#!/usr/bin/env python3
"""Mechanical package gate; recorded manual reviews are declarations, not automated tax or visual certification."""
import argparse, hashlib, json, re, subprocess, unicodedata, zipfile
from pathlib import Path, PurePosixPath
from xml.etree import ElementTree as ET

REQUIRED={
    "chat_fonte":".md","chat_pdf":".pdf","executivo_pdf":".pdf","tecnico_pdf":".pdf","tecnico_docx":".docx",
    "simulador":".xlsx","infografico":".png","fluxo":".png","mapa":".png","plano":".xlsx","qualidade_pdf":".pdf"}
REVIEWS=("chat_equivalencia","tecnico_equivalencia","infografico_ptbr","fluxo_ptbr","mapa_ptbr",
         "planilhas","calculos_fontes","privacidade","acoes_junta")
def normalize(text):
    return re.sub(r"\s+"," ",unicodedata.normalize("NFKC",text)).strip().casefold()

def sha(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        while b:=f.read(1024*1024): h.update(b)
    return h.hexdigest()

def safe(root,s):
    if not isinstance(s,str) or not s or "\\" in s: raise ValueError("Path relativo ausente/inválido.")
    pp=PurePosixPath(s)
    if pp.is_absolute() or ".." in pp.parts: raise ValueError("Path fora da entrega.")
    p=(root/pp).resolve()
    if not p.is_relative_to(root.resolve()): raise ValueError("Path fora da entrega.")
    return p

def pdf_text(p):
    try:
        import pymupdf
        with pymupdf.open(p) as d:
            if d.page_count<1 or d.needs_pass: raise ValueError("PDF vazio/protegido")
            return "\n".join(page.get_text() for page in d)
    except ImportError:
        r=subprocess.run(["pdftotext","-layout",str(p),"-"],capture_output=True,text=True,check=True)
        return r.stdout

def inspect(p,ext):
    if not p.is_file() or p.stat().st_size<1 or p.suffix.lower()!=ext: raise ValueError("Ausente, vazio ou extensão incorreta.")
    if ext==".pdf":
        if not p.read_bytes()[:5]==b"%PDF-": raise ValueError("Assinatura PDF inválida.")
        if not pdf_text(p).strip(): raise ValueError("PDF sem texto extraível para conferência.")
    elif ext==".png":
        from PIL import Image
        with Image.open(p) as im:
            if im.format!="PNG" or im.width<1200 or im.height<800: raise ValueError("PNG inválido ou resolução inferior a 1200×800.")
            im.verify()
        with Image.open(p) as im: im.load()
    elif ext in (".docx",".xlsx",".zip"):
        with zipfile.ZipFile(p) as z:
            if z.testzip(): raise ValueError("ZIP CRC inválido.")
            names=set(z.namelist())
            if not names: raise ValueError("ZIP vazio.")
            for n in names:
                q=PurePosixPath(n)
                if q.is_absolute() or ".." in q.parts or "\\" in n: raise ValueError("Membro ZIP inseguro.")
            if ext==".docx":
                ET.fromstring(z.read("word/document.xml"))
            if ext==".xlsx":
                ET.fromstring(z.read("xl/workbook.xml"))
                sheets=[n for n in names if re.fullmatch(r"xl/worksheets/sheet\d+\.xml",n)]
                if not sheets: raise ValueError("Planilha sem abas.")
                for n in sheets:
                    tree=ET.fromstring(z.read(n))
                    if any(e.tag.endswith("}c") and e.get("t")=="e" for e in tree.iter()):
                        raise ValueError("Célula de erro encontrada no arquivo salvo.")
            if ext==".zip" and p.name.startswith("09_"):
                if not any(n.lower().endswith(".xml") for n in names): raise ValueError("ZIP de XML sem XML.")
    elif ext==".md":
        if not p.read_text(encoding="utf-8").strip(): raise ValueError("Fonte vazia.")

def run(manifest,pre_zip=False):
    root=manifest.resolve().parent
    m=json.loads(manifest.read_text(encoding="utf-8")); issues=[]; records={}; paths={}
    if m.get("modo")!="COMPLETO": issues.append("Manifesto não declara modo COMPLETO.")
    if m.get("xml_autorizado") not in (True,False) or not isinstance(m.get("xml_autorizado"),bool):
        issues.append("xml_autorizado exige booleano explícito.")
    required=dict(REQUIRED)
    if m.get("xml_autorizado") is True: required["xml_zip"]=".zip"
    if not pre_zip: required["bundle"]=".zip"
    for k,ext in required.items():
        try:
            p=safe(root,m["arquivos"][k]); inspect(p,ext)
            if p in paths.values(): raise ValueError("Mesmo caminho reutilizado para artefatos distintos.")
            paths[k]=p; records[k]={"path":p.relative_to(root).as_posix(),"sha256":sha(p),"bytes":p.stat().st_size,"status":"PASS"}
        except Exception as e:
            issues.append(k+": "+str(e));records[k]={"status":"FALHA"}
    pdf_ids=("chat_pdf","executivo_pdf","tecnico_pdf")
    if len({records.get(k,{}).get("sha256") for k in pdf_ids})<3:
        issues.append("Os três PDFs precisam ser arquivos distintos.")
    try:
        raw=paths["chat_fonte"].read_text(encoding="utf-8")
        text_pdf=normalize(pdf_text(paths["chat_pdf"]))
        canon=normalize(raw); markers=m["marcadores_chat"]
        unique={normalize(s) for s in markers if isinstance(s,str) and len(s.strip())>=8}
        if len(unique)<4: raise ValueError("Informe >=4 marcadores substantivos distintos.")
        absent=[s for s in unique if s not in canon or s not in text_pdf]
        if absent: raise ValueError("Marcadores ausentes em fonte/PDF: "+" | ".join(sorted(absent)))
    except Exception as e: issues.append("chat_marcadores: "+str(e))
    for review in REVIEWS:
        v=m.get("revisoes",{}).get(review,{})
        if v.get("status")!="PASS" or not isinstance(v.get("evidencia"),str) or len(v["evidencia"].strip())<12:
            issues.append("Revisão requerida sem PASS fundamentado: "+review)
    if m.get("xml_autorizado") is False and m.get("arquivos",{}).get("xml_zip"):
        issues.append("XML ZIP declarado sem autorização.")
    if not pre_zip and "bundle" in paths:
        try:
            with zipfile.ZipFile(paths["bundle"]) as z:
                expected={p.relative_to(root).as_posix():p for k,p in paths.items() if k!="bundle"}
                expected[manifest.name]=manifest
                names=z.namelist()
                if len(names)!=len(set(names)): raise ValueError("Membros ZIP repetidos.")
                if paths["bundle"].relative_to(root).as_posix() in names: raise ValueError("ZIP inclui a si próprio.")
                for name,p in expected.items():
                    if name not in names: raise ValueError("ZIP sem "+name)
                    if hashlib.sha256(z.read(name)).hexdigest()!=sha(p): raise ValueError("Arquivo no ZIP diverge: "+name)
        except Exception as e: issues.append("bundle: "+str(e))
    return {"status":"ENTREGA_PARCIAL_NAO_LIBERADA" if issues else ("PRE_ZIP_OK" if pre_zip else "INTEGRIDADE_MECANICA_OK"),
        "arquivos":records,"falhas":issues,
        "limite":"Verificação mecânica e presença de declarações de revisão. Não comprova equivalência semântica, idioma dos PNGs, validade fiscal, revisão efetivamente realizada ou homologação."}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("manifesto",type=Path);p.add_argument("--out",required=True,type=Path);p.add_argument("--pre-zip",action="store_true")
    a=p.parse_args();r=run(a.manifesto,a.pre_zip)
    a.out.write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding="utf-8")
    print(r["status"]);raise SystemExit(1 if r["falhas"] else 0)
if __name__=="__main__":main()
