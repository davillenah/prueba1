"""Routing v6 (E-110): trays, drops, risers, terrace conduits and busway feeders for the 11 boards of tableros-TS-CDM.json v6.

The DWG rules the quantities and every platform is one system: its board feeds the indoor units of the platform and the
outdoor systems that rise through the riser of the platform (as many as copper pipes in the riser multileader).
Rules kept from E-067/E-068/E-072/E-073:
- indoor: one straight tray under the platform along its long axis, at the board's coordinate; drops in conduit perpendicular to each feed point;
- outdoor: tray from the board to the thermo riser of its platform, 0.3 m beside the thermo tray, up to the
  terrace, then one conduit per module in L;
- feeder and outdoor trays share one tray network wherever their routes go the same way (E-113): the feeder ends at a junction
  box on the busway run its route reaches first; each tray piece records the circuits it carries (grouping of the LV calc).
Usage: canalizaciones_v6.py <project folder>
"""
import json, math, os, re, sys
import ezdxf
from ezdxf.fonts import fonts
from scipy.optimize import linear_sum_assignment

PR = sys.argv[1]; D = PR + "/02_planos/"; DAT = PR + "/03_datos/"
W = 0.15; DX = 500.0; H = 0.15; MARGIN = 0.10   # E-130: label text 0.15 as the user sample multileader
font = fonts.make_font("arialnb.ttf", 1.0)   # E-130: Arial Narrow bold, the font of the multileaders
L_TRAY, L_JBOX, L_FEED, L_CNDT, L_CABL, L_EQPM, L_ANNO = ("291-E-CABL-TRAY-N", "291-E-POWR-JBOX-N", "291-E-POWR-FEED-N",
                                                        "291-E-POWR-CNDT-N", "291-E-POWR-CABL-N", "291-E-POWR-EQPM-N", "291-E-ANNO-IDEN")
# platforms: outlines of the client layers PLATAFORMA PROPUESTA, PLATAFORMAS EXISTENTES and CORTINA DE AIRE + PLATAFORMA EXISTENTE
PLAT = {"A/6,6": (6611.93, -1872.14, 6614.43, -1865.2), "A/10,0": (6611.83, -1820.58, 6614.53, -1812.76),
        "A/10,8": (6611.83, -1810.07, 6614.53, -1801.99), "A/11,6": (6611.83, -1797.66, 6614.33, -1789.58),
        "A/12,4": (6611.83, -1785.54, 6614.33, -1777.46), "J/8,7": (6719.54, -1842.19, 6724.02, -1832.94),
        "J/14,4": (6721.18, -1754.89, 6724.02, -1746.77), "E/14,2": (6667.92, -1755.85, 6675.92, -1753.35),
        "F/12,2": (6681.92, -1785.85, 6689.92, -1783.35), "H/11": (6701.92, -1803.34, 6709.92, -1800.84),
        "J/12 (cortina)": (6722.24, -1780.6, 6725.06, -1776.04)}
# feed point of each indoor unit (unit label in the DWG). Measured on the DWG: E-031/E-092 (A and J platforms, F/12,2 and H/11,
# checked again on the new base in E-110); J/14,4 in E-107; E/14,2 moved with its platform (-27,885 m in Y) and the air curtain
# units at their electrical box (E-110: the old points were 0,7 m off, outside the units).
UI = [
    ("A/6,6", "UI_1", (6613.003, -1871.222)), ("A/6,6", "UI_2", (6613.369, -1869.649)), ("A/6,6", "UI_3", (6613.369, -1867.684)), ("A/6,6", "UI_4", (6613.369, -1866.12)),
    ("J/8,7", "UI_1", (6720.044, -1833.891)), ("J/8,7", "UI_2", (6720.044, -1836.059)), ("J/8,7", "Ind 6", (6720.044, -1839.06)),
    ("J/8,7", "UI_4", (6720.044, -1841.03)), ("J/8,7", "UI_3", (6721.04, -1841.5)), ("J/8,7", "Ind 5", (6723.195, -1841.644)),
    ("E/14,2", "UI_1", (6669.061, -1754.70)), ("E/14,2", "UI_2", (6670.629, -1754.70)), ("E/14,2", "UI_3", (6672.605, -1754.70)), ("E/14,2", "UI_4", (6674.165, -1754.70)),
    ("A/11,6", "UI_1", (6613.22, -1796.12)), ("A/11,6", "UI_2", (6613.22, -1794.55)), ("A/11,6", "UI_3", (6613.22, -1792.59)), ("A/11,6", "UI_4", (6613.22, -1791.02)),
    ("A/10,0", "UI_4", (6613.15, -1814.02)), ("A/10,0", "UI_3", (6613.16, -1815.59)), ("A/10,0", "UI_2", (6613.16, -1817.56)), ("A/10,0", "UI_1", (6613.16, -1819.12)),
    ("A/12,4", "UI_1", (6613.02, -1784.06)), ("A/12,4", "UI_2", (6613.02, -1779.12)),
    ("J/14,4", "UI_1", (6722.807, -1754.08)), ("J/14,4", "UI_2", (6722.807, -1752.52)), ("J/14,4", "UI_3", (6722.29, -1750.55)), ("J/14,4", "UI_4", (6723.14, -1748.99)),
    ("A/10,8", "UI_4", (6613.2, -1803.52)), ("A/10,8", "UI_3", (6613.2, -1805.08)), ("A/10,8", "UI_2", (6613.2, -1807.05)), ("A/10,8", "UI_1", (6613.2, -1808.62)),
    ("F/12,2", "UI_1", (6682.841, -1783.832)), ("F/12,2", "UI_2", (6684.409, -1783.832)), ("F/12,2", "UI_3", (6685.977, -1785.415)),
    ("F/12,2", "UI_4", (6687.545, -1783.826)), ("F/12,2", "UI_5", (6689.113, -1785.416)), ("F/12,2", "UI_6", (6689.112, -1783.826)),
    ("H/11", "UI_1", (6702.797, -1801.291)), ("H/11", "UI_2", (6704.365, -1801.291)), ("H/11", "UI_3", (6705.933, -1802.904)),
    ("H/11", "UI_4", (6706.331, -1801.291)), ("H/11", "UI_5", (6707.899, -1801.292)), ("H/11", "UI_6", (6707.499, -1802.904)),
    ("J/12 (cortina)", "Ind 3", (6722.52, -1776.52)), ("J/12 (cortina)", "Ind 1", (6722.52, -1778.66)),
]
# thermo risers: tip of the client multileaders "BPC ... n x CAÑERIA DE COBRE" (BASE-PLANTA): x, y, tray width mm
# E-134: thermo-mechanical risers as the HVAC plan draws them (montantes_tm_v6.py -> 03_datos/montantes-tm.json):
# name -> (centre x, centre y, width mm); TM_BOX: the extents of the symbol, which the electric riser must keep clear of
_TM = json.load(open(PR + "/03_datos/montantes-tm.json", encoding="utf-8"))["montantes"]
RISER = {n: (m["centro_m"][0], m["centro_m"][1], m["ancho_mm"]) for n, m in _TM.items()}
TM_BOX = {n: tuple(m["extension_m"]) for n, m in _TM.items()}
TM_TRAYS = [tuple(b_) for m in _TM.values() for b_ in m.get("bandejas_tm_cerca", [])]   # TM trays near the risers


