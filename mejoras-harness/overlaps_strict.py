"""Stricter label check for plan files: text boxes closer than GAP, and leader lines that run over a text of another label."""
import sys, ezdxf
from ezdxf import bbox
P, files, GAP = sys.argv[1], sys.argv[2].split(","), float(sys.argv[3]) if len(sys.argv) > 3 else 0.3
sys.path.insert(0, __file__.rsplit("/", 1)[0] if "/" in __file__ else ".")
def seg_hits_box(p, q, b, pad=0.0):
    x0, y0, x1, y1 = b[0]-pad, b[1]-pad, b[2]+pad, b[3]+pad
    t0, t1, dx, dy = 0.0, 1.0, q[0]-p[0], q[1]-p[1]
    for pp, qq in ((-dx, p[0]-x0), (dx, x1-p[0]), (-dy, p[1]-y0), (dy, y1-p[1])):
        if pp == 0:
            if qq < 0: return False
        else:
            r = qq/pp
            if pp < 0: t0 = max(t0, r)
            else: t1 = min(t1, r)
            if t0 > t1: return False
    return True
T, L = [], []
for f in files:
    ms = ezdxf.readfile(f"{P}/{f}.dxf").modelspace(); c = bbox.Cache()
    for t in ms.query("TEXT MTEXT"):
        b = bbox.extents([t], cache=c)
        if b.has_data: T.append(((t.dxf.text if t.dxftype()=="TEXT" else t.plain_text())[:30], [b.extmin.x, b.extmin.y, b.extmax.x, b.extmax.y]))
    for pl in ms.query("LWPOLYLINE"):
        if pl.dxf.layer == "291-E-ANNO-IDEN" and not pl.closed:
            pts = [tuple(p[:2]) for p in pl.get_points()]; L.append(list(zip(pts[:-1], pts[1:])))
near = [(a[0], b[0]) for i, a in enumerate(T) for b in T[i+1:] if min(a[1][2], b[1][2])-max(a[1][0], b[1][0]) > -GAP+0.01 and min(a[1][3], b[1][3])-max(a[1][1], b[1][1]) > -GAP+0.01]
# a leader may touch the texts sitting on its own shelf (just above it); count only crossings through a text's middle band
cross = []
for segs in L:
    for p, q in segs:
        for s, b in T:
            mid = [b[0], b[1]+0.25*(b[3]-b[1]), b[2], b[3]-0.1*(b[3]-b[1])]
            if seg_hits_box(p, q, mid): cross.append(s)
print(",".join(files), "textos", len(T), "| a menos de", GAP, "m:", len(near), near[:8], "| lineas sobre texto:", len(cross), cross[:8])
