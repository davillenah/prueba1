"""Move leader labels of the plan files so that no text overlaps another (default planta: BANDEJAS + CANALIZACIONES, TABLEROS fixed; any set of files by argument).

A label = leader polyline on the annotation layer (anchor point -> elbow -> horizontal shelf) and the texts that sit on
its shelf. Candidate placements: shelf to the right or the left, elbow raised or lowered in steps. The label keeps its
place when it is free; otherwise the nearest free candidate wins. Text-to-text only (boxes with a small clearance).
"""
import sys, math, ezdxf
from ezdxf import bbox

P = sys.argv[1]
ANNO = "291-E-ANNO-IDEN"
GAP = 0.3
# usage: declutter.py <folder> [movable files, comma separated] [fixed files, comma separated]
MOVABLE = sys.argv[2].split(",") if len(sys.argv) > 2 else ["PTA-CANALIZACIONES", "PTA-BANDEJAS"]
FIXED = [f for f in (sys.argv[3].split(",") if len(sys.argv) > 3 else ["PTA-TABLEROS"]) if f]


def tbox(e, cache):
    b = bbox.extents([e], cache=cache)
    return [b.extmin.x, b.extmin.y, b.extmax.x, b.extmax.y]


def seg_hits_box(p, q, b, pad=0.05):
    """Segment p-q crosses the box b (grown by pad)."""
    x0, y0, x1, y1 = b[0] - pad, b[1] - pad, b[2] + pad, b[3] + pad
    t0, t1, dx, dy = 0.0, 1.0, q[0] - p[0], q[1] - p[1]
    for pp, qq in ((-dx, p[0] - x0), (dx, x1 - p[0]), (-dy, p[1] - y0), (dy, y1 - p[1])):
        if pp == 0:
            if qq < 0:
                return False
        else:
            r = qq / pp
            if pp < 0:
                t0 = max(t0, r)
            else:
                t1 = min(t1, r)
            if t0 > t1:
                return False
    return True


