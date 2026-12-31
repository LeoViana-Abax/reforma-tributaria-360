#!/usr/bin/env python3
"""Converte Markdown revisado em PDF (PyMuPDF) e/ou DOCX (python-docx), com o mesmo conteúdo.

Aceita: títulos #/##/###, parágrafos, listas - e 1., citação >, tabelas |, imagens sozinhas na linha, ---,
**negrito**, `código` e [texto](url). Sintaxe fora disso vira texto comum: revisar o resultado renderizado.
"""
import argparse, html, re, sys
from pathlib import Path

NAVY, TEAL, GRAY = "#183D54", "#176B5B", "#51636D"
INLINE = re.compile(r"\*\*(.+?)\*\*|`([^`]+)`|\[([^\]]+)\]\((https?://[^)\s]+)\)")

def celulas(l): return [c.strip() for c in l.strip().strip("|").split("|")]

def blocos(texto):
    ls, i, out = re.sub(r"R\$ (?=[\d-])", "R$\u00a0", texto).splitlines(), 0, []
    while i < len(ls):
        l = ls[i]
        if not l.strip(): i += 1; continue
        if m := re.match(r"(#{1,3}) (.+)", l): out.append(("h%d" % len(m[1]), m[2])); i += 1
        elif l.strip() == "---": out.append(("hr", None)); i += 1
        elif m := re.fullmatch(r"!\[(.*)\]\(([^)]+)\)\s*", l): out.append(("img", (m[2], m[1]))); i += 1
        elif l.startswith("|"):
            t = []
            while i < len(ls) and ls[i].startswith("|"): t.append(celulas(ls[i])); i += 1
            if len(t) < 2 or not all(re.fullmatch(r":?-+:?", c) for c in t[1]): raise ValueError("Tabela sem linha separadora: " + " | ".join(t[0])[:60])
            t.pop(1)
            if len({len(r) for r in t}) != 1: raise ValueError("Tabela com número de colunas diferente: " + " | ".join(t[0])[:60])
            out.append(("table", t))
        elif re.match(r"(- |\d+\. )", l):
            tipo = "ul" if l.startswith("- ") else "ol"; itens = []; pad = r"- (.+)" if tipo == "ul" else r"\d+\. (.+)"
            while i < len(ls) and (m := re.match(pad, ls[i])): itens.append(m[1]); i += 1
            out.append((tipo, itens))
        elif l.startswith(">"):
            t = []
            while i < len(ls) and ls[i].startswith(">"): t.append(ls[i][1:].strip()); i += 1
            out.append(("quote", " ".join(t)))
        else:
            t = [l.strip()]; i += 1
            while i < len(ls) and ls[i].strip() and not re.match(r"(#{1,3} |\||- |\d+\. |>|!\[|---$)", ls[i]): t.append(ls[i].strip()); i += 1
            out.append(("p", " ".join(t)))
    if not out: raise ValueError("Markdown vazio.")
    return out

def trechos(s):
    """Lista de (texto, estilo, url)."""
    r, p = [], 0
    for m in INLINE.finditer(s):
        if m.start() > p: r.append((s[p:m.start()], "", None))
        r.append((m[1], "b", None) if m[1] else (m[2], "c", None) if m[2] else (m[3], "a", m[4])); p = m.end()
    if p < len(s): r.append((s[p:], "", None))
    return r

def em_html(s):
    f = {"": "{}", "b": "<b>{}</b>", "c": "<code>{}</code>"}
    esc = lambda t: re.sub(r"f(?=[fil])", "f<span></span>", html.escape(t))  # sem ligadura: busca e cópia do PDF funcionam
    return "".join(f'<a href="{html.escape(u)}">{esc(t)}</a>' if e == "a" else f[e].format(esc(t)) for t, e, u in trechos(s))

def plano(s): return "".join(t for t, _, _ in trechos(s))

