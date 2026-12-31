#!/usr/bin/env python3
"""Planilha de trabalho da conferência de lote: o que reter, por quê e quem resolve. Usada por conferir_xml_rtc.py --xlsx.

Os valores são gravados prontos, para abrir em qualquer visualizador. Só o andamento usa fórmula.
Não decide crédito, enquadramento nem autorização; vale para qualquer ERP.
"""
import argparse, json, re, sys
from datetime import date
from decimal import Decimal as D
from pathlib import Path
from openpyxl import Workbook
from conferir_calculos import chave_ok
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

NAVY, TEAL = "183D54", "176B5B"
COR = {"RETER": ("FDEBE9", "A63232"), "VERIFICAR": ("FFF2DD", "945616"), "SEM DIVERGÊNCIA": ("E7F3F0", TEAL), "IGNORAR": ("EAF0F4", "51636D")}
MAX_LINHAS = 100_000
TRIBUTO = {"vCBS": "CBS", "vIBSUF": "IBS", "vIBSMun": "IBS"}  # só estes entram nas somas, para não contar duas vezes
FIN = {"1": "1 normal", "2": "2 complementar", "3": "3 ajuste", "4": "4 devolução"}
ANDAMENTO = ("a tratar", "com o Fiscal", "com Compras", "com o fornecedor", "resolvida")
PEDIR = "Fiscal define o tratamento e o que corrigir; depois Compras pede ao fornecedor"

def explicar(status, campo, indicio=None):
    """(problema, ação, responsável) para uma verificação que não fechou."""
    if campo.startswith("total "):
        return "Total da nota diferente da soma dos itens", PEDIR, "Fiscal"
    if status == "AUSENTE":
        return "Campo ausente no XML", "Fiscal verifica se o campo era exigido; se era, Compras pede a correção", "Fiscal"
    if campo.endswith("pAliqEfet"): return "Alíquota efetiva não corresponde à redução informada", PEDIR, "Fiscal"
    if campo.endswith("vDif"): return "Valor diferido não corresponde ao percentual informado", PEDIR, "Fiscal"
    if campo.endswith("vCredPres"): return "Crédito presumido não corresponde a base × percentual", PEDIR, "Fiscal"
    if campo == "vIBS": return "IBS diferente da soma de UF e município", PEDIR, "Fiscal"
    if indicio and indicio.startswith("diferença de centavos"): return "Valor não corresponde a base, alíquota, redução e diferimento informados", "Fiscal decide se aceita a diferença de centavos ou se pede correção", "Fiscal"
    return "Valor não corresponde a base, alíquota, redução e diferimento informados", PEDIR, "Fiscal"

SITUACAO = {
    "SEM_GRUPO_IBSCBS": ("Item sem IBS e CBS", "Fiscal verifica se o fornecedor estava dispensado do destaque na data"),
    "SEM_VALORES": ("Item com classificação e sem valores", "Fiscal verifica se o tratamento dispensa os valores"),
    "ERRO_ESTRUTURA": ("Item sem a base de cálculo", "Fiscal verifica o XML original; se faltar, Compras pede a correção"),
    "ERRO_LEITURA": ("Arquivo não pôde ser lido", "TI obtém o XML original de novo"),
    "MODELO_NAO_SUPORTADO": ("Documento não é NF-e nem NFC-e", "Conferir à parte, pela regra do próprio documento"),
    "SEM_ITENS": ("Nota sem itens", "TI obtém o XML original de novo")}

