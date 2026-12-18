"""Export the board calculation reports (E-MC) and summaries (E-SP) to .docx.

Uses 07_memorias/plantilla.docx (never modified) as pandoc reference document and
fills, per document, the cover (first-page footer) and the running header with the
document type, board, project and code. Output: 07_memorias/<same name>.docx.

Run: py 07_memorias/_fuentes/exportar_docx.py [--no-pdf]   (PDF through Word)
"""
import io
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
MEMOS = HERE.parent
TEMPLATE = MEMOS / "plantilla.docx"

OBRA = "XXXX – HVAC para la planta de CDM"  # as in the PET-001 cover
MONTHS = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto",
          "Septiembre", "Octubre", "Noviembre", "Diciembre"]
KINDS = {
    "MC": ("MEMORIA DE CÁLCULO", "TABLERO {board}"),
    "SP": ("SÍNTESIS DE PROYECTO", "TABLERO {board}"),
}


def front_matter(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    meta = {}
    for line in m.group(1).splitlines():
        k, _, v = line.partition(":")
        meta[k.strip()] = v.strip().strip('"')
    return meta, text[m.end():]


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def set_paragraph_text(xml, old, new):
    """Replace the whole text of the one paragraph whose text is `old`.

    The first text run keeps its formatting and gets the new text; the other text
    runs of that paragraph are emptied.
    """
    paras = list(re.finditer(r"<w:p[ >].*?</w:p>", xml, re.S))
    hits = [p for p in paras
            if "".join(re.findall(r"<w:t(?: [^>]*)?>([^<]*)</w:t>", p.group(0))) == old]
    if len(hits) != 1:
        raise ValueError(f"paragraph {old!r} found {len(hits)} times")
    p = hits[0]
    first = [True]

    def repl(m):
        if first[0]:
            first[0] = False
            return f'<w:t xml:space="preserve">{esc(new)}</w:t>'
        return "<w:t></w:t>"

    body = re.sub(r"<w:t(?: [^>]*)?>[^<]*</w:t>", repl, p.group(0))
    return xml[:p.start()] + body + xml[p.end():]


TEXT_WIDTH = 11906 - 1418 - 567  # A4 minus the template margins, twips
HEADER_FILL = '<w:shd w:val="clear" w:color="auto" w:fill="D9D9D9"/>'  # grey header as in the PET


def add_compact_style(xml):
    """Pandoc writes table text with style Compact; the template has none: 9 pt, no spacing."""
    if 'w:styleId="Compact"' in xml:
        return xml
    style = ('<w:style w:type="paragraph" w:customStyle="1" w:styleId="Compact"><w:name w:val="Compact"/>'
             '<w:basedOn w:val="Normal"/><w:qFormat/><w:pPr><w:spacing w:before="20" w:after="20" w:line="240" '
             'w:lineRule="auto"/><w:jc w:val="left"/></w:pPr><w:rPr><w:sz w:val="18"/><w:szCs w:val="18"/></w:rPr></w:style>')
    return xml.replace("</w:styles>", style + "</w:styles>")


def format_tables(xml):
    """Grid style of the template, grey header row, column widths by content."""
    def one(m):
        t = m.group(0).replace('<w:tblStyle w:val="Table" />', '<w:tblStyle w:val="Tablaconcuadrcula"/>')
        rows = re.findall(r"<w:tr>.*?</w:tr>", t, re.S)
        word, total = None, None  # longest unbreakable word and longest cell text, per column
        for row in rows:
            cells = ["".join(re.findall(r"<w:t(?: [^>]*)?>([^<]*)</w:t>", c))
                     for c in re.findall(r"<w:tc>.*?</w:tc>", row, re.S)]
            w = [max((len(x) for x in c.split()), default=0) for c in cells]
            n = [len(c) for c in cells]
            word = [max(a, b) for a, b in zip(word, w)] if word else w
            total = [max(a, b) for a, b in zip(total, n)] if total else n
        floor = [x * 105 + 230 for x in word]  # 9 pt text, ~105 twips a character, plus cell margins
        spare = max(TEXT_WIDTH - sum(floor), 0)
        extra = [max(n - w, 0) for n, w in zip(total, word)]
        widths = [int(f + spare * e / (sum(extra) or 1)) for f, e in zip(floor, extra)]
        if sum(widths) > TEXT_WIDTH:  # too many long words: scale down
            widths = [int(x * TEXT_WIDTH / sum(widths)) for x in widths]
        grid = "<w:tblGrid>" + "".join(f'<w:gridCol w:w="{w}"/>' for w in widths) + "</w:tblGrid>"
        t = re.sub(r"<w:tblGrid>.*?</w:tblGrid>", grid, t, count=1, flags=re.S)
        t = re.sub(r"(<w:tr><w:trPr><w:tblHeader[^>]*/></w:trPr>)(.*?)(</w:tr>)",
                   lambda r: r.group(1) + r.group(2).replace("<w:tcPr />", f"<w:tcPr>{HEADER_FILL}</w:tcPr>") + r.group(3),
                   t, count=1, flags=re.S)
        return t
    return re.sub(r"<w:tbl>.*?</w:tbl>", one, xml, flags=re.S)


def patch(docx_bytes, kind, board, code, date):
    y, m, d = date.split("-")
    title, sub = KINDS[kind]
    sub = sub.format(board=board)
    header = [
        ("MEMORIA DE CALCULO", title),
        ("CÁLCULO ELÉCTRICO INTEGRAL Y SELECCIÓN DE EQUIPAMIENTO", sub),
        ("N° XXXX – PROYECTO FOTOVOLTAICO PARA LA CONTAINERA", "N° " + OBRA.upper()),
        ("Code: XXXX-XXX-SOXXXXXX-FV-MC-02", "Code: " + code.removesuffix("-" + board)),
        ("Fecha de Publicación: Diciembre 2026", f"Fecha de Publicación: {MONTHS[int(m) - 1]} {y}"),
    ]
    cover = [
        ("MEMORIA DE CALCULO", title),
        ("CÁLCULO ELÉCTRICO INTEGRAL Y SELECCIÓN DE EQUIPAMIENTO", sub),
        ("OBRA: xxxx – proyecto fotovoltaico para LA containera ", "OBRA: " + OBRA),
        ("04/12/2026", f"{d}/{m}/{y}"),
    ]
    src = zipfile.ZipFile(io.BytesIO(docx_bytes))
    rels = src.read("word/_rels/document.xml.rels").decode("utf8")
    doc = src.read("word/document.xml").decode("utf8")

    def part(kind_, type_):
        for tag in re.findall(rf"<w:{kind_}Reference [^>]*>", doc):
            if f'w:type="{type_}"' in tag:
                rid = re.search(r'r:id="([^"]+)"', tag).group(1)
                break
        for tag in re.findall(r"<Relationship [^>]*>", rels):
            if f'Id="{rid}"' in tag:
                return "word/" + re.search(r'Target="([^"]+)"', tag).group(1)
        raise KeyError(rid)

    edits = {part("header", "default"): header, part("footer", "first"): cover}
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as dst:
        for item in src.infolist():
            data = src.read(item.filename)
            if item.filename in edits:
                xml = data.decode("utf8")
                for old, new in edits[item.filename]:
                    xml = set_paragraph_text(xml, old, new)
                data = xml.encode("utf8")
            elif item.filename == "word/document.xml":
                # page 1 is the cover (first-page footer): the body starts on page 2
                brk = '<w:p><w:r><w:br w:type="page"/></w:r></w:p>'
                xml = doc.replace("<w:body>", "<w:body>" + brk, 1)
                # the index stands alone on page 2: the content starts on a new page
                assert "</w:sdt>" in xml, "table of contents not found"
                xml = xml.replace("</w:sdt>", "</w:sdt>" + brk, 1)
                data = format_tables(xml).encode("utf8")
            elif item.filename == "word/styles.xml":
                data = add_compact_style(data.decode("utf8")).encode("utf8")
            elif item.filename == "docProps/core.xml":
                xml = data.decode("utf8")
                xml = re.sub(r"<dc:title>.*?</dc:title>|<dc:title/>",
                             f"<dc:title>{esc(title.title() + ' – ' + board)}</dc:title>", xml)
                data = xml.encode("utf8")
            dst.writestr(item, data)
    return out.getvalue()


def export(md):
    meta, body = front_matter(md.read_text(encoding="utf8"))
    code = meta["documento"]
    kind = re.search(r"-E-(MC|SP)-\d{3}-", code).group(1)
    board = re.search(r"(TS-CDM-\d+)$", code).group(1)
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "in.md"
        src.write_text(body, encoding="utf8")
        raw = Path(tmp) / "out.docx"
        subprocess.run(["pandoc", str(src), "-f", "markdown", "-t", "docx",
                        "--reference-doc", str(TEMPLATE), "--toc", "--toc-depth=2",
                        "-M", "toc-title=Índice", "-M", "lang=es-AR", "-o", str(raw)],
                       check=True)
        data = patch(raw.read_bytes(), kind, board, code, meta["fecha"])
    target = md.with_suffix(".docx")
    target.write_bytes(data)
    return target


PDF_PS = r"""
param([string]$list)
$w = New-Object -ComObject Word.Application
$w.Visible = $false; $w.DisplayAlerts = 0
try {
  foreach ($f in Get-Content -LiteralPath $list -Encoding utf8) {
    $d = $w.Documents.Open($f, $false, $false)
    $d.Fields.Update() | Out-Null
    foreach ($t in $d.TablesOfContents) { $t.Update() }
    $d.Save()                                   # keep the updated index and page numbers in the .docx
    $d.ExportAsFixedFormat([IO.Path]::ChangeExtension($f, '.pdf'), 17)
    $d.Close($false)
  }
} finally { $w.Quit() }
"""


def to_pdf(docs):
    """Update fields and index with Word, save, and export each document to PDF beside it."""
    with tempfile.TemporaryDirectory() as tmp:
        ps, lst = Path(tmp) / "pdf.ps1", Path(tmp) / "list.txt"
        ps.write_text(PDF_PS, encoding="utf-8-sig")
        lst.write_text("\n".join(str(d) for d in docs), encoding="utf8")
        subprocess.run(["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ps), str(lst)],
                       check=True)


if __name__ == "__main__":
    mds = sorted(MEMOS.glob("107-*-E-[MS][CP]-*.md"))
    docs = [export(md) for md in mds]
    for d in docs:
        print(d.name)
    if "--no-pdf" not in sys.argv:
        to_pdf(docs)
        print(len(docs), "documents, .docx and .pdf")
