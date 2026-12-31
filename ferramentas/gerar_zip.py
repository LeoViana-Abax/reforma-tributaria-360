#!/usr/bin/env python3
"""Gera o zip instalável da skill, só com a pasta reforma-tributaria-360. Uso: gerar_zip.py pasta-de-saida [--tag v3.8]"""
import argparse, sys, zipfile
from pathlib import Path
from verificar_repositorio import RAIZ, SKILL, verificar

if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument("saida", type=Path); ap.add_argument("--tag"); a = ap.parse_args()
    erros, _, versao = verificar(publicar=bool(a.tag))
    if erros: sys.exit("Corrigir antes:\n" + "\n".join(erros))
    if a.tag and a.tag != f"v{versao}": sys.exit(f"A tag {a.tag} não corresponde à versão {versao} do SKILL.md.")
    a.saida.mkdir(parents=True, exist_ok=True); destino = a.saida / f"reforma-tributaria-360-v{versao}.zip"
    arquivos = [p for p in sorted(SKILL.rglob("*")) if p.is_file() and "__pycache__" not in p.parts]
    with zipfile.ZipFile(destino, "x", zipfile.ZIP_DEFLATED) as z:
        for p in arquivos: z.write(p, p.relative_to(RAIZ).as_posix())
    print(destino.name, len(arquivos), "arquivos")