def rect(a, b, w=None):
    w = W if w is None else w
    if abs(a[0] - b[0]) < 1e-6:
        return [(a[0] - w / 2, min(a[1], b[1])), (a[0] + w / 2, min(a[1], b[1])), (a[0] + w / 2, max(a[1], b[1])), (a[0] - w / 2, max(a[1], b[1]))]
    return [(min(a[0], b[0]), a[1] - w / 2), (max(a[0], b[0]), a[1] - w / 2), (max(a[0], b[0]), a[1] + w / 2), (min(a[0], b[0]), a[1] + w / 2)]


SHELVES = {}   # E-129: label boxes already placed per layout; a new label never starts on top of one (declutter_xref tells the texts
              # of two labels apart by where their shelf is, so two labels born at the same point got mixed and stayed overlapped)


def label(msp, x, y, lines, dx=2.0, dy=-1.6):
    w = max(font.text_width(s) for s in lines) * H + 0.2; ex, ey = x + dx, y + dy
    hgt = len(lines) * (H + 0.15) + 0.3; taken = SHELVES.setdefault(id(msp), [])
    box = lambda yy: ((ex if dx >= 0 else ex - w), yy - hgt, (ex + w if dx >= 0 else ex), yy + H + 0.2)
    while any(min(box(ey)[2], o[2]) > max(box(ey)[0], o[0]) and min(box(ey)[3], o[3]) > max(box(ey)[1], o[1]) for o in taken):
        ey -= hgt + 0.2
    taken.append(box(ey))
    shelf = [(ex, ey), (ex + w, ey)] if dx >= 0 else [(ex, ey), (ex - w, ey)]
    msp.add_lwpolyline([(x, y)] + shelf, dxfattribs={"layer": L_ANNO})
    x0 = ex if dx >= 0 else ex - w
    msp.add_text(lines[0], dxfattribs={"layer": L_ANNO, "style": "ARIAL", "height": H}).set_placement((x0 + 0.1, ey + 0.08))
    for i, s in enumerate(lines[1:]):
        msp.add_text(s, dxfattribs={"layer": L_ANNO, "style": "ARIAL", "height": H}).set_placement((x0 + 0.1, ey - 0.08 - H - i * (H + 0.15)))


def riser_mark(msp, x, y, layer):
    msp.add_circle((x, y), 0.35, dxfattribs={"layer": layer})
    msp.add_line((x - 0.25, y - 0.25), (x + 0.25, y + 0.25), dxfattribs={"layer": layer})
    msp.add_line((x - 0.25, y + 0.25), (x + 0.25, y - 0.25), dxfattribs={"layer": layer})


def length(path): return sum(math.dist(*s) for s in path)


boards = {b["id"]: b for b in json.load(open(DAT + "tableros-TS-CDM.json", encoding="utf-8"))["tableros"]}
docs = {n: ezdxf.readfile(D + n + ".dxf") for n in ("PTA-BANDEJAS", "PTA-CANALIZACIONES", "PTA-TERRAZA")}
for d in docs.values():
    for e in list(d.modelspace()): d.modelspace().delete_entity(e)
    for n, c in ((L_TRAY, 5), (L_JBOX, 30), (L_FEED, 1), (L_CNDT, 2), (L_CABL, 1), (L_EQPM, 6), (L_ANNO, 7)):
        if not d.layers.has_entry(n): d.layers.add(n, color=c)
    if not d.styles.has_entry("ARIAL"): d.styles.add("ARIAL", font="arial.ttf")
bm, cm, tm = (docs[n].modelspace() for n in ("PTA-BANDEJAS", "PTA-CANALIZACIONES", "PTA-TERRAZA"))
trays = []  # all tray segments drawn, to choose L paths that do not run over them


SEGS = []   # (a, b, width m): every horizontal tray, drawn at the end as a ladder tray with its bends, tees and crosses (E-114)


def add_tray(a, b, msp=None, w=None, h=65):
    if math.dist(a, b) < 1e-6: return
    SEGS.append((tuple(round(v, 3) for v in a), tuple(round(v, 3) for v in b), W if w is None else w, h)); trays.append((a, b))


# ---------- ladder tray drawing (E-135): the tray module of the drawing harness (drawingharness.shared.trays, CHG-019/CHG-048),
# loaded from the harness folder untouched: plan lines of runs and fittings, covers, own codes and names of every part.
sys.path.insert(0, "C:/Users/Daniel A Villena H/Documents/291-harnesses/291-dwg-module/src")
from dataclasses import replace as _replace
from collections import defaultdict
from drawingharness.shared import trays as HT
from drawingharness.shared.trays import codes as HC
_HREF = "C:/Users/Daniel A Villena H/Documents/291-harnesses/291-dwg-module/src/drawingharness/shared/trays/data/"
_DS = json.load(open(_HREF + "drawing-sizes.json", encoding="utf-8"))["ladder"]
_CAT = json.load(open(_HREF + "catalogue.json", encoding="utf-8"))
SECTION_M = _CAT["length_mm"] / 1000   # 3 m sections
LADDER = HT.TraySizes(lip=_DS["lip_m"], rung_pitch=_DS["rung_pitch_m"], rung_width=_DS["rung_m"], slot_pitch=_DS["slot_pitch_m"],
                      slot_length=_DS["slot_m"], wire_pitch=_DS["wire_pitch_m"], radius=_CAT["inner_bend_radius_mm"] / 1000,
                      joint_pitch=SECTION_M)
L_COVER = "291-E-CABL-TRAY-COVR"
for _d in docs.values():
    if not _d.layers.has_entry(L_COVER): _d.layers.add(L_COVER, color=8)
BOM = defaultdict(float)   # (code, name es, unit) -> quantity, every tray part drawn (E-135)


def bom(fitting, w, h, qty=1.0, unit="u"):
    BOM[(HC.code("ladder", round(w * 1000), h, fitting), f"{HC.name('ladder', fitting)['es']} {round(w * 1000)}x{h}", unit)] += qty


