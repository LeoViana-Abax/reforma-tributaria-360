#!/usr/bin/env python3
"""Copia XLSX/DOCX removendo autor, último usuário e caminho local gravados pelo Office. O conteúdo não muda."""
import argparse, re, sys, zipfile
from pathlib import Path

def limpar(origem, destino):
    achou = []
    with zipfile.ZipFile(origem) as z, zipfile.ZipFile(destino, "x", zipfile.ZIP_DEFLATED) as o:
        for i in z.infolist():
            b = z.read(i)
            if i.filename == "docProps/core.xml":
                b, n = re.subn(rb"<(dc:creator|cp:lastModifiedBy)>[^<]+</\1>", b"", b); achou += ["usuário"] * bool(n)
            elif i.filename == "docProps/app.xml":
                b, n = re.subn(rb"<(Company|Manager)>[^<]+</\1>", b"", b); achou += ["empresa"] * bool(n)
            elif i.filename == "xl/workbook.xml":
                b, n = re.subn(rb"<mc:AlternateContent\b(?:(?!</mc:AlternateContent>).)*?absPath.*?</mc:AlternateContent>", b"", b, flags=re.S); achou += ["caminho local"] * bool(n)
            o.writestr(i.filename, b)
    return achou

if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument("origem", type=Path); ap.add_argument("destino", type=Path); a = ap.parse_args()
    if a.destino.exists(): ap.error("Destino já existe.")
    print(a.destino.name, "| removido:", ", ".join(limpar(a.origem, a.destino)) or "nada")
