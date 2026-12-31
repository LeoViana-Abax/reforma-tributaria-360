#!/usr/bin/env python3
"""Valores esperados calculados à mão, sem usar a própria ferramenta."""
import io, json, re, sys, tempfile, unittest, zipfile
from contextlib import redirect_stdout
from decimal import Decimal as D
from pathlib import Path
from conferir_calculos import calculate, tributo
from conferir_xml_rtc import conferir, cruzar, main, resumir
CASO = Path(__file__).resolve().parents[1] / "assets" / "caso-demonstrativo"
def ler(n): return CASO.joinpath(n).read_bytes().replace(b"200999", b"200034").replace(b"510999", b"510001")  # códigos reais; os do caso são inventados
class T(unittest.TestCase):
    def test_exemplo_da_nota_tecnica(self):
        self.assertEqual(tributo(D(100), D(10), D(40), D(5))["aliquota_efetiva"], D("5.7000"))
    def test_diferimento_parcial(self):
        c = tributo(D(1000), D("10.4"), diferimento=D(30))
        self.assertEqual((c["diferimento"], c["valor"]), (D("31.20"), D("72.80")))
    def test_devolucao_e_reducao_de_base(self):
        self.assertEqual(tributo(D(1000), D(10), devolucao=D(5), reducao_base=D(200))["valor"], D("75.00"))
    def test_percentual_invalido(self):
        with self.assertRaises(ValueError): tributo(D(1), D(1), D(101))
    def test_csv_com_reducao(self):
        r = calculate(dict(base="500", aliquota_percentual="10.4", reducao_aliquota_percentual="60", casas="2", arredondamento="HALF_UP",
                           formula_confirmada="sim", premissa_id="P1", valor_xml="20.80"))
        self.assertEqual((r["valor_esperado"], r["status_xml"]), ("20.80", "EXATO"))
    def test_nota_coerente(self):
        r = conferir(ler("nota-1-coerente.xml"), "N1")
        self.assertEqual(r["status"], "ARITMETICA_OK", r)
        self.assertEqual(len(r["itens"]), 3)
    def test_nota_com_erro(self):
        r = conferir(ler("nota-2-com-erro.xml"), "N2")
        self.assertEqual([i["status"] for i in r["itens"]], ["ARITMETICA_OK", "DIVERGENTE", "ARITMETICA_OK"])
        ruim = [c for c in r["itens"][1]["conferencias"] if c["status"] != "OK"]
        self.assertEqual([(c["campo"], c["xml"], c["esperado"]) for c in ruim], [("vCBS", "52.00", "20.80")])
        self.assertTrue(all(t["status"] == "OK" for t in r["totais"]))
    def test_resumo_agrupa_e_aponta_causa(self):
        r = resumir([conferir(ler("nota-2-com-erro.xml"), "N2")])
        self.assertIn("52.00, esperado 20.80", r)
        self.assertIn("diferença somada 31.20", r)
        self.assertIn("alíquota cheia", r)
    def test_resumo_nao_cresce_com_o_lote(self):
        d = ler("nota-2-com-erro.xml")
        um, mil = resumir([conferir(d, "N0001")]), resumir([conferir(d, f"N{i:04}") for i in range(1000)])
        self.assertLess(len(mil), len(um) + 400)
        self.assertIn("1000 ocorrência(s) | diferença somada 31200.00", mil)
    def test_resumo_avisa_o_que_omitiu(self):
        d = ler("nota-2-com-erro.xml").replace(b"<cClassTrib>000001</cClassTrib>", b"")
        self.assertIn("ATENÇÃO: mais 1 grupo", resumir([conferir(d, "N")], max_grupos=1))
    def test_resumo_mostra_arquivo_ilegivel(self):
        self.assertIn("ERRO_LEITURA", resumir([{"id": "N", "status": "ERRO_LEITURA"}]).split("\n")[1])
    def test_resumo_mostra_ambiente_data_e_protocolo(self):
        r = resumir([conferir(ler("nota-1-coerente.xml"), "N1")])
        for t in ("2027-03-15", "homologação", "sem protocolo"): self.assertIn(t, r)
    def test_total_divergente(self):
        r = conferir(ler("nota-1-coerente.xml").replace(b"<vCBS>124.80</vCBS>", b"<vCBS>124.90</vCBS>"), "N")
        self.assertEqual(r["status"], "DIVERGENTE")
    def test_classificacao_ausente(self):
        r = conferir(ler("nota-1-coerente.xml").replace(b"<cClassTrib>000001</cClassTrib>", b""), "N")
        self.assertEqual(r["itens"][0]["status"], "ALERTA")
    def test_grupo_nao_coberto(self):
        r = conferir(ler("nota-1-coerente.xml").replace(b"</gIBSCBS></IBSCBS>", b"<gTribRegular/></gIBSCBS></IBSCBS>", 1), "N")
        self.assertEqual(r["itens"][0]["status"], "NAO_COBERTO")
    def test_outro_modelo(self):
        self.assertEqual(conferir(b"<CTe/>", "N")["status"], "MODELO_NAO_SUPORTADO")
    def test_dtd(self):
        with self.assertRaises(ValueError): conferir(b'<!DOCTYPE r [<!ENTITY x "a">]><r/>', "N")
