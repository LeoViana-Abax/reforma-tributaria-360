#!/usr/bin/env python3
"""Synthetic package fixtures test mechanical behavior only: no fiscal documents or real approvals."""
import json, tempfile, unittest, zipfile
from pathlib import Path
import pymupdf
from PIL import Image
from docx import Document
from openpyxl import Workbook
from validar_entrega import run, REVIEWS, REQUIRED

ASSET=Path(__file__).resolve().parents[1]/"assets"/"manifesto_entrega_v3.json"
MARKERS=["Analise de demonstracao","E01 documento ficticio","Valor nao fornecido","Conclusao: revisar cadastro"]
class TestGate(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name); self.m=self.root/"manifesto.json"
        self.data=json.loads(ASSET.read_text()); self.data["marcadores_chat"]=MARKERS
        self.data["revisoes"]={k:{"status":"PASS","evidencia":"Declaracao sintetica de teste, nao revisao real."} for k in REVIEWS}
        for k,ext in REQUIRED.items():
            f=self.root/self.data["arquivos"][k]
            if ext==".md": f.write_text("\n".join(MARKERS))
            elif ext==".pdf":
                d=pymupdf.open();page=d.new_page();page.insert_text((50,50),"\n".join(MARKERS) if k=="chat_pdf" else "Fixture PDF "+k);d.save(f);d.close()
            elif ext==".docx":
                d=Document();d.add_paragraph("Fixture tecnica");d.save(f)
            elif ext==".xlsx":
                w=Workbook();w.active["A1"]="Fixture";w.save(f)
            elif ext==".png": Image.new("RGB",(1200,800),"white").save(f)
        self.write()
    def tearDown(self):self.tmp.cleanup()
    def write(self):self.m.write_text(json.dumps(self.data))
    def bundle(self,skip=None):
        with zipfile.ZipFile(self.root/self.data["arquivos"]["bundle"],"w") as z:
            z.write(self.m,self.m.name)
            for k in REQUIRED:
                if k!=skip:z.write(self.root/self.data["arquivos"][k],self.data["arquivos"][k])
    def test_positive(self):
        self.assertEqual(run(self.m,True)["status"],"PRE_ZIP_OK"); self.bundle()
        self.assertEqual(run(self.m)["status"],"INTEGRIDADE_MECANICA_OK")
    def test_missing_png(self):
        (self.root/self.data["arquivos"]["fluxo"]).unlink()
        self.assertTrue(any("fluxo:" in s for s in run(self.m,True)["falhas"]))
    def test_corrupt_png(self):
        (self.root/self.data["arquivos"]["mapa"]).write_bytes(b"BAD")
        self.assertTrue(any("mapa:" in s for s in run(self.m,True)["falhas"]))
    def test_manifest_pending(self):
        self.data["revisoes"]["mapa_ptbr"]={"status":"PENDENTE","evidencia":""};self.write()
        self.assertTrue(any("mapa_ptbr" in s for s in run(self.m,True)["falhas"]))
    def test_marker(self):
        self.data["marcadores_chat"].append("Ausente do documento");self.write()
        self.assertTrue(any("chat_marcadores" in s for s in run(self.m,True)["falhas"]))
    def test_zip_missing(self):
        self.bundle("fluxo")
        self.assertTrue(any("bundle:" in s for s in run(self.m)["falhas"]))
    def test_bad_path(self):
        self.data["arquivos"]["mapa"]="../mapa.png"; self.write()
        self.assertTrue(any("mapa:" in s for s in run(self.m,True)["falhas"]))
    def test_fake_duplicate(self):
        self.data["arquivos"]["executivo_pdf"]=self.data["arquivos"]["chat_pdf"];self.write()
        self.assertTrue(any("executivo_pdf:" in s for s in run(self.m,True)["falhas"]))
class TestFluxo(unittest.TestCase):
    BASE=json.loads((ASSET.parent/"entrada_paineis_v3.json").read_text(encoding="utf-8"))
    def gerar(self,muda=lambda f:None):
        from gerar_paineis_v3 import fluxo
        c=json.loads(json.dumps(self.BASE)); muda(c["fluxo"])
        with tempfile.TemporaryDirectory() as t:
            fluxo(c,Path(t))
            with Image.open(Path(t)/"07_Fluxo_Responsaveis.png") as im: return im.size
    def test_exemplo(self): self.assertEqual(self.gerar(),(2880,1620))
    def test_recusas(self):
        casos=(lambda f:f["etapas"][0].update(area="Outra"),        # área inexistente
               lambda f:f["etapas"][4].update(area="Compras"),      # duas etapas no mesmo lugar
               lambda f:f["etapas"][0].update(depois_de=[6]),       # seta para trás
               lambda f:f["etapas"][2].update(depois_de=[99]),      # etapa inexistente
               lambda f:f["etapas"][2].update(texto="palavra "*40)) # não cabe legível
        for m in casos:
            with self.assertRaises(ValueError): self.gerar(m)
    def test_seta_nao_atravessa(self):
        from gerar_paineis_v3 import rota
        self.assertEqual(rota((0,1),(0,3),{(0,1),(0,3)}),"sai")
        self.assertIsNone(rota((0,1),(0,3),{(0,1),(0,2),(0,3)}))
        self.assertEqual(rota((0,1),(1,3),{(0,1),(1,2),(1,3)}),"chega")
class TestDocumentos(unittest.TestCase):
    MD="# Titulo\n\nTexto **fiscal** com R$ 10,00.\n\n- item um\n\n| A | B |\n|---|---|\n| D02 | ficha |\n"
    def test_pdf_docx_mesmo_texto(self):
        from gerar_documentos import blocos, gerar_docx, gerar_pdf
        with tempfile.TemporaryDirectory() as t:
            t=Path(t); b=blocos(self.MD); gerar_pdf(b,t,t/"a.pdf","Rodape"); gerar_docx(b,t,t/"a.docx","Rodape")
            with pymupdf.open(t/"a.pdf") as d: p=d[0].get_text()
            x=Document(t/"a.docx"); w="\n".join(q.text for q in x.paragraphs)+"\n".join(c.text for r in x.tables[0].rows for c in r.cells)
            for s in ("Titulo","fiscal","item um","D02","ficha"): self.assertIn(s,p); self.assertIn(s,w)
    def test_tabela_irregular(self):
        from gerar_documentos import blocos
        with self.assertRaises(ValueError): blocos("| A | B |\n|---|---|\n| so um |\n")
    def test_metadados(self):
        from limpar_metadados import limpar
        with tempfile.TemporaryDirectory() as t:
            t=Path(t); w=Workbook(); w.properties.lastModifiedBy="Pessoa Teste"; w.active["A1"]="ok"; w.save(t/"a.xlsx")
            self.assertIn("usuário",limpar(t/"a.xlsx",t/"b.xlsx"))
            with zipfile.ZipFile(t/"b.xlsx") as z: self.assertNotIn(b"Pessoa Teste",z.read("docProps/core.xml"))
if __name__=="__main__":unittest.main()
