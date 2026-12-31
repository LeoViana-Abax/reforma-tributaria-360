#!/usr/bin/env python3
"""Lê a página oficial da SVRS, já salva em disco: mostra os cClassTrib de um NCM (--ncm) ou gera assets/cclasstrib.csv (--data e --out).

Página: https://dfe-portal.svrs.rs.gov.br/CFF/ClassificacaoTributaria
"""
import argparse, csv, json, re, sys
from pathlib import Path

def extrair(texto):
    out = {}
    for m in re.finditer(r'"ClassificacoesTributarias":(?=\[)', texto):
        for x in json.JSONDecoder().raw_decode(texto, m.end())[0]:
            if re.fullmatch(r"\d{6}", x.get("CodClassTrib") or ""): out[x["CodClassTrib"]] = x
    if len(out) < 100: raise ValueError("Página diferente do esperado; não atualizar.")
    return out

def por_ncm(c, ncm):
    """[(código, permissão, condição, exceção, anexo, redução CBS)]; aceita NCM listado por prefixo (ex.: 0201)."""
    return sorted({(k, a["TipoPermissao"] or "", a["DescCondicao"] or "", a["DescExcecao"] or a["Observacao"] or "", a["NroAnexo"] or "", x["PercRedCbs"])
                   for k, x in c.items() for a in x.get("Anexos") or [] if a["TipoCodigo"] == "NCM" and not a["DthFimVig"] and (n := re.sub(r"\D", "", a["CodNcmNbs"] or "")) and ncm.startswith(n)})

if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("html", type=Path); ap.add_argument("--ncm"); ap.add_argument("--data", help="data em que a página foi baixada, AAAA-MM-DD"); ap.add_argument("--out", type=Path)
    a = ap.parse_args()
    if a.ncm:
        ncm = re.sub(r"\D", "", a.ncm)
        if len(ncm) != 8: ap.error("NCM deve ter 8 dígitos.")
        l = por_ncm(extrair(a.html.read_bytes().decode("utf-8", errors="replace")), ncm)
        for k, perm, cond, exc, anexo, red in l: print(f"{k} | {perm} | anexo {anexo} | redução CBS {red:g}%" + (f" | condição: {cond}" if cond else "") + (f" | exceção/observação: {exc}" if exc else ""))
        print(f"{len(l)} vínculo(s). " + ("O mesmo NCM pode ter vários códigos; a operação decide." if l else "NCM fora da lista não prova tributação integral; ver base legal e operação.")); raise SystemExit
    if not a.data or not a.out: ap.error("Informar --ncm, ou --data e --out.")
    if a.out.exists() or not re.fullmatch(r"\d{4}-\d\d-\d\d", a.data): ap.error("Saída já existe ou data inválida.")
    c = extrair(a.html.read_bytes().decode("utf-8", errors="replace"))
    with a.out.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter=";", lineterminator="\n"); w.writerow(["codigo", "inicio", "fim", "reducao_ibs", "reducao_cbs", "nfe", "nfce", "consulta"])
        for k, x in sorted(c.items()):
            w.writerow([k, (x["DthIniVig"] or "")[:10], (x["DthFimVig"] or "")[:10], x["PercRedIbs"], x["PercRedCbs"], int(x["IndNfe"]), int(x["IndNfce"]), a.data])
    print(len(c), "códigos em", a.out)