def segs_cross(a, b, c, d):
    def o(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return o(a, b, c) * o(a, b, d) < 0 and o(c, d, a) * o(c, d, b) < 0


def hit(a, b):
    return min(a[2], b[2]) - max(a[0], b[0]) > -GAP and min(a[3], b[3]) - max(a[1], b[1]) > -GAP


docs = {f: ezdxf.readfile(f"{P}/{f}.dxf") for f in MOVABLE + FIXED}
cache = bbox.Cache()
fixed_boxes, groups = [], []
for f, d in docs.items():
    ms = d.modelspace()
    texts = [t for t in ms.query("TEXT") if t.dxf.layer == ANNO]
    if f in FIXED:
        fixed_boxes += [tbox(t, cache) for t in texts]
        continue
    leaders = []
    for pl in ms.query("LWPOLYLINE"):
        if pl.dxf.layer != ANNO or pl.closed:
            continue
        pts = [tuple(p[:2]) for p in pl.get_points()]
        if len(pts) >= 3 and abs(pts[-1][1] - pts[-2][1]) < 1e-6:
            leaders.append((pl, pts))
    owner = {}
    for t in texts:   # each text belongs to the shelf it starts on (nearest shelf start, then nearest level)
        best = None
        for i, (pl, pts) in enumerate(leaders):
            (ex, ey), (sx2, _) = pts[-2], pts[-1]
            lo, hi = min(ex, sx2), max(ex, sx2)
            if lo - 0.3 <= t.dxf.insert.x <= hi + 0.3 and abs(t.dxf.insert.y - ey) < 1.7:
                score = abs(t.dxf.insert.x - (lo + 0.1)) + 2 * abs(t.dxf.insert.y - ey)
                if best is None or score < best[0]:
                    best = (score, i)
        if best:
            owner.setdefault(best[1], []).append(t)
    used = {t.dxf.handle for ts in owner.values() for t in ts}
    for i, mine in owner.items():
        pl, pts = leaders[i]
        groups.append(dict(file=f, pl=pl, pts=pts, texts=mine, boxes=[tbox(t, cache) for t in mine]))
    fixed_boxes += [tbox(t, cache) for t in texts if t.dxf.handle not in used]


leader_handles = {g["pl"].dxf.handle for g in groups}
geo_segs, geo_boxes = [], []
for f, d in docs.items():
    for e in d.modelspace():
        t = e.dxftype()
        if t == "LWPOLYLINE" and e.dxf.handle not in leader_handles:
            pts = [tuple(p[:2]) for p in e.get_points()]
            if e.closed:
                pts.append(pts[0])
            geo_segs += list(zip(pts[:-1], pts[1:]))
        elif t == "LINE":
            geo_segs.append((tuple(e.dxf.start)[:2], tuple(e.dxf.end)[:2]))
        elif t == "CIRCLE":
            c, r = e.dxf.center, e.dxf.radius
            geo_boxes.append([c.x - r, c.y - r, c.x + r, c.y + r])
print("obstaculos", len(geo_segs), "segmentos", len(geo_boxes), "circulos")


def free_of_geometry(boxes, own):
    """No text box over a drawn line or point (other than its own leader and anchor)."""
    ax, ay = own
    for b in boxes:
        for p, q in geo_segs:
            if seg_hits_box(p, q, b, pad=0.1):
                return False
        for o in geo_boxes:
            if hit(b, o) and not (o[0] <= ax <= o[2] and o[1] <= ay <= o[3]):
                return False
    return True


def place(g, side, dy, run=None):
    """Text boxes and new leader points of group g with shelf on `side` (+1 right, -1 left) and elbow at anchor + dy."""
    ax, ay = g["pts"][0]
    (ex, ey), (sx2, _) = g["pts"][-2], g["pts"][-1]
    L = abs(sx2 - ex)
    run = run or abs(ex - ax) or 1.2
    nex, ney = ax + side * run, ay + dy
    shelf_lo = nex if side > 0 else nex - L
    old_lo = min(ex, sx2)
    mx, my = shelf_lo - old_lo, ney - ey
    boxes = [[b[0] + mx, b[1] + my, b[2] + mx, b[3] + my] for b in g["boxes"]]
    return boxes, (mx, my), [(ax, ay), (nex, ney), (nex + side * L, ney)]


placed, segs, moved = [], [], 0
for g in groups:
    (ax, ay), (ex, ey) = g["pts"][0], g["pts"][-2]
    side0 = 1 if g["pts"][-1][0] >= ex else -1
    dy0 = ey - ay
    run0 = abs(ex - ax) or 1.2
    cands = [(side0, dy0, run0)]
    for k in range(0, 30):
        for run in (run0, run0 + 2.0, run0 + 4.0, run0 + 7.0):
            for s_ in (side0, -side0):
                for sign in (1, -1):
                    cands.append((s_, math.copysign(abs(dy0) + 0.9 * k, sign * (dy0 or -1)), run))
    cands.sort(key=lambda c: (abs(c[1] - dy0) + abs(c[2] - run0) + (3 if c[0] != side0 else 0)))
    best = None
    for level in (2, 1, 0):   # 2: no crossing at all; 1: leaders may cross leaders; 0: leaders may cross texts too
        for side, dy, run in cands:
            boxes, mv, newpts = place(g, side, dy, run)
            others = fixed_boxes + placed
            if any(hit(b, o) for b in boxes for o in others):
                continue
            if level >= 1 and not free_of_geometry(boxes, g["pts"][0]):
                continue
            lines = list(zip(newpts[:-1], newpts[1:]))
            if level >= 1 and any(seg_hits_box(p, q, o) for p, q in lines for o in others):
                continue
            # the leader up to the elbow must not run over its own texts (the shelf itself sits under them)
            if any(seg_hits_box(p, q, [o[0], o[1] + 0.25 * (o[3] - o[1]), o[2], o[3]], pad=0.0) for p, q in lines[:-1] for o in boxes):
                continue
            # prefer short leaders: no leader up to the elbow longer than 6 m while a level is strict
            if level >= 2 and math.dist(newpts[0], newpts[1]) > 6.0:
                continue
            if level >= 2 and any(segs_cross(p, q, c, d) for p, q in lines for c, d in segs):
                continue
            best = (side, dy, run, boxes, mv, newpts, lines)
            break
        if best:
            if level < 2:
                print("nivel", level, [t.dxf.text for t in g["texts"]][:1])
            break
    if best is None:
        print("sin lugar libre:", [t.dxf.text for t in g["texts"]])
        placed += g["boxes"]
        continue
    side, dy, run, boxes, (mx, my), newpts, lines = best
    # compare geometry, not parameters: a label whose elbow lies opposite to its shelf is rebuilt even at "zero" move
    if any(math.dist(p, q) > 1e-6 for p, q in zip(newpts, g["pts"])) or len(newpts) != len(g["pts"]):
        moved += 1
        g["pl"].set_points(newpts, format="xy")
        for t in g["texts"]:
            t.translate(mx, my, 0)
    placed += boxes
    segs += lines
for f in MOVABLE:
    docs[f].saveas(f"{P}/{f}.dxf")
print("grupos", len(groups), "movidos", moved)