def chave(n):
    c = f"{n:043d}"; r = sum(int(x) * p for x, p in zip(c[::-1], [2, 3, 4, 5, 6, 7, 8, 9] * 6)) % 11
    return c + str(0 if r < 2 else 11 - r)
def nota(base, n, forn="11111111000191", nome="FORNECEDOR UM", cstat="100", amb="1", *trocas):
    t = ler(base).decode("utf-8").split("?>", 1)[1]
    t = re.sub(r'Id="[^"]+"', f'Id="NFe{chave(n)}"', t); t = re.sub(r"<nNF>\d+<", f"<nNF>{n}<", t).replace("<tpAmb>2<", f"<tpAmb>{amb}<")
    t = t.replace("<emit>", f"<emit><CNPJ>{forn}</CNPJ>").replace("FORNECEDOR FICTICIO", nome)
    for a, b in trocas:
        assert a in t, a
        t = t.replace(a, b)
    prot = f"<protNFe><infProt><cStat>{cstat}</cStat></infProt></protNFe>" if cstat else ""
    return f'<nfeProc xmlns="http://www.portalfiscal.inf.br/nfe">{t}{prot}</nfeProc>'.encode()
OK_, ERRO = "nota-1-coerente.xml", "nota-2-com-erro.xml"
class Lote(unittest.TestCase):
    def rodar(self, arquivos, zipado=False, hoje="2027-03-31"):
        from openpyxl import load_workbook
        with tempfile.TemporaryDirectory() as t:
            t = Path(t); ent = t / "lote"; ent.mkdir()
            for k, v in arquivos.items(): (ent / k).write_bytes(v)
            if zipado:
                with zipfile.ZipFile(t / "l.zip", "w") as z:
                    for k in arquivos: z.write(ent / k, "sub/" + k)
                ent = t / "l.zip"
            argv, sys.argv = sys.argv, ["x", str(ent), "--out", str(t / "d.json"), "--xlsx", str(t / "l.xlsx"), "--hoje", hoje]
            try:
                with redirect_stdout(io.StringIO()): self.assertEqual(main(), 0)
            finally: sys.argv = argv
            w = load_workbook(t / "l.xlsx"); abas = {s.title: list(s.iter_rows(values_only=True)) for s in w}
            self.tipos = {c.data_type for r in w["Notas"].iter_rows(min_row=5) for c in r}
            w.close(); return abas
    def decisoes(self, abas): return {r[1]: r[10] for r in abas["Notas"][4:]}
    def test_decisoes(self):
        ev = b'<procEventoNFe xmlns="http://www.portalfiscal.inf.br/nfe"><evento><infEvento><chNFe>%s</chNFe><tpEvento>110111</tpEvento></infEvento></evento></procEventoNFe>' % chave(6).encode()
        a = self.rodar({"a.xml": nota(OK_, 1), "b.xml": nota(ERRO, 2), "c.xml": nota(ERRO, 2), "d.xml": nota(OK_, 4, amb="2"), "e.xml": nota(OK_, 5, cstat=None),
                        "f.xml": nota(ERRO, 6), "g.xml": ev, "h.xml": b"<CTe/>", "i.xml": b"<NFe", "j.xml": nota(OK_, 10, cstat="225")})
        self.assertEqual(self.decisoes(a), {"a.xml": "SEM DIVERGÊNCIA", "b.xml": "RETER", "c.xml": "IGNORAR", "d.xml": "RETER", "e.xml": "VERIFICAR",
                                            "f.xml": "RETER", "g.xml": "IGNORAR", "h.xml": "VERIFICAR", "i.xml": "RETER", "j.xml": "RETER"})
        # 31,20 uma vez só: nem a repetida nem a cancelada somam
        self.assertEqual([r[2] for r in a["Resumo"] if r[0] == "CBS"], [31.2])
        # toda nota a reter ou verificar tem pelo menos uma linha de pendência com responsável
        com = {r[0] for r in a["Pendencias"][4:] if r[16] and r[17]}
        self.assertEqual({r[0] for r in a["Notas"][4:] if r[10] in ("RETER", "VERIFICAR")}, com)
    def test_data_futura_e_chave(self):
        a = self.rodar({"a.xml": nota(OK_, 1)}, hoje="2027-03-14"); self.assertEqual((a["Notas"][4][10], a["Notas"][4][11]), ("RETER", "data de emissão no futuro"))
        a = self.rodar({"a.xml": nota(OK_, 1).replace(chave(1).encode(), b"1" * 44)}); self.assertEqual(self.decisoes(a), {"a.xml": "VERIFICAR"})
    def test_maior_diferenca_primeiro(self):
        a = self.rodar({"a.xml": nota(OK_, 1, "1", "U", "100", "1", ("<vCBS>104.00<", "<vCBS>103.97<"), ("<vCBS>124.80<", "<vCBS>124.77<")), "b.xml": nota(ERRO, 2)})
        self.assertEqual([r[1] for r in a["Notas"][4:]], ["b.xml", "a.xml"]); self.assertEqual(a["Pendencias"][4][13], 31.2)
    def test_soma_separa_maior_e_menor(self):
        a = self.rodar({"a.xml": nota(ERRO, 1), "b.xml": nota(OK_, 2, "2", "DOIS", "100", "1", ("<vCBS>104.00<", "<vCBS>94.00<"), ("<vCBS>124.80<", "<vCBS>114.80<"))}, zipado=True)
        self.assertEqual([(r[2], r[3]) for r in a["Resumo"] if r[0] == "CBS"], [(31.2, -10)])
        self.assertEqual([(r[0], r[5], r[6]) for r in a["Fornecedores"][4:]], [("11111111000191", 31.2, 0), ("2", 0, -10)])
    def test_mesma_chave_conteudo_diferente(self):
        a = self.rodar({"a.xml": nota(OK_, 1), "b.xml": nota(ERRO, 1)})
        self.assertEqual(set(self.decisoes(a).values()), {"RETER"})
    def test_repetida_prefere_a_que_tem_protocolo(self):
        d = cruzar([conferir(nota(OK_, 1, cstat=None), "A"), conferir(nota(OK_, 1), "B")])
        self.assertEqual([x["status"] for x in d], ["DUPLICADO", "ARITMETICA_OK"])
    def test_texto_do_xml_nao_vira_formula(self):
        a = self.rodar({"a.xml": nota(OK_, 1, "1", '=HYPERLINK("http://x","y")')})
        self.assertEqual(a["Notas"][4][4], '=HYPERLINK("http://x","y")'); self.assertNotIn("f", self.tipos)
    def test_indicios(self):
        x = conferir(nota(OK_, 1, "1", "U", "100", "1", ("<vCBS>104.00<", "<vCBS>103.97<"), ("<vCBS>0.00<", "<vCBS>83.20<")), "N")
        self.assertEqual([c["indicio"] for i in x["itens"] for c in i["conferencias"] if c["status"] != "OK"],
                         ["diferença de centavos, possível arredondamento", "valor bate sem descontar o diferimento informado"])
    def test_aliquota_fora_da_geral(self):
        antes = lambda n, *t: nota(OK_, n, "1", "U", "100", "1", ("2027-03-15", "2026-12-15"), *t)
        d = conferir(antes(1), "N"); self.assertIn("CBS 10,4% (geral 0,9%)", d["aliquota_geral"]["texto"])
        # CBS 124,80 x (1 - 0,9/10,4) = 114,00; IBS estadual 0,60 x (1 - 0,1/0,05) = -0,60; municipal 0,60 inteiro
        self.assertEqual(d["aliquota_geral"]["efeito"], "114.00")
        self.assertIsNone(conferir(nota(OK_, 1), "N")["aliquota_geral"])
        self.assertIsNone(conferir(nota(OK_, 1, "1", "U", "100", "1", ("2027-03-15", "2030-03-15")), "N")["aliquota_geral"])
        a = self.rodar({"a.xml": antes(1)}); self.assertEqual(self.decisoes(a), {"a.xml": "VERIFICAR"}); self.assertIn("114,00", a["Pendencias"][4][16])
    def test_transicao_aceita_aliquota_de_2026(self):
        def al(data, *t): return conferir(nota(OK_, 1, "1", "U", "100", "1", ("2027-03-15", data), *t), "N")["aliquota_geral"]
        velha = (("<pCBS>10.4000<", "<pCBS>0.9000<"), ("<pIBSUF>0.0500<", "<pIBSUF>0.1000<"), ("<pIBSMun>0.0500<", "<pIBSMun>0.0000<"))
        self.assertIsNone(al("2027-01-01", *velha)); self.assertIsNone(al("2027-02-28", *velha)); self.assertIsNone(al("2027-01-15"))
        self.assertIn("CBS 0,9% (geral 10,4%)", al("2027-03-01", *velha)["texto"])
        # conjunto misturado não é nem o de 2026 nem o de 2027
        self.assertIn("CBS 0,9%", al("2027-01-15", velha[0])["texto"])
    def test_compra_governamental_muda_a_aliquota_de_campo(self):
        from conferir_xml_rtc import fora_da_geral
        f = lambda ente, *a, d="2027-04-10": fora_da_geral(d, [{"conferencias": [], "aliquotas": a}], ente)
        for ente, a in (("1", ("10.5", "0", "0")), ("2", ("10.4", "0.1", "0")), ("3", ("10.4", "0.1", "0")), ("4", ("10.4", "0", "0.1"))): self.assertIsNone(f(ente, *a))
        self.assertIn("IBS estadual 0,05% (geral 0%)", f("4", "10.4", "0.05", "0.05")["texto"])
        self.assertIsNone(f("1", "10.4", "0", "0", d="2027-01-10"))
    def test_tela_lista_codigos_e_ficticio(self):
        r = resumir([conferir(ler(OK_), "N")]); self.assertIn("200034 (1)", r); self.assertIn("fictício ou de exemplo", r)
        self.assertNotIn("fictício ou de exemplo", resumir([conferir(re.sub(rb"<!--.*?-->", b"", ler(OK_), flags=re.S), "N")]))
    def test_tabela_oficial(self):
        al = lambda x: conferir(x, "N")["itens"][1]["alertas"]
        self.assertEqual(al(ler(OK_)), [])
        self.assertIn("Código 200999 não consta", al(CASO.joinpath(OK_).read_bytes())[0])
        # 200003 (cesta básica) é redução de 100% na tabela; a nota traz 60%
        x = al(ler(OK_).replace(b"200034", b"200003")); self.assertEqual(len(x), 2); self.assertIn("Redução de CBS do código 200003: 60% na nota e 100% na tabela", x[0])
        self.assertTrue(any("fora da vigência" in z for z in al(ler(OK_).replace(b"200034", b"220001"))))
        a = self.rodar({"a.xml": nota(OK_, 1, "1", "U", "100", "1", ("200034", "200999"))}); self.assertEqual(self.decisoes(a), {"a.xml": "VERIFICAR"})
    def test_idade_da_tabela(self):
        import conferir_xml_rtc as c
        base = next(iter(c.OFICIAL.values()))["consulta"]; self.assertEqual(c.idade_tabela(base), 0)
        orig = c.idade_tabela
        try:
            for dias, avisa in ((30, False), (31, True)):
                c.idade_tabela = lambda hoje=None, d=dias: d
                self.assertEqual("ATENÇÃO: a cópia da tabela" in resumir([conferir(ler(OK_), "N")]), avisa)
        finally: c.idade_tabela = orig
    def test_sem_zero_negativo(self):
        x = conferir(nota(OK_, 1, "1", "U", "100", "1", ("<vCBS>0.00<", "<vCBS>83.20<")), "N"); self.assertNotIn("-0.00", json.dumps(x))
    def test_total_aparece_no_motivo(self):
        a = self.rodar({"a.xml": nota(OK_, 1, "1", "U", "100", "1", ("<vCBS>124.80<", "<vCBS>134.80<"))}); self.assertIn("R$ 10,00", a["Notas"][4][11])
    def test_cancelamento_sem_comprovante(self):
        ev = lambda r: b'<procEventoNFe xmlns="http://www.portalfiscal.inf.br/nfe"><evento><infEvento><chNFe>%s</chNFe><tpEvento>110111</tpEvento></infEvento></evento>%s</procEventoNFe>' % (chave(1).encode(), r)
        for r, falta in ((b"", True), (b"<retEvento><infEvento><cStat>135</cStat></infEvento></retEvento>", False)):
            a = self.rodar({"a.xml": nota(OK_, 1), "e.xml": ev(r)}); self.assertEqual("sem comprovante" in a["Notas"][4][11], falta); self.assertEqual(a["Notas"][4][10], "RETER")
    def test_tela_acusa_data_futura_e_chave(self):
        r = resumir([conferir(nota(OK_, 1).replace(chave(1).encode(), b"1" * 44), "N")], hoje="2027-01-01"); self.assertIn("emissão no futuro", r); self.assertIn("ausente ou inválida", r)
