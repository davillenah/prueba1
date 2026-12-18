"""E-158: export each single-line diagram (02_planos/UNIFILAR-TS-CDM-NN.dxf) to a vector PDF, one A3 page per sheet
(paper space layouts A3-01, A3-02 ...), next to the deliverable DWG in 02_planos/entregable with the same name.

Use: py mejoras-harness/unifilares_pdf.py   (from the project folder or anywhere)
"""
from pathlib import Path

import ezdxf
import pymupdf
from ezdxf.addons.drawing import Frontend, RenderContext, layout, pymupdf as pdfbackend
from ezdxf.addons.drawing.config import BackgroundPolicy, ColorPolicy, Configuration

PR = Path(__file__).resolve().parents[1]
OUT = PR / "02_planos" / "entregable"
CFG = Configuration(background_policy=BackgroundPolicy.WHITE, color_policy=ColorPolicy.MONOCHROME)


def export(k):
    tag = f"TS-CDM-{k:02d}"
    doc = ezdxf.readfile(PR / "02_planos" / f"UNIFILAR-{tag}.dxf")
    out = pymupdf.open()
    for name in sorted(n for n in doc.layouts.names() if n.startswith("A3-")):
        backend = pdfbackend.PyMuPdfBackend()
        Frontend(RenderContext(doc), backend, config=CFG).draw_layout(doc.layouts.get(name), finalize=True)
        page = layout.Page(420, 297, layout.Units.mm, margins=layout.Margins.all(0))
        out.insert_pdf(pymupdf.open("pdf", backend.get_pdf_bytes(page, settings=layout.Settings(fit_page=False, scale=1))))
    target = OUT / f"107-XXXX-SOXXXXXX-E-DU-{k:03d}-{tag}_Diagrama_Unifilar.pdf"
    out.save(target)
    return target, out.page_count


if __name__ == "__main__":
    for k in range(1, 12):
        t, n = export(k)
        print(t.name, n, "hoja(s)")
