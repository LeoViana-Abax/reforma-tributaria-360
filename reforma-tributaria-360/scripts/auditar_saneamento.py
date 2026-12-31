#!/usr/bin/env python3
"""Compare normalized, authorized observations of a master-data field, not fiscal classification.
One observation per context/field/origin; never match product by description nor infer legal validity.
"""
import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path
from datetime import date

KEY = ("empresa", "filial", "entidade", "id", "ponto", "papel_operacao", "competencia", "campo")
COLS = KEY + ("origem", "valor", "evidencia", "aplicabilidade", "semantica_confirmada")
ORIGENS = ("XML", "ERP", "REGRA")
APLIC = ("SIM", "NAO", "DESCONHECIDO")
ENT = ("PRODUTO", "SERVICO", "FORNECEDOR", "CLIENTE", "REGRA")
MAX_ROWS = 200_000
MAX_SIZE = 64 * 1024 * 1024
def audit(path):
    if path.stat().st_size > MAX_SIZE:
        raise ValueError("CSV acima do limite de 64 MiB; segmentar por escopo.")
    groups = defaultdict(lambda: defaultdict(list))
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, delimiter=";")
        if reader.fieldnames is None or len(reader.fieldnames) != len(COLS) or set(reader.fieldnames) != set(COLS):
            raise ValueError("Cabeçalho diferente do modelo entrada_saneamento.csv.")
        for i, orig in enumerate(reader, 2):
            if i > MAX_ROWS + 1: raise ValueError("Limite de linhas excedido.")
            if None in orig or any(v is None for v in orig.values()):
                raise ValueError(f"Linha {i}: número de colunas inválido.")
            r = {k:v.strip() for k,v in orig.items()}
            for col in ("entidade","origem","aplicabilidade","semantica_confirmada"):
                r[col] = r[col].upper()
            if not all(r[k] for k in KEY) or r["origem"] not in ORIGENS or r["entidade"] not in ENT:
                raise ValueError(f"Linha {i}: chave de contexto incompleta ou entidade/origem inválida.")
            try: date.fromisoformat(r["competencia"])
            except ValueError: raise ValueError(f"Linha {i}: competencia deve ser data ISO (YYYY-MM-DD).") from None
            if r["aplicabilidade"] not in APLIC or r["semantica_confirmada"] not in ("SIM","NAO","DESCONHECIDO"):
                raise ValueError(f"Linha {i}: aplicabilidade/semântica deve ser SIM, NAO ou DESCONHECIDO.")
            groups[tuple(r[k] for k in KEY)][r["origem"]].append(r)
    results=[]; counts=Counter(); entcounts=defaultdict(Counter)
    for key, by in sorted(groups.items()):
        row=dict(zip(KEY,key))
        obs=[r for vv in by.values() for r in vv]
        duplicate = [src for src, rr in by.items() if len(rr)>1]
        refs={src: [{"valor":r["valor"] or None,"evidencia":r["evidencia"] or None,
                     "aplicabilidade":r["aplicabilidade"],"semantica_confirmada":r["semantica_confirmada"]} for r in rr]
              for src,rr in by.items()}
        # Duplicate rows are not arbitrarily selected even if values coincide.
        if duplicate: status="AMBIGUO"
        elif all(r["aplicabilidade"]=="NAO" for r in obs): status="NAO_APLICAVEL"
        elif any(r["aplicabilidade"]!="SIM" for r in obs): status="NAO_AVALIADO"
        elif any(r["semantica_confirmada"]!="SIM" for r in obs): status="NAO_AVALIADO"
        elif any(not r["evidencia"] for r in obs): status="SEM_EVIDENCIA"
        elif any(not r["valor"] for r in obs): status="SEM_DADO"
        elif len(by)<2: status="SEM_COMPARADOR"
        else: status="COINCIDE_OBSERVADO" if len({r["valor"] for r in obs})==1 else "DIVERGENCIA_OBSERVADA"
        # Compare only expressly supplied same-context rule, do not derive expectations.
        row.update({"status":status,"fontes":refs,"duplicidade_origem":duplicate,
                    "regra_fornecida":"REGRA" in by,"validade_legal":"NAO_AVALIADA"})
        results.append(row);counts[status]+=1;entcounts[row["entidade"]][status]+=1
    comparable=counts["COINCIDE_OBSERVADO"]+counts["DIVERGENCIA_OBSERVADA"]
    return {"aviso":"Diagnóstico comparativo de valores observados em contexto idêntico; não prova classificação legal, direito a crédito ou erro de cadastro. Revisão fiscal obrigatória.",
            "denominador_campos_contextualizados":len(results),
            "comparaveis":comparable,"nao_comparaveis":len(results)-comparable,
            "divergencias_observadas":counts["DIVERGENCIA_OBSERVADA"],
            "contagem_status":dict(counts),"contagem_entidade":{k:dict(v) for k,v in entcounts.items()},
            "resultados":results}

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("csv",type=Path);ap.add_argument("--out",type=Path,required=True)
    args=ap.parse_args()
    if args.csv.resolve()==args.out.resolve() or args.out.exists():
        ap.error("saída deve ser arquivo novo, diferente da entrada.")
    try: result=audit(args.csv)
    except (ValueError, UnicodeError) as e: ap.error(str(e))
    with args.out.open("x", encoding="utf8") as f: json.dump(result,f,ensure_ascii=False,indent=2)
if __name__ == "__main__": main()
