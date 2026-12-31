#!/usr/bin/env python3
"""Confere, por item, a aritmética de IBS e CBS de NF-e/NFC-e (modelos 55 e 65).

Fórmulas da NT 2025.002-RTC v1.62. Não confirma enquadramento, direito a crédito, autorização ou XSD.
A tela mostra só o resumo, com problemas iguais agrupados; o detalhe por item vai para --out.
Não cobre monofásico, ZFM/ALC, tributação regular nem ajustes: esses itens saem como NAO_COBERTO.
"""
import argparse, csv, json, re, sys, zipfile
from datetime import date
from decimal import Decimal as D
from pathlib import Path
from lxml import etree
from conferir_calculos import NUM, chave_ok, tributo
from inspecionar_xml import entries, parser

NS = {"n": "http://www.portalfiscal.inf.br/nfe"}
TOL = D("0.01")
MAX_NOTAS, MAX_BYTES = 5000, 1024 ** 3  # lote mensal; um XML por vez na memória
CANCELA = {"110111", "110112"}
# Alíquotas gerais (CBS, IBS UF, IBS município) por data de emissão. Mesma fonte e data de references/vigencias.md: atualizar junto.
# Até 28/02/2027 a SEFAZ aceita também o conjunto de 2026 (NT 2025.002 v1.62, observação 1).
ACEITA_2026_ATE = "2027-02-28"
GERAIS = (("2026-01-01", "2026-12-31", ("0.9", "0.1", "0")), ("2027-01-01", "2027-12-31", ("10.4", "0.05", "0.05")))
BASICOS = {"vBC", "gIBSUF", "gIBSMun", "vIBS", "gCBS"}
GRUPOS = (("IBS_UF", "gIBSUF", "pIBSUF", "vIBSUF", "vRedBCIBS"),
          ("IBS_MUN", "gIBSMun", "pIBSMun", "vIBSMun", "vRedBCIBS"),
          ("CBS", "gCBS", "pCBS", "vCBS", "vRedBCCBS"))

def num(el, caminho):
    """None = ausente; ValueError = presente e não numérico."""
    t = el.findtext("/".join("n:" + p for p in caminho.split("/")), namespaces=NS) if el is not None else None
    if t is None:
        return None
    if not NUM.fullmatch(t.strip()):
        raise ValueError("Valor não numérico em " + caminho)
    return D(t.strip())

def nome(el): return etree.QName(el).localname

def comparar(campo, xml, esperado):
    esperado += 0  # evita "-0.00"
    st = "AUSENTE" if xml is None else "OK" if abs(xml - esperado) <= TOL else "DIVERGENTE"
    return {"campo": campo, "xml": None if xml is None else str(xml), "esperado": str(esperado), "status": st}

def tabela_oficial():
    """Cópia datada da tabela de cClassTrib da SVRS (atualizar_cclasstrib.py). Sem o arquivo, não avalia."""
    p = Path(__file__).resolve().parents[1] / "assets" / "cclasstrib.csv"
    if not p.is_file(): return {}
    with p.open(encoding="utf-8", newline="") as f: return {r["codigo"]: r for r in csv.DictReader(f, delimiter=";")}
OFICIAL = tabela_oficial()
CONSULTA = "/".join(reversed(next(iter(OFICIAL.values()))["consulta"].split("-"))) if OFICIAL else None

def idade_tabela(hoje=None):
    """Dias desde a consulta da cópia da tabela oficial."""
    return (date.fromisoformat(hoje or date.today().isoformat()) - date.fromisoformat(next(iter(OFICIAL.values()))["consulta"])).days if OFICIAL else 0

def pela_tabela(cod, g, emissao, modelo):
    """Avisos do código contra a cópia da tabela: existência, vigência, modelo e percentual de redução."""
    t = OFICIAL.get(cod)
    if not OFICIAL: return []
    if t is None: return [f"Código {cod} não consta na tabela oficial de cClassTrib (cópia de {CONSULTA})"]
    out = []
    if emissao and (emissao < t["inicio"] or (t["fim"] and emissao >= t["fim"])): out.append(f"Código {cod} fora da vigência na data da nota, pela tabela oficial (cópia de {CONSULTA})")
    if t[{"55": "nfe", "65": "nfce"}.get(modelo, "nfe")] == "0": out.append(f"Código {cod} não é indicado para este modelo de nota, pela tabela oficial (cópia de {CONSULTA})")
    for nome_t, grupo, col in (("CBS", "gCBS", "reducao_cbs"), ("IBS", "gIBSUF", "reducao_ibs")):
        if g is None or g.find("n:" + grupo, NS) is None: continue
        x, esp = num(g, grupo + "/gRed/pRedAliq") or D(0), D(t[col])
        if x != esp: out.append(f"Redução de {nome_t} do código {cod}: {pc(x)} na nota e {pc(esp)} na tabela oficial (cópia de {CONSULTA})")
    return out