def draw_ladders(msp, segs, terminals, covers=False):
    """Draw the tray network: straight runs and elbows as chains through corner nodes of one width, a tee or a cross where three
    or four runs meet. `terminals` are boxes (x0, y0, x1, y1) where a run just ends (boards)."""
    q = lambda p: (round(p[0], 3), round(p[1], 3))
    segs = [(q(a), q(b), w, (x[0] if x else 65)) for a, b, w, *x in segs if math.dist(a, b) > 1e-3]   # (a, b, width m, rail mm)
    pts = {p for a, b, *_ in segs for p in (a, b)}
    split = []   # cut a run where another one ends on it, so every junction is a node
    for a, b, w, h in segs:
        hz = abs(a[1] - b[1]) < 1e-6
        inside = (lambda p: abs(p[1] - a[1]) < 1e-6 and min(a[0], b[0]) + 1e-3 < p[0] < max(a[0], b[0]) - 1e-3) if hz else \
                 (lambda p: abs(p[0] - a[0]) < 1e-6 and min(a[1], b[1]) + 1e-3 < p[1] < max(a[1], b[1]) - 1e-3)
        cut = sorted({p for p in pts if inside(p)}, key=lambda p: math.dist(a, p))
        chain = [a] + cut + [b]
        split += [(u, v, w, h) for u, v in zip(chain, chain[1:])]
    edges, rail = {}, {}
    for a, b, w, h in split:   # the same stretch drawn twice keeps its widest tray (and the highest rail)
        k = tuple(sorted((a, b)))
        if (w, h) > (edges.get(k, 0), rail.get(k, 0)): edges[k], rail[k] = w, h   # the widest tray with its own rail
    rail_at = lambda n: max(rail[tuple(sorted((n, m)))] for m, _ in adj[n])
    adj = defaultdict(list)
    for (a, b), w in edges.items(): adj[a].append((b, w)); adj[b].append((a, w))
    term = lambda p: any(x0 - 1e-3 <= p[0] <= x1 + 1e-3 and y0 - 1e-3 <= p[1] <= y1 + 1e-3 for x0, y0, x1, y1 in terminals)
    unit = lambda a, b: (round((b[0] - a[0]) / math.dist(a, b)), round((b[1] - a[1]) / math.dist(a, b)))
    fit_p = _replace(LADDER, joint_pitch=0.4)   # short arms on the fittings
    junction = {}
    for n, nb in adj.items():
        if len(nb) >= 3 and not term(n):
            wf = max(w for _, w in nb); reach = wf / 2 + LADDER.radius; arm = reach + fit_p.joint_pitch / 4
            dirs = {unit(n, m) for m, _ in nb}
            if len(dirs) == 4:
                kind, ang = "cross", 0
            else:
                br = next(d for d in dirs if (-d[0], -d[1]) not in dirs)   # the branch: the direction without its opposite
                ang = {(0, -1): 0, (1, 0): 90, (0, 1): 180, (-1, 0): 270}[br]   # local branch is -y
                kind = "tee"
            c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            bom(kind, wf, rail_at(n))
            for (u, v) in HT.fitting_lines(kind, wf, fit_p, arm=arm, kind="ladder"):
                msp.add_line((n[0] + u[0] * c - u[1] * s_, n[1] + u[0] * s_ + u[1] * c), (n[0] + v[0] * c - v[1] * s_, n[1] + v[0] * s_ + v[1] * c),
                             dxfattribs={"layer": L_TRAY})
            junction[n] = (arm, wf)
    counts = defaultdict(int)
    trims = {}   # (node, neighbour): how much of that run end is taken by a fitting

    def place(lines, origin, u):
        """Lines of a fitting in its local frame (main run along +x) moved to `origin` with +x along the unit vector `u`."""
        for (a_, b_) in lines:
            msp.add_line((origin[0] + a_[0] * u[0] - a_[1] * u[1], origin[1] + a_[0] * u[1] + a_[1] * u[0]),
                         (origin[0] + b_[0] * u[0] - b_[1] * u[1], origin[1] + b_[0] * u[1] + b_[1] * u[0]), dxfattribs={"layer": L_TRAY})

    def reduction(big, small, origin, u, lr, h=65):
        """reduction_central of the drawing harness: wide tray -lr..0, taper 0..lr, narrow tray lr..2lr along u."""
        place(HT.fitting_lines("reduction_central", big, LADDER, small=small, length=lr, kind="ladder"), origin, u)
        counts["reducciones"] += 1
        BOM[(HC.code("ladder", round(big * 1000), h, "reduction_central") + f"-R{round(small * 1000)}", f"{HC.name('ladder', 'reduction_central')['es']} {round(big * 1000)}x{h} a {round(small * 1000)}", "u")] += 1

    for n, (arm, wf) in junction.items():   # a narrower branch of a tee or cross starts with a reduction
        for m, w in adj[n]:
            L = math.dist(n, m); u = ((m[0] - n[0]) / L, (m[1] - n[1]) / L)
            lr = min(0.15, (L - arm) / 3) if w < wf - 1e-6 else 0.0
            if lr > 0.02:
                reduction(wf, w, (n[0] + u[0] * (arm + lr), n[1] + u[1] * (arm + lr)), u, lr, rail_at(n))
                trims[(n, m)] = arm + 3 * lr
            else:
                trims[(n, m)] = min(arm, L)
    for n, nb in adj.items():   # two runs of different width meeting in line: a reduction centred on the node
        if len(nb) == 2 and n not in junction and not term(n) and nb[0][1] != nb[1][1]:
            (m1, w1), (m2, w2) = sorted(nb, key=lambda x: -x[1])
            u = ((m2[0] - m1[0]) / math.dist(m1, m2), (m2[1] - m1[1]) / math.dist(m1, m2))
            if abs(abs(u[0]) + abs(u[1]) - 1) > 1e-6: continue   # a bend between two widths: the runs just meet
            lr = min(0.15, math.dist(n, m1) / 1.5, math.dist(n, m2) / 1.5)
            if lr > 0.02:
                reduction(w1, w2, (n[0] - u[0] * lr / 2, n[1] - u[1] * lr / 2), u, lr, rail[tuple(sorted((n, m1)))])
                trims[(n, m1)] = trims[(n, m2)] = 1.5 * lr
    stop = lambda n, w: len(adj[n]) != 2 or term(n) or any(w2 != w for _, w2 in adj[n])
    done = set()
    for (a, b), w in sorted(edges.items()):
        if (a, b) in done: continue
        path = [a, b]; done.add((a, b))
        for end in (0, 1):   # grow the chain both ways through corner nodes of the same width
            while True:
                n = path[-1] if end else path[0]; prev = path[-2] if end else path[1]
                if stop(n, w): break
                m = next(m for m, _ in adj[n] if m != prev); k = tuple(sorted((n, m)))
                if k in done: break
                done.add(k); path = path + [m] if end else [m] + path
        h = max(rail[tuple(sorted((u_, v_)))] for u_, v_ in zip(path, path[1:]))   # rail of the chain, before its ends are cut
        for i in (0, -1):   # cut the ends that a fitting takes
            n = path[i]; nxt = path[1] if i == 0 else path[-2]; t = trims.get((n, nxt), 0.0)
            if t > 0:
                L = math.dist(n, nxt); t = min(t, L); path[i] = (n[0] + (nxt[0] - n[0]) * t / L, n[1] + (nxt[1] - n[1]) * t / L)
        if sum(math.dist(u, v) for u, v in zip(path, path[1:])) < 0.02: continue
        for u, v in HT.tray_lines(path, "ladder", w, LADDER):
            msp.add_line(u, v, dxfattribs={"layer": L_TRAY})
        counts["tramos"] += 1
        length = sum(math.dist(u_, v_) for u_, v_ in zip(path, path[1:]))
        bom("straight", w, h, length, "m")
        for k_ in range(1, len(path) - 1):   # a corner of the chain is a 90 degree elbow
            a_, b_, c_ = path[k_ - 1], path[k_], path[k_ + 1]
            if abs((b_[0] - a_[0]) * (c_[0] - b_[0]) + (b_[1] - a_[1]) * (c_[1] - b_[1])) < 1e-6: bom("elbow90", w, h)
        if covers:   # E-135: the cover of every section, as the harness draws a cover (outline and diagonals)
            bom("cover", w, h, length, "m")
            for u_, v_ in zip(path, path[1:]):
                L_ = math.dist(u_, v_)
                if L_ < 1e-6: continue
                d_ = ((v_[0] - u_[0]) / L_, (v_[1] - u_[1]) / L_); t_ = 0.0
                while t_ < L_ - 1e-3:
                    piece = min(SECTION_M, L_ - t_); o_ = (u_[0] + d_[0] * t_, u_[1] + d_[1] * t_)
                    for a2, b2 in HT.fitting_lines("cover", w, LADDER, arm=piece):
                        msp.add_line((o_[0] + a2[0] * d_[0] - a2[1] * d_[1], o_[1] + a2[0] * d_[1] + a2[1] * d_[0]),
                                     (o_[0] + b2[0] * d_[0] - b2[1] * d_[1], o_[1] + b2[0] * d_[1] + b2[1] * d_[0]), dxfattribs={"layer": L_COVER})
                    t_ += piece
    return {"tramos": counts["tramos"], "reducciones": counts["reducciones"], "T": sum(1 for n in junction if len(adj[n]) == 3), "cruces": sum(1 for n in junction if len(adj[n]) == 4)}


