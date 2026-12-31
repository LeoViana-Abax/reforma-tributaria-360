#!/usr/bin/env python3
import tempfile, unittest, zipfile
from pathlib import Path
import inspecionar_xml as x
import conferir_calculos as c
class Tests(unittest.TestCase):
    def test_xml(self):
        r=x.inspect(b'<doc versao="1.02"><CNPJ>12345678901234</CNPJ><vCBS>1.20</vCBS><CST>000</CST></doc>',"E1")
        self.assertTrue(r["xml_bem_formado"])
        self.assertEqual(r["autorizacao"],"NAO_VERIFICADA")
        self.assertEqual([i["campo"] for i in r["campos_candidatos"]],["vCBS","CST"])
    def test_dtd(self):
        self.assertFalse(x.inspect(b'<!DOCTYPE r [<!ENTITY x "bad">]><r>&x;</r>',"E1")["xml_bem_formado"])
    def test_badxml(self):
        self.assertFalse(x.inspect(b"<r>","E1")["xml_bem_formado"])
    def test_xsd(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"synthetic.xsd"
            p.write_text('<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema"><xs:element name="r" type="xs:decimal"/></xs:schema>')
            s,h=x.load_schema(p,None)
            self.assertEqual(x.inspect(b"<r>1.2</r>","E1",s,h)["xsd"],"VALIDADO")
            self.assertEqual(x.inspect(b"<r>abc</r>","E1",s,h)["xsd"],"INVALIDO")
    def test_xsd_external(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"synthetic.xsd"
            p.write_text('<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema"><xs:include schemaLocation="https://example.invalid/schema.xsd"/></xs:schema>')
            with self.assertRaises((OSError,x.etree.LxmlError)):x.load_schema(p,None)
    def test_zip(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"bad.zip"
            with zipfile.ZipFile(p,"w") as z:z.writestr("../abc.xml","<r/>")
            with self.assertRaises(ValueError):list(x.entries([p]))
    def row(self,**kw):
        return dict(base="100.50",aliquota_percentual="1",valor_xml="1.01",valor_erp="",casas="2",arredondamento="HALF_UP",formula_confirmada="sim",premissa_id="P01",**kw)
    def test_decimal(self):
        r=c.calculate(self.row())
        self.assertEqual(r["valor_esperado"],"1.01")
        self.assertEqual(r["status_xml"],"EXATO")
        self.assertEqual(r["status_erp"],"PENDENTE")
    def test_formula(self):
        row=self.row();row["formula_confirmada"]="nao"
        self.assertEqual(c.calculate(row)["status"],"BLOQUEADO_FORMULA_NAO_CONFIRMADA")
    def test_invalid(self):
        row=self.row();row["base"]="NaN"
        with self.assertRaises(ValueError): c.calculate(row)
    def test_difference(self):
        row=self.row();row["valor_xml"]="1.02";row["tolerancia"]="0.01"
        self.assertEqual(c.calculate(row)["status_xml"],"DENTRO_TOLERANCIA_PARAMETRIZADA")
if __name__=="__main__":unittest.main()