def pc(v): return format(v.normalize(), "f").replace(".", ",") + "%"

def item(det, redutor, emissao="", modelo=None):
    r = {"item": det.get("nItem"), **{k: det.findtext("n:prod/n:" + k, namespaces=NS) for k in ("cProd", "xProd", "NCM", "CFOP")},
         "conferencias": [], "alertas": [], "nao_coberto": []}
    ib = det.find("n:imposto/n:IBSCBS", NS)
    if ib is None:
        r["status"] = "SEM_GRUPO_IBSCBS"
        return r, None
    r["CST"] = ib.findtext("n:CST", namespaces=NS)
    r["cClassTrib"] = ib.findtext("n:cClassTrib", namespaces=NS)
    if not r["cClassTrib"]:
        r["alertas"].append("cClassTrib ausente")
    elif r["CST"] and not r["cClassTrib"].startswith(r["CST"]):
        r["alertas"].append("cClassTrib não começa pelo CST informado; conferir na tabela oficial")
    g = ib.find("n:gIBSCBS", NS)
    if r["cClassTrib"]: r["alertas"] += pela_tabela(r["cClassTrib"].strip()[:20], g, emissao, modelo)
    extras = [nome(e) for e in ib if isinstance(e.tag, str) and nome(e) not in ("CST", "cClassTrib", "indDoacao", "gIBSCBS")]
    if g is None:
        r["nao_coberto"] = extras
        r["status"] = "NAO_COBERTO" if extras else "SEM_VALORES"
        return r, None
    extras += [nome(e) for e in g if isinstance(e.tag, str) and nome(e) not in BASICOS]
    r["nao_coberto"] = sorted(set(extras))
    base = num(g, "vBC")
    if base is None:
        r["status"] = "ERRO_ESTRUTURA"; r["alertas"].append("vBC ausente")
        return r, None
    tot = {"vBC": base}
    r["aliquotas"] = [None if x is None else str(x.normalize()) for x in (num(g, "gCBS/pCBS"), num(g, "gIBSUF/pIBSUF"), num(g, "gIBSMun/pIBSMun"))]
    for rot, grupo, p, v, red_bc in GRUPOS:
        e = g.find("n:" + grupo, NS)
        aliq = num(e, p)
        if aliq is None:
            r["conferencias"].append({"campo": p, "xml": None, "esperado": None, "status": "AUSENTE"})
            continue
        tem_red = e.find("n:gRed", NS) is not None
        red_base = det.findtext(".//n:" + red_bc, namespaces=NS)
        c = tributo(base, aliq, reducao=num(e, "gRed/pRedAliq") if tem_red else None,
                    redutor=redutor if tem_red else None, diferimento=num(e, "gDif/pDif"),
                    devolucao=num(e, "gDevTrib/vDevTrib"), reducao_base=D(red_base) if red_base else None)
        if tem_red:
            r["conferencias"].append(comparar(grupo + "/gRed/pAliqEfet", num(e, "gRed/pAliqEfet"), c["aliquota_efetiva"]))
        if e.find("n:gDif", NS) is not None:
            r["conferencias"].append(comparar(grupo + "/gDif/vDif", num(e, "gDif/vDif"), c["diferimento"]))
        cv = comparar(v, num(e, v), c["valor"])
        if cv["status"] == "DIVERGENTE":
            x, dif, dev, rb = num(e, v), num(e, "gDif/pDif"), num(e, "gDevTrib/vDevTrib"), D(red_base) if red_base else None
            red = dict(reducao=num(e, "gRed/pRedAliq"), redutor=redutor) if tem_red else {}
            if tem_red and abs(x - tributo(base, aliq, diferimento=dif, devolucao=dev, reducao_base=rb)["valor"]) <= TOL:
                cv["indicio"] = "valor bate com a alíquota cheia, sem a redução informada"
            elif dif and abs(x - tributo(base, aliq, devolucao=dev, reducao_base=rb, **red)["valor"]) <= TOL:
                cv["indicio"] = "valor bate sem descontar o diferimento informado"
            elif abs(x - c["valor"]) <= D("0.05"): cv["indicio"] = "diferença de centavos, possível arredondamento"
        r["conferencias"].append(cv)
        tot[v] = num(e, v) or D(0)
    cred = "gCredPresOper" in extras
    if "vIBSUF" in tot and "vIBSMun" in tot and not cred:
        r["conferencias"].append(comparar("vIBS", num(g, "vIBS"), tot["vIBSUF"] + tot["vIBSMun"]))
    tot["vIBS"] = num(g, "vIBS") or D(0)
    co = ib.find("n:gCredPresOper", NS)
    if co is not None:
        bc = num(co, "vBCCredPres")
        for sub in ("gIBSCredPres", "gCBSCredPres"):
            pc = num(co, sub + "/pCredPres")
            if bc is not None and pc is not None and num(co, sub + "/vCredPres") is not None:
                r["conferencias"].append(comparar(sub + "/vCredPres", num(co, sub + "/vCredPres"), tributo(bc, pc)["valor"]))
        r["alertas"].append("Crédito presumido: só base x percentual; o direito e a dedução dependem da tabela cCredPres")
    ruim = any(c["status"] != "OK" for c in r["conferencias"])
    outros = [x for x in r["nao_coberto"] if x != "gCredPresOper"]
    r["status"] = "DIVERGENTE" if ruim else "NAO_COBERTO" if outros else "ALERTA" if r["alertas"] else "ARITMETICA_OK"
    return r, tot

