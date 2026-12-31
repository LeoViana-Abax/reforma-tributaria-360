#!/usr/bin/env python3
"""Uma mensagem por fornecedor, a partir da planilha do lote (conferir_xml_rtc.py --xlsx).

Entram só as pendências que o Fiscal liberou: Andamento = "com Compras". --previa gera, como RASCUNHO, só o que ainda espera liberação.
Não envia nada. Cada arquivo tem só as notas daquele fornecedor.
"""
import argparse, re, sys
from datetime import date
from pathlib import Path
from openpyxl import Workbook, load_workbook

LIBERADO, MAX_LINHAS = "com Compras", 20
FEITO = ("resolvida", "com o fornecedor")
CAMPOS = {"vCBS": "valor da CBS", "vIBSUF": "valor do IBS estadual", "vIBSMun": "valor do IBS municipal", "vIBS": "valor total do IBS"}
TOTAIS = {**CAMPOS, "vBCIBSCBS": "valor da base de IBS e CBS"}
INDICIO = {"valor bate com a alíquota cheia, sem a redução informada": "o valor parece calculado sem a redução de alíquota que a própria nota informa",
           "valor bate sem descontar o diferimento informado": "o valor parece calculado sem descontar o diferimento que a própria nota informa",
           "diferença de centavos, possível arredondamento": "a diferença é de centavos e pode ser arredondamento"}
FRASES = (("Item sem IBS e CBS", "não localizamos os campos de IBS e CBS. Podem confirmar se há dispensa do destaque e o motivo?"),
          ("Item com classificação e sem valores", "há classificação de IBS e CBS, mas sem valores. Podem confirmar se é o esperado?"),
          ("Item sem a base", "não localizamos a base de cálculo de IBS e CBS. Podem verificar?"),
          ("cClassTrib ausente", "não localizamos o código de classificação tributária (cClassTrib). Podem informar?"),
          ("Nota de homologação", "o arquivo recebido foi emitido em ambiente de teste (homologação). Podem enviar o XML da nota de produção?"),
          ("Há evento de cancelamento", "recebemos um evento de cancelamento desta nota. Podem confirmar e informar se há nota substituta?"),
          ("Sem protocolo", "o arquivo recebido veio sem o protocolo de autorização. Podem enviar o XML autorizado?"),
          ("Mesma chave", "recebemos dois arquivos com a mesma chave e conteúdos diferentes. Podem enviar o XML autorizado?"),
          ("Data de emissão", "a data de emissão está à frente da data em que conferimos. Podem confirmar?"),
          ("Chave de acesso", "a chave de acesso do arquivo está ausente ou inválida. Podem enviar o XML autorizado?"))

def texto(v, n=120): return re.sub(r"\s+", " ", re.sub(r"[\x00-\x1f\x7f\u200b-\u200f\u2028-\u202e\u2066-\u2069]", " ", str(v or ""))).strip()[:n]
def reais(v): return ("R$ " + f"{abs(v):,.2f}".translate(str.maketrans(",.", ".,"))) if isinstance(v, (int, float)) else str(v)

def pct(v): return f"{v:g}%".replace(".", ",")

def ler(w, nome):
    if nome not in w.sheetnames: raise ValueError(f"Aba {nome} não encontrada; usar a planilha gerada por conferir_xml_rtc.py --xlsx.")
    it = w[nome].iter_rows(min_row=4, values_only=True); cab = next(it, ())
    return cab, [dict(zip(cab, r)) for r in it if r and r[0]]

def frase(p):
    """Descrição neutra, sem culpa, crédito ou penalidade. O esperado parte do que a própria nota informa."""
    campo, x, e = p["Campo"], p["Na nota"], p["Esperado"]
    if x is not None and e is not None:
        rot = CAMPOS.get(campo, texto(campo))
        if str(campo).startswith("total "): return f"no total da nota, o {TOTAIS.get(texto(campo).split('/')[-1], 'IBS/CBS')} é {reais(x)}, mas a soma dos itens é {reais(e)} (campo {texto(campo)[6:]})."
        if str(campo).endswith("pAliqEfet"): return f"a alíquota efetiva ({texto(campo)}) está {pct(x)}, e pela redução informada seria {pct(e)}."
        ind = INDICIO.get(p["Indício de causa"])
        return f"{rot} informado: {reais(x)}; pelos dados da própria nota, seria {reais(e)}" + (f" ({ind})." if ind else ".")
    m = re.match(r"Protocolo (\d+)", str(p["Problema"]))
    if m: return f"o arquivo recebido traz o código {m[1]} no protocolo, que não é de autorização. Podem confirmar a situação e enviar o XML autorizado?"
    m = re.match(r"Alíquota diferente da geral na data: (.+)", str(p["Problema"]))
    if m: return f"a alíquota destacada difere da alíquota geral que temos para a data de emissão: {m[1]}. Podem confirmar a alíquota e, se for o caso, a regra específica aplicada?"
    m = re.match(r"Código (\S+) (não consta|fora da vigência|não é indicado)", str(p["Problema"]))
    if m: return f"o cClassTrib informado, {texto(m[1], 20)}, {'não foi localizado' if m[2] == 'não consta' else 'aparece ' + m[2] + ' na data' if m[2][0] == 'f' else 'não aparece indicado para este tipo de nota'} na tabela oficial que consultamos. Podem confirmar o código?"
    m = re.match(r"Redução de (CBS|IBS) do código (\S+): (\S+) na nota e (\S+) na tabela", str(p["Problema"]))
    if m: return f"a redução de {m[1]} informada é {m[3]}, e a tabela oficial que consultamos traz {m[4]} para o cClassTrib {texto(m[2], 20)}. Podem confirmar o código e o percentual?"
    for ini, f in FRASES:
        if str(p["Problema"]).startswith(ini): return f
    if p["Problema"] == "Campo ausente no XML": return f"não localizamos o campo {texto(campo)}. Podem verificar?"
    return None

