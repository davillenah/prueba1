"""Move the leader labels of some plan files so that no text overlaps anything shown with them in the XREF master (E-108).

declutter.py only compared the texts inside the files it moved. In the master the labels also landed on the texts and
boxes of PTA-TABLEROS, PTA-SISTEMAS-TM and on the units of the base. Here every other file shown in the same frame is an
obstacle: its texts, its hatches (system boxes), its small blocks (units) and its lines.

usage: declutter_xref.py <plans folder> <movable files, comma separated> <obstacle files, comma separated>
an obstacle file may carry an offset to the movable frame: NAME@dx@dy (PTA-BLINDOBARRA@0.03@-500.05).
Levels, strict first: 3 text free of every line too; 2 base lines allowed (only units, hatches, own geometry);
1 leaders may cross leaders; 0 only text against text.
"""
import sys, math, ezdxf
from ezdxf import bbox

P = sys.argv[1]
MOVABLE = sys.argv[2].split(",")
OBST = [f for f in sys.argv[3].split(",") if f]
ANNO = "291-E-ANNO-IDEN"
GAP, CELL, NEAR = 0.3, 2.0, 10.0
ANGLE, ROW, MIN_RISE = 30.0, 0.5, 0.75   # E-136/E-144: leader inclination (degrees, user: 30), row pitch, least rise
COL_LINK_X, COL_LINK_Y = 10.0, 20.0   # E-144: labels of one side this close share one column of texts
COL_OFFS = [1.0 + 1.0 * k for k in range(12)]
COL_STEP, COL_EXTRA, COL_PEN = 2.5, 2, 1.5   # a label that finds no room on its group column takes the next column out   # distance of the column from the outermost target of its group (m)


def hit(a, b, gap=GAP):
    return min(a[2], b[2]) - max(a[0], b[0]) > -gap and min(a[3], b[3]) - max(a[1], b[1]) > -gap


def seg_hits_box(p, q, b, pad=0.05):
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


class Grid:
    """Segments and boxes indexed by 2 m cells."""
    def __init__(self):
        self.c = {}

    def _cells(self, b):
        for i in range(int(math.floor(b[0] / CELL)), int(math.floor(b[2] / CELL)) + 1):
            for j in range(int(math.floor(b[1] / CELL)), int(math.floor(b[3] / CELL)) + 1):
                yield (i, j)

    def add(self, item, b):
        if (b[2] - b[0]) / CELL * (b[3] - b[1]) / CELL > 4000:
            return
        for k in self._cells(b):
            self.c.setdefault(k, []).append(item)

    def near(self, b):
        seen = set()
        for k in self._cells([b[0] - 0.5, b[1] - 0.5, b[2] + 0.5, b[3] + 0.5]):
            for it in self.c.get(k, ()):
                if id(it) not in seen:
                    seen.add(id(it)); yield it


cache = bbox.Cache()


def ebox(e, dx=0.0, dy=0.0):
    try:
        b = bbox.extents([e], cache=cache)
    except Exception:
        return None
    if not b.has_data:
        return None
    return [b.extmin.x + dx, b.extmin.y + dy, b.extmax.x + dx, b.extmax.y + dy]


def explode(e, depth=0):
    try:
        for v in e.virtual_entities():
            if v.dxftype() == "INSERT" and depth < 4:
                yield from explode(v, depth + 1)
            else:
                yield v
    except Exception:
        return


def segs_of(e, dx=0.0, dy=0.0):
    t = e.dxftype()
    if t == "LINE":
        return [((e.dxf.start.x + dx, e.dxf.start.y + dy), (e.dxf.end.x + dx, e.dxf.end.y + dy))]
    if t == "LWPOLYLINE":
        pts = [(p[0] + dx, p[1] + dy) for p in e.get_points("xy")]
        if e.closed and pts:
            pts.append(pts[0])
        return list(zip(pts[:-1], pts[1:]))
    return []


