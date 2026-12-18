"""E-150: reubicación de los MULTILEADER de planta y terraza con ángulo libre (pedido del usuario: "ignora la regla de los 30
grados en los Mleader, optimízalos que se vean bien"). Reemplaza el resultado de E-136/E-144 (30°, columnas por lado).

Para cada rótulo se prueban ubicaciones del apoyo (landing) alrededor de su punto: 16 direcciones y distancias de 0,8 a 12 m,
el texto siempre del lado contrario al punto. Costo de cada ubicación:
  - prohibido: texto sobre otro texto (de cualquier archivo del mismo marco) o línea de referencia que atraviesa un texto;
  - penalidad alta: texto sobre líneas eléctricas (bandejas, caños, tableros, recuadros de sistemas), sobre unidades o rellenos,
    o línea de referencia que cruza otra línea de referencia;
  - penalidad media: texto sobre líneas de la base de arquitectura;
  - largo de la línea de referencia, y un poco por apartarse de 45° (se ven más prolijas).
Primero los rótulos de las zonas más cargadas; después dos pasadas en las que cada rótulo se vuelve a ubicar con los demás fijos.
Los MULTILEADER se rehacen con el estilo de E-130 (Arial Narrow negrita 0,15, sin flecha, apoyo horizontal subrayado).
Uso: mleader_optimizar_v6.py <carpeta de planos> planta|terraza
"""
import math, re, sys, collections
import ezdxf
from ezdxf import bbox
from ezdxf.math import Vec2
from ezdxf.render import mleader
from ezdxf.render.arrows import ARROWS

P, FRAME = sys.argv[1], sys.argv[2]
MOV = {"planta": ["PTA-TABLEROS", "PTA-BANDEJAS", "PTA-CANALIZACIONES", "PTA-SISTEMAS-TM"],
       "terraza": ["PTA-TERRAZA", "PTA-SISTEMAS-TM-TERRAZA"]}[FRAME]
OBS = {"planta": [("BASE-PLANTA", 0, 0), ("PTA-BLINDOBARRA", 0.03, -500.05)], "terraza": [("BASE-TECHO", 0, 0)]}[FRAME]
ANNO = "291-E-ANNO-IDEN"
CH, GAP, DOGLEG = 0.15, 0.15, 0.5
ATT = mleader.HorizontalConnection.bottom_of_top_line_underline
BYLAYER = -1073741824
ANGLES = [a for a in range(0, 360, 15) if a % 90 != 0]          # 16 directions, never straight up/down or flat
DIST = [0.8, 1.2, 1.6, 2.0, 2.5, 3.0, 3.5, 4.0, 5.0, 6.0, 7.0, 8.5, 10.0, 12.0]
INF = 1e9
CELL = 2.0
cache = bbox.Cache()


def hit(a, b, gap=0.0):
    return min(a[2], b[2]) - max(a[0], b[0]) > -gap and min(a[3], b[3]) - max(a[1], b[1]) > -gap


def seg_box(p, q, b):
    x0, y0, x1, y1 = b; t0, t1, dx, dy = 0.0, 1.0, q[0] - p[0], q[1] - p[1]
    for pp, qq in ((-dx, p[0] - x0), (dx, x1 - p[0]), (-dy, p[1] - y0), (dy, y1 - p[1])):
        if pp == 0:
            if qq < 0: return False
        else:
            r = qq / pp
            if pp < 0: t0 = max(t0, r)
            else: t1 = min(t1, r)
            if t0 > t1: return False
    return True


def cross(a, b, c, d):
    o = lambda p, q, r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return o(a, b, c) * o(a, b, d) < 0 and o(c, d, a) * o(c, d, b) < 0


class Grid:
    def __init__(self): self.c = collections.defaultdict(list)
    def cells(self, b):
        for i in range(math.floor(b[0] / CELL), math.floor(b[2] / CELL) + 1):
            for j in range(math.floor(b[1] / CELL), math.floor(b[3] / CELL) + 1): yield (i, j)
    def add(self, it, b):
        if (b[2] - b[0]) * (b[3] - b[1]) / CELL ** 2 > 4000: return
        for k in self.cells(b): self.c[k].append(it)
    def near(self, b):
        seen = set()
        for k in self.cells(b):
            for it in self.c.get(k, ()):
                if id(it) not in seen: seen.add(id(it)); yield it


def ebox(e, dx=0.0, dy=0.0):
    try: b = bbox.extents([e], cache=cache)
    except Exception: return None
    return [b.extmin.x + dx, b.extmin.y + dy, b.extmax.x + dx, b.extmax.y + dy] if b.has_data else None


def segs_of(e, dx=0.0, dy=0.0):
    t = e.dxftype()
    if t == "LINE": return [((e.dxf.start.x + dx, e.dxf.start.y + dy), (e.dxf.end.x + dx, e.dxf.end.y + dy))]
    if t == "LWPOLYLINE":
        pts = [(p[0] + dx, p[1] + dy) for p in e.get_points("xy")]
        if e.closed and pts: pts.append(pts[0])
        return list(zip(pts[:-1], pts[1:]))
    return []