def doc(inf, quem): return next((t for k in ("CNPJ", "CPF", "idEstrangeiro") if (t := inf.findtext(f"n:{quem}/n:{k}", namespaces=NS))), None)

def longo(p):
    """No Windows, caminho acima de 260 caracteres some da listagem sem erro; o prefixo evita isso."""
    r = str(p.resolve())
    return Path("\\\\?\\" + r) if sys.platform == "win32" and not r.startswith("\\\\") else p

def fora_da_geral(emissao, itens, ente=None):
    """Alíquota destacada diferente da geral na data. É aviso: regime específico pode ter outra. Fora do período conhecido, não avalia."""
    geral = next((g for a, b, g in GERAIS if a <= emissao <= b), None)
    if not geral: return None
    if ente:  # compra governamental: regras UB18-20, UB37-20 e UB56-20 da NT; antes de 01/03/2027 não avalia
        geral = {"1": ("10.5", "0", "0"), "2": ("10.4", "0.1", "0"), "3": ("10.4", "0.1", "0"), "4": ("10.4", "0", "0.1")}.get(ente) if "2027-03-01" <= emissao <= "2027-12-31" else None
        if not geral: return None
    achou, efeito = {}, D(0)
    antiga = GERAIS[0][2] if "2027-01-01" <= emissao <= ACEITA_2026_ATE else None
    for i in itens:
        if antiga and all(x is None or D(x) == D(g) for x, g in zip(i.get("aliquotas") or (), antiga)): continue
        vals = {c["campo"]: c["xml"] for c in i["conferencias"]}
        for nome_t, campo, x, g in zip(("CBS", "IBS estadual", "IBS municipal"), ("vCBS", "vIBSUF", "vIBSMun"), i.get("aliquotas") or (), geral):
            if x is None or D(x) == D(g): continue
            achou.setdefault((nome_t, format(D(x), "f"), g), None)
            if D(x) and vals.get(campo): efeito += D(vals[campo]) * (1 - D(g) / D(x))
    if not achou: return None
    v = lambda s: s.replace(".", ",") + "%"
    return {"texto": "alíquota diferente da geral na data: " + ", ".join(f"{t} {v(x)} (geral {v(g)})" for t, x, g in achou), "efeito": str(efeito.quantize(TOL))}