def larguras(t, util=495):
    """Fração por coluna: garante a maior palavra e divide a sobra conforme o conteúdo."""
    mn, ex = [], []
    for k in range(len(t[0])):
        col = [plano(r[k]) for r in t]
        mn.append(max(len(w) for c in col for w in (c.split() or [""])) * 5.4 + 12)
        ex.append(min(60, max(map(len, col))) ** .85 + 1)
    sobra = max(0, util - sum(mn)); v = [m + sobra * e / sum(ex) for m, e in zip(mn, ex)]
    return [x / sum(v) for x in v]

CSS = f"""body{{margin:0;font-family:sans-serif;font-size:10.5pt;line-height:1.35;color:#22313A}}
h1{{font-size:19pt;line-height:1.2;color:{NAVY};margin:0 0 10pt 0}} h2{{font-size:13.5pt;color:{TEAL};margin:0 0 5pt 0}} h3{{font-size:11.5pt;color:{NAVY};margin:0 0 3pt 0}}
p{{margin:0 0 7pt 0}} a{{color:{TEAL}}} code{{font-size:9.5pt}} .leg{{font-size:9pt;color:{GRAY};margin:0 0 9pt 0}} .cred{{font-size:8.5pt;color:{GRAY}}}"""

def gerar_pdf(bs, base, saida, titulo):
    import pymupdf
    from PIL import Image
    A4 = pymupdf.paper_rect("a4"); L, T, R, B = 50, 48, A4.width - 50, A4.height - 52; util = R - L
    doc = pymupdf.open(); est = {"pg": None, "y": B}
    def nova(): est["pg"] = doc.new_page(width=A4.width, height=A4.height); est["y"] = T
    def altura(h, w):
        mais, cheio = pymupdf.Story(h, user_css=CSS).place(pymupdf.Rect(0, 0, w, 5000))
        if mais: raise ValueError("Bloco grande demais.")
        return cheio[3]
    def por(h, x, w, y):
        a = altura(h, w)
        if a > B - T: raise ValueError("Bloco maior que uma página: dividir o texto.")
        sobra, _ = est["pg"].insert_htmlbox(pymupdf.Rect(x, y, x + w + 1, y + a * 1.3 + 14), h, css=CSS, scale_low=1)
        if sobra < 0: raise ValueError("Texto não coube: " + re.sub("<[^>]+>", "", h)[:60])
    def bloco(h, reserva=0):
        a = altura(h, util)
        if est["y"] + a + reserva > B: nova()
        por(h, L, util, est["y"]); est["y"] += a
    def reserva(k):
        t = bs[k][0] if k < len(bs) else ""
        if t == "img":
            with Image.open(base / bs[k][1][0]) as im: return min(400, util * im.height / im.width) + 32
        return {"table": 80, "p": 45, "ul": 45, "ol": 45, "quote": 60}.get(t, 0)
    def tabela(v):
        ws = [f * util for f in larguras(v)]; sz = 9 if len(v[0]) < 7 else 8
        def cel(c, cab):
            x = em_html(c)
            return f'<p style="font-size:{sz}pt;line-height:1.25;margin:0;{"color:#FFFFFF" if cab else ""}">{"<b>" + x + "</b>" if cab else x}</p>'
        def linha(r, cab, par):
            a = max(altura(cel(c, cab), w - 8) if c else 0 for c, w in zip(r, ws)) + 7
            if est["y"] + a > B:
                nova()
                if not cab: linha(v[0], True, False)
            y, x = est["y"], L
            est["pg"].draw_rect(pymupdf.Rect(L, y, R, y + a), color=None, fill=(.094, .239, .329) if cab else (.95, .97, .98) if par else (1, 1, 1))
            for c, w in zip(r, ws):
                if c: por(cel(c, cab), x + 4, w - 8, y + 3)
                x += w
            est["pg"].draw_line((L, y + a), (R, y + a), color=(.82, .87, .89), width=.5); est["y"] += a
        if est["y"] + 60 > B: nova()
        for n, r in enumerate(v): linha(r, n == 0, n % 2 == 0)
        est["y"] += 11
    nova(); cred = False
    for k, (t, v) in enumerate(bs):
        if t in ("h1", "h2", "h3"):
            if est["y"] > T: est["y"] += 9
            bloco(f"<{t}>{em_html(v)}</{t}>", reserva(k + 1))
        elif t == "p": bloco(f'<p class="{"cred" if cred else "n"}">{em_html(v)}</p>')
        elif t == "quote":
            h = f"<p>{em_html(v)}</p>"; a = altura(h, util - 24)
            if est["y"] + a + 10 > B: nova()
            y = est["y"]
            est["pg"].draw_rect(pymupdf.Rect(L, y, R, y + a + 6), color=None, fill=(.93, .96, .97))
            est["pg"].draw_rect(pymupdf.Rect(L, y, L + 3, y + a + 6), color=None, fill=(.09, .42, .36))
            por(h, L + 14, util - 24, y + 6); est["y"] = y + a + 15
        elif t in ("ul", "ol"):
            for n, it in enumerate(v, 1):
                h = f"<p>{em_html(it)}</p>"; a = altura(h, util - 20)
                if est["y"] + a > B: nova()
                por("<p>" + ("•" if t == "ul" else f"{n}.") + "</p>", L + 4, 18, est["y"])
                por(h, L + 20, util - 20, est["y"]); est["y"] += a - 3
            est["y"] += 4
        elif t == "hr":
            cred = True; est["y"] += 6; est["pg"].draw_line((L, est["y"]), (R, est["y"]), color=(.8, .85, .87)); est["y"] += 8
        elif t == "img":
            p = base / v[0]
            with Image.open(p) as im: prop = im.height / im.width
            w = min(util, 400 / prop); h = w * prop
            if est["y"] + h + 26 > B: nova()
            x = L + (util - w) / 2
            est["pg"].insert_image(pymupdf.Rect(x, est["y"], x + w, est["y"] + h), filename=str(p), alpha=0); est["y"] += h + 4
            bloco(f'<p class="leg">{em_html(v[1])}</p>')
        elif t == "table": tabela(v)
    for n, pg in enumerate(doc, 1):
        pg.insert_htmlbox(pymupdf.Rect(L, A4.height - 38, R, A4.height - 18), f'<p style="font-size:8pt;color:{GRAY};text-align:right">{em_html(titulo)} · página {n} de {len(doc)}</p>', css=CSS)
    doc.set_metadata({"title": (plano(bs[0][1]) if bs[0][0] == "h1" else titulo).replace("\u00a0", " ")})
    doc.subset_fonts(); doc.ez_save(str(saida)); return len(doc)