def pendencias(d):
    """Uma linha por problema: item, produto, campo, valores, tributo somável, problema, indício, ação, responsável."""
    out = []
    def add(i, campo, xml, esp, problema, indicio, acao, quem, trib=None):
        dif = D(xml) - D(esp) if xml is not None and esp is not None else None
        out.append({"item": i, "campo": campo, "xml": xml, "esperado": esp, "dif": dif, "tributo": trib if dif is not None else None,
                    "problema": problema, "indicio": indicio, "acao": acao, "quem": quem})
    if "itens" not in d or d["status"] == "SEM_ITENS":
        if d["status"] in SITUACAO:
            p, a = SITUACAO[d["status"]]; add(None, None, None, None, p, None, a, "TI" if a.startswith("TI") else "Fiscal")
        return out
    for i in d["itens"]:
        for c in i["conferencias"]:
            if c["status"] == "OK": continue
            p, a, q = explicar(c["status"], c["campo"], c.get("indicio"))
            add(i, c["campo"], c["xml"], c["esperado"], p, c.get("indicio"), a, q, TRIBUTO.get(c["campo"]))
        for x in i["alertas"]:
            if i["status"] != "ERRO_ESTRUTURA": add(i, None, None, None, x, None, "Fiscal confere na tabela oficial vigente na data; se confirmar o erro, não lançar", "Fiscal")
        for x in i["nao_coberto"]:
            if x != "gCredPresOper": add(i, x, None, None, "Grupo não coberto por esta conferência", None, "Fiscal confere à parte", "Fiscal")
        if i["status"] in SITUACAO:
            p, a = SITUACAO[i["status"]]; add(i, None, None, None, p, None, a, "Fiscal")
    for t in d["totais"]:
        if t["status"] != "OK":
            p, a, q = explicar(t["status"], "total " + t["campo"]); add(None, "total " + t["campo"], t["xml"], t["soma_itens"], p, None, a, q)
    return out

def avisos(d, hoje):
    """Problemas da nota inteira: (reter?, motivo, ação, responsável)."""
    if "itens" not in d: return []
    out, prot = [], d.get("protocolo_cStat")
    if d.get("cancelamento"): out.append((True, "há evento de cancelamento no lote" + ("" if d["cancelamento"] == "registrado" else ", sem comprovante de registro"), "Fiscal confirma o cancelamento na SEFAZ", "Fiscal"))
    if d.get("conflito"): out.append((True, "mesma chave com conteúdo diferente no lote", "Fiscal obtém o XML autorizado e descarta o outro", "Fiscal"))
    if d.get("tpAmb") == "2": out.append((True, "nota de homologação, sem valor fiscal", "Fiscal confirma; depois Compras pede a nota de produção", "Fiscal"))
    if prot not in (None, "100", "150"): out.append((True, f"protocolo {prot}, que não é de autorização", "Fiscal consulta a situação na SEFAZ", "Fiscal"))
    if (d.get("emissao") or "") > hoje: out.append((True, "data de emissão no futuro", "Fiscal confere a data e a autorização na SEFAZ", "Fiscal"))
    if d.get("aliquota_geral"): out.append((False, d["aliquota_geral"]["texto"], f"Fiscal confere a alíquota vigente e se há regra específica; efeito aproximado na nota: R$ {br(d['aliquota_geral']['efeito'])}", "Fiscal"))
    if prot is None: out.append((False, "sem protocolo no arquivo", "Fiscal confirma a autorização na SEFAZ", "Fiscal"))
    if chave_ok(d.get("chave")) is False: out.append((False, "chave de acesso ausente ou inválida", "Fiscal confere a chave na SEFAZ", "Fiscal"))
    return out

def br(v): return f"{D(v):,.2f}".translate(str.maketrans(",.", ".,"))

def fora_da_soma(d):
    """Nota sem efeito fiscal, ou repetida em conflito, não entra nos valores."""
    return d.get("cancelamento") or d.get("conflito") or d.get("tpAmb") == "2" or d.get("protocolo_cStat") not in (None, "100", "150")