def montar(notas, pends, previa=False):
    """[(fornecedor, doc, assunto, corpo, linhas)], fora = pendências que não viraram mensagem."""
    por_id = {n["ID"]: n for n in notas}; grupos, fora = {}, []
    for p in pends:
        if p["Andamento"] in FEITO or (p["Andamento"] == LIBERADO) == previa: continue
        n = por_id.get(p["ID"]); f = frase(p)
        orient = texto(p.get("Orientação do Fiscal ao fornecedor"), 400)
        if previa and not orient and "na SEFAZ" in str(p["O que fazer"]): fora.append(p); continue  # o Fiscal consulta antes de qualquer contato
        if not n or not (n["CNPJ/CPF do fornecedor"] or n["Fornecedor"]) or not (f or orient): fora.append(p); continue
        k = n["CNPJ/CPF do fornecedor"] or "sem CNPJ: " + str(n["Fornecedor"])
        grupos.setdefault(k, {}).setdefault(p["ID"], (n, []))[1].append((p, f, orient))
    out = []
    for doc, ns in grupos.items():
        nome = texto(next(iter(ns.values()))[0]["Fornecedor"]) or doc; nums = [str(n["Nota"] or "sem número") for n, _ in ns.values()]
        corpo, linhas = [], []
        for n, ps in ns.values():
            corpo += [f"Nota {texto(n['Nota'])}" + (f", série {texto(n['Série'])}" if n["Série"] else "") + (f", emitida em {texto(n['Emissão'])}" if n["Emissão"] else "")]
            if n["Chave"]: corpo.append(f"Chave: {texto(n['Chave'])}")
            ditas, juntos = [], {}
            for p, f, o in ps:
                onde = f"Item {texto(p['Item'])}" + (f" ({texto(p['Produto'], 60)})" if p["Produto"] else "") if p["Item"] else "Nota"
                if f: juntos.setdefault(f, []).append((texto(p["Item"]), onde))
                if o and o not in ditas: ditas.append(o)
                linhas.append([texto(n["Nota"]), texto(n["Série"]), texto(n["Emissão"]), texto(n["Chave"]), texto(p["Item"]), texto(p["Produto"]), texto(p["Campo"]), p["Na nota"], p["Esperado"], f or "", o])
            for f, l in juntos.items():
                its = [i for i, _ in l if i]
                onde = l[0][1]
                corpo.append(f"- {'Itens ' + ', '.join(its[:-1]) + ' e ' + its[-1] if len(its) > 1 else onde + ': '}{': ' if len(its) > 1 else ''}{f}" if its else f"- {f[0].upper() + f[1:]}")
            corpo += [f"- Orientação do nosso Fiscal: {o}" for o in ditas] + [""]
        if len(linhas) > MAX_LINHAS:
            corpo = [f"São {len(linhas)} pontos em {len(ns)} nota(s). A relação completa está na planilha anexa.", ""]
        q = "na nota " + nums[0] if len(nums) == 1 else f"em {len(nums)} notas"
        fiscal = any(p["Item"] or p["Campo"] or str(p["Problema"]).startswith("Alíquota") for _, ps in ns.values() for p, *_ in ps); valor = any(p["Esperado"] is not None and not o for _, ps in ns.values() for p, _, o in ps)
        dest = sorted({texto(n["CNPJ/CPF do destinatário"]) for n, _ in ns.values() if n["CNPJ/CPF do destinatário"]})
        assunto = ("Conferência de IBS e CBS: " if fiscal else "Pendência no recebimento: ") + ("nota " + nums[0] if len(nums) == 1 else "notas " + ", ".join(nums[:3]) + (f" e mais {len(nums) - 3}" if len(nums) > 3 else ""))
        msg = ["Olá,", "", f"Na conferência do recebimento, encontramos {("um ponto" if len(linhas) == 1 else "pontos") + (" de IBS e CBS" if fiscal else "")} a esclarecer {q}." + (f" Empresa compradora: CNPJ/CPF {', '.join(dest)}." if dest else ""), "", *corpo,
               "Podem verificar e nos responder até [data]?" + (" Se concordarem que há correção a fazer, informem qual será o procedimento e enviem o novo XML, se houver." if fiscal else "") + (" Se entenderem que o valor está correto, pedimos a explicação do cálculo ou o fundamento." if valor else ""),
               "", "Até a resposta, a nota fica pendente no nosso recebimento." if len(nums) == 1 else "Até a resposta, essas notas ficam pendentes no nosso recebimento.", "", "Obrigado,", "[nome]", "[empresa e telefone]"]
        out.append((nome, doc, assunto, "\n".join(msg), linhas))
    return out, fora