def cruzar(docs):
    """Marca arquivo repetido (mesma chave) e nota com evento de cancelamento no mesmo lote."""
    cancel = {}
    for d in docs:
        if d["status"] == "EVENTO" and d["tpEvento"] in CANCELA and cancel.get(d["chave"]) != "registrado": cancel[d["chave"]] = "registrado" if d.get("cStat") in ("135", "136", "155") else "sem comprovante"
    vistas = {}
    for k, d in enumerate(docs):
        ch = d.get("chave")
        if "itens" not in d or not ch: continue
        if ch in cancel: d["cancelamento"] = cancel[ch]
        if ch not in vistas: vistas[ch] = k; continue
        o = docs[vistas[ch]]
        if (o["itens"], o["totais"]) != (d["itens"], d["totais"]): o["conflito"] = d["conflito"] = True; continue
        fica, sai = (k, vistas[ch]) if o["protocolo_cStat"] is None and d["protocolo_cStat"] else (vistas[ch], k)
        docs[sai] = {"id": docs[sai]["id"], "status": "DUPLICADO", "nNF": d["nNF"], "arquivo": docs[sai].get("arquivo"), "repete": docs[fica]["id"]}
        vistas[ch] = fica
    return docs

def conferir(data, ident):
    root = etree.fromstring(data, parser())
    if root.getroottree().docinfo.doctype:
        raise ValueError("DTD não permitido.")
    inf = root if nome(root) == "infNFe" else root.find(".//n:infNFe", NS)
    if inf is None:
        ev = root if nome(root) == "infEvento" else root.find(".//n:evento/n:infEvento", NS)
        if ev is not None: return {"id": ident, "status": "EVENTO", "tpEvento": ev.findtext("n:tpEvento", namespaces=NS), "cStat": root.findtext(".//n:retEvento/n:infEvento/n:cStat", namespaces=NS), "chave": ev.findtext("n:chNFe", namespaces=NS)}
        return {"id": ident, "status": "MODELO_NAO_SUPORTADO"}
    redutor = num(inf, "ide/gCompraGov/pRedutor")
    itens, soma = [], {}
    emissao, modelo = (inf.findtext("n:ide/n:dhEmi", namespaces=NS) or "")[:10], inf.findtext("n:ide/n:mod", namespaces=NS)
    completo = True
    for det in inf.findall("n:det", NS):
        r, t = item(det, redutor, emissao, modelo)
        itens.append(r)
        if t is None:
            completo = completo and r["status"] == "SEM_GRUPO_IBSCBS"
            continue
        for k, v in t.items(): soma[k] = soma.get(k, D(0)) + v
    totais = []
    tt = inf.find("n:total/n:IBSCBSTot", NS)
    if soma and completo:
        for campo, cam in (("vBC", "vBCIBSCBS"), ("vIBSUF", "gIBS/gIBSUF/vIBSUF"), ("vIBSMun", "gIBS/gIBSMun/vIBSMun"),
                           ("vIBS", "gIBS/vIBS"), ("vCBS", "gCBS/vCBS")):
            x, s = num(tt, cam), soma.get(campo, D(0))
            totais.append({"campo": cam, "xml": None if x is None else str(x), "soma_itens": str(s),
                           "status": "AUSENTE" if x is None else "OK" if x == s else "DIVERGENTE"})
    st = [i["status"] for i in itens] + ["DIVERGENTE" for t in totais if t["status"] != "OK"]
    ordem = ("ERRO_ESTRUTURA", "DIVERGENTE", "NAO_COBERTO", "SEM_VALORES", "SEM_GRUPO_IBSCBS", "ALERTA", "ARITMETICA_OK")
    prot = root.find(".//n:protNFe/n:infProt/n:cStat", NS)
    return {"id": ident, "nNF": inf.findtext("n:ide/n:nNF", namespaces=NS), "tpAmb": inf.findtext("n:ide/n:tpAmb", namespaces=NS),
            "chave": (inf.get("Id") or "").removeprefix("NFe") or None, "serie": inf.findtext("n:ide/n:serie", namespaces=NS), "finNFe": inf.findtext("n:ide/n:finNFe", namespaces=NS),
            "fornecedor": inf.findtext("n:emit/n:xNome", namespaces=NS), "doc_fornecedor": doc(inf, "emit"), "doc_destinatario": doc(inf, "dest"),
            "emissao": emissao, "ficticio": bool(re.search(rb"<!--(?:(?!-->).)*(fict[i\xc3]|exemplo)", data, re.I | re.S)), "aliquota_geral": fora_da_geral(emissao, itens, inf.findtext("n:ide/n:gCompraGov/n:tpEnteGov", namespaces=NS)), "protocolo_cStat": None if prot is None else prot.text, "status": next((o for o in ordem if o in st), "SEM_ITENS"),
            "itens": itens, "totais": totais}

