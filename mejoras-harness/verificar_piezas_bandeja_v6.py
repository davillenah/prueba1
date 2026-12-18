"""E-138: check that no two tray parts drawn in plan overlap (rectangles of the blocks; rotations are multiples of 90 degrees).
Usage: python verificar_piezas_bandeja_v6.py <project folder>"""
import math, re, sys
import ezdxf
from ezdxf import bbox

PR = sys.argv[1]; bad_total = 0
EX_LAYER = "ES-E-LV-CMS-W-AE-1PH"   # E-140: perforated trays of another system already in the base drawings
def existing(base):
    out = []
    for e in ezdxf.readfile(f"{PR}/02_planos/{base}.dxf").modelspace().query("INSERT"):
        acc = re.search(r"(?i)ladder|escalera", e.dxf.name)   # E-142: the access ladders of the platforms too
        if e.dxf.layer == EX_LAYER or re.match(r"^(Montante_Perforada_\d+|T\d{3}|RED\d{3}-\d{3})$", e.dxf.name) or acc:
            b = bbox.extents([e])
            if b.has_data and b.size.x < 60 and b.size.y < 60:
                out.append((b.extmin.x, b.extmin.y, b.extmax.x, b.extmax.y, ("escalera de acceso " if acc else "existente ") + e.dxf.name))
    return out
def square_cross(r, q):
    """A straight of ours that crosses an existing straight square to it, from side to side: passed at another level."""
    if any(k in r[4] for k in ("-C90-", "-T-", "-X-", "-RC-")): return False
    along = lambda b: "x" if (b[2] - b[0]) > 1.5 * (b[3] - b[1]) else "y" if (b[3] - b[1]) > 1.5 * (b[2] - b[0]) else ""
    a, e = along(r), along(q)
    if not a or not e or a == e: return False
    return (q[1] >= r[1] - 0.03 and q[3] <= r[3] + 0.03) if a == "y" and False else \
        ((r[0] <= q[0] + 0.03 and r[2] >= q[2] - 0.03) if a == "y" else (r[1] <= q[1] + 0.03 and r[3] >= q[3] - 0.03)) or \
        ((q[0] <= r[0] + 0.03 and q[2] >= r[2] - 0.03) if e == "y" else (q[1] <= r[1] + 0.03 and q[3] >= r[3] - 0.03))
for f, base in (("PTA-BANDEJAS", "BASE-PLANTA"), ("PTA-TERRAZA", "BASE-TECHO")):
    d = ezdxf.readfile(f"{PR}/02_planos/{f}.dxf"); loc = {}; rects = []
    for e in d.modelspace().query("INSERT"):
        n = e.dxf.name
        if not n.startswith("BN-ESC") or "-TP-" in n: continue
        if n not in loc:
            b = bbox.extents(d.blocks[n]); loc[n] = (b.extmin.x, b.extmin.y, b.extmax.x, b.extmax.y)
        x0, y0, x1, y1 = loc[n]; a = math.radians(e.dxf.rotation); c, s = round(math.cos(a)), round(math.sin(a))
        pts = [(e.dxf.insert.x + u * e.dxf.xscale * c - v * e.dxf.yscale * s, e.dxf.insert.y + u * e.dxf.xscale * s + v * e.dxf.yscale * c)
               for u, v in ((x0, y0), (x1, y1))]
        rects.append((min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts), n))
    bad = []
    for i, r in enumerate(rects):
        for q in rects[i + 1:]:
            ox = min(r[2], q[2]) - max(r[0], q[0]); oy = min(r[3], q[3]) - max(r[1], q[1])
            if ox > 0.03 and oy > 0.03: bad.append((r[4], q[4], round((r[0] + r[2]) / 2, 2), round((r[1] + r[3]) / 2, 2), round(ox, 2), round(oy, 2)))
    ex = existing(base); clash = []
    for r in rects:
        for q in ex:
            ox = min(r[2], q[2]) - max(r[0], q[0]); oy = min(r[3], q[3]) - max(r[1], q[1])
            if ox > 0.03 and oy > 0.03 and not square_cross(r, q): clash.append((r[4], q[4], round((r[0] + r[2]) / 2, 2), round((r[1] + r[3]) / 2, 2), round(ox, 2), round(oy, 2)))
    print(f, len(rects), "piezas, superpuestas:", len(bad), "| sobre bandejas existentes:", len(clash), f"({len(ex)} existentes)")
    bad_total += len(bad) + len(clash)
    for b in clash: print("  E", b)
    for b in bad: print("  ", b)
sys.exit(1 if bad_total else 0)