def gerar_docx(bs, base, saida, titulo):
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.opc.constants import RELATIONSHIP_TYPE as RT
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt, RGBColor
    cor = lambda h: RGBColor.from_string(h[1:])
    d = Document(); s = d.sections[0]; s.page_width, s.page_height = Cm(21), Cm(29.7); util = 17.2
    s.left_margin = s.right_margin = s.top_margin = s.bottom_margin = Cm(1.9)
    n = d.styles["Normal"]; n.font.name = "Calibri"; n.font.size = Pt(11); n.paragraph_format.space_after = Pt(7)
    lang = OxmlElement("w:lang"); lang.set(qn("w:val"), "pt-BR"); n.element.get_or_add_rPr().append(lang)
    for nome, tam, c in (("Title", 20, NAVY), ("Heading 1", 14, TEAL), ("Heading 2", 12, NAVY)):
        e = d.styles[nome]; e.font.name = "Calibri"; e.font.size = Pt(tam); e.font.bold = True; e.font.color.rgb = cor(c)
        f = e.element.get_or_add_rPr().find(qn("w:rFonts"))
        for a in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme"): f.attrib.pop(qn("w:" + a), None)
    def runs(p, txt, tam=None, c=None, neg=False):
        for t, e, u in trechos(txt):
            r = p.add_run(t)
            if e == "b" or neg: r.bold = True
            if e == "c": r.font.name = "Consolas"
            if tam: r.font.size = Pt(tam)
            if c and e != "a": r.font.color.rgb = cor(c)
            if e == "a":
                r.font.color.rgb = cor(TEAL); r.font.underline = True
                h = OxmlElement("w:hyperlink"); h.set(qn("r:id"), d.part.relate_to(u, RT.HYPERLINK, is_external=True))
                p._p.remove(r._r); h.append(r._r); p._p.append(h)
        return p
    cred = False
    for t, v in bs:
        if t == "h1": runs(d.add_paragraph(style="Title"), v)
        elif t in ("h2", "h3"): runs(d.add_paragraph(style="Heading 1" if t == "h2" else "Heading 2"), v)
        elif t == "p": runs(d.add_paragraph(), v, 9 if cred else None, GRAY if cred else None)
        elif t == "quote": runs(d.add_paragraph(), v, None, GRAY).paragraph_format.left_indent = Cm(.6)
        elif t == "hr": cred = True
        elif t in ("ul", "ol"):
            for k, it in enumerate(v, 1):
                f = runs(d.add_paragraph(), ("•" if t == "ul" else f"{k}.") + "\t" + it).paragraph_format
                f.left_indent = Cm(.75); f.first_line_indent = Cm(-.6); f.space_after = Pt(3); f.tab_stops.add_tab_stop(Cm(.75))
        elif t == "img":
            p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.keep_with_next = True; p.paragraph_format.space_after = Pt(3)
            pic = p.add_run().add_picture(str(base / v[0]), width=Cm(util))
            if pic.height > Cm(14): pic.width = int(pic.width * Cm(14) / pic.height); pic.height = Cm(14)
            pic._inline.docPr.set("descr", plano(v[1])); runs(d.add_paragraph(), v[1], 9, GRAY)
        elif t == "table":
            tb = d.add_table(rows=len(v), cols=len(v[0])); tb.style = "Table Grid"; tb.autofit = False; ws = larguras(v); sz = 9 if len(v[0]) < 7 else 8
            for k, w in enumerate(ws): tb.columns[k].width = Cm(util * w)
            for i, r in enumerate(v):
                pr = tb.rows[i]._tr.get_or_add_trPr(); pr.append(OxmlElement("w:cantSplit"))
                if i == 0: pr.append(OxmlElement("w:tblHeader"))
                for k, c in enumerate(r):
                    tc = tb.cell(i, k); tc.width = Cm(util * ws[k]); p = tc.paragraphs[0]; p.paragraph_format.space_after = Pt(1)
                    runs(p, c, sz, "#FFFFFF" if i == 0 else None, i == 0)
                    if i == 0:
                        x = OxmlElement("w:shd"); x.set(qn("w:val"), "clear"); x.set(qn("w:fill"), NAVY[1:]); tc._tc.get_or_add_tcPr().append(x)
            d.add_paragraph().paragraph_format.space_after = Pt(2)
    p = s.footer.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.RIGHT; runs(p, titulo + " · página ", 8, GRAY)
    for tipo in ("begin", None, "end"):
        r = p.add_run(); r.font.size = Pt(8)
        x = OxmlElement("w:fldChar" if tipo else "w:instrText")
        if tipo: x.set(qn("w:fldCharType"), tipo)
        else: x.text = "PAGE"
        r._r.append(x)
    d.core_properties.title = plano(bs[0][1]) if bs[0][0] == "h1" else titulo; d.core_properties.author = ""; d.core_properties.comments = ""
    d.save(str(saida))

def main():
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("md", type=Path); ap.add_argument("--pdf", type=Path); ap.add_argument("--docx", type=Path)
    ap.add_argument("--rodape", default="Reforma Tributária 360°"); ap.add_argument("--imagens", type=Path, help="pasta das imagens; padrão: a do Markdown")
    a = ap.parse_args()
    if not (a.pdf or a.docx): ap.error("Informe --pdf e/ou --docx.")
    for p in (a.pdf, a.docx):
        if p and p.exists(): ap.error("Saída já existe: " + p.name)
    bs = blocos(a.md.read_text(encoding="utf-8")); base = a.imagens or a.md.resolve().parent
    if a.pdf: print(a.pdf.name, gerar_pdf(bs, base, a.pdf, a.rodape), "página(s)")
    if a.docx: gerar_docx(bs, base, a.docx, a.rodape); print(a.docx.name)

if __name__ == "__main__": main()
