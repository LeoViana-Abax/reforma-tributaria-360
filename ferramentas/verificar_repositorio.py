#!/usr/bin/env python3
"""Verifica o repositório antes de aceitar uma mudança. Com --publicar, exige também licença e endereço oficial.

Procura sinais de dado real; não garante que não exista. A revisão humana continua necessária.
"""
import argparse, io, os, re, sys, zipfile
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
if sys.platform == "win32" and not str(RAIZ).startswith("\\\\"): RAIZ = Path("\\\\?\\" + str(RAIZ))  # caminho acima de 260 caracteres
SKILL = RAIZ / "reforma-tributaria-360"
FICTICIOS = {"11111111000191", "11111111000272", "22222222000191", "33333333000191", "44444444000191", "99999999000191", "12345678901234"}
TEXTO = {".md", ".py", ".xml", ".json", ".csv", ".txt", ".yml", ".yaml", ".svg"}

def cnpj_ok(c):
    def dv(b, p): r = sum(int(x) * y for x, y in zip(b, p)) % 11; return "0" if r < 2 else str(11 - r)
    p = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]; a = dv(c[:12], p[1:]); return c[12:] == a + dv(c[:12] + a, p)

def textos(p):
    """(nome, conteúdo) do arquivo; abre zip e xlsx por dentro."""
    if p.suffix.lower() in (".zip", ".xlsx"):
        with zipfile.ZipFile(io.BytesIO(p.read_bytes())) as z:
            for n in z.namelist():
                if Path(n).suffix.lower() in TEXTO: yield f"{p.relative_to(RAIZ).as_posix()}!{n}", z.read(n).decode("utf-8", "replace")
    elif p.suffix.lower() in TEXTO or p.name.startswith("."): yield p.relative_to(RAIZ).as_posix(), p.read_text(encoding="utf-8", errors="replace")

def verificar(publicar=False, hoje=None):
    erros, avisos = [], []
    arquivos = [p for p in RAIZ.rglob("*") if p.is_file() and not {".git", "__pycache__", ".venv"} & set(p.relative_to(RAIZ).parts)]
    for p in arquivos:
        rel = p.relative_to(RAIZ).as_posix()
        if p.suffix.lower() in (".pfx", ".p12", ".pem") or p.name.startswith(".env"): erros.append(f"{rel}: arquivo sensível"); continue
        if p.suffix.lower() == ".xml" and not rel.startswith("reforma-tributaria-360/assets/caso-demonstrativo/"): erros.append(f"{rel}: XML fora da pasta de exemplo fictício")
        for nome, t in textos(p):
            limpo = re.sub(r"https?://\S+", " ", t)
            for c in {re.sub(r"\D", "", x) for x in re.findall(r"(?<!\d)(?:\d{14}|\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2})(?!\d)", limpo)}:
                if c not in FICTICIOS and cnpj_ok(c): erros.append(f"{nome}: possível CNPJ real ({c[:4]}...)")
            for c in set(re.findall(r"(?<!\d)\d{44}(?!\d)", limpo)):
                if not c.startswith("00") and len(set(c)) > 1: erros.append(f"{nome}: possível chave de nota real ({c[:4]}...)")
            for e in set(re.findall(r"[\w.+-]+@[\w-]+\.[\w.]+", limpo)): erros.append(f"{nome}: e-mail ({e[:3]}...)")
            if re.search(r"[A-Za-z]:[\\/]+Users[\\/]+\w|/(?:home|Users)/\w", limpo): erros.append(f"{nome}: caminho de computador pessoal")
    sk = (SKILL / "SKILL.md").read_text(encoding="utf-8"); log = (SKILL / "CHANGELOG.md").read_text(encoding="utf-8")
    v, w = re.search(r"\| v(\d+(?:\.\d+)+)", sk), re.search(r"^## (\d+(?:\.\d+)+)", log, re.M)
    if not v or not w or v[1] != w[1]: erros.append("Versão do SKILL.md diferente da primeira do CHANGELOG.md")
    for f in set(re.findall(r"\b[a-z0-9-]+\.md\b", sk)):
        if not (SKILL / "references" / f).is_file(): erros.append(f"SKILL.md cita {f}, que não existe em references/")
    for p in RAIZ.rglob("*.md"):
        if ".git" in p.parts: continue
        for l in re.findall(r"\]\((?!https?:|#|mailto:)([^)#\s]+)", p.read_text(encoding="utf-8")):
            if not os.path.exists(os.path.normpath(p.parent / l)): erros.append(f"{p.relative_to(RAIZ).as_posix()}: link quebrado para {l}")
    vig = (SKILL / "references" / "vigencias.md").read_text(encoding="utf-8"); m = re.search(r"Conferido em \*\*(\d\d)/(\d\d)/(\d{4})", vig)
    if not m: erros.append("vigencias.md sem a data de conferência no topo")
    elif (dias := ((hoje or date.today()) - date(int(m[3]), int(m[2]), int(m[1]))).days) > 30: avisos.append(f"Fontes conferidas há {dias} dias; fazer a revisão semanal")
    faltam = []
    if not (RAIZ / "LICENSE").is_file(): faltam.append("Falta o arquivo LICENSE")
    if "Repositório oficial: NAO_INFORMADO" in (SKILL / "references" / "sobre.md").read_text(encoding="utf-8"): faltam.append("Falta o endereço do repositório em sobre.md")
    (erros if publicar else avisos).extend(faltam)
    return sorted(set(erros)), avisos, v[1] if v else None

if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument("--publicar", action="store_true"); a = ap.parse_args()
    erros, avisos, versao = verificar(a.publicar)
    for x in avisos: print("AVISO:", x)
    for x in erros: print("ERRO:", x)
    print(f"Versão {versao}: {len(erros)} erro(s), {len(avisos)} aviso(s)"); sys.exit(bool(erros))