docs = {f: ezdxf.readfile(f"{P}/{f}.dxf") for f in MOVABLE}
# ---- labels of the movable files (as declutter.py)
groups, own_text_boxes, own_segs, own_circles = [], [], [], []
for f, d in docs.items():
    ms = d.modelspace()
    texts = [t for t in ms.query("TEXT") if t.dxf.layer == ANNO]
    leaders = []
    for pl in ms.query("LWPOLYLINE"):
        if pl.dxf.layer != ANNO or pl.closed:
            continue
        pts = [tuple(p[:2]) for p in pl.get_points()]
        if len(pts) >= 3 and abs(pts[-1][1] - pts[-2][1]) < 1e-6:
            leaders.append((pl, pts))
    owner = {}
    for t in texts:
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
        groups.append(dict(pl=pl, pts=pts, texts=mine, boxes=[ebox(t) for t in mine]))
    own_text_boxes += [ebox(t) for t in texts if t.dxf.handle not in used]
    lh = {pl.dxf.handle for pl, _ in leaders}
    for e in ms:
        if e.dxftype() == "MULTILEADER":   # E-130: a label already turned into a multileader stays where it is, as an obstacle
            b = ebox(e)
            if b: own_text_boxes.append(b)
        elif e.dxftype() == "CIRCLE":
            c, r = e.dxf.center, e.dxf.radius
            own_circles.append([c.x - r, c.y - r, c.x + r, c.y + r])
        elif e.dxftype() == "HATCH":   # E-110: platform/system fills of a movable file are places text must not sit on
            b = ebox(e)
            if b: own_circles.append(b)
        elif e.dxftype() == "LWPOLYLINE" and e.closed and e.dxf.layer.startswith("SIS-"):   # E-112: system outline without fill
            b = ebox(e)
            if b: own_circles.append(b)
        elif e.dxf.handle not in lh:
            own_segs += segs_of(e)

xs = [p[0] for g in groups for p in g["pts"]]; ys = [p[1] for g in groups for p in g["pts"]]
REG = [min(xs) - 20, min(ys) - 20, max(xs) + 20, max(ys) + 20]

# ---- obstacles of the other files
obs_text, obs_soft, base_lines = [], [], Grid()   # texts; boxes text must not sit on (units, hatches); lines
hard_lines = Grid()   # lines of the overlay files (system boxes), not of the base
for spec in OBST:
    name, *off = spec.split("@"); dx, dy = (float(off[0]), float(off[1])) if off else (0.0, 0.0)
    base = name.startswith("BASE-")
    for e in ezdxf.readfile(f"{P}/{name}.dxf").modelspace():
        t = e.dxftype()
        if t in ("TEXT", "MTEXT", "MULTILEADER", "HATCH", "INSERT", "CIRCLE", "ARC"):
            b = ebox(e, dx, dy)
            if not b or not hit(b, REG, 0.01):
                continue
            if t in ("TEXT", "MTEXT", "MULTILEADER"):
                obs_text.append(b)
            elif t == "HATCH":
                if not base:
                    obs_soft.append(b)
            elif t == "INSERT":
                if math.hypot(b[2] - b[0], b[3] - b[1]) < 6.0:
                    obs_soft.append(b)
                else:   # big block (zones, stairs, grids): its lines count as lines
                    for v in explode(e):
                        for s in segs_of(v, dx, dy):
                            sb = [min(s[0][0], s[1][0]), min(s[0][1], s[1][1]), max(s[0][0], s[1][0]), max(s[0][1], s[1][1])]
                            if hit(sb, REG, 0.01):
                                (base_lines if base else hard_lines).add(s, sb)
            else:
                obs_soft.append(b)
        else:
            for s in segs_of(e, dx, dy):
                b = [min(s[0][0], s[1][0]), min(s[0][1], s[1][1]), max(s[0][0], s[1][0]), max(s[0][1], s[1][1])]
                if hit(b, REG, 0.01):
                    (base_lines if base else hard_lines).add(s, b)
