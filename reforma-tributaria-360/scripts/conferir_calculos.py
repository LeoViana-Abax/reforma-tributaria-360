#!/usr/bin/env python3
"""Conferência aritmética: base × alíquota, com redução, diferimento e devolução opcionais.

Fórmulas de IBS/CBS da NT 2025.002-RTC v1.62. Não determina tributo, enquadramento ou crédito.
"""
import argparse, csv, json, re, sys
from decimal import Decimal, localcontext, ROUND_HALF_UP, ROUND_HALF_EVEN, ROUND_DOWN
from pathlib import Path

NUM=re.compile(r"[-+]?\d{1,25}(?:\.\d{1,12})?\Z")
MODES={"HALF_UP":ROUND_HALF_UP,"HALF_EVEN":ROUND_HALF_EVEN,"DOWN":ROUND_DOWN}
FIELDS=("cenario","documento_id","item","tributo","base","aliquota_percentual","valor_xml","valor_erp","tolerancia","casas","arredondamento","fonte_id","premissa_id","formula_confirmada")
OPCIONAIS=("reducao_aliquota_percentual","redutor_compra_gov_percentual","diferimento_percentual","valor_devolucao","reducao_base")
def chave_ok(ch):
    """Dígito verificador (módulo 11) da chave numérica de 44 posições; None se houver letras (não avaliado)."""
    if not ch or len(ch) != 44: return False
    if not ch.isdigit(): return None
    r = sum(int(c) * p for c, p in zip(reversed(ch[:43]), [2, 3, 4, 5, 6, 7, 8, 9] * 6)) % 11
    return int(ch[43]) == (0 if r < 2 else 11 - r)

def tributo(base,aliquota,reducao=None,redutor=None,diferimento=None,devolucao=None,reducao_base=None,casas=2,modo=ROUND_HALF_UP):
    """pAliqEfet = aliq x (1-red) x (1-redutor), 4 casas; vDif = vBC x aliq x pDif; valor = (vBC-vRedBC) x aliq - vDif - vDev."""
    z=Decimal(0); cem=Decimal(100)
    for pc in (reducao,redutor,diferimento):
        if pc is not None and not z<=pc<=cem: raise ValueError("Percentual fora de 0 a 100.")
    if any(v is not None and v<0 for v in (devolucao,reducao_base)): raise ValueError("Dedução negativa.")
    with localcontext() as ctx:
        ctx.prec=90
        efet=aliquota
        if reducao is not None or redutor is not None:
            efet=(aliquota*(1-(reducao or z)/cem)*(1-(redutor or z)/cem)).quantize(Decimal("0.0001"),rounding=ROUND_HALF_UP)
        q=Decimal(1).scaleb(-casas)
        dif=(base*efet/cem*(diferimento or z)/cem).quantize(q,rounding=modo)
        bruto=(base-(reducao_base or z))*efet/cem-dif-(devolucao or z)
        return {"aliquota_efetiva":efet,"diferimento":dif,"antes_arredondamento":bruto,"valor":bruto.quantize(q,rounding=modo)}
def dec(v,required=True):
    v=(v or "").strip()
    if not v and not required: return None
    if not NUM.fullmatch(v): raise ValueError("Número inválido. Use ponto decimal; sem milhar.")
    return Decimal(v)
def calculate(row):
    out={k:row.get(k,"") for k in FIELDS}
    if row.get("formula_confirmada","").strip().lower()!="sim":
        out.update(status="BLOQUEADO_FORMULA_NAO_CONFIRMADA")
        return out
    if not (row.get("fonte_id","").strip() or row.get("premissa_id","").strip()):
        out.update(status="BLOQUEADO_SEM_FONTE_OU_PREMISSA")
        return out
    if not row.get("base","").strip() or not row.get("aliquota_percentual","").strip():
        out.update(status="PENDENTE_DADOS")
        return out
    b,p=dec(row["base"]),dec(row["aliquota_percentual"])
    casas=int(row.get("casas",""))
    modo=row.get("arredondamento","")
    if not 0<=casas<=8 or modo not in MODES: raise ValueError("Casas/modo inválidos.")
    tol=dec(row.get("tolerancia"),False)
    if tol is not None and tol<0: raise ValueError("Tolerância negativa.")
    red,gov,dif,dev,rbc=(dec(row.get(k),False) for k in OPCIONAIS)
    c=tributo(b,p,red,gov,dif,dev,rbc,casas,MODES[modo])
    with localcontext() as ctx:
        ctx.prec=90
        raw,exp=c["antes_arredondamento"],c["valor"]
        out.update({k:row.get(k,"") for k in OPCIONAIS if row.get(k)})
        out.update(formula="(base - reducao_base) * aliquota_efetiva / 100 - diferimento - devolucao",
                   aliquota_efetiva=str(c["aliquota_efetiva"]),valor_diferimento=str(c["diferimento"]),valor_antes_arredondamento=str(raw),valor_esperado=str(exp))
        for src in ("xml","erp"):
            val=dec(row.get("valor_"+src),False)
            delta=None if val is None else val-exp
            out["delta_"+src]=None if delta is None else str(delta)
            out["status_"+src]=("PENDENTE" if delta is None else "EXATO" if delta==0
                   else "DENTRO_TOLERANCIA_PARAMETRIZADA" if tol is not None and abs(delta)<=tol else "DIVERGENTE")
        out["status"]="CALCULADO_NAO_VALIDADO_FISCALMENTE"
    return out

def run(inp,out):
    if out.exists(): raise FileExistsError("Saída já existe.")
    results=[]
    with inp.open(encoding="utf-8-sig",newline="") as f:
        reader=csv.DictReader(f,delimiter=";")
        if not reader.fieldnames or not set(FIELDS).issubset(reader.fieldnames): raise ValueError("Cabeçalho incompleto.")
        for i,row in enumerate(reader,1):
            if i>100000: raise ValueError("Limite de linhas excedido.")
            try:
                result=calculate({k:(row.get(k) or "").strip() for k in FIELDS+OPCIONAIS})
            except (ValueError, ArithmeticError):
                result={"linha":i,"status":"ENTRADA_INVALIDA","observacao":"Revisar base, percentual, casas, modo e tolerância."}
            results.append(result)
    if not results: raise ValueError("CSV vazio.")
    with out.open("x",encoding="utf-8") as f:
        json.dump({"formula_limitada":"Aritmética com redução de alíquota, redutor de compra governamental, diferimento, devolução e redução de base informados. Não valida norma, classificação, crédito, monofásico ou regime especial. Tolerância informada não é necessariamente permitida. Não agrega cenários ou tributos automaticamente.","resultados":results},f,ensure_ascii=False,indent=2)
    return len(results)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("csv",type=Path);ap.add_argument("--out",required=True,type=Path)
    args=ap.parse_args()
    try: print(f"{run(args.csv,args.out)} linha(s) processada(s).")
    except (ValueError,OSError,csv.Error) as e:
        print("Não foi possível processar. Verifique cabeçalho, entradas e saída nova.",file=sys.stderr); return 2
    return 0
if __name__=="__main__": sys.exit(main())