def explode(e, depth=0):
    try:
        for v in e.virtual_entities():
            if v.dxftype() == "INSERT" and depth < 4: yield from explode(v, depth + 1)
            else: yield v
    except Exception: return


sbox = lambda s: [min(s[0][0], s[1][0]), min(s[0][1], s[1][1]), max(s[0][0], s[1][0]), max(s[0][1], s[1][1])]

# ---------------- labels
docs = {f: ezdxf.readfile(f"{P}/{f}.dxf") for f in MOV}
labels = []
for f, d in docs.items():
    for m in d.modelspace().query("MULTILEADER"):
        if m.dxf.layer != ANNO: continue
        c = m.context
        T = Vec2(c.leaders[0].lines[0].vertices[0])
        # size from the text itself (ezdxf's MTEXT box wraps these lines): Arial Narrow bold 0.15 measured on the plan,
        # 0.113 m per character of the longest line, 0.25 m between lines
        rows = [re.sub(r"\\[A-Za-z][^;]*;|[{}]", "", r) for r in c.mtext.default_content.split("\\P")]
        w, h = 0.113 * max(len(r) for r in rows) + 0.1, CH + 0.25 * (len(rows) - 1)
        labels.append(dict(f=f, e=m, T=T, w=w, h=h, content=c.mtext.default_content))
xs = [l["T"].x for l in labels]; ys = [l["T"].y for l in labels]
REG = [min(xs) - 25, min(ys) - 25, max(xs) + 25, max(ys) + 25]

# ---------------- obstacles
texts, soft, elec, base = Grid(), Grid(), Grid(), Grid()
mine = {id(l["e"]) for l in labels}
# layers not shown in the XREF master (off or frozen there, or in their own file) are no obstacle
XR = {"BASE-PLANTA": "XR_PLANTA", "BASE-TECHO": "XR_TECHO", "PTA-TABLEROS": "XR_TABLEROS", "PTA-BLINDOBARRA": "XR_BLINDOBARRA",
      "PTA-BANDEJAS": "XR_BANDEJAS", "PTA-CANALIZACIONES": "XR_CANALIZACIONES", "PTA-TERRAZA": "XR_TERRAZA",
      "PTA-SISTEMAS-TM": "XR_SISTEMAS_TM", "PTA-SISTEMAS-TM-TERRAZA": "XR_SISTEMAS_TM_TERRAZA"}
_m = ezdxf.readfile(f"{P}/XREF_Master.dxf")
HIDDEN = collections.defaultdict(set)
for lay in _m.layers:
    n = lay.dxf.name
    if "|" in n and (lay.dxf.color < 0 or lay.dxf.flags & 1): HIDDEN[n.split("|")[0]].add(n.split("|", 1)[1].upper())
def add_file(doc, dx, dy, is_base, name=""):
    hidden = HIDDEN[XR.get(name, "")] | {l.dxf.name.upper() for l in doc.layers if l.dxf.color < 0 or l.dxf.flags & 1}
    for e in doc.modelspace():
        t = e.dxftype()
        if id(e) in mine or e.dxf.layer.upper() in hidden: continue
        if t in ("TEXT", "MTEXT", "MULTILEADER"):
            b = ebox(e, dx, dy)
            if b and hit(b, REG, 0.01): texts.add(b, b)
        elif t in ("HATCH", "CIRCLE", "ARC") or (t == "INSERT" and not is_base):
            b = ebox(e, dx, dy)
            if not b or not hit(b, REG, 0.01): continue
            if t == "HATCH" and is_base: continue
            if t == "INSERT" and math.hypot(b[2] - b[0], b[3] - b[1]) > 6.0:   # tray pieces and big blocks: their lines
                for v in explode(e):
                    for s in segs_of(v, dx, dy):
                        if hit(sbox(s), REG, 0.01): elec.add(s, sbox(s))
            else:
                soft.add(b, b)
        elif t == "INSERT":   # base blocks
            b = ebox(e, dx, dy)
            if not b or not hit(b, REG, 0.01): continue
            if math.hypot(b[2] - b[0], b[3] - b[1]) < 6.0: soft.add(b, b)
            else:
                for v in explode(e):
                    for s in segs_of(v, dx, dy):
                        if hit(sbox(s), REG, 0.01): base.add(s, sbox(s))
        else:
            for s in segs_of(e, dx, dy):
                if hit(sbox(s), REG, 0.01): (base if is_base else elec).add(s, sbox(s))
for name, dx, dy in OBS: add_file(ezdxf.readfile(f"{P}/{name}.dxf"), dx, dy, name.startswith("BASE-"), name)
for f, d in docs.items(): add_file(d, 0, 0, False, f)
print(FRAME, "rótulos", len(labels))