def gravar(msgs, pasta, previa):
    pasta.mkdir(parents=True)
    for i, (nome, doc, assunto, corpo, linhas) in enumerate(msgs, 1):
        base = f"{i:02d}_" + (re.sub(r"[^A-Za-z0-9]+", "_", nome).strip("_")[:40] or "fornecedor")
        aviso = "RASCUNHO: NÃO ENVIAR. Falta a liberação do Fiscal.\n\n" if previa else ""
        (pasta / (base + ".txt")).write_text(f"{aviso}Para: {nome} ({doc})\nAssunto: {assunto}\n\n{corpo}\n", encoding="utf-8-sig")
        if len(linhas) > MAX_LINHAS:
            wb = Workbook(); w = wb.active; w.title = "Pontos"; w.append(["Nota", "Série", "Emissão", "Chave", "Item", "Produto", "Campo", "Na nota", "Pelos dados da nota", "Ponto", "Orientação"])
            for r, l in enumerate(linhas, 2):
                for c, v in enumerate(l, 1):
                    x = w.cell(r, c); x.value = v
                    if isinstance(v, str): x.data_type = "s"
            for c, l in zip("ABCDEFGHIJK", (10, 7, 12, 48, 6, 30, 20, 13, 18, 70, 50)): w.column_dimensions[c].width = l
            w.freeze_panes = "A2"; wb.save(pasta / (base + "_anexo.xlsx"))

def main():
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("planilha", type=Path); ap.add_argument("--pasta", type=Path, required=True, help="pasta nova para as mensagens")
    ap.add_argument("--previa", action="store_true", help="inclui o que o Fiscal ainda não liberou, marcado como RASCUNHO")
    a = ap.parse_args()
    if a.pasta.exists(): ap.error("A pasta já existe; indicar uma nova.")
    try:
        w = load_workbook(a.planilha, data_only=True); _, notas = ler(w, "Notas"); cab, pends = ler(w, "Pendencias")
        if "Andamento" not in cab: raise ValueError("A aba Pendencias está sem a coluna Andamento.")
    except (OSError, ValueError, KeyError) as e: ap.error(str(e))
    msgs, fora = montar(notas, pends, a.previa)
    espera = [p for p in pends if p["Andamento"] not in (LIBERADO, *FEITO)]; hoje = date.today().isoformat()
    futuras = sum("/".join(reversed(hoje.split("-"))) != n["Emissão"] and "-".join(reversed(str(n["Emissão"] or "").split("/"))) > hoje for n in notas)
    if msgs: gravar(msgs, a.pasta, a.previa)
    print(f"Mensagens: {len(msgs)}" + (" (RASCUNHO, não enviar)" if a.previa and msgs else "") + f" | pendências ainda sem liberação do Fiscal: {len(espera)}")
    for nome, doc, assunto, _, linhas in msgs: print(f"- {nome[:40]}: {assunto} | {len(linhas)} ponto(s)" + (" | com anexo" if len(linhas) > MAX_LINHAS else ""))
    if espera and not a.previa:
        nn = sorted({f"{texto(p['Fornecedor'], 30) or p['ID']} (nota {p['Nota']})" if p["Nota"] else str(p["ID"]) for p in espera})
        print("Sem liberação:", "; ".join(nn[:10]) + (f"; e mais {len(nn) - 10}" if len(nn) > 10 else ""))
    if "Aliquotas" in w.sheetnames and "não acusa alíquota errada" in str(w["Aliquotas"]["A2"].value):
        print("ATENÇÃO: planilha de versão anterior, que não acusava alíquota fora da geral nem cClassTrib inexistente. Refazer a conferência com os XMLs antes de enviar.")
    if futuras: print(f"ATENÇÃO: {futuras} nota(s) com emissão no futuro; esclarecer antes de enviar.")
    if fora: print("Sem mensagem, o Fiscal trata antes (SEFAZ, arquivo ou problema sem texto pronto):", ", ".join(sorted({f"nota {texto(p['Nota'], 20)}" if p["Nota"] else str(p["ID"]) for p in fora})))
    if not msgs: print(f'Nada a gerar. O Fiscal libera mudando o Andamento para "{LIBERADO}" na aba Pendencias; salvar e rodar de novo. Para o Fiscal revisar o texto antes, usar --previa.')
    return 0

if __name__ == "__main__": sys.exit(main())