class Mensagem(unittest.TestCase):
    def rodar(self, arquivos, liberar=(), orient=None, previa=False):
        """liberar: arquivos cujas pendências o Fiscal passou para 'com Compras'."""
        import mensagem_fornecedor as mf, planilha_lote as pl
        from openpyxl import load_workbook
        with tempfile.TemporaryDirectory() as t:
            t = Path(t); docs = []
            for k, (nome, x) in enumerate(arquivos.items(), 1):
                docs.append(conferir(x, f"E{k:04d}")); docs[-1]["arquivo"] = nome
            pl.gerar(cruzar(docs), t / "l.xlsx", "2027-03-31")
            w = load_workbook(t / "l.xlsx"); s = w["Pendencias"]; ids = {d["id"] for d in docs if d["arquivo"] in liberar}
            for r in range(5, s.max_row + 1):
                if s[f"A{r}"].value in ids: s[f"S{r}"] = "com Compras"; s[f"U{r}"] = orient; s[f"T{r}"] = "NOTA INTERNA"
            w.save(t / "l2.xlsx"); argv, sys.argv = sys.argv, ["x", str(t / "l2.xlsx"), "--pasta", str(t / "m")] + (["--previa"] if previa else [])
            tela = io.StringIO()
            try:
                with redirect_stdout(tela): self.assertEqual(mf.main(), 0)
            finally: sys.argv = argv
            self.anexos = {p.name: [list(r) for r in load_workbook(p).active.iter_rows(values_only=True)] for p in (t / "m").glob("*.xlsx")}
            return [p.read_text(encoding="utf-8-sig") for p in sorted((t / "m").glob("*.txt"))], tela.getvalue()
    def test_nada_sem_liberacao(self):
        m, tela = self.rodar({"a.xml": nota(ERRO, 1)}); self.assertEqual(m, []); self.assertIn("Nada a gerar", tela)
    def test_so_o_liberado_e_um_fornecedor_por_mensagem(self):
        m, _ = self.rodar({"a.xml": nota(ERRO, 111), "b.xml": nota(ERRO, 222, "22222222000191", "FORNECEDOR DOIS"), "c.xml": nota(ERRO, 333)}, ("a.xml", "b.xml"), "Reemitir o item 2")
        self.assertEqual(len(m), 2)
        self.assertIn(chave(111), m[0]); self.assertIn("R$ 52,00", m[0]); self.assertIn("R$ 20,80", m[0]); self.assertIn("Reemitir o item 2", m[0])
        for proibido in (chave(222), "FORNECEDOR DOIS", chave(333), "NOTA INTERNA", "RASCUNHO", "crédito"): self.assertNotIn(proibido, m[0])
        self.assertNotIn("FORNECEDOR UM", m[1])
    def test_mesmo_nome_cnpj_diferente_nao_mistura(self):
        m, _ = self.rodar({"a.xml": nota(ERRO, 1), "b.xml": nota(ERRO, 2, "11111111000272")}, ("a.xml", "b.xml")); self.assertEqual(len(m), 2)
    def test_previa_nao_repete_o_liberado(self):
        m, _ = self.rodar({"a.xml": nota(ERRO, 1), "b.xml": nota(ERRO, 2)}, ("a.xml",), previa=True); self.assertEqual(len(m), 1); self.assertNotIn(chave(1), m[0]); self.assertIn(chave(2), m[0])
    def test_fecho_respeita_orientacao_e_mostra_codigo(self):
        m, _ = self.rodar({"a.xml": nota(ERRO, 1)}, ("a.xml",), "Aplicar a redução"); self.assertNotIn("Se entenderem", m[0]); self.assertIn("um ponto de IBS e CBS", m[0])
        m, _ = self.rodar({"a.xml": nota(ERRO, 1)}, ("a.xml",)); self.assertIn("Se entenderem", m[0])
        m, _ = self.rodar({"a.xml": nota(OK_, 1, cstat="225").replace(b"<dest>", b"<dest><CNPJ>99999999000191</CNPJ>")}, ("a.xml",)); self.assertIn("código 225", m[0]); self.assertIn("99999999000191", m[0])
    def test_previa_e_rascunho(self):
        m, tela = self.rodar({"a.xml": nota(ERRO, 1)}, previa=True); self.assertTrue(m[0].startswith("RASCUNHO: NÃO ENVIAR")); self.assertIn("RASCUNHO", tela)
    def test_previa_deixa_sefaz_com_o_fiscal(self):
        m, tela = self.rodar({"a.xml": nota(OK_, 1, cstat="225"), "b.xml": nota(ERRO, 2)}, previa=True); self.assertEqual(len(m), 1); self.assertNotIn("225", m[0]); self.assertIn("nota 1\n", tela)
    def test_assunto_e_aliquota(self):
        x = lambda n: nota(OK_, n, "1", "U", "100", "1", ("2027-03-15", "2026-12-15"))
        m, _ = self.rodar({"a.xml": x(11), "b.xml": x(12)}, ("a.xml", "b.xml")); self.assertIn("IBS e CBS: notas 11, 12\n", m[0]); self.assertIn("CBS 10,4% (geral 0,9%)", m[0])
    def test_frase_de_codigo_e_reducao(self):
        m, _ = self.rodar({"a.xml": nota(OK_, 1, "1", "U", "100", "1", ("200034", "200999")), "b.xml": nota(OK_, 2, "1", "U", "100", "1", ("200034", "200003"))}, ("a.xml", "b.xml"))
        self.assertIn("200999, não foi localizado", m[0]); self.assertIn("CBS informada é 60%, e a tabela oficial que consultamos traz 100% para o cClassTrib 200003", m[0])
    def test_texto_do_xml_nao_cria_linha(self):
        m, _ = self.rodar({"a.xml": nota(ERRO, 1, "1", "ACME\nAssunto: outro")}, ("a.xml",)); self.assertEqual(sum(l.startswith("Assunto:") for l in m[0].splitlines()), 1)
    def test_muitos_pontos_vao_para_anexo(self):
        lote = {f"{i}.xml": nota(ERRO, i, "1", "U", "100", "1", ("PRODUTO B", "=1+1")) for i in range(1, 26)}
        m, _ = self.rodar(lote, tuple(lote)); self.assertIn("planilha anexa", m[0]); (a,) = self.anexos.values(); self.assertEqual(len(a), 26); self.assertEqual(a[1][5], "=1+1")
    def test_itens_iguais_juntos_e_assunto_sem_tributo(self):
        sem = re.sub(rb"<IBSCBS>.*?</IBSCBS>", b"", nota(OK_, 1), flags=re.S)
        m, _ = self.rodar({"a.xml": sem, "b.xml": nota(OK_, 2, "2", "DOIS", amb="2")}, ("a.xml", "b.xml"))
        a, b = sorted(m, key=lambda x: "DOIS" in x); self.assertIn("Itens 1, 2 e 3: ", a); self.assertNotIn("CBS", b)
    def test_todo_problema_da_nota_tem_frase(self):
        trocas = [("<cClassTrib>000001</cClassTrib>", "")]
        lote = {"a.xml": nota(OK_, 1, amb="2"), "b.xml": nota(OK_, 2, cstat=None), "c.xml": nota(OK_, 3, cstat="225"), "d.xml": nota(OK_, 4, "1", "U", "100", "1", *trocas),
                "e.xml": re.sub(rb"<IBSCBS>.*?</IBSCBS>", b"", nota(OK_, 5), flags=re.S), "f.xml": nota(OK_, 6).replace(chave(6).encode(), b"1" * 44)}
        m, tela = self.rodar(lote, tuple(lote)); self.assertNotIn("Sem mensagem", tela); self.assertEqual(sum(x.count("Chave: ") for x in m), 6)
if __name__ == "__main__": unittest.main()