def geom(l, a, r):
    T = l["T"]; L = T + Vec2.from_deg_angle(a, r); s = 1 if math.cos(math.radians(a)) > 0 else -1
    x0 = L.x + s * (DOGLEG + GAP); box = [x0, L.y - (l["h"] - CH) - 0.06, x0 + l["w"], L.y + CH + 0.06] if s > 0 else \
                                       [x0 - l["w"], L.y - (l["h"] - CH) - 0.06, x0, L.y + CH + 0.06]
    return L, s, box, [(tuple(T), tuple(L)), (tuple(L), (L.x + s * DOGLEG, L.y))]


def count_lines(grid, b, pad=0.15):   # 0.15: the system outlines are drawn 0.15 wide
    bb = [b[0] - pad, b[1] - pad, b[2] + pad, b[3] + pad]
    return sum(1 for p, q in grid.near(bb) if seg_box(p, q, bb))


def cost(l, a, r, placed):
    L, s, box, segs = geom(l, a, r)
    if any(hit(box, o, 0.08) for o in texts.near(box)): return INF
    T = l["T"]
    for k, o in placed.items():
        if k == id(l): continue
        if hit(box, o["box"], 0.1): return INF
        if seg_box(*segs[0], o["box"]) or seg_box(*o["segs"][0], box): return INF
    c = r + 0.6 * abs(((a % 180) - (45 if (a % 180) < 90 else 135))) / 45
    c += 60 * count_lines(elec, box) + 15 * count_lines(base, box)
    c += 40 * sum(1 for o in soft.near(box) if hit(box, o, 0.05))   # also the unit or tray the label points to
    for k, o in placed.items():
        if k == id(l): continue
        if any(cross(*p, *q) for p in segs for q in o["segs"]): c += 60
    # leader through texts of other files
    lb = sbox(segs[0])
    if any(seg_box(*segs[0], [o[0] + 0.05, o[1] + 0.05, o[2] - 0.05, o[3] - 0.05]) for o in texts.near(lb)): c += 30
    return c


dens = {id(l): sum(1 for m in labels if (m["T"] - l["T"]).magnitude < 6) for l in labels}
order = sorted(labels, key=lambda l: -dens[id(l)])
placed = {}   # id(label) -> placement
keys = {id(l): id(l) for l in labels}
def best_for(l):
    best = None
    for r in DIST:
        for a in ANGLES:
            c = cost(l, a, r, placed)
            if best is None or c < best[0]: best = (c, a, r)
        if best[0] < r + 0.6: break   # nothing shorter can be better
    return best
for l in order:
    c, a, r = best_for(l); L, s, box, segs = geom(l, a, r); placed[keys[id(l)]] = dict(box=box, segs=segs, a=a, r=r, c=c)
for it in range(2):
    changed = 0
    for l in order:
        k = keys[id(l)]; old = placed.pop(k)
        c, a, r = best_for(l)
        if c + 1e-6 < old["c"] or c >= INF: L, s, box, segs = geom(l, a, r); placed[k] = dict(box=box, segs=segs, a=a, r=r, c=c); changed += 1
        else: placed[k] = old
    print("pasada", it + 1, "cambios", changed)

# ---------------- rebuild multileaders
st = collections.Counter()
for l in labels:
    p = placed[keys[id(l)]]; L, s, box, segs = geom(l, p["a"], p["r"]); ms = docs[l["f"]].modelspace()
    st["prohibido" if p["c"] >= INF else ("con choque" if p["c"] > p["r"] + 1.0 else "libre")] += 1
    ml = ms.add_multileader_mtext("Standard", dxfattribs={"layer": ANNO})
    ml.set_content(l["content"], char_height=CH, alignment=mleader.TextAlignment.left if s > 0 else mleader.TextAlignment.right)
    ml.set_connection_properties(landing_gap=GAP, dogleg_length=DOGLEG)
    ml.set_connection_types(left=ATT, right=ATT)
    ml.set_arrow_properties(name=ARROWS.none, size=0.18)
    ml.add_leader_line(mleader.ConnectionSide.left if s > 0 else mleader.ConnectionSide.right, [l["T"]])
    ml.build(insert=L + Vec2(DOGLEG + GAP if s > 0 else -(DOGLEG + GAP), 0))
    ml.multileader.dxf.leader_line_color = ml.multileader.dxf.text_color = BYLAYER
    ml.context.mtext.color = BYLAYER
    for LL in ml.context.leaders:
        for ln in LL.lines: ln.color = BYLAYER
    dv = L - Vec2(ml.context.leaders[0].last_leader_point)
    if dv.magnitude > 1e-6:
        ml.context.base_point += dv; ml.context.plane_origin += dv
        ml.context.mtext.insert += dv
        for LL in ml.context.leaders: LL.last_leader_point += dv
    ms.delete_entity(l["e"])
for f, d in docs.items(): d.saveas(f"{P}/{f}.dxf")
rs = [placed[keys[id(l)]]["r"] for l in labels]
print(FRAME, dict(st), "| largo de línea de referencia: medio", round(sum(rs) / len(rs), 2), "m, máx", max(rs), "m")