# tray sizes from bandejas_v6.py (E-113): drawn width and label; 150x50 until the sizes exist
SZ = json.load(open(DAT + "bandejas-v6.json", encoding="utf-8")) if os.path.exists(DAT + "bandejas-v6.json") else {"tramos": [], "montantes": [], "bandejas_ui": []}
UIW = {x["tablero"]: (x["ancho_mm"], x["alto_mm"]) for x in SZ["bandejas_ui"]}
BBC = {t: b_["codigo"] for b_ in json.load(open(DAT + "blindobarras-cliente.json", encoding="utf-8"))["blindobarras"] for t in b_["tableros"]}   # E-121
RSW = {x["tablero"]: (x["ancho_mm"], x["alto_mm"]) for x in SZ["montantes"]}
RISER_W = 0.45   # electric riser tray kept 0.3 m clear of the thermo tray for the widest electric riser (450 mm)


def overlap(seg):
    (a, b) = seg; n = max(1, int(math.dist(a, b) / 0.1)); hit = 0
    for i in range(n + 1):
        x = a[0] + (b[0] - a[0]) * i / n; y = a[1] + (b[1] - a[1]) * i / n
        hit += any(min(p[0], q[0]) - 0.3 <= x <= max(p[0], q[0]) + 0.3 and min(p[1], q[1]) - 0.3 <= y <= max(p[1], q[1]) + 0.3 for p, q in trays)
    return hit


def best_L(p, q):
    A = [(p, (q[0], p[1])), ((q[0], p[1]), q)]; B = [(p, (p[0], q[1])), ((p[0], q[1]), q)]
    return [s for s in min((A, B), key=lambda P: sum(overlap(s) for s in P if math.dist(*s) > 1e-6)) if math.dist(*s) > 1e-6]



# ---------- indoor units: ids, trunks and drops
plat_board = {b["plataforma"]: bid for bid, b in boards.items()}
ids = []; n = 0
for bid, b in boards.items():
    us = [u for u in UI if u[0] == b["plataforma"]]
    assert len(us) == b["interiores"][0]["cantidad"], (bid, len(us))   # the DWG count rules: board data and feed points must agree
    for pl, lab, p in us:
        n += 1; ids.append({"id": f"UI-{n:02d}", "tablero": bid, "plataforma": pl, "modelo": b["interiores"][0]["modelo"], "rotulo_dwg": lab, "punto": list(p)})
res = {}
UI_LINES = {}   # E-115: indoor trunk of each board as fixed tray lines of the shared network (no tray drawn apart)
SNAP = 0.15     # a trunk this close to the board axis is put on the axis (no 10-25 mm parallel trays)
for bid, b in boards.items():
    us = [u for u in ids if u["tablero"] == bid]
    bx, by = b["x_m"], b["y_m"]; r = {"bandejas_ui": [], "bajadas": []}
    x0, y0, x1, y1 = PLAT[b["plataforma"]]
    horiz = (x1 - x0) > (y1 - y0)   # tray along the long axis of the platform
    if horiz:
        y = min(max(by, y0 + MARGIN + W / 2), y1 - MARGIN - W / 2); y = by if abs(y - by) < SNAP else y
        xs = [u["punto"][0] for u in us] + [bx]
        a, c = (min(xs), y), (max(xs), y); k_ = (bx, y)
    else:
        x = min(max(bx, x0 + MARGIN + W / 2), x1 - MARGIN - W / 2); x = bx if abs(x - bx) < SNAP else x
        ys = [u["punto"][1] for u in us] + [by]
        a, c = (x, min(ys)), (x, max(ys)); k_ = (x, by)
    q3 = lambda p: (round(p[0], 3), round(p[1], 3))
    a, c, k_ = q3(a), q3(c), q3(k_)
    UI_LINES[bid] = [s_ for s_ in ((q3((bx, by)), k_), (k_, a), (k_, c)) if math.dist(*s_) > 1e-3]
    uw = UIW.get(bid, (300, 65))   # drawn after the grid is built, on its lines (E-115)
    r["bandejas_ui"].append([list(a), list(c)])
    label(bm, (a[0] + c[0]) / 2, (a[1] + c[1]) / 2, [f"BE {uw[0]}x{uw[1]} - CIRCUITOS UI {bid}", "NPT +2.95"], dx=2.0, dy=1.2)
    for u in us:
        p = tuple(u["punto"])
        s = (p[0], a[1] - W / 2 if p[1] < a[1] else a[1] + W / 2) if horiz else (a[0] - W / 2 if p[0] < a[0] else a[0] + W / 2, p[1])
        cm.add_lwpolyline([s, p], dxfattribs={"layer": L_CNDT}); r["bajadas"].append({"unidad": u["id"], "desde": [round(v, 3) for v in s], "hasta": list(p), "largo_m": round(math.dist(s, p), 2)})
    res[bid] = r
    for u in us:
        p = tuple(u["punto"]); cm.add_circle(p, 0.08, dxfattribs={"layer": L_CABL})
        label(cm, p[0], p[1], [f"{u['id']} {u['rotulo_dwg']} ({u['plataforma']})", "NPT +2.60"], dx=-1.2, dy=0.9)