def decidir(d, pend, av):
    """Decisão sugerida e motivos. Nunca 'pode lançar': a conferência é só aritmética."""
    if d["status"] == "DUPLICADO": return "IGNORAR", f"arquivo repetido de {d['repete']}"
    if d["status"] == "EVENTO": return "IGNORAR", "é um evento, não uma nota"
    if "itens" not in d or d["status"] == "SEM_ITENS":
        return ("VERIFICAR" if d["status"] == "MODELO_NAO_SUPORTADO" else "RETER"), SITUACAO[d["status"]][0]
    graves = ("Campo ausente no XML", SITUACAO["ERRO_ESTRUTURA"][0])
    reter = [m for r, m, *_ in av if r]; ver = [m for r, m, *_ in av if not r]
    for p in pend:
        grave = p["dif"] is not None or p["problema"] in graves
        m = p["indicio"] or p["problema"] + (f" ({p['campo'].split('/')[-1]}: R$ {br(p['dif'])})" if str(p["campo"]).startswith("total ") and p["dif"] else ""); alvo = reter if grave else ver
        if m not in alvo: alvo.append(m)
    txt = reter + ver
    return ("RETER" if reter else "VERIFICAR" if ver else "SEM DIVERGÊNCIA"), "; ".join(txt[:4]) + (f"; e mais {len(txt) - 4}" if len(txt) > 4 else "") or "a aritmética fecha"

def data(v): return "/".join(reversed(v.split("-"))) if v and re.fullmatch(r"\d{4}-\d\d-\d\d", v) else v

def limpo(v):
    return re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", " ", v)[:500] if isinstance(v, str) else float(v) if isinstance(v, D) else v

def aba(wb, nome, titulo, nota, cab, linhas, larg, fmt=()):
    w = wb.create_sheet(nome); w["A1"] = titulo; w["A1"].font = Font(bold=True, size=14, color=NAVY)
    w["A2"] = nota; w["A2"].font = Font(size=10, color="51636D")
    borda = Border(bottom=Side(style="thin", color="D3DDE1")); topo = Alignment(wrap_text=True, vertical="top")
    for j, c in enumerate(cab, 1):
        x = w.cell(4, j, c); x.font = Font(bold=True, color="FFFFFF"); x.fill = PatternFill("solid", fgColor=NAVY); x.alignment = Alignment(wrap_text=True, vertical="center")
        w.column_dimensions[get_column_letter(j)].width = larg[j - 1]
    for i, r in enumerate(linhas, 5):
        for j, v in enumerate(r, 1):
            v = limpo(v); x = w.cell(i, j); x.value = v
            if isinstance(v, str): x.data_type = "s"  # texto do XML nunca vira fórmula
            x.alignment = topo; x.border = borda
            if isinstance(v, float): x.number_format = '#,##0.00##' if j in fmt else '#,##0.00'
            if v in COR: x.fill = PatternFill("solid", fgColor=COR[v][0]); x.font = Font(bold=True, color=COR[v][1])
    w.freeze_panes = w.cell(5, 1); w.sheet_view.showGridLines = False
    if linhas: w.auto_filter.ref = f"A4:{get_column_letter(len(cab))}{4 + len(linhas)}"
    w.page_setup.orientation = "landscape"; w.page_setup.fitToWidth = 1; w.page_setup.fitToHeight = 0; w.sheet_properties.pageSetUpPr.fitToPage = True
    w.print_title_rows = "4:4"
    return w

def lista(w, col, linhas, valores):
    if not linhas: return
    dv = DataValidation(type="list", formula1='"' + ",".join(valores) + '"', allow_blank=True, showErrorMessage=True)
    w.add_data_validation(dv); dv.add(f"{col}5:{col}{4 + linhas}")
    for r in range(5, 5 + linhas): w[f"{col}{r}"].fill = PatternFill("solid", fgColor="FFF4D6")