def resumir(docs, max_grupos=20, max_exemplos=3, hoje=None):
    """Agrupa problemas iguais. O tamanho cresce com os tipos de problema, não com o lote."""
    grupos = {}
    def soma(chave, onde, dif=None):
        g = grupos.setdefault(chave, {"n": 0, "dif": D(0), "tem": False, "ex": []})
        g["n"] += 1
        if dif is not None: g["dif"] += dif; g["tem"] = True
        if len(g["ex"]) < max_exemplos: g["ex"].append(onde)
    cont, n_itens = {}, 0
    for d in docs:
        cont[d["status"]] = cont.get(d["status"], 0) + 1
        ref = d["id"] + (f" (nota {d['nNF'][:9]})" if d.get("nNF") else "")
        if "itens" not in d: soma((d["status"],), ref)
        for i in d.get("itens", []):
            n_itens += 1
            cls, onde = f"CST {i.get('CST')} cClassTrib {i.get('cClassTrib')}", f"{ref} item {i['item']}"
            for c in i["conferencias"]:
                if c["status"] == "OK": continue
                dif = D(c["xml"]) - D(c["esperado"]) if c["xml"] is not None and c["esperado"] is not None else None
                soma((c["status"], c["campo"], cls) + ((c["indicio"],) if c.get("indicio") else ()),
                     onde + (f": XML {c['xml']}, esperado {c['esperado']}" if dif is not None else ""), dif)
            for a in i["alertas"]: soma(("ALERTA", a), onde)
            for x in i["nao_coberto"]:
                if x != "gCredPresOper": soma(("NAO_COBERTO", x), onde)
            if i["status"] in ("SEM_GRUPO_IBSCBS", "SEM_VALORES"): soma((i["status"],), onde)
        for t in d.get("totais", []):
            if t["status"] != "OK":
                soma((t["status"], "total " + t["campo"]), ref + f": XML {t['xml']}, soma dos itens {t['soma_itens']}",
                     D(t["xml"]) - D(t["soma_itens"]) if t["xml"] is not None else None)
    ls = [f"Documentos: {len(docs)} | Itens: {n_itens} | " + ", ".join(f"{k}: {v}" for k, v in sorted(cont.items()))]
    notas = [d for d in docs if "itens" in d]
    if notas:
        datas = sorted(d["emissao"] for d in notas if d.get("emissao"))
        ls.append(f"Emissão: {datas[0]} a {datas[-1]}" if datas else "Emissão: não informada")
        for rot, sel in (("em homologação (tpAmb 2)", [d for d in notas if d.get("tpAmb") == "2"]),
                         ("sem protocolo no arquivo", [d for d in notas if d.get("protocolo_cStat") is None]),
                         ("com evento de cancelamento no lote", [d for d in notas if d.get("cancelamento")]),
                         ("com emissão no futuro", [d for d in notas if (d.get("emissao") or "") > (hoje or date.today().isoformat())]),
                         ("com chave de acesso ausente ou inválida", [d for d in notas if chave_ok(d.get("chave")) is False]),
                         ("com a mesma chave e conteúdo diferente", [d for d in notas if d.get("conflito")]),
                         ("com protocolo diferente de 100/150", [d for d in notas if d.get("protocolo_cStat") not in (None, "100", "150")])):
            if sel: ls.append(f"- {len(sel)} {rot}; ex.: " + ", ".join(d["id"] for d in sel[:max_exemplos]))
        for d in [d for d in notas if d.get("aliquota_geral")][:max_exemplos]:
            ls.append(f"- VERIFICAR {d['id']} (nota {str(d['nNF'])[:9]}): {d['aliquota_geral']['texto']}; efeito aproximado {d['aliquota_geral']['efeito']}")
        fora = sum(bool(d.get("aliquota_geral")) for d in notas)
        if fora > max_exemplos: ls.append(f"  {fora} nota(s) ao todo com alíquota diferente da geral")
        cods = {}
        for d in notas:
            for i in d["itens"]:
                if i.get("cClassTrib"): cods[i["cClassTrib"][:6]] = cods.get(i["cClassTrib"][:6], 0) + 1
        if cods: ls.append("cClassTrib na entrada" + (f" (comparados com a tabela oficial de {CONSULTA}): " if OFICIAL else " (conferir na tabela oficial): ") + ", ".join(f"{k} ({n})" for k, n in sorted(cods.items(), key=lambda kv: (-kv[1], kv[0]))[:15]) + (f" e mais {len(cods) - 15}" if len(cods) > 15 else ""))
        if cods and idade_tabela() > 30: ls.append(f"ATENÇÃO: a cópia da tabela de cClassTrib tem {idade_tabela()} dias; confirmar na tabela atual os códigos acusados e ver se há versão nova da skill.")
        ficticios = [d["id"] for d in notas if d.get("ficticio")]
        if ficticios: ls.append(f"- {len(ficticios)} com comentário que declara o arquivo fictício ou de exemplo; ex.: " + ", ".join(ficticios[:max_exemplos]))
    peso = {"ERRO_ESTRUTURA": 0, "ERRO_LEITURA": 0, "DIVERGENTE": 1, "AUSENTE": 2, "NAO_COBERTO": 3}
    ordem = sorted(grupos.items(), key=lambda kv: (peso.get(kv[0][0], 4), -kv[1]["n"], kv[0]))
    for k, g in ordem[:max_grupos]:
        ls.append(f"- {' | '.join(k)} | {g['n']} ocorrência(s)" + (f" | diferença somada {g['dif']}" if g["tem"] else ""))
        ls.append("  ex.: " + "; ".join(g["ex"]))
    if len(ordem) > max_grupos:
        ls.append(f"ATENÇÃO: mais {len(ordem) - max_grupos} grupo(s) não exibido(s); usar --grupos ou o arquivo de detalhe.")
    return "\n".join(ls)