# ---------- outdoor: systems of each riser (as many as its copper pipes), modules, tray board -> riser, conduits
tt = ezdxf.readfile(D + "BASE-TECHO.dxf").modelspace()
MOD = [(e.dxf.insert.x, e.dxf.insert.y, e.dxf.text.strip()) for e in tt.query("TEXT") if re.fullmatch(r"RXYQ\d+TY1", e.dxf.text.strip())]
SYST = [(e.dxf.insert.x, e.dxf.insert.y, e.dxf.text.strip()) for e in tt.query("TEXT") if re.fullmatch(r"RXYQ\d+THY1", e.dxf.text.strip())]
slots = [(bid, b["montante"]) for bid, b in boards.items() for _ in range(b["sistemas"][0]["cantidad"])]
assert len(slots) == len(SYST), (len(slots), len(SYST))   # 23 copper pipes = 23 systems on the roof
cost = [[math.hypot(s[0] - (RISER[rk][0] + DX), s[1] - RISER[rk][1]) for s in SYST] for bid, rk in slots]
rows_, cols_ = linear_sum_assignment(cost)   # each system to the riser that rises nearest, with the pipe count of every riser
ue = []; k = 0
for bid, b in boards.items():
    mine = sorted([SYST[j] for i, j in zip(rows_, cols_) if slots[i][0] == bid], key=lambda s: (-s[1], s[0]))
    for st in mine:
        assert st[2] == b["sistemas"][0]["modelo"], (bid, st)
        ms = sorted([m for m in MOD if abs(m[1] - (st[1] - 0.1)) < 0.3 and abs(m[0] - st[0]) < 2.2], key=lambda m: abs(m[0] - st[0]))[:3]
        ms = sorted(ms, key=lambda m: m[0]); k += 1
        ue.append({"id": f"UE-{k:02d}", "tablero": bid, "montante": b["montante"], "plataforma": b["plataforma"], "modelo": st[2], "texto_sistema": [round(st[0], 2), round(st[1], 2)],
                   "distancia_a_montante_m": round(math.hypot(st[0] - RISER[b["montante"]][0] - DX, st[1] - RISER[b["montante"]][1]), 1),
                   "modulos": [{"id": f"UE-{k:02d}{'abc'[i]}", "modelo": m[2], "punto_terraza": [round(m[0] + 0.45, 2), round(m[1] - 0.45, 2)]} for i, m in enumerate(ms)]})
# ---------- shared trays (E-113): feeders (busway -> board) and outdoor circuits (board -> riser) on one tray network.
# Routes run on the Hanan grid of boards, riser points and busway runs; an edge already used costs SHARE of its length and
# every bend costs BEND, so routes join where they go the same way. Rip-up and reroute until nothing changes.
import heapq
from collections import defaultdict
SHARE, BEND = 0.25, 1.0
bb = ezdxf.readfile(D + "PTA-BLINDOBARRA.dxf"); OX, OY = 0.03, -500.05
runs = []
for e in bb.modelspace().query("LWPOLYLINE"):
    p = [(x + OX, y + OY) for x, y, *_ in e.get_points("xy")]
    if sum(math.dist(a, c) for a, c in zip(p, p[1:])) > 5 and len(p) <= 3: runs.append(p)
assert all(abs(a[1] - c[1]) < 0.01 for p in runs for a, c in zip(p, p[1:])), "busway runs must be horizontal"
RUNS = [(min(a[0] for a in p), max(a[0] for a in p), p[0][1]) for p in runs]   # x0, x1, y
nmod_of = {bid: sum(len(m["modulos"]) for m in ue if m["tablero"] == bid) for bid in boards}
conns = {}
E_RISERS = []   # E-134: electric riser boxes placed so far


def beside_tm(rk, q):
    """The electric riser beside its thermo-mechanical riser: on one of the four sides of the TM symbol, CLEAR from its edge,
    the side nearest the board whose riser box touches no other TM riser and no other electric riser."""
    x0, y0, x1, y1 = TM_BOX[rk]; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; h = RISER_W / 2
    sides = []   # the four sides, centred or slid along the side (the corner positions), nearest first
    for s_ in (0.0, 0.35, -0.35, 0.7, -0.7):
        sides += [((x1 + E_CLEAR + h, cy + s_), s_), ((x0 - E_CLEAR - h, cy + s_), s_), ((cx + s_, y1 + E_CLEAR + h), s_), ((cx + s_, y0 - E_CLEAR - h), s_)]
    box = lambda p: (p[0] - h, p[1] - h, p[0] + h, p[1] + h)
    hit = lambda a, c: a[0] < c[2] + 0.1 and c[0] < a[2] + 0.1 and a[1] < c[3] + 0.1 and c[1] < a[3] + 0.1
    free = [(p, s_) for p, s_ in sides if not any(hit(box(p), TM_BOX[o]) for o in TM_BOX) and not any(hit(box(p), e) for e in E_RISERS)
            and not any(hit(box(p), t_) for t_ in TM_TRAYS)]   # E-134: clear of every TM riser, TM tray and electric riser
    p = min(free or sides, key=lambda t_: abs(t_[0][0] - q[0]) + abs(t_[0][1] - q[1]) + 2 * abs(t_[1]))[0]
    if not free: print("AVISO: montante eléctrica sin lugar libre junto a", rk)
    E_RISERS.append(box(p))
    return p


E_CLEAR = 0.15   # gap between the TM riser symbol and the electric riser tray
for bid, b in boards.items():
    q = (round(b["x_m"], 3), round(b["y_m"], 3)); rk = b["montante"]
    r = beside_tm(rk, q)
    conns["UE " + bid] = dict(kind="ue", board=bid, start=q, end=(round(r[0], 3), round(r[1], 3)), weight=nmod_of[bid])
    conns["ALIM " + bid] = dict(kind="alim", board=bid, start=q, end=None, weight=1)
UIP = {p for ls in UI_LINES.values() for s_ in ls for p in s_}
GRID_MIN = 0.30   # E-115: grid lines closer than this become one (no trays 10 cm apart); the line kept is the one that matters most


def grid(levels):
    """levels: {value: priority (0 boards and trunks and busway, 1 risers, 2 busway ends)} -> (lines, index of every value)."""
    vals = sorted(levels); groups = [[vals[0]]]
    for v in vals[1:]:
        if v - groups[-1][0] < GRID_MIN: groups[-1].append(v)
        else: groups.append([v])
    lines = [min(g, key=lambda v: (levels[v], v)) for g in groups]
    return lines, {v: k for k, g in enumerate(groups) for v in g}


lx, ly = {}, {}
for d_, vals, pr in ((lx, [v for x0, x1, _ in RUNS for v in (round(x0, 3), round(x1, 3))], 2), (ly, [round(y, 3) for *_, y in RUNS], 0),
                     (lx, [c["end"][0] for c in conns.values() if c["end"]], 1), (ly, [c["end"][1] for c in conns.values() if c["end"]], 1),
                     (lx, [c["start"][0] for c in conns.values()] + [p[0] for p in UIP], 0), (ly, [c["start"][1] for c in conns.values()] + [p[1] for p in UIP], 0)):
    for v in vals: d_[v] = min(d_.get(v, 9), pr)
(XS, XI), (YS, YI) = grid(lx), grid(ly)
snap = lambda p: (XS[XI[p[0]]], YS[YI[p[1]]])
UI_LINES = {bid: [(snap(p_), snap(q_)) for p_, q_ in ls if math.dist(snap(p_), snap(q_)) > 1e-3] for bid, ls in UI_LINES.items()}
for bid, ls in UI_LINES.items():
    for p_, q_ in ls: add_tray(p_, q_, w=UIW.get(bid, (300, 65))[0] / 1000, h=UIW.get(bid, (300, 65))[1])


