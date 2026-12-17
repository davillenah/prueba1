"""Systems overlay v6 (E-110): one system per platform (the DWG rules; the TM VRV project is out of date).

Rewrites 02_planos/PTA-SISTEMAS-TM.dxf (plant) and PTA-SISTEMAS-TM-TERRAZA.dxf (terrace) with one colour per board:
the platform box in the plant, the outdoor systems of its riser on the terrace, and one label on a leader (layer
291-E-ANNO-IDEN, entity colour of the system) so that declutter_xref.py can move it. The file names stay because the
XREF_Master points at them. Data: 03_datos/tableros-TS-CDM.json and canalizaciones-v6.json; writes 03_datos/sistemas-v6.json.
usage: sistemas_v6.py <project folder>
"""
import json, sys, ezdxf
from ezdxf.fonts import fonts

PR = sys.argv[1]; D = PR + "/02_planos/"; DAT = PR + "/03_datos/"
font = fonts.make_font("arialnb.ttf", 1.0); H = 0.15;   # E-130: as the user sample multileader
ANNO = "291-E-ANNO-IDEN"
COL = [1, 3, 8, 6, 22, 30, 5, 40, 150, 210, 4]
tab = json.load(open(DAT + "tableros-TS-CDM.json", encoding="utf-8"))["tableros"]
can = json.load(open(DAT + "canalizaciones-v6.json", encoding="utf-8"))
PLAT = {"A/6,6": (6611.93, -1872.14, 6614.43, -1865.2), "A/10,0": (6611.83, -1820.58, 6614.53, -1812.76),
        "A/10,8": (6611.83, -1810.07, 6614.53, -1801.99), "A/11,6": (6611.83, -1797.66, 6614.33, -1789.58),
        "A/12,4": (6611.83, -1785.54, 6614.33, -1777.46), "J/8,7": (6719.54, -1842.19, 6724.02, -1832.94),
        "J/14,4": (6721.18, -1754.89, 6724.02, -1746.77), "E/14,2": (6667.92, -1755.85, 6675.92, -1753.35),
        "F/12,2": (6681.92, -1785.85, 6689.92, -1783.35), "H/11": (6701.92, -1803.34, 6709.92, -1800.84),
        "J/12 (cortina)": (6722.24, -1780.6, 6725.06, -1776.04)}


def doc(path):
    d = ezdxf.readfile(path)
    for e in list(d.modelspace()): d.modelspace().delete_entity(e)
    if not d.styles.has_entry("ARIAL"): d.styles.add("ARIAL", font="arial.ttf")
    if not d.layers.has_entry(ANNO): d.layers.add(ANNO, color=7)
    return d


def box(msp, r, L, pad):
    x0, y0, x1, y1 = r[0] - pad, r[1] - pad, r[2] + pad, r[3] + pad
    msp.add_lwpolyline([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], close=True, dxfattribs={"layer": L, "const_width": 0.15})
    # no fill (E-112): the white hatches hid the drawing; declutter_xref.py keeps texts out of the outline instead


def label(msp, x, y, lines, c, dx, dy):
    """Leader label in the declutter_xref.py format: anchor -> elbow -> shelf, texts on the shelf."""
    w = max(font.text_width(s) for s in lines) * H + 0.2; ex, ey = x + dx, y + dy
    msp.add_lwpolyline([(x, y), (ex, ey), (ex + w if dx >= 0 else ex - w, ey)], dxfattribs={"layer": ANNO, "color": c})
    x0 = ex if dx >= 0 else ex - w
    for i, s in enumerate(lines):
        yy = ey + 0.08 if i == 0 else ey - 0.08 - H - (i - 1) * (H + 0.15)
        msp.add_text(s, dxfattribs={"layer": ANNO, "style": "ARIAL", "height": H, "color": c}).set_placement((x0 + 0.1, yy))


P, T = doc(D + "PTA-SISTEMAS-TM.dxf"), doc(D + "PTA-SISTEMAS-TM-TERRAZA.dxf")
pm, tm = P.modelspace(), T.modelspace()
rows = []
for b, c in zip(tab, COL):
    bid = b["id"]; L = "SIS-" + bid
    for d in (P, T):
        if not d.layers.has_entry(L): d.layers.add(L, color=c, lineweight=50)
    s, i = b["sistemas"][0], b["interiores"][0]
    txt = [f"SISTEMA {bid} - plataforma {b['plataforma']}", f"{s['cantidad']} x {s['modelo']} + {i['cantidad']} x {i['modelo']}", f"Montante {b['montante']}"]
    r = PLAT[b["plataforma"]]; box(pm, r, L, 0.4)
    west = r[0] < 6650
    label(pm, r[2] + 0.6 if west else r[0] - 0.6, (r[1] + r[3]) / 2, txt, c, 3.0 if west else -3.0, 2.0)
    ues = [u for u in can["exteriores"] if u["tablero"] == bid]
    rects = []
    for u in ues:
        xs = [m["punto_terraza"][0] - 0.45 for m in u["modulos"]]; yy = u["modulos"][0]["punto_terraza"][1] + 0.45
        rr = (min(xs) - 0.35, yy - 1.0, max(xs) + 0.95, yy + 0.15); rects.append(rr); box(tm, rr, L, 0.0)
    gx0, gy1, gx1 = min(q[0] for q in rects), max(q[3] for q in rects), max(q[2] for q in rects)
    label(tm, gx0 - 0.2, gy1 + 0.2, txt[:2], c, -2.5, 2.0)   # anchor just outside the fill, so the fill still counts as obstacle
    rows.append({"tablero": bid, "plataforma": b["plataforma"], "montante": b["montante"], "color_aci": c, "capa": L,
                 "exteriores": [u["id"] for u in ues], "interiores": [u["id"] for u in can["interiores"] if u["tablero"] == bid]})
P.saveas(D + "PTA-SISTEMAS-TM.dxf"); T.saveas(D + "PTA-SISTEMAS-TM-TERRAZA.dxf")
json.dump({"nota": "Sistemas v6 (E-110): un sistema por plataforma, con su tablero; manda el plano. Script mejoras-harness/sistemas_v6.py.", "sistemas": rows},
          open(DAT + "sistemas-v6.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("sistemas", len(rows))