for s in own_segs:
    hard_lines.add(s, [min(s[0][0], s[1][0]), min(s[0][1], s[1][1]), max(s[0][0], s[1][0]), max(s[0][1], s[1][1])])
print("obstaculos: textos", len(obs_text), "unidades/rellenos", len(obs_soft), "grupos", len(groups))


def lines_free(boxes, grid):
    for b in boxes:
        for p, q in grid.near(b):
            if seg_hits_box(p, q, b, pad=0.08):
                return False
    return True


def place(g, side, dy, run):
    ax, ay = g["pts"][0]
    (ex, ey), (sx2, _) = g["pts"][-2], g["pts"][-1]
    L = abs(sx2 - ex)
    nex, ney = ax + side * run, ay + dy
    shelf_lo = nex if side > 0 else nex - L
    mx, my = shelf_lo - min(ex, sx2), ney - ey
    boxes = [[b[0] + mx, b[1] + my, b[2] + mx, b[3] + my] for b in g["boxes"]]
    return boxes, (mx, my), [(ax, ay), (nex, ney), (nex + side * L, ney)]


placed, segs, moved, report = [], [], 0, []
fixed = obs_text + own_text_boxes
TAN = math.tan(math.radians(ANGLE))


def check(g, side, dy, run, pl_, sg_):
    """The best level (3 strict .. 0) at which label g fits with this leader, or None."""
    (ax, ay) = g["pts"][0]
    boxes, mv, newpts = place(g, side, dy, run)
    others = fixed + pl_
    if any(hit(b, o) for b in boxes for o in others): return None
    lines = list(zip(newpts[:-1], newpts[1:]))
    if any(seg_hits_box(p, q, [o[0], o[1] + 0.25 * (o[3] - o[1]), o[2], o[3]], pad=0.0) for p, q in lines[:-1] for o in boxes): return None
    for level in (3, 2, 1.5, 1, 0):
        if level >= 1.5 and (any(hit(b, o, 0.1) for b in boxes for o in obs_soft) or not lines_free(boxes, hard_lines)): continue
        if level >= 1.5 and any(hit(b, o, 0.05) and not (o[0] <= ax <= o[2] and o[1] <= ay <= o[3]) for b in boxes for o in own_circles): continue
        if level >= 3 and not lines_free(boxes, base_lines): continue
        if level >= 1 and any(seg_hits_box(p, q, o) for p, q in lines for o in others
                               if not (o[0] - 0.3 <= ax <= o[2] + 0.3 and o[1] - 0.3 <= ay <= o[3] + 0.3)): continue
        if level >= 2 and any(segs_cross(p, q, c, d) for p, q in lines for c, d in sg_): continue
        return level
    return 0


# E-144 (user): "deberian estar para evitar cruzarse siempre con el mismo angulo de inclinacion digamos a 30 grados, y
# siempre los que estan hacia la izquierda los ponemos a la izquierda y los que estan a la derecha los ponemos a la
# derecha ... de esta forma alineamos que todos los textos se vean como en una sola linea recta". Every leader leaves its
# target at 30 degrees, up or down, toward the side its label already is on (never flipped). The labels of one side that
# are near each other form a group with one column: all their landings on the same vertical line, so the texts line up
# (on the left side the texts end on the column, right aligned; on the right side they start on it, left aligned). The
# column goes as near the targets as lets every label of the group sit free; the rise of each leader follows from it.
import statistics
SIDE_NEAR = 20.0   # E-144: the targets within this distance make the zone whose middle splits left from right
for g in groups:   # a target left of the middle of its zone gets its label on the left, else on the right
    ax_, ay_ = g["pts"][0]
    mid = statistics.median(h["pts"][0][0] for h in groups if abs(h["pts"][0][0] - ax_) < SIDE_NEAR and abs(h["pts"][0][1] - ay_) < SIDE_NEAR)
    g["side"] = -1 if ax_ < mid - 1e-6 else 1 if ax_ > mid + 1e-6 else (1 if g["pts"][-1][0] >= g["pts"][-2][0] else -1)