# E-129: each feeder ends on the busway it was assigned (asignacion_blindobarras_v6.py, sum of Ib <= rating). The run is found
# by its grid row index, not by its y value: a busway line merged with a board line 0.3 m away keeps the board's value.
BBRUN = {t: (b_["x_desde_m"], b_["x_hasta_m"], b_["y_proyecto_m"]) for b_ in json.load(open(DAT + "blindobarras-cliente.json", encoding="utf-8"))["blindobarras"] for t in b_["tableros"]}
RUN_OF = {bid: min(RUNS, key=lambda r: abs(r[2] - BBRUN[bid][2]) + abs(r[0] - BBRUN[bid][0]) + abs(r[1] - BBRUN[bid][1])) for bid in boards}
assert all(abs(RUN_OF[b][2] - BBRUN[b][2]) < 0.05 for b in boards), "assigned busway not found in PTA-BLINDOBARRA"


def on_busway(i, j, bid):
    x0, x1, y = RUN_OF[bid]
    return j == YI[round(y, 3)] and x0 - 2e-3 <= XS[i] <= x1 + 2e-3


used = defaultdict(set)   # edge ((i, j), (i2, j2)) sorted -> connection ids


def route(cid):
    c = conns[cid]; s = (XI[c["start"][0]], YI[c["start"][1]])
    goal = (lambda n: n == (XI[c["end"][0]], YI[c["end"][1]])) if c["end"] else (lambda n: on_busway(*n, c["board"]))
    pq = [(0.0, s, None)]; best = {(s, None): 0.0}; prev = {}
    while pq:
        d, n, dr = heapq.heappop(pq)
        if d > best.get((n, dr), 9e9) + 1e-9: continue
        if goal(n):
            path = [n]; st = (n, dr)
            while st in prev: st = prev[st]; path.append(st[0])
            return path[::-1]
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            m = (n[0] + di, n[1] + dj)
            if not (0 <= m[0] < len(XS) and 0 <= m[1] < len(YS)): continue
            e = tuple(sorted((n, m)))
            if e in BLOCK: continue
            L = abs(XS[m[0]] - XS[n[0]]) + abs(YS[m[1]] - YS[n[1]])
            others = used[e] - {cid}
            nd = d + L * (SHARE if others else 1.0) + (BEND if dr is not None and dr != (di, dj) else 0.0)
            if nd < best.get((m, (di, dj)), 9e9) - 1e-9:
                best[(m, (di, dj))] = nd; prev[(m, (di, dj))] = (n, dr); heapq.heappush(pq, (nd, m, (di, dj)))
    raise RuntimeError(f"no route for {cid}")


paths = {}
CLEAR = 0.60   # E-115: feeders and outdoor circuits keep off the indoor trunks: no edge parallel to a trunk closer than this
UI_SEGS = [s_ for ls in UI_LINES.values() for s_ in ls]
BOARD_C = [snap((round(b["x_m"], 3), round(b["y_m"], 3))) for b in boards.values()]


def near_trunk(a, b):
    for p_, q_ in UI_SEGS:
        if abs(a[1] - b[1]) < 1e-9 and abs(p_[1] - q_[1]) < 1e-9 and abs(a[1] - p_[1]) < CLEAR:
            if min(max(a[0], b[0]), max(p_[0], q_[0])) - max(min(a[0], b[0]), min(p_[0], q_[0])) > 1e-3: return True
        if abs(a[0] - b[0]) < 1e-9 and abs(p_[0] - q_[0]) < 1e-9 and abs(a[0] - p_[0]) < CLEAR:
            if min(max(a[1], b[1]), max(p_[1], q_[1])) - max(min(a[1], b[1]), min(p_[1], q_[1])) > 1e-3: return True
        # crossing a trunk across it (only a board centre on the trunk may be touched)
        if abs(a[1] - b[1]) < 1e-9 and abs(p_[0] - q_[0]) < 1e-9:   # horizontal edge, vertical trunk
            X, Y = p_[0], a[1]
            if min(a[0], b[0]) - 0.2 < X < max(a[0], b[0]) + 0.2 and min(p_[1], q_[1]) - 0.2 < Y < max(p_[1], q_[1]) + 0.2 and \
               not any(math.dist((X, Y), bc) < 0.05 for bc in BOARD_C): return True
        if abs(a[0] - b[0]) < 1e-9 and abs(p_[1] - q_[1]) < 1e-9:   # vertical edge, horizontal trunk
            X, Y = a[0], p_[1]
            if min(a[1], b[1]) - 0.2 < Y < max(a[1], b[1]) + 0.2 and min(p_[0], q_[0]) - 0.2 < X < max(p_[0], q_[0]) + 0.2 and \
               not any(math.dist((X, Y), bc) < 0.05 for bc in BOARD_C): return True
    return False


BLOCK = {tuple(sorted(((i, j), (i + di, j + dj)))) for i in range(len(XS)) for j in range(len(YS)) for di, dj in ((1, 0), (0, 1))
         if i + di < len(XS) and j + dj < len(YS) and near_trunk((XS[i], YS[j]), (XS[i + di], YS[j + dj]))}
order = sorted(conns, key=lambda k: -abs(conns[k]["start"][1] - (conns[k]["end"] or conns[k]["start"])[1]))
for it in range(6):
    changed = 0
    for cid in order:
        if cid in paths:
            for e in zip(paths[cid], paths[cid][1:]): used[tuple(sorted(e))].discard(cid)
        p = route(cid); changed += p != paths.get(cid); paths[cid] = p
        for e in zip(p, p[1:]): used[tuple(sorted(e))].add(cid)
    if not changed: break
print("red de bandejas: pasadas", it + 1)
used = {e: s for e, s in used.items() if s}
P = lambda n: (XS[n[0]], YS[n[1]])
# merge collinear edges that carry the same connections into straight tray runs
net = []
for e, s in sorted(used.items()):
    a, b = P(e[0]), P(e[1]); hz = abs(a[1] - b[1]) < 1e-9
    for t in net:
        if t["cids"] == s and t["hz"] == hz and (abs(t["a"][1] - a[1]) < 1e-9 if hz else abs(t["a"][0] - a[0]) < 1e-9) and (t["b"] == a or t["a"] == b):
            t["a"], t["b"] = (t["a"], b) if t["b"] == a else (a, t["b"]); break
    else:
        net.append(dict(a=a, b=b, hz=hz, cids=s))
changed = True
while changed:   # second merge pass (edges came in any order)
    changed = False
    for t in net:
        for u in net:
            if t is not u and t["cids"] == u["cids"] and t["hz"] == u["hz"] and (t["b"] == u["a"] or u["b"] == t["a"]) and \
               (abs(t["a"][1] - u["a"][1]) < 1e-9 if t["hz"] else abs(t["a"][0] - u["a"][0]) < 1e-9):
                t["a"], t["b"] = (t["a"], u["b"]) if t["b"] == u["a"] else (u["a"], t["b"]); net.remove(u); changed = True; break
        if changed: break