def main():
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("inputs", nargs="+", type=Path, help="XML, ZIP ou pasta com XML"); ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--grupos", type=int, default=20, help="máximo de grupos na tela")
    ap.add_argument("--xlsx", type=Path, help="gera também a planilha de trabalho")
    ap.add_argument("--hoje", help="data de referência AAAA-MM-DD para acusar emissão futura; padrão: hoje")
    a = ap.parse_args()
    if a.out.exists() or (a.xlsx and a.xlsx.exists()): ap.error("Saída já existe; não substituir arquivos.")
    if a.xlsx and a.xlsx.suffix.lower() != ".xlsx": ap.error("A planilha deve terminar em .xlsx.")
    if a.xlsx:
        try: import planilha_lote
        except ImportError: ap.error("Falta a biblioteca openpyxl; repetir sem --xlsx.")
    if a.hoje and not re.fullmatch(r"\d{4}-\d\d-\d\d", a.hoje): ap.error("--hoje deve ser AAAA-MM-DD.")
    docs, nomes = [], {}
    arquivos = [f for p in a.inputs for f in (sorted(x for x in longo(p).rglob("*") if x.suffix.lower() == ".xml" and not x.is_dir()) if p.is_dir() else [longo(p)])]
    try:
        for ident, data in entries(arquivos, MAX_NOTAS, MAX_BYTES, nomes):
            try: docs.append(conferir(data, ident))
            except (ValueError, etree.LxmlError): docs.append({"id": ident, "status": "ERRO_LEITURA"})
            docs[-1]["arquivo"] = nomes[ident]
    except (OSError, ValueError, zipfile.BadZipFile) as e:
        print("Falha na leitura das entradas:", e, file=sys.stderr); return 2
    if not docs: print("Nenhum XML encontrado.", file=sys.stderr); return 2
    cruzar(docs)
    rel = {"base": "NT 2025.002-RTC v1.62; conferir se há versão posterior",
           "limite": "Conferência aritmética. ARITMETICA_OK não confirma cClassTrib, alíquota vigente, crédito, XSD ou autorização.",
           "documentos": docs}
    with a.out.open("x", encoding="utf-8") as f: json.dump(rel, f, ensure_ascii=False, indent=2)
    print(resumir(docs, a.grupos, hoje=a.hoje))
    if a.xlsx:
        cont, cortadas, reter, forn = planilha_lote.gerar(docs, a.xlsx, a.hoje)
        print("Planilha:", a.xlsx.name, "|", ", ".join(f"{k}: {v}" for k, v in cont.items()) + (f" | ATENÇÃO: {cortadas} pendências fora da aba" if cortadas else ""))
        for n, m in reter[:10]: print(f"- RETER {n}: {m}")
        if len(reter) > 10: print(f"  e mais {len(reter) - 10} a reter; ver a aba Notas")
        if forn: print("Fornecedores com mais notas a reter:", "; ".join(f"{str(n)[:40]} ({q})" for n, q in forn[:3]))
    print("Detalhe por item em", a.out.name, "| Só aritmética: não confirma cClassTrib, crédito nem autorização.")
    return 0

if __name__ == "__main__": sys.exit(main())
