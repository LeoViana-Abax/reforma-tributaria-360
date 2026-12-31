#!/usr/bin/env python3
import csv, tempfile
from pathlib import Path
from auditar_saneamento import audit, COLS
with tempfile.TemporaryDirectory() as tmp:
    f=Path(tmp)/"caso.csv"
    rows=[]
    def add(ponto,campo,origem,valor,sem="SIM",aplic="SIM",evid="E01"):
        rows.append(("E01","F01","PRODUTO","SKU01",ponto,"ENTRADA_COMPRA","2027-03-01",campo,origem,valor,evid,aplic,sem))
    add("A","NCM","XML","01010000");add("A","NCM","ERP","01010000")
    add("A","cClassTrib","XML","000001");add("A","cClassTrib","ERP","000002")
    add("B","NBM","ERP","01010000","DESCONHECIDO")
    add("B","NCM","XML","01010000")
    add("C","NCM","XML","01010000");add("C","NCM","XML","01010000")
    add("D","NCM","ERP","");add("D","NCM","XML","01010000")
    add("E","NCM","XML","00000000",aplic="NAO")
    add("F","NCM","ERP","01010000",evid="")
    with f.open("w",newline="",encoding="utf-8") as h:
        writer=csv.writer(h,delimiter=";");writer.writerow(COLS);writer.writerows(rows)
    r=audit(f)
    assert r["denominador_campos_contextualizados"]==8, r
    assert r["comparaveis"]==2 and r["divergencias_observadas"]==1
    for k in ["COINCIDE_OBSERVADO","DIVERGENCIA_OBSERVADA","NAO_AVALIADO","SEM_COMPARADOR","AMBIGUO","SEM_DADO","NAO_APLICAVEL","SEM_EVIDENCIA"]:
        assert r["contagem_status"][k]==1,(k,r)
    assert all(i["validade_legal"]=="NAO_AVALIADA" for i in r["resultados"])
    print("8 cenários sintéticos: OK (comparação, ausência, casos não aplicáveis, ambiguidade, semântica e evidência).")