SIZE = {(tuple(t["desde"]), tuple(t["hasta"])): (t["ancho_mm"], t["alto_mm"]) for t in SZ["tramos"]}
short = lambda bid: bid[-2:]
for k, t in enumerate(net, 1):
    t["id"] = f"BR-{k:02d}"; t["largo_m"] = round(math.dist(t["a"], t["b"]), 2)
    t["circuitos"] = sum(conns[c]["weight"] for c in t["cids"])
    key = (tuple(round(v, 3) for v in t["a"]), tuple(round(v, 3) for v in t["b"]))
    if SZ["tramos"] and key not in SIZE: print("AVISO: tramo sin tamaño, correr bandejas_v6.py otra vez:", t["id"], key)
    t["ancho_mm"], t["alto_mm"] = SIZE.get(key, (300, 65))
    add_tray(t["a"], t["b"], w=t["ancho_mm"] / 1000, h=t["alto_mm"])
# one label per set of connections, on its longest run
for s in {frozenset(t["cids"]) for t in net}:
    mine = [t for t in net if frozenset(t["cids"]) == s]; t = max(mine, key=lambda t: t["largo_m"])
    if sum(x["largo_m"] for x in mine) < 0.5: continue
    al = sorted(conns[c]["board"] for c in s if conns[c]["kind"] == "alim"); uu = sorted(conns[c]["board"] for c in s if conns[c]["kind"] == "ue")
    ui = sorted(conns[c]["board"] for c in s if conns[c]["kind"] == "ui")
    wtxt = f"BE {t['ancho_mm']}x{t['alto_mm']}"
    if len(s) == 1:
        lines = [f"{wtxt} - ALIMENTACIÓN {al[0]}", f"Desde blindobarra {BBC.get(al[0], '')}"] if al else \
                [f"{wtxt} - CIRCUITOS UE {uu[0]}"] if uu else [f"{wtxt} - CIRCUITOS UI {ui[0]}", "NPT +2.95"]
    else:
        parts = ([f"ALIM. TS-CDM-{'/'.join(short(b) for b in al)}"] if al else []) + ([f"UE TS-CDM-{'/'.join(short(b) for b in uu)}"] if uu else []) + ([f"UI TS-CDM-{'/'.join(short(b) for b in ui)}"] if ui else [])
        lines = [f"{wtxt} COMPARTIDA (un carril c/u)", " + ".join(parts)]
    m_ = ((t["a"][0] + t["b"][0]) / 2, (t["a"][1] + t["b"][1]) / 2); label(bm, m_[0], m_[1], lines, dx=-2.0, dy=-1.5)


def pieces(cid):
    """Tray pieces of one route: length and circuits in the tray (all the connections that share it)."""
    out = []
    for e in zip(paths[cid], paths[cid][1:]):
        s = used[tuple(sorted(e))]; L = math.dist(P(e[0]), P(e[1])); n = sum(conns[c]["weight"] for c in s)
        others = sorted(c for c in s if c != cid)
        if out and out[-1]["circuitos"] == n and out[-1]["comparte_con"] == others: out[-1]["largo_m"] += L
        else: out.append({"largo_m": L, "circuitos": n, "comparte_con": others})
    for o in out: o["largo_m"] = round(o["largo_m"], 2)
    return out


segs_of_path = lambda cid: [[[round(v, 3) for v in P(a)], [round(v, 3) for v in P(b)]] for a, b in zip(paths[cid], paths[cid][1:])]
subidas = []; TSEGS = []   # E-117: terrace runs in ladder tray (no conduits): trunk along the riser arrival, one branch per module
for bid, b in boards.items():
    c = conns["UE " + bid]; r = c["end"]; rk = b["montante"]; bw = RISER[rk][2]
    us = [u for u in ue if u["tablero"] == bid]; nmod = nmod_of[bid]
    rw = RSW.get(bid, (300, 65))
    bm.add_lwpolyline(rect((r[0], r[1] - 0.2), (r[0], r[1] + 0.2), w=rw[0] / 1000), close=True, dxfattribs={"layer": L_FEED})
    riser_mark(cm, *r, L_FEED)
    label(cm, r[0], r[1], [f"MONTANTE ELÉCTRICO {bid} ({nmod} módulos UE) - BE {rw[0]}x{rw[1]} vertical", f"Junto a montante termomecánico {rk} (BPC {bw})", "Sube a terraza - ver lámina 2"])
    R = (r[0] + DX, r[1]); riser_mark(tm, *R, L_FEED)
    label(tm, R[0], R[1], [f"LLEGA MONTANTE ELÉCTRICO {bid}", f"Junto a {rk} ({nmod} módulos)"], dx=-2.0, dy=-1.6)
    Lr = 0; q3 = lambda p: (round(p[0], 3), round(p[1], 3)); R3 = q3(R)
    mods = [q3(m["punto_terraza"]) for u in us for m in u["modulos"]]
    xs_ = sorted({R3[0]} | {U[0] for U in mods})
    for x_a, x_b in zip(xs_, xs_[1:]):   # trunk: width of the riser tray, every module on it
        if x_b - x_a > 1e-3: TSEGS.append(((x_a, R3[1]), (x_b, R3[1]), (rw[0] / 1000, rw[1])))
    for U in mods:
        if abs(U[1] - R3[1]) > 1e-3: TSEGS.append(((U[0], R3[1]), U, (0.30, 65)))   # branch: one module, project minimum 300 mm (E-119)
        Lr = max(Lr, abs(R[0] - U[0]) + abs(R[1] - U[1]))
        tm.add_circle(U, 0.15, dxfattribs={"layer": L_EQPM})
    label(tm, (R3[0] + max(xs_, key=lambda v: abs(v - R3[0]))) / 2, R3[1], [f"BE {rw[0]}x{rw[1]} CON TAPA - CIRCUITOS UE {bid} (terraza)", "Ramales BE 300 con tapa a cada módulo"], dx=1.5, dy=-2.4)
    for u in us:
        x0_ = min(m["punto_terraza"][0] for m in u["modulos"]); y0_ = max(m["punto_terraza"][1] for m in u["modulos"])
        label(tm, x0_, y0_, [f"{u['id']} {u['modelo']} ({bid}, {u['plataforma']})", "LBS a pie de máquina por módulo"], dx=-1.5, dy=1.4)
    pc = pieces("UE " + bid)
    subidas.append({"tablero": bid, "montante_termomecanico": rk, "subida_planta": [round(r[0], 2), round(r[1], 2)], "llegada_terraza": [round(R[0], 2), round(R[1], 2)],
                    "bandeja_planta": segs_of_path("UE " + bid), "bandeja_planta_m": round(sum(p["largo_m"] for p in pc), 2), "tramos": pc,
                    "bandeja_terraza_max_m": round(Lr, 2), "sistemas": [u["id"] for u in us]})