def gerar(docs, destino, hoje=None):
    hoje = hoje or date.today().isoformat()
    notas, pends, forn, probl, aliq, dest = [], [], {}, {}, {}, {}
    cont = dict.fromkeys(COR, 0); val = {k: [D(0), D(0)] for k in ("CBS", "IBS")}
    for d in docs:
        ps = pendencias(d); vale = not fora_da_soma(d); av = avisos(d, hoje); dec, motivo = decidir(d, ps, av); cont[dec] += 1
        ps += [{"item": None, "campo": None, "xml": None, "esperado": None, "dif": None, "tributo": None, "problema": m[0].upper() + m[1:], "indicio": None, "acao": ac, "quem": q} for _, m, ac, q in av]
        soma = {k: [D(0), D(0)] for k in val}
        for p in ps:
            if p["tributo"] and vale: soma[p["tributo"]][0 if p["dif"] > 0 else 1] += p["dif"]
            g = probl.setdefault((p["problema"], p["indicio"] or ""), [0, set(), D(0)]); g[0] += 1; g[1].add(d["id"])
            if p["tributo"] and vale: g[2] += p["dif"]
            i = p["item"] or {}
            pends.append([d["id"], d.get("nNF"), d.get("fornecedor"), i.get("item"), i.get("cProd"), i.get("xProd"), i.get("NCM"), i.get("CFOP"), i.get("CST"), i.get("cClassTrib"),
                          p["campo"], D(p["xml"]) if p["xml"] is not None else None, D(p["esperado"]) if p["esperado"] is not None else None, p["dif"],
                          p["problema"], p["indicio"], p["acao"], p["quem"], ANDAMENTO[0], None if d.get("nNF") else d.get("arquivo"), None, (list(COR).index(dec), -abs(p["dif"] or 0))])
        for k in val:
            for s in (0, 1): val[k][s] += soma[k][s]
        notas.append([d["id"], d.get("arquivo"), d.get("nNF"), d.get("serie"), d.get("fornecedor"), d.get("doc_fornecedor"), d.get("doc_destinatario"), data(d.get("emissao")),
                      FIN.get(d.get("finNFe"), d.get("finNFe")), len(d["itens"]) if "itens" in d else None, dec, motivo,
                      sum(soma["CBS"]) if "itens" in d else None, sum(soma["IBS"]) if "itens" in d else None, d.get("chave") if "itens" in d else None])
        if "itens" in d:
            k = d.get("doc_destinatario") or "não informado"; dest[k] = dest.get(k, 0) + 1
            f = forn.setdefault(d.get("doc_fornecedor") or d.get("fornecedor") or "não informado", [d.get("fornecedor"), 0, 0, 0, D(0), D(0), D(0), D(0)])
            f[1] += 1; f[2] += dec == "RETER"; f[3] += len(ps)
            for n, (k, s) in enumerate((("CBS", 0), ("CBS", 1), ("IBS", 0), ("IBS", 1)), 4): f[n] += soma[k][s]
            for i in d["itens"]:
                if i.get("aliquotas"):
                    k = ((d.get("emissao") or "")[:7] or "sem data", *i["aliquotas"]); aliq[k] = aliq.get(k, 0) + 1
    ordem = list(COR); notas.sort(key=lambda r: (ordem.index(r[10]), -abs(r[12] or 0) - abs(r[13] or 0), r[0]))
    pends.sort(key=lambda r: (r[-1], r[0])); pends = [r[:-1] for r in pends]
    cortadas = max(0, len(pends) - MAX_LINHAS); pends = pends[:MAX_LINHAS]
    wb = Workbook(); s = wb.active; s.title = "Resumo"; s.sheet_view.showGridLines = False
    for c, l in zip("ABCDE", (62, 46, 14, 14, 20)): s.column_dimensions[c].width = l
    linha = [1]
    def aviso(t):
        esc(t); r = linha[0] - 1; s.merge_cells(f"A{r}:E{r}"); s.row_dimensions[r].height = 15 * (1 + len(t) // 150)
    def esc(*vs, titulo=False, cab=False):
        for j, v in enumerate(vs, 1):
            f = isinstance(v, str) and v.startswith("=COUNTIF("); x = s.cell(linha[0], j); x.value = v if f else limpo(v)
            if isinstance(v, str) and not f: x.data_type = "s"
            if isinstance(v, D): x.number_format = "#,##0.00"
            x.alignment = Alignment(wrap_text=True, vertical="top")
            if titulo: x.font = Font(bold=True, size=13, color=TEAL); x.alignment = Alignment(vertical="top")
            if cab: x.font = Font(bold=True, color="FFFFFF"); x.fill = PatternFill("solid", fgColor=NAVY)
            if v in COR: x.fill = PatternFill("solid", fgColor=COR[v][0]); x.font = Font(bold=True, color=COR[v][1])
        linha[0] += 1
    esc("Conferência de IBS e CBS do lote", titulo=True); s["A1"].font = Font(bold=True, size=16, color=NAVY)
    dt = sorted(d["emissao"] for d in docs if d.get("emissao"))
    esc(f"{len(docs)} arquivo(s)" + (f", emissão de {data(dt[0])} a {data(dt[-1])}" if dt else "")); linha[0] += 1
    esc("O que fazer com cada arquivo", titulo=True); esc("Decisão sugerida", "Significado", "Arquivos", cab=True)
    for k, t in zip(COR, ("não lançar até tratar o motivo", "falta uma confirmação do Fiscal ou da SEFAZ", "a conta fecha; ainda não prova crédito nem enquadramento", "repetido ou evento")): esc(k, t, cont[k])
    linha[0] += 1; esc("Diferença entre a nota e o esperado (R$)", titulo=True); esc("Tributo", "", "A maior", "A menor", cab=True)
    for k in val: esc(k, "", *val[k])
    aviso("Esperado = conta com a base, a alíquota, a redução e o diferimento que a própria nota informa. Não é valor a recuperar. Diferença só no total da nota aparece no motivo e não entra aqui. Ficam fora canceladas, rejeitadas, de homologação e chaves em conflito."); linha[0] += 1
    esc("Problemas mais frequentes", titulo=True); esc("Problema", "Indício de causa", "Linhas", "Arquivos", "Diferença (R$)", cab=True)
    for (p, ind), (n, ds, df) in sorted(probl.items(), key=lambda kv: (-kv[1][0], kv[0]))[:15]: esc(p, ind, n, len(ds), df if df else None)
    if not probl: esc("nenhum")
    linha[0] += 1; esc("Destinatários das notas", titulo=True); esc("CNPJ/CPF", "Conferir se é a sua empresa ou filial", "Notas", cab=True)
    for k, n in sorted(dest.items(), key=lambda kv: -kv[1])[:10]: esc(k, "", n)
    if len(dest) > 10: esc(f"e mais {len(dest) - 10}")
    linha[0] += 1; esc("Andamento das pendências", titulo=True); esc("Situação", "", "Linhas", cab=True)
    for a in ANDAMENTO: esc(a, "", f'=COUNTIF(Pendencias!$S$5:$S${max(5, 4 + len(pends))},A{linha[0]})')
    linha[0] += 1; esc("Limites", titulo=True)
    for t in ("Confere só a aritmética de IBS e CBS de NF-e e NFC-e (NT 2025.002-RTC v1.62). Não confere NCM, ICMS, IPI, total geral da nota, assinatura nem se o código é o certo para a operação.",
              "Cancelamento só é percebido se o arquivo do evento estiver no lote. Confirmar a situação da nota na SEFAZ.",
              "Contém dados comerciais e de fornecedores: manter em local restrito."): aviso(t)
    if cortadas: aviso(f"ATENÇÃO: {cortadas} pendência(s) não couberam na aba; dividir o lote. As somas acima incluem todas.")
    s.page_setup.orientation = "landscape"; s.page_setup.fitToWidth = 1; s.page_setup.fitToHeight = 0; s.sheet_properties.pageSetUpPr.fitToPage = True
    aba(wb, "Notas", "Notas do lote", "Ordenadas pela decisão e pelo tamanho da diferença. Diferença = valor da nota menos o esperado.",
        ["ID", "Arquivo", "Nota", "Série", "Fornecedor", "CNPJ/CPF do fornecedor", "CNPJ/CPF do destinatário", "Emissão", "Finalidade", "Itens", "Decisão sugerida", "Motivo", "Diferença CBS (R$)", "Diferença IBS (R$)", "Chave"],
        notas, [8, 30, 11, 7, 32, 20, 20, 12, 15, 7, 18, 46, 14, 14, 48])
    w = aba(wb, "Pendencias", "Pendências, uma por linha", "As colunas amarelas são para acompanhar. O Fiscal libera a conversa com o fornecedor mudando o Andamento para \"com Compras\". Observação é interna; a última coluna vai na mensagem.",
        ["ID", "Nota", "Fornecedor", "Item", "Código", "Produto", "NCM", "CFOP", "CST", "cClassTrib", "Campo", "Na nota", "Esperado", "Diferença", "Problema", "Indício de causa", "O que fazer", "Quem começa", "Andamento", "Observação", "Orientação do Fiscal ao fornecedor"],
        pends, [8, 11, 28, 6, 14, 28, 11, 8, 6, 12, 20, 12, 12, 12, 38, 34, 42, 12, 17, 30, 40], (12, 13, 14))
    w.freeze_panes = "D5"
    lista(w, "S", len(pends), ANDAMENTO)
    for r in range(5, 5 + len(pends)): w[f"T{r}"].fill = w[f"U{r}"].fill = PatternFill("solid", fgColor="FFF4D6")
    aba(wb, "Fornecedores", "Fornecedores, do maior para o menor número de notas retidas", "Ordem para Compras procurar os fornecedores, depois que o Fiscal definir o que corrigir.",
        ["CNPJ/CPF", "Fornecedor", "Notas", "Notas a reter", "Pendências", "CBS a maior (R$)", "CBS a menor (R$)", "IBS a maior (R$)", "IBS a menor (R$)"],
        [[k, *v] for k, v in sorted(forn.items(), key=lambda kv: (-kv[1][2], -kv[1][3], kv[0]))], [20, 38, 9, 14, 12, 16, 16, 16, 16])
    aba(wb, "Aliquotas", "Alíquotas que vieram nas notas", "A conta usa a alíquota da própria nota. Alíquota diferente da geral da data vira VERIFICAR; ver as notas na aba Notas. Regime específico pode ter outra alíquota.",
        ["Mês de emissão", "CBS (%)", "IBS UF (%)", "IBS Município (%)", "Itens"],
        [[k[0], *(D(x) if x is not None else None for x in k[1:]), n] for k, n in sorted(aliq.items(), key=lambda kv: (kv[0][0], -kv[1]))], [16, 12, 12, 18, 9], (2, 3, 4))
    if Path(destino).exists(): raise ValueError("Saída já existe; não substituir arquivos.")
    wb.save(destino)
    topo = [f"nota {r[2]}" if r[2] else r[0] for r in notas if r[10] == "RETER"], [r[11] for r in notas if r[10] == "RETER"]
    return cont, cortadas, list(zip(*topo)), [(v[0] or k, v[2]) for k, v in sorted(forn.items(), key=lambda kv: (-kv[1][2], -kv[1][3], kv[0])) if v[2]]

if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Gera a planilha a partir do JSON de conferir_xml_rtc.py."); ap.add_argument("json", type=Path); ap.add_argument("--out", type=Path, required=True); a = ap.parse_args()
    try: print(gerar(json.loads(a.json.read_text(encoding="utf-8"))["documentos"], a.out)[0])
    except ValueError as e: ap.error(str(e))
