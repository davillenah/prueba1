"""E-138: check that no two tray parts drawn in plan overlap (rectangles of the blocks; rotations are multiples of 90 degrees).
Usage: python verificar_piezas_bandeja_v6.py <project folder>"""
import math, sys
import ezdxf
from ezdxf import bbox

PR = sys.argv[1]; bad_total = 0
for f in ("PTA-BANDEJAS", "PTA-TERRAZA"):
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
    print(f, len(rects), "piezas, superpuestas:", len(bad)); bad_total += len(bad)
    for b in bad: print("  ", b)
sys.exit(1 if bad_total else 0)