alim = []; taps = defaultdict(int)
for bid, b in boards.items():
    cid = "ALIM " + bid; tap = P(paths[cid][-1]); k_ = taps[tap]; taps[tap] += 1
    x0r, x1r, yr = RUN_OF[bid]
    tx = tap[0] + 0.6 * k_   # boxes side by side when several feeders reach the busway at the same point
    if tx + 0.25 > x1r: tx = tap[0] - 0.6 * k_ - (0.25 if k_ == 0 else 0)   # E-129: never past the end of the busway
    if abs(tap[1] - yr) > 1e-3:   # E-129: the grid line merged with a board line; the box sits on the real busway, tray closes the gap
        add_tray((tap[0], tap[1]), (tap[0], yr), w=0.3); tap = (tap[0], yr)
    bm.add_lwpolyline([(tx - 0.25, tap[1] - 0.2), (tx + 0.25, tap[1] - 0.2), (tx + 0.25, tap[1] + 0.2), (tx - 0.25, tap[1] + 0.2)], close=True, dxfattribs={"layer": L_JBOX})
    label(bm, tx, tap[1], [f"PLUG-IN A BLINDOBARRA {BBC.get(bid, '')}", f"Alimentación {bid}"], dx=1.5, dy=1.2)   # E-121: client busway code
    pc = pieces(cid)
    alim.append({"tablero": bid, "ib_a": b["ib_a"], "caja_derivacion": [round(tx, 2), round(tap[1], 2)], "distancia_directa_m": round(math.dist(tap, conns[cid]["start"]), 2),
                 "bandeja": segs_of_path(cid), "largo_bandeja_m": round(sum(p["largo_m"] for p in pc), 2), "tramos": pc})
red = [{"id": t["id"], "desde": [round(v, 3) for v in t["a"]], "hasta": [round(v, 3) for v in t["b"]], "largo_m": t["largo_m"], "conexiones": sorted(t["cids"]),
        "circuitos": t["circuitos"], "ancho_mm": t["ancho_mm"], "alto_mm": t["alto_mm"]} for t in net]
tot_sep = sum(math.dist(P(a), P(b)) for cid in paths for a, b in zip(paths[cid], paths[cid][1:]))
print("bandeja de alimentación + UE: tramos", len(net), "largo instalado", round(sum(t["largo_m"] for t in net), 1), "m; suma de recorridos", round(tot_sep, 1), "m")

BOARD_BOX = [(b["x_m"] - 0.35, b["y_m"] - 0.35, b["x_m"] + 0.35, b["y_m"] + 0.35) for b in boards.values()]
print("bandeja escalera:", draw_ladders(bm, SEGS, BOARD_BOX))
def union_runs(segs, tol=0.30):
    """E-117: one tray where runs coincide: axes closer than tol become one, collinear runs are merged and cut at every node,
    each piece takes the widest run over it (several boards share the terrace tray, one lane each)."""
    def cluster(vals):
        m, g = {}, None
        for v in sorted(set(vals)):
            if g is None or v - g > tol: g = v
            m[v] = g
        return m
    X = cluster([p[0] for a_, b_, _ in segs for p in (a_, b_)]); Y = cluster([p[1] for a_, b_, _ in segs for p in (a_, b_)])
    segs = [((X[a_[0]], Y[a_[1]]), (X[b_[0]], Y[b_[1]]), w_) for a_, b_, w_ in segs]
    nodes = {p for a_, b_, _ in segs for p in (a_, b_)}
    out = {}
    for hz in (True, False):
        k, o = (1, 0) if hz else (0, 1)
        lines = defaultdict(list)
        for a_, b_, w_ in segs:
            if math.dist(a_, b_) < 1e-6 or (abs(a_[k] - b_[k]) > 1e-9): continue
            lines[a_[k]].append((min(a_[o], b_[o]), max(a_[o], b_[o]), w_))
        for c_, iv in lines.items():
            cuts = sorted({v for lo, hi, _ in iv for v in (lo, hi)} | {p[o] for p in nodes if abs(p[k] - c_) < 1e-9})
            for u0, u1 in zip(cuts, cuts[1:]):
                ws = [w_ for lo, hi, w_ in iv if lo <= u0 + 1e-9 and u1 <= hi + 1e-9]
                if ws:
                    pa, pb = ((u0, c_), (u1, c_)) if hz else ((c_, u0), (c_, u1))
                    out[(pa, pb)] = max(ws)
    return [(a_, b_, w_) for (a_, b_), w_ in out.items()]


TSEGS = [(a_, b_, wh[0], wh[1]) for a_, b_, wh in union_runs(TSEGS)]   # (width, rail) kept together through the union
print("bandeja escalera terraza:", draw_ladders(tm, TSEGS, [], covers=True))
json.dump([[list(a_), list(b_), w_] for a_, b_, w_, _h in TSEGS], open(DAT + "bandejas-segmentos-terraza-v6.json", "w", encoding="utf-8"))
json.dump([[list(a_), list(b_), w_] for a_, b_, w_, _h in SEGS], open(DAT + "bandejas-segmentos-v6.json", "w", encoding="utf-8"))   # check of overlaps
# E-135: parts of the whole tray network with the harness own codes (straights and covers in metres and 3 m sections)
_bom = []
for (code_, name_, unit_), qty in sorted(BOM.items()):
    row = {"codigo": code_, "descripcion": name_, "unidad": unit_, "cantidad": round(qty, 1) if unit_ == "m" else int(qty)}
    if unit_ == "m": row["tramos_3m"] = math.ceil(qty / SECTION_M)
    _bom.append(row)
json.dump({"nota": "E-135: piezas de bandeja escalera de toda la red (planta y terraza), códigos propios del harness de dibujo "
                   "(drawingharness.shared.trays). Rectos y tapas en metros y en tramos de 3 m (sin reserva de compra).",
           "piezas": _bom}, open(DAT + "bandejas-materiales-v6.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("piezas de bandeja:", "; ".join(f"{r['codigo']} {r['cantidad']}{' m' if r['unidad'] == 'm' else ''}" for r in _bom))
for nme, d in docs.items(): d.saveas(D + nme + ".dxf")
json.dump({"nota": "Canalizaciones v6 (E-110), tableros v6: manda el plano, cada plataforma es un sistema. Coordenadas de planta en metros; terraza = planta + 500 m en X. Script mejoras-harness/canalizaciones_v6.py.",
           "interiores": ids, "exteriores": ue, "bandejas_y_bajadas_ui": res, "subidas_terraza": subidas, "alimentadores": alim, "red_bandejas": red},
          open(DAT + "canalizaciones-v6.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for bid in boards:
    r = res.get(bid, {}); sb = [s for s in subidas if s["tablero"] == bid]; a = next((x for x in alim if x["tablero"] == bid), {"largo_bandeja_m": 0})
    print(bid, "| bandeja UI", round(sum(math.dist(*s) for s in r.get("bandejas_ui", [])), 1), "| bajadas", len(r.get("bajadas", [])),
          round(sum(x["largo_m"] for x in r.get("bajadas", [])), 1), "m max", max([x["largo_m"] for x in r.get("bajadas", [])] or [0]),
          "| UE", [(s["montante_termomecanico"], s["bandeja_planta_m"], s["bandeja_terraza_max_m"]) for s in sb], "| alim", a["largo_bandeja_m"], "m")
print("UI", len(ids), "UE", len(ue), "modulos", sum(len(u["modulos"]) for u in ue))