clusters = []
for g in sorted(groups, key=lambda g: (g["side"], g["pts"][0][0])):
    for c in clusters:
        if c[0]["side"] == g["side"] and any(abs(h["pts"][0][0] - g["pts"][0][0]) < COL_LINK_X and abs(h["pts"][0][1] - g["pts"][0][1]) < COL_LINK_Y for h in c):
            c.append(g); break
    else:
        clusters.append([g])
merged = True
while merged:   # single linkage
    merged = False
    for i in range(len(clusters)):
        for j in range(i + 1, len(clusters)):
            a_, b_ = clusters[i], clusters[j]
            if a_[0]["side"] == b_[0]["side"] and any(abs(h["pts"][0][0] - k["pts"][0][0]) < COL_LINK_X and abs(h["pts"][0][1] - k["pts"][0][1]) < COL_LINK_Y for h in a_ for k in b_):
                a_ += b_; del clusters[j]; merged = True; break
        if merged: break
cols = []
for c in clusters:
    # E-144 (user): "una para la izquierda y una para la derecha, de forma que no se crucen". One column per side and zone.
    # In it the labels whose targets are higher go up and the lower ones go down (a fan): leaders of one direction are
    # parallel and the two directions open away from each other, so no leader crosses another of its column.
    side = c[0]["side"]; edge = (max if side > 0 else min)(g["pts"][0][0] for g in c)
    order = sorted(c, key=lambda g: -g["pts"][0][1]); best = None
    for off in COL_OFFS:
        X = edge + side * off
        for k in range(len(order) + 1):   # the first k (highest targets) go up, the rest down
            pl_, sg_, picks, score = list(placed), list(segs), [], 0.0
            for i, g in enumerate(order):
                ax, ay = g["pts"][0]; sg = 1 if i < k else -1; opt = None
                for ci in range(COL_EXTRA + 1):   # a label with no room on the column moves out to the next one, parallel
                    run = abs(X + side * COL_STEP * ci - ax); dy = run * TAN * sg
                    lv = check(g, side, dy, run, pl_, sg_)
                    v_ = ((3 - lv) if lv is not None else 10) + COL_PEN * ci
                    if opt is None or v_ < opt[0]: opt = (v_, dy, run, lv)
                    if lv is not None and lv >= 2: break
                v_, dy, run, lv = opt
                picks.append((g, dy, run, lv)); score += v_
                boxes, mv, newpts = place(g, side, dy, run); pl_ += boxes; sg_ += list(zip(newpts[:-1], newpts[1:]))
                if best is not None and score >= best[0]: break
            score += 0.05 * off
            if len(picks) == len(order) and (best is None or score < best[0]): best = (score, X, picks)
        if best and best[0] < 0.05 * off + 1e-9: break
    cols.append((side, best[1], len(c)))
    for g, dy, run, lv in best[2]:
        boxes, (mx, my), newpts = place(g, side, dy, run)
        report.append((lv, g["texts"][0].dxf.text if g["texts"] else "?"))
        moved += 1
        g["pl"].set_points(newpts, format="xy")
        for t in g["texts"]: t.translate(mx, my, 0)
        placed += boxes; segs += list(zip(newpts[:-1], newpts[1:]))
print("columnas de textos:", len(cols), "| etiquetas por columna", sorted(n for *_, n in cols))
for f in MOVABLE:
    docs[f].saveas(f"{P}/{f}.dxf")
from collections import Counter
print("movidos", moved, "por nivel", Counter(l for l, _ in report))
for l, t in report:
    if l is None or l < 3:
        print("  nivel", l, t)
