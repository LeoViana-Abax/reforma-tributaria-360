#!/usr/bin/env python3
"""Calcula a taxa de acerto a partir de um julgamento já feito. Não julga respostas."""
import json, sys
from pathlib import Path
def pontuar(gab, jul):
    linhas, ids = [], {c["id"] for c in gab["casos"]}
    if set(jul) - ids: raise ValueError("Caso desconhecido: " + ", ".join(sorted(set(jul) - ids)))
    for c in gab["casos"]:
        j = jul.get(c["id"])
        if j is None: linhas.append((c["id"], "NAO_AVALIADO", 0)); continue
        for k in ("obrigatorio", "proibido"):
            if len(j[k]) != len(c[k]) or not all(isinstance(x, bool) for x in j[k]): raise ValueError(f"{c['id']}: {k} incompatível com o gabarito")
        linhas.append((c["id"], "APROVADO" if all(j["obrigatorio"]) and not any(j["proibido"]) else "REPROVADO", sum(j["proibido"])))
    av = [l for l in linhas if l[1] != "NAO_AVALIADO"]
    return {"total": len(linhas), "avaliados": len(av), "aprovados": sum(l[1] == "APROVADO" for l in av),
            "proibidos": sum(l[2] for l in av), "sem_validacao_fiscal": sum(not c.get("validado_por") for c in gab["casos"]), "casos": linhas}
if __name__ == "__main__":
    if len(sys.argv) != 3: raise SystemExit("Uso: pontuar_avaliacao.py gabarito.json julgamento.json")
    r = pontuar(*(json.loads(Path(p).read_text(encoding="utf-8")) for p in sys.argv[1:]))
    for l in r["casos"]: print(*l[:2])
    print(f"Aprovados: {r['aprovados']} de {r['avaliados']} avaliados ({r['total']} no gabarito). Proibidos: {r['proibidos']}. Sem validação fiscal: {r['sem_validacao_fiscal']}.")
