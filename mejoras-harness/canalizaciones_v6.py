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


# ---------- ladder tray drawing (E-137): every part is a block of the project library 03_datos/bloques-bandeja (own codes,
# plan view in mm, geometry of the catalogue drawings the user gave; built by mejoras-harness/bloques_bandeja_v6.py).
# Straights in 3 m sections (the last one cut to length), elbows, tees, crosses and central reducers as real parts.
from collections import defaultdict
BLK = DAT + "bloques-bandeja/"
sys.path.insert(0, "C:/Users/Daniel A Villena H/Documents/291-harnesses/291-dwg-module/src")   # read only, untouched
from drawingharness.shared.trays import assembly as HA
ASM = HA.rules()   # straight 3 m, shortest cut 0.6 m: full straights from the start, the cut one last, next to the fitting
SECTION_M, RED_M = 3.0, 0.45   # straight section and central reducer lengths (m)
reach = lambda w: w / 2000 + 0.445   # from the centre of an elbow, tee or cross to each end (m), as drawn in the blocks
L_COVER = "291-E-CABL-TRAY-COVR"
for _d in docs.values():
    if not _d.layers.has_entry(L_COVER): _d.layers.add(L_COVER, color=8)
BOM = defaultdict(float)   # (code, name, unit) -> quantity, counted from the blocks inserted
SOLAPES = []   # runs too short for the parts at both ends: the route needs more room there (for the user to optimise)
_NAME = {"C90": "Curva plana 90°", "T": "Unión T", "X": "Unión cruz", "RC": "Reducción central"}
_TP = {"C90": "Tapa de curva plana 90°", "T": "Tapa de unión T", "X": "Tapa de unión cruz"}


def part_name(code):
    k = code.split("-")[2]
    if k == "TP":
        sub = code.split("-")[3]
        return (_TP[sub] if sub in _TP else "Tapa de tramo recto") + f" {code.split('-')[-1]}"
    if k in _NAME: return f"{_NAME[k]} {code.split('-')[3]}" + (f" a {code.split('-R')[-1]}" if k == "RC" else "")
    return f"Tramo recto bandeja escalera {k}"


from drawingharness.shared.trays import views as HV   # E-141 (user): the harness draws the trays: its plan views and its cut


def harness_code(code):
    """Our block code -> the code of the same piece in the harness tray views (library/trays)."""
    m = re.match(r"^BN-ESC-(?:(C90|T|X)-)?(\d+)x(\d+)$", code)
    if m: return f"BN-ESC-{m.group(1) + '-' if m.group(1) else ''}{m.group(2)}x{m.group(3)}-18"
    m = re.match(r"^BN-ESC-RC-(\d+)x(\d+)-R(\d+)$", code)
    if m: return f"BN-ESC-RC-{m.group(1)}x{m.group(2)}-18-R{m.group(3)}"
    m = re.match(r"^BN-ESC-TP-(?:(C90|T|X)-)?(\d+)$", code)
    if m:
        w_ = int(m.group(2)); g_ = 22 if w_ <= 300 else 20
        return {None: f"BN-ESC-TP-{w_}x90", "C90": f"BN-ESC-TC90-{w_}x90-{g_}", "T": f"BN-ESC-TT-{w_}x90-{g_}", "X": f"BN-ESC-TX-{w_}x90-{g_}"}[m.group(1)]
    raise ValueError(code)


_FRAME = {}
def frame_of(code):
    """Where the harness view (lowest corner at the origin) sits in the frame our layout uses for the piece (its port at
    (W/2, 0) for a fitting): the lowest corner of our frame, from the block measured when the piece was first converted."""
    if code not in _FRAME:
        from ezdxf import bbox as _bb
        b_ = _bb.extents(ezdxf.readfile(BLK + code + ".dxf").modelspace())
        _FRAME[code] = (b_.extmin.x, b_.extmin.y)
    return _FRAME[code]


def view_block(doc, name, polylines, at=(0.0, 0.0)):
    b = doc.blocks.new(name)
    for poly in polylines:
        b.add_lwpolyline([(x + at[0], y + at[1]) for x, y in zip(poly[0::2], poly[1::2])], dxfattribs={"layer": "0", "color": 0, "linetype": "BYBLOCK"})


def put(msp, code, local_mm, world, ang, layer, sx=1.0):
    """Insert block `code` so that its local point `local_mm` (mm) lands on `world`, rotated `ang` degrees; sx cuts a straight."""
    doc = msp.doc
    straight = code.count("-") == 2 or (code.startswith("BN-ESC-TP-") and code.count("-") == 3)
    plan = HV.lines(harness_code(code), "plan")   # E-141: the harness plan view of the piece (lowest corner at the origin)
    assert plan, f"the harness has no plan view of {harness_code(code)}"
    if code not in doc.blocks: view_block(doc, code, plan, frame_of(code))
    name = code
    if straight and sx < 0.9995:   # E-141 (user): a cut straight is the same piece shorter, never squeezed (harness views.cut)
        L_mm = round(SECTION_M * sx * 1000); name = f"{code}-L{L_mm}"
        if name not in doc.blocks: view_block(doc, name, HV.cut(plan, L_mm), frame_of(code))
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    lx, ly = local_mm[0] / 1000, local_mm[1] / 1000
    msp.add_blockref(name, (world[0] - (lx * c - ly * s), world[1] - (lx * s + ly * c)),
                     dxfattribs={"layer": layer, "rotation": ang, "xscale": 1 / 1000, "yscale": 1 / 1000, "zscale": 1 / 1000})
    BOM[(code, part_name(code), "m" if straight else "u")] += SECTION_M * sx if straight else 1


def draw_ladders(msp, segs, terminals, covers=False):
    """Tray network from blocks: a fitting on every corner, tee and cross node, reducers where the width drops, straights between.
    `terminals` are boxes (x0, y0, x1, y1) where runs just end (boards): no tee or cross there."""
    q = lambda p: (round(p[0], 3), round(p[1], 3))
    segs = [(q(a), q(b), w, (x[0] if x else 65)) for a, b, w, *x in segs if math.dist(a, b) > 1e-3]
    pts = {p for a, b, *_ in segs for p in (a, b)}
    split = []   # cut a run where another one ends on it, so every junction is a node
    for a, b, w, h in segs:
        hz = abs(a[1] - b[1]) < 1e-6
        inside = (lambda p: abs(p[1] - a[1]) < 1e-6 and min(a[0], b[0]) + 1e-3 < p[0] < max(a[0], b[0]) - 1e-3) if hz else \
                 (lambda p: abs(p[0] - a[0]) < 1e-6 and min(a[1], b[1]) + 1e-3 < p[1] < max(a[1], b[1]) - 1e-3)
        chain = [a] + sorted({p for p in pts if inside(p)}, key=lambda p: math.dist(a, p)) + [b]
        split += [(u, v, w, h) for u, v in zip(chain, chain[1:])]
    edges, rail = {}, {}
    for a, b, w, h in split:   # the same stretch drawn twice keeps its widest tray with its own rail
        k = tuple(sorted((a, b)))
        if (w, h) > (edges.get(k, 0), rail.get(k, 0)): edges[k], rail[k] = w, h
    term = lambda p: any(x0 - 1e-3 <= p[0] <= x1 + 1e-3 and y0 - 1e-3 <= p[1] <= y1 + 1e-3 for x0, y0, x1, y1 in terminals)
    # E-138: a run too short for a reducer between the parts at its ends takes the width (and rail) of the wider part, so the
    # reducer moves to the next longer run
    def is_fit(n, nb):
        if len(nb) >= 3: return not term(n)
        if len(nb) == 2:
            (p1, _), (p2, _) = nb
            return abs((p1[0] - n[0]) * (p2[0] - n[0]) + (p1[1] - n[1]) * (p2[1] - n[1])) < 1e-6
        return False
    for _ in range(6):
        nbs = defaultdict(list)
        for (a, b), w in edges.items(): nbs[a].append((b, w)); nbs[b].append((a, w))
        grown = False
        for (a, b), w in list(edges.items()):
            ends = [n for n in (a, b) if is_fit(n, nbs[n])]
            need = sum(reach(max(w2 for _, w2 in nbs[n]) * 1000) for n in ends)
            wide = max((max(w2 for _, w2 in nbs[n]) for n in ends), default=w)   # only a fitting passes its width on
            if wide > w + 1e-6 and math.dist(a, b) < need + RED_M:
                k = tuple(sorted((a, b))); edges[k] = wide
                rail[k] = max([rail[k]] + [rail[tuple(sorted((n, m)))] for n in (a, b) for m, w2 in nbs[n] if abs(w2 - wide) < 1e-6])
                grown = True
        if not grown: break
    # E-142: a width change in line closer to a fitting than the fitting's own arm would put the reducer inside the fitting:
    # the two stretches become one run of the narrower width, and the reducer goes at the end of the fitting's arm
    for _ in range(20):
        nbs = defaultdict(list)
        for (a, b), w in edges.items(): nbs[a].append((b, w)); nbs[b].append((a, w))
        merged = False
        for n, nb in nbs.items():
            if len(nb) != 2 or term(n) or abs(nb[0][1] - nb[1][1]) < 1e-6 or is_fit(n, nb): continue
            (m1, w1), (m2, w2) = sorted(nb, key=lambda x: -x[1])
            if is_fit(m1, nbs[m1]) and math.dist(n, m1) < reach(max(w_ for _, w_ in nbs[m1]) * 1000) + RED_M - 1e-6:
                k1, k2 = tuple(sorted((n, m1))), tuple(sorted((n, m2)))
                h_ = max(rail[k1], rail[k2]); del edges[k1], edges[k2]
                k = tuple(sorted((m1, m2))); edges[k], rail[k] = w2, h_; merged = True; break
        if not merged: break
    adj = defaultdict(list)
    for (a, b), w in edges.items(): adj[a].append((b, round(w * 1000))); adj[b].append((a, round(w * 1000)))
    R = lambda a, b: rail[tuple(sorted((a, b)))]
    unit = lambda a, b: ((b[0] - a[0]) / math.dist(a, b), (b[1] - a[1]) / math.dist(a, b))
    deg = lambda u: math.degrees(math.atan2(u[1], u[0]))
    trims = defaultdict(float)   # (node, neighbour): length of that edge taken by parts at the node
    counts = defaultdict(int)

    def reducer(big, small, h, at, u):   # wide end on `at`, narrow end RED_M further along u
        put(msp, f"BN-ESC-RC-{big}x{h}-R{small}", (big / 2, 0), at, deg(u) - 90, L_TRAY); counts["reducciones"] += 1

    for n, nb in adj.items():
        dirs = [unit(n, m) for m, _ in nb]
        wf = max(w for _, w in nb); h = max(R(n, m) for m, _ in nb); ctr = (wf / 2, wf / 2 + 445)
        fit = None
        if len(nb) >= 3 and not term(n):
            if len(nb) == 4: fit, ang = "X", 0.0
            else:
                br = next(d for d in dirs if not any(abs(d[0] + e[0]) + abs(d[1] + e[1]) < 1e-6 for e in dirs))
                fit, ang = "T", deg(br)   # the branch is local +x
        elif len(nb) == 2 and abs(dirs[0][0] * dirs[1][0] + dirs[0][1] * dirs[1][1]) < 1e-6:   # a corner
            fit = "C90"
            for da, db in ((dirs[0], dirs[1]), (dirs[1], dirs[0])):   # local -y goes to da, local +x to db
                ang = deg(db); c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
                if abs(s - da[0]) < 1e-6 and abs(-c - da[1]) < 1e-6: break
        if fit:
            put(msp, f"BN-ESC-{fit}-{wf}x{h}", ctr, n, ang, L_TRAY); counts[fit] += 1
            if covers: put(msp, f"BN-ESC-TP-{fit}-{wf}", ctr, n, ang, L_COVER)
            for (m, w), u in zip(nb, dirs):
                trims[(n, m)] = reach(wf)
                if w < wf:   # a narrower run leaves the fitting through a reducer
                    reducer(wf, w, h, (n[0] + u[0] * reach(wf), n[1] + u[1] * reach(wf)), u); trims[(n, m)] += RED_M
        elif len(nb) >= 3:   # E-138: at a board the side runs stop at the edge of the run passing through, no crossing
            for (m, w), u in zip(nb, dirs):
                through = [w2 for (m2, w2), u2 in zip(nb, dirs) if abs(u2[0] * u[0] + u2[1] * u[1]) < 1e-6]
                if len(through) == 2: trims[(n, m)] = max(through) / 2000
        elif len(nb) == 2 and not term(n) and nb[0][1] != nb[1][1]:   # two widths in line: reducer at the node
            (m1, w1), (m2, w2) = sorted(nb, key=lambda x: -x[1])
            reducer(w1, w2, max(R(n, m1), R(n, m2)), n, unit(n, m2)); trims[(n, m2)] = RED_M
    passes = lambda n, w, h: len(adj[n]) == 2 and all(w2 == w for _, w2 in adj[n]) and len({R(n, m) for m, _ in adj[n]}) == 1 \
        and abs(abs(sum(unit(n, m)[0] for m, _ in adj[n])) + abs(sum(unit(n, m)[1] for m, _ in adj[n]))) < 1e-6
    done = set()
    for (a, b), w_ in sorted(edges.items()):
        if (a, b) in done: continue
        w, h = round(w_ * 1000), rail[(a, b)]
        path = [a, b]; done.add((a, b))
        for end in (0, 1):   # grow the straight run through nodes where the same tray just continues
            while True:
                n = path[-1] if end else path[0]; prev = path[-2] if end else path[1]
                if not passes(n, w, h): break
                m = next(m for m, _ in adj[n] if m != prev); k = tuple(sorted((n, m)))
                if k in done: break
                done.add(k); path = path + [m] if end else [m] + path
        a, b = path[0], path[-1]; u = unit(a, b); L = math.dist(a, b)
        t0, t1 = trims[(a, path[1])], trims[(b, path[-2])]
        if L - t0 - t1 < -0.02:
            counts["solapes"] += 1
            SOLAPES.append({"plano": "terraza" if covers else "planta", "desde": list(a), "hasta": list(b), "ancho_mm": w,
                            "falta_m": round(t0 + t1 - L, 2)})
        run = L - t0 - t1
        if run < 0.02: continue
        counts["tramos"] += 1
        t = 0.0
        for piece in HA.lengths(run, ASM["straight_m"], ASM["shortest_cut_m"]):   # E-139: the harness rule (CHG-050)
            p = (a[0] + u[0] * (t0 + t), a[1] + u[1] * (t0 + t))
            put(msp, f"BN-ESC-{w}x{h}", (0, w / 2), p, deg(u), L_TRAY, piece / SECTION_M)
            if covers: put(msp, f"BN-ESC-TP-{w}", (0, w / 2), p, deg(u), L_COVER, piece / SECTION_M)
            t += piece
    return dict(counts)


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
UI_GEO = {}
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
    UI_GEO[bid] = (horiz, a, c, k_, (bx, by), (x0, y0, x1, y1), us)   # drops drawn once the trunk line is final (E-142)
    res[bid] = r
    for u in us:
        p = tuple(u["punto"]); cm.add_circle(p, 0.08, dxfattribs={"layer": L_CABL})
        label(cm, p[0], p[1], [f"{u['id']} {u['rotulo_dwg']} ({u['plataforma']})", "NPT +4.65"], dx=-1.2, dy=0.9)

# ---------- outdoor: systems of each riser (as many as its copper pipes), modules, tray board -> riser, conduits
tt = ezdxf.readfile(D + "BASE-TECHO.dxf").modelspace()
# E-140 (user): the roof already has perforated trays of another system under the unit rows (BASE-TECHO, layer
# ES-E-LV-CMS-W-AE-1PH). A ladder of ours never runs on top of one: the run moves beside it, parallel, on the side of the
# riser line (the shorter spine), with a small clearance between the two trays.
from ezdxf import bbox as _bbox
EX_LAYER, EX_GAP = "ES-E-LV-CMS-W-AE-1PH", 0.05
EXIST = []
EX_BLOCKS = re.compile(r"^(Montante_Perforada_\d+|T\d{3}|RED\d{3}-\d{3})$")   # the same system's risers, tees and reducers on the base layer
for e in tt.query("INSERT"):
    if e.dxf.layer != EX_LAYER and not EX_BLOCKS.match(e.dxf.name): continue
    b_ = _bbox.extents([e])
    if b_.has_data: EXIST.append((b_.extmin.x, b_.extmin.y, b_.extmax.x, b_.extmax.y))
# E-140: the roof plan draws each thermo-mechanical riser again, but not exactly 500 m to the right of the floor one (up to
# 0.4 m off). The electric riser keeps on the roof the same place beside its TM riser that it has on the floor.
from ezdxf import bbox as _bbox0
_roof_tm = []
for e in tt.query("INSERT"):
    if e.dxf.name.startswith("Montante_Perforada"):
        b_ = _bbox0.extents([e]); _roof_tm.append((((b_.extmin.x + b_.extmax.x) / 2, (b_.extmin.y + b_.extmax.y) / 2), round(300 * abs(e.dxf.xscale))))
ROOF_SHIFT = {}
for rk_, (cx_, cy_, w_r) in RISER.items():
    c_, d_ = min(((c, math.dist(c, (cx_ + DX, cy_))) for c, w in _roof_tm if w == w_r), key=lambda t: t[1], default=(None, 9))
    ROOF_SHIFT[rk_] = (c_[0] - cx_ - DX, c_[1] - cy_) if c_ and d_ < 1.0 else (0.0, 0.0)
print("terraza: corrimiento de cada montante TM en la planta de techo", {k: tuple(round(v, 2) for v in t) for k, t in ROOF_SHIFT.items()})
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
FIT_MIN, FIT_PEN = 1.35, 4.0   # E-138: a turn onto a run shorter than two real fittings (tee or bend 300/450) costs extra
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


def beside_tm(rk, q, bid=None):
    """The electric riser beside its thermo-mechanical riser: on one of the four sides of the TM symbol, CLEAR from its edge,
    the side nearest the board whose riser box touches no other TM riser and no other electric riser."""
    x0, y0, x1, y1 = TM_BOX[rk]; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; h = RISER_W / 2
    sides = []   # the four sides, centred or slid along the side (the corner positions), nearest first
    for s_ in (0.0, 0.35, -0.35, 0.7, -0.7):
        sides += [((x1 + E_CLEAR + h, cy + s_), s_), ((x0 - E_CLEAR - h, cy + s_), s_), ((cx + s_, y1 + E_CLEAR + h), s_), ((cx + s_, y0 - E_CLEAR - h), s_)]
    box = lambda p: (p[0] - h, p[1] - h, p[0] + h, p[1] + h)
    roof_box = lambda p, k: box((p[0] + DX + ROOF_SHIFT[k][0], p[1] + ROOF_SHIFT[k][1]))
    hit = lambda a, c: a[0] < c[2] + 0.1 and c[0] < a[2] + 0.1 and a[1] < c[3] + 0.1 and c[1] < a[3] + 0.1
    free = [(p, s_) for p, s_ in sides if not any(hit(box(p), TM_BOX[o]) for o in TM_BOX) and not any(hit(box(p), e) for e in E_RISERS)
            and not any(hit(box(p), t_) for t_ in TM_TRAYS)
            and not any(hit(roof_box(p, rk), t_) for t_ in EXIST)]   # E-134: clear of every TM riser, TM tray and electric riser;
    # E-140: and, on the roof, clear of the perforated trays leaving the TM riser there (they may leave on another side)
    def aligned(p):   # E-138: on the axis of a nearby electric riser, so both terrace trunks share one tray
        return any(math.dist(p, ((e[0] + e[2]) / 2, (e[1] + e[3]) / 2)) < 4.0 and
                   (abs(p[1] - (e[1] + e[3]) / 2) < 1e-3 or abs(p[0] - (e[0] + e[2]) / 2) < 1e-3) for e in E_RISERS)
    um = [m["punto_terraza"] for u in ue if u["tablero"] == bid for m in u["modulos"]]
    def near_bus(p):   # E-140: a riser under the plug-in boxes tangles its tray with the feeders' (two fittings need 1.5 m)
        return any(x0_ - 1.5 < p[0] < x1_ + 1.5 and abs(p[1] - yb_) < 1.5 for x0_, x1_, yb_ in RUNS)
    def inner(p):   # E-140 (user, solucion-2.png): on the roof, the side of the TM riser that faces the units, inside its trays
        if not um: return False
        C = (sum(v[0] for v in um) / len(um), sum(v[1] for v in um) / len(um)); T = (cx + DX + ROOF_SHIFT[rk][0], cy + ROOF_SHIFT[rk][1])
        P_ = (p[0] + DX + ROOF_SHIFT[rk][0], p[1] + ROOF_SHIFT[rk][1]); a_, b_ = (P_[0] - T[0], P_[1] - T[1]), (C[0] - T[0], C[1] - T[1])
        return a_[0] * b_[0] + a_[1] * b_[1] > 0 and abs(a_[0] * b_[1] - a_[1] * b_[0]) / (math.hypot(*a_) * math.hypot(*b_) + 1e-9) < 0.8
    p = min(free or sides, key=lambda t_: abs(t_[0][0] - q[0]) + abs(t_[0][1] - q[1]) + 2 * abs(t_[1]) - (3.0 if aligned(t_[0]) else 0)
            - (6.0 if inner(t_[0]) else 0) + (8.0 if near_bus(t_[0]) else 0))[0]
    if not free: print("AVISO: montante eléctrica sin lugar libre junto a", rk)
    E_RISERS.append(box(p))
    return p


E_CLEAR = 0.15   # gap between the TM riser symbol and the electric riser tray
for bid, b in boards.items():
    q = (round(b["x_m"], 3), round(b["y_m"], 3)); rk = b["montante"]
    r = beside_tm(rk, q, bid)
    conns["UE " + bid] = dict(kind="ue", board=bid, start=q, end=(round(r[0], 3), round(r[1], 3)), weight=nmod_of[bid])
    conns["ALIM " + bid] = dict(kind="alim", board=bid, start=q, end=None, weight=1)
# E-142 (user): "en la plataforma del cdm-01 tienes 2 bandejas en paralelo, podrias solucionarlo solo con 1 bandeja recta y
# la t". When the riser of the board stands on the platform, off the indoor trunk line by less than UI_JOIN, the indoor trunk
# moves onto the riser line: one straight carries feeder, outdoor and indoor circuits, and the board joins it with one tee.
UI_JOIN = 1.0
JOINED_LINES = []
# E-142 (user): "verifica que no choque con la bandeja de tm ni con la escalera". Obstacles of the floor: the existing TM
# trays and the access ladders of the platforms (BASE-PLANTA blocks named ladder / escalera). The shared line is put where
# it keeps the most clearance from them (the riser moves with it, by a few centimetres, while it stays clear of the TM riser).
FLOOR_OBST, ACCESS = [], []
for e in ezdxf.readfile(D + "BASE-PLANTA.dxf").modelspace().query("INSERT"):
    acc = re.search(r"(?i)ladder|escalera|escala\b", e.dxf.name)
    if e.dxf.layer != EX_LAYER and not EX_BLOCKS.match(e.dxf.name) and not acc: continue
    b_ = _bbox.extents([e])
    if b_.has_data and b_.size.x < 60 and b_.size.y < 60:
        FLOOR_OBST.append((b_.extmin.x, b_.extmin.y, b_.extmax.x, b_.extmax.y))
        if acc: ACCESS.append(FLOOR_OBST[-1])
SHARED_HALF, FEED_HALF = 0.225, 0.15   # half width of the shared straight on the platform (up to 450) and of the feeder alone


def band_clear(v, horiz, lo, hi, half):
    """Smallest gap between the band of a straight on line v, from lo to hi along it, `half` wide each side, and the floor
    obstacles beside it (negative when it lies on one)."""
    g = 9.0
    for q in FLOOR_OBST:
        a0, a1, b0, b1 = (q[0], q[2], q[1], q[3]) if horiz else (q[1], q[3], q[0], q[2])   # along, across
        if a1 <= lo or a0 >= hi: continue
        g = min(g, max(b0 - (v + half), (v - half) - b1))
    return g


# E-143 (user): "la idea es pasar la mayoria de bandejas por debajo de las unidades, y por debajo de la plataforma, sin
# chocar con la escalera ni con las bandejas de TM". The user drew those routes by hand in PTA-BANDEJAS; they are kept as
# data (03_datos/trazado-usuario.json). Each line is moved only as much as needed to keep EX_GAP from the TM trays and the
# access ladders (its band and the corner fittings where two of them meet). The floor router prefers them (cheaper per
# metre) and the indoor trunk of each of their boards lies on them, so feeder, outdoor and indoor circuits share one tray.
_UD = json.load(open(DAT + "trazado-usuario.json", encoding="utf-8")) if os.path.exists(DAT + "trazado-usuario.json") else {}
USER_LINES, USER_PLUG = _UD.get("lineas", []), _UD.get("enchufes", {})
FIT_ARM = 0.445   # from the edge of the tray to the end of a fitting arm


def _box_gap(r):
    """Smallest gap between box r and the floor obstacles it is near (negative when it lies on one)."""
    g = 9.0
    for q in FLOOR_OBST:
        dx_ = max(q[0] - r[2], r[0] - q[2]); dy_ = max(q[1] - r[3], r[1] - q[3])
        if dx_ < 0 and dy_ < 0: g = min(g, max(dx_, dy_))
        elif dx_ < 0 or dy_ < 0: g = min(g, max(dx_, dy_))
    return g


def _corner_box(ln, other, at_end):
    """The box of the elbow where line `ln` meets line `other` (one along x, the other along y)."""
    h = max(ln["ancho_max_m"], other["ancho_max_m"]) / 2
    cx, cy = (other["valor"], ln["valor"]) if ln["eje"] == "y" else (ln["valor"], other["valor"])
    sx = 1 if (ln["hasta"] if ln["eje"] == "y" else other["hasta"]) > cx + 1e-6 and ln["eje"] == "y" and not at_end else None
    # arms: along each line, toward its far end
    ax = 1 if ((ln if ln["eje"] == "y" else other)["desde"] + (ln if ln["eje"] == "y" else other)["hasta"]) / 2 > cx else -1
    ay = 1 if ((ln if ln["eje"] == "x" else other)["desde"] + (ln if ln["eje"] == "x" else other)["hasta"]) / 2 > cy else -1
    xs = (cx - h, cx + h + FIT_ARM) if ax > 0 else (cx - h - FIT_ARM, cx + h)
    ys = (cy - h, cy + h + FIT_ARM) if ay > 0 else (cy - h - FIT_ARM, cy + h)
    return (xs[0], ys[0], xs[1], ys[1])


def _meets(l1, l2):
    if l1["eje"] == l2["eje"]: return False
    h_, v_ = (l1, l2) if l1["eje"] == "y" else (l2, l1)
    return min(h_["desde"], h_["hasta"]) - 0.05 <= v_["valor"] <= max(h_["desde"], h_["hasta"]) + 0.05 and \
        min(v_["desde"], v_["hasta"]) - 0.05 <= h_["valor"] <= max(v_["desde"], v_["hasta"]) + 0.05


def _line_ok(ln, v):
    lo, hi = sorted((ln["desde"], ln["hasta"]))
    return band_clear(v, ln["eje"] == "y", lo, hi, ln["ancho_max_m"] / 2) >= EX_GAP - 1e-6


for ln in USER_LINES:   # the band of each line clear of TM trays and ladders, by the smallest move
    v0 = ln["valor"]; ln["valor_usuario"] = v0
    ok = [v0 + k * 0.005 for k in sorted(range(-120, 121), key=abs) if _line_ok(ln, v0 + k * 0.005)]
    ln["valor"] = round(ok[0], 3) if ok else v0
for _ in range(4):   # the elbows where two lines meet clear as well: both lines may move, the smallest total move wins
    moved = False
    for l1 in USER_LINES:
        for l2 in USER_LINES:
            if l1 is l2 or not _meets(l1, l2) or _box_gap(_corner_box(l1, l2, False)) >= EX_GAP - 1e-6: continue
            v1, v2 = l1["valor"], l2["valor"]; best = None
            steps = sorted(range(-60, 61), key=abs)
            ok1 = [k for k in steps if _line_ok(l1, v1 + k * 0.01)]; ok2 = [k for k in steps if _line_ok(l2, v2 + k * 0.01)]
            for k1 in ok1:
                if best and abs(k1) >= best[0]: break
                l1["valor"] = v1 + k1 * 0.01
                for k2 in ok2:
                    if best and abs(k1) + abs(k2) >= best[0]: break
                    l2["valor"] = v2 + k2 * 0.01
                    if _box_gap(_corner_box(l1, l2, False)) >= EX_GAP - 1e-6:
                        best = (abs(k1) + abs(k2), k1, k2); break
            l1["valor"], l2["valor"] = v1, v2
            if best:
                l1["valor"], l2["valor"] = round(v1 + best[1] * 0.01, 3), round(v2 + best[2] * 0.01, 3); moved = True
    if not moved: break
for ln in USER_LINES:
    if abs(ln["valor"] - ln["valor_usuario"]) > 1e-3:
        print(f"trazado del usuario {ln['id']} ({', '.join(ln['tableros'])}): corrido {(ln['valor'] - ln['valor_usuario']) * 100:+.1f} cm "
              f"para no pisar bandejas TM ni escaleras ({ln['eje']} = {ln['valor']:.3f})")
for l1 in USER_LINES:   # lines that meet end on each other exactly (no gaps between pieces)
    for l2 in USER_LINES:
        if l1 is not l2 and _meets(l1, l2):
            i_ = min(("desde", "hasta"), key=lambda k: abs(l1[k] - l2["valor"]))
            l1[i_] = l2["valor"]


def user_line_of(bid, horiz):
    """The hand-drawn line of a board along the trunk axis, if any."""
    for ln in USER_LINES:
        if bid in ln["tableros"] and (ln["eje"] == "y") == horiz: return ln
    return None


for bid, (horiz, a, c, k_, bq, (x0, y0, x1, y1), us) in list(UI_GEO.items()):
    e_ = conns["UE " + bid]["end"]; ev = e_[1] if horiz else e_[0]; tv = a[1] if horiz else a[0]
    ul = user_line_of(bid, horiz)
    if ul:   # E-143: the indoor trunk lies on the hand-drawn line, along the units
        v = ul["valor"]
        lo_, hi_ = sorted((ul["desde"], ul["hasta"]))   # the trunk stays within the drawn line (the far units get a longer drop)
        cl_ = lambda t: min(max(t, lo_), hi_)
        a, c, k_ = ((cl_(a[0]), v), (cl_(c[0]), v), (k_[0], v)) if horiz else ((v, cl_(a[1])), (v, cl_(c[1])), (v, k_[1]))
        print(f"{bid}: troncal UI sobre el trazado del usuario {ul['id']} ({'y' if horiz else 'x'} = {v:.3f})")
    elif abs(ev - tv) < UI_JOIN and ((y0 if horiz else x0) + W / 2 <= ev <= (y1 if horiz else x1) - W / 2):
        bus_ = next(b_["y_proyecto_m"] for b_ in json.load(open(DAT + "blindobarras-cliente.json", encoding="utf-8"))["blindobarras"] if bid in b_["tableros"]); kb = bq[0] if horiz else bq[1]; er = e_[0] if horiz else e_[1]
        span_sh = (min(er, kb, a[0] if horiz else a[1]), max(er, kb, c[0] if horiz else c[1]))
        tee_ = SHARED_HALF + 0.445 + RED_M   # the tee arm and the reducer below the board are still the wide tray
        span_sh = (min(span_sh[0], kb - tee_), span_sh[1]) if bus_ < kb else (span_sh[0], max(span_sh[1], kb + tee_))
        span_fd = (min(kb, bus_), max(kb, bus_)) if not horiz else (kb, kb)
        rw = RSW.get(bid, (300, 65))[0] / 1000 / 2
        def ok_riser(v):
            p_ = (e_[0], v) if horiz else (v, e_[1]); bx_ = (p_[0] - rw, p_[1] - rw, p_[0] + rw, p_[1] + rw)
            return not any(bx_[0] < t_[2] + 0.1 and t_[0] < bx_[2] + 0.1 and bx_[1] < t_[3] + 0.1 and t_[1] < bx_[3] + 0.1
                           for t_ in list(TM_BOX.values()) + TM_TRAYS + FLOOR_OBST)
        cands = [round(ev + k * 0.005, 3) for k in range(-30, 31)]
        score = lambda v: min(band_clear(v, horiz, *span_sh, SHARED_HALF),
                              band_clear(v, horiz, *span_fd, FEED_HALF) if span_fd[1] > span_fd[0] else 9.0)
        v = max([v for v in cands if ok_riser(v)] or [ev], key=lambda v: (round(min(score(v), 0.10), 3), -abs(v - ev)))
        if v != ev:
            conns["UE " + bid]["end"] = (e_[0], v) if horiz else (v, e_[1])
            print(f"{bid}: montante corrida {abs(v - ev) * 100:.1f} cm para dejar paso libre (holgura {score(v) * 100:.0f} cm)")
        a, c, k_ = ((a[0], v), (c[0], v), (k_[0], v)) if horiz else ((v, a[1]), (v, c[1]), (v, k_[1])); JOINED_LINES.append(v)
        print(f"{bid}: troncal UI sobre la línea de la montante ({'y' if horiz else 'x'} = {v:.3f}), holgura a TM y escaleras {score(v) * 100:.0f} cm")
    UI_LINES[bid] = [s_ for s_ in ((bq, k_), (k_, a), (k_, c)) if math.dist(*s_) > 1e-3]
    uw = UIW.get(bid, (300, 65)); r = res[bid]
    r["bandejas_ui"].append([list(a), list(c)])
    label(bm, (a[0] + c[0]) / 2, (a[1] + c[1]) / 2, [f"BE {uw[0]}x{uw[1]} - CIRCUITOS UI {bid}", "NPT +4.20"], dx=2.0, dy=1.2)
    for u in us:
        p = tuple(u["punto"])
        s_ = (p[0], a[1] - W / 2 if p[1] < a[1] else a[1] + W / 2) if horiz else (a[0] - W / 2 if p[0] < a[0] else a[0] + W / 2, p[1])
        cm.add_lwpolyline([s_, p], dxfattribs={"layer": L_CNDT}); r["bajadas"].append({"unidad": u["id"], "desde": [round(v, 3) for v in s_], "hasta": list(p), "largo_m": round(math.dist(s_, p), 2)})
UIP = {p for ls in UI_LINES.values() for s_ in ls for p in s_}
EXACT_LINES = {round(ln["valor"], 3) for ln in USER_LINES} | {round(v, 3) for v in JOINED_LINES}   # E-143
BOARD_VALS = {round(v, 3) for b_ in boards.values() for v in (b_["x_m"], b_["y_m"])}
GRID_MIN = 0.30   # E-115: grid lines closer than this become one (no trays 10 cm apart); the line kept is the one that matters most


BUS_SLIDE = 1.20   # E-138: a plug-in box slides along its busway, so a busway end line this close to another line joins it


def grid(levels):
    """levels: {value: priority (0 boards and trunks and busway, 1 risers, 2 busway ends)} -> (lines, index of every value).
    E-138: a busway end closer than BUS_SLIDE to another line joins that line (the plug-in box slides along the busway), so no
    tray line runs a few decimetres beside another one only to reach a busway end."""
    fixed = sorted(v for v, p in levels.items() if p < 2)
    slide = {v for v, p in levels.items() if p == 2 and fixed and min(abs(u - v) for u in fixed) < BUS_SLIDE}
    vals = sorted(v for v in levels if v not in slide); groups = [[vals[0]]]
    for v in vals[1:]:
        if v - groups[-1][0] < GRID_MIN: groups[-1].append(v)
        else: groups.append([v])
    # E-143: the exact lines (hand-drawn lines, trunks placed for clearance) never merge with each other: a group holding
    # several of them splits, and every other value joins the nearest exact line of its group
    split = []
    for g in groups:
        ex_ = sorted(v for v in g if v in EXACT_LINES)
        if ex_:   # a board next to an exact line keeps its own line too (its stub, its trays where it is)
            ex_ = sorted(set(ex_) | {v for v in g if v in BOARD_VALS and min(abs(v - e) for e in ex_) > 0.10})
        if len(ex_) < 2: split.append(g); continue
        parts = {e: [e] for e in ex_}
        for v in g:
            if v not in parts: parts[min(ex_, key=lambda e: abs(e - v))].append(v)
        split += [parts[e] for e in ex_]
    groups = split
    lines = []
    for g in groups:
        rep = next((v for v in g if v in EXACT_LINES), None)
        if rep is None and any(abs(v - e) <= GRID_MIN for v in g for e in EXACT_LINES): rep = next((v for v in g if v in BOARD_VALS), None)
        lines.append(rep if rep is not None else min(g, key=lambda v: (levels[v], v)))
    idx = {v: k for k, g in enumerate(groups) for v in g}
    for v in slide: idx[v] = min(range(len(lines)), key=lambda k: abs(lines[k] - v))
    return lines, idx


lx, ly = {}, {}
for d_, vals, pr in ((lx, [v for x0, x1, _ in RUNS for v in (round(x0, 3), round(x1, 3))], 2), (ly, [round(y, 3) for *_, y in RUNS], 0),
                     (lx, [c["end"][0] for c in conns.values() if c["end"]], 1), (ly, [c["end"][1] for c in conns.values() if c["end"]], 1),
                     (lx, [c["start"][0] for c in conns.values()] + [p[0] for p in UIP], 0), (ly, [c["start"][1] for c in conns.values()] + [p[1] for p in UIP], 0)):
    for v in vals: d_[v] = min(d_.get(v, 9), pr)
for v in USER_PLUG.values(): lx[round(v, 3)] = 0   # E-143: the plug-in the user drew
for ln in USER_LINES:   # E-143: the hand-drawn lines are grid lines of the first rank, and so are their ends
    (ly if ln["eje"] == "y" else lx)[round(ln["valor"], 3)] = 0
    for t in (ln["desde"], ln["hasta"]): (lx if ln["eje"] == "y" else ly).setdefault(round(t, 3), 1)
# E-140 (user): on the floor too, our trays never lie on the existing perforated (TM) trays of BASE-PLANTA. Grid lines are
# added just beside each existing piece (so a tray can run along it), an edge whose tray band would lie on one is blocked,
# and an edge that crosses a long existing straight square, from side to side, costs extra (passed at another level).
PL_EX = []
for e in ezdxf.readfile(D + "BASE-PLANTA.dxf").modelspace().query("INSERT"):
    if e.dxf.layer != EX_LAYER and not EX_BLOCKS.match(e.dxf.name): continue
    b_ = _bbox.extents([e])
    if b_.has_data and b_.size.x < 60 and b_.size.y < 60: PL_EX.append((b_.extmin.x, b_.extmin.y, b_.extmax.x, b_.extmax.y))
PL_EX += ACCESS   # E-142: no tray over the access ladder of a platform
PL_HALF, PL_CROSS = 0.20, 2.0   # half band of our tray kept clear (up to 400 mm wide); cost of one square crossing
PL_NEAR = 0.80   # a line beside an existing tray is added only where no grid line stands this close (no twin trays)
fx0, fy0 = [v for v, p_ in lx.items() if p_ < 1.5], [v for v, p_ in ly.items() if p_ < 1.5]
for b_ in PL_EX:
    for v in (b_[0] - EX_GAP - PL_HALF, b_[2] + EX_GAP + PL_HALF):
        if all(abs(v - u) >= PL_NEAR for u in fx0): lx[round(v, 3)] = min(lx.get(round(v, 3), 9), 1.5)
    for v in (b_[1] - EX_GAP - PL_HALF, b_[3] + EX_GAP + PL_HALF):
        if all(abs(v - u) >= PL_NEAR for u in fy0): ly[round(v, 3)] = min(ly.get(round(v, 3), 9), 1.5)
(XS, XI), (YS, YI) = grid(lx), grid(ly)


def ex_edge(a, b):
    """0 if the tray band of edge a-b is clear of the existing trays, 1 if it only crosses long ones square, 2 if it lies on one."""
    hor = abs(a[1] - b[1]) < 1e-9
    r = (min(a[0], b[0]), a[1] - PL_HALF, max(a[0], b[0]), a[1] + PL_HALF) if hor else (a[0] - PL_HALF, min(a[1], b[1]), a[0] + PL_HALF, max(a[1], b[1]))
    out = 0
    for q in PL_EX:
        ox = min(r[2], q[2]) - max(r[0], q[0]); oy = min(r[3], q[3]) - max(r[1], q[1])
        if ox <= 0.03 or oy <= 0.03: continue
        along = "x" if (q[2] - q[0]) > 1.5 * (q[3] - q[1]) else "y" if (q[3] - q[1]) > 1.5 * (q[2] - q[0]) else ""
        if along == ("y" if hor else "x") and ((r[0] <= q[0] + 0.03 and r[2] >= q[2] - 0.03) if hor else (r[1] <= q[1] + 0.03 and r[3] >= q[3] - 0.03)):
            out = max(out, 1)
        else: return 2
    return out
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
    if bid in USER_PLUG:   # E-143: the plug-in where the user drew it
        return j == YI[round(y, 3)] and abs(XS[i] - USER_PLUG[bid]) < GRID_MIN
    return j == YI[round(y, 3)] and x0 - 2e-3 <= XS[i] <= x1 + 2e-3


used = defaultdict(set)   # edge ((i, j), (i2, j2)) sorted -> connection ids


_BEND_CACHE = {}
def bend_on_existing(n, u, v, w=0.45):
    """Whether a bend (or tee) at node n with arms along u and v, for a tray up to `w` wide, lies on an existing floor tray."""
    k = (n, u, v)
    if k not in _BEND_CACHE:
        x, y = XS[n[0]], YS[n[1]]; h, rch_ = w / 2, w / 2 + 0.445
        pts = [(x - h, y - h), (x + h, y + h)] + [(x + a * rch_ + b * h * s_, y + b * rch_ + a * h * s_) for a, b in (u, v) for s_ in (-1, 1)]
        r = (min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts))
        _BEND_CACHE[k] = any(min(r[2], q[2]) - max(r[0], q[0]) > 0.03 and min(r[3], q[3]) - max(r[1], q[1]) > 0.03 for q in PL_EX)
    return _BEND_CACHE[k]


NARROW, REMOVED = _UD.get("pasos_angostos", []), _UD.get("quitados", [])


def narrow_blocked(cid, n, m):
    """E-143: an edge inside a narrow pass of a hand-drawn line is closed to the circuits that do not fit there."""
    a_, b_ = (XS[n[0]], YS[n[1]]), (XS[m[0]], YS[m[1]])
    if abs(a_[1] - b_[1]) < 1e-9 and any(abs(a_[1] - r_[2]) < 1e-3 for r_ in RUNS) and not on_user_line(n, m): return True   # E-143: no tray rides on a busway (unless the user drew it)
    for q in REMOVED:   # a stretch the user deleted is not used again
        if cid in q.get("excepto", []): continue
        lo, hi = sorted((q["desde"], q["hasta"]))
        if q["eje"] == "y" and abs(a_[1] - b_[1]) < 1e-9 and abs(a_[1] - q["valor"]) < GRID_MIN and min(a_[0], b_[0]) < hi and max(a_[0], b_[0]) > lo: return True
        if q["eje"] == "x" and abs(a_[0] - b_[0]) < 1e-9 and abs(a_[0] - q["valor"]) < GRID_MIN and min(a_[1], b_[1]) < hi and max(a_[1], b_[1]) > lo: return True
    if not NARROW or cid in _NARROW_OK: return False
    for pa in NARROW:
        if cid in pa["solo"]: continue
        ln = next(l for l in USER_LINES if l["id"] == pa["linea"]); lo, hi = sorted((pa["desde"], pa["hasta"]))
        if ln["eje"] == "x" and abs(a_[0] - b_[0]) < 1e-9 and abs(a_[0] - ln["valor"]) < GRID_MIN / 2 and min(a_[1], b_[1]) < hi and max(a_[1], b_[1]) > lo: return True
        if ln["eje"] == "y" and abs(a_[1] - b_[1]) < 1e-9 and abs(a_[1] - ln["valor"]) < GRID_MIN / 2 and min(a_[0], b_[0]) < hi and max(a_[0], b_[0]) > lo: return True
    return False
_NARROW_OK = set()


USER_PREF = 0.10   # E-143: a metre along a hand-drawn line costs this much (the user drew it: it wins over a shorter way)


def on_user_line(n, m):
    k = (n, m) if n <= m else (m, n)
    if k not in _UL_CACHE:
        a_, b_ = (XS[n[0]], YS[n[1]]), (XS[m[0]], YS[m[1]]); hit = False
        for ln in USER_LINES:
            lo, hi = sorted((ln["desde"], ln["hasta"]))
            if ln["eje"] == "y" and abs(a_[1] - b_[1]) < 1e-9 and abs(a_[1] - ln["valor"]) < GRID_MIN / 2 and lo - 0.05 <= min(a_[0], b_[0]) and max(a_[0], b_[0]) <= hi + 0.05: hit = True
            if ln["eje"] == "x" and abs(a_[0] - b_[0]) < 1e-9 and abs(a_[0] - ln["valor"]) < GRID_MIN / 2 and lo - 0.05 <= min(a_[1], b_[1]) and max(a_[1], b_[1]) <= hi + 0.05: hit = True
        _UL_CACHE[k] = hit
    return _UL_CACHE[k]
_UL_CACHE = {}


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
            if narrow_blocked(cid, n, m): continue   # E-143: a narrow pass takes only the circuits that fit
            xe = EXE.get(e, 0)
            L = abs(XS[m[0]] - XS[n[0]]) + abs(YS[m[1]] - YS[n[1]])
            others = used[e] - {cid}
            turn = dr is not None and dr != (di, dj)
            if turn and bend_on_existing(n, (-dr[0], -dr[1]), (di, dj)): turn_pen = 25.0   # E-140: the bend itself would lie on an existing tray
            else: turn_pen = 0.0
            nd = d + L * (SHARE if others else 1.0) * (USER_PREF if on_user_line(n, m) else 1.0) + (BEND if turn else 0.0) + (FIT_PEN if turn and L < FIT_MIN else 0.0) + (0.0 if on_user_line(n, m) else PL_CROSS if xe == 1 else 8.0 if xe == 3 else 0.0) + turn_pen   # E-143: the user's lines are already checked
            if nd < best.get((m, (di, dj)), 9e9) - 1e-9:
                best[(m, (di, dj))] = nd; prev[(m, (di, dj))] = (n, dr); heapq.heappush(pq, (nd, m, (di, dj)))
    raise RuntimeError(f"no route for {cid}")


paths = {}
CLEAR = 0.60   # E-115: feeders and outdoor circuits keep off the indoor trunks: no edge parallel to a trunk closer than this
UI_SEGS = [s_ for ls in UI_LINES.values() for s_ in ls]
BOARD_C = [snap((round(b["x_m"], 3), round(b["y_m"], 3))) for b in boards.values()]


XTOL = 0.05   # E-143: an edge stopping this short of a trunk still counts as crossing it (was 0.2: with exact lines 9 cm apart
              # it closed the board stubs that end on a trunk just past another line)


def near_trunk(a, b):
    for p_, q_ in UI_SEGS:
        if abs(a[1] - b[1]) < 1e-9 and abs(p_[1] - q_[1]) < 1e-9 and 1e-6 < abs(a[1] - p_[1]) < CLEAR:   # E-142: on it is fine
            if min(max(a[0], b[0]), max(p_[0], q_[0])) - max(min(a[0], b[0]), min(p_[0], q_[0])) > 1e-3: return True
        if abs(a[0] - b[0]) < 1e-9 and abs(p_[0] - q_[0]) < 1e-9 and 1e-6 < abs(a[0] - p_[0]) < CLEAR:
            if min(max(a[1], b[1]), max(p_[1], q_[1])) - max(min(a[1], b[1]), min(p_[1], q_[1])) > 1e-3: return True
        # crossing a trunk across it (only a board centre on the trunk may be touched; E-142: an edge that ends on the trunk
        # joins it with a tee and shares it, that is no crossing)
        if abs(a[1] - b[1]) < 1e-9 and abs(p_[0] - q_[0]) < 1e-9:   # horizontal edge, vertical trunk
            X, Y = p_[0], a[1]
            if min(a[0], b[0]) - XTOL < X < max(a[0], b[0]) + XTOL and min(p_[1], q_[1]) - 0.2 < Y < max(p_[1], q_[1]) + 0.2 and \
               not any(math.dist((X, Y), bc) < 0.05 for bc in BOARD_C) and \
               not (min(math.dist((X, Y), a), math.dist((X, Y), b)) < 1e-6 and min(p_[0], q_[0]) - 1e-6 <= X <= max(p_[0], q_[0]) + 1e-6
                    and min(p_[1], q_[1]) - 1e-6 <= Y <= max(p_[1], q_[1]) + 1e-6): return True
        if abs(a[0] - b[0]) < 1e-9 and abs(p_[1] - q_[1]) < 1e-9:   # vertical edge, horizontal trunk
            X, Y = a[0], p_[1]
            if min(a[1], b[1]) - XTOL < Y < max(a[1], b[1]) + XTOL and min(p_[0], q_[0]) - 0.2 < X < max(p_[0], q_[0]) + 0.2 and \
               not any(math.dist((X, Y), bc) < 0.05 for bc in BOARD_C) and \
               not (min(math.dist((X, Y), a), math.dist((X, Y), b)) < 1e-6 and min(p_[0], q_[0]) - 1e-6 <= X <= max(p_[0], q_[0]) + 1e-6
                    and min(p_[1], q_[1]) - 1e-6 <= Y <= max(p_[1], q_[1]) + 1e-6): return True
    return False


BLOCK = {tuple(sorted(((i, j), (i + di, j + dj)))) for i in range(len(XS)) for j in range(len(YS)) for di, dj in ((1, 0), (0, 1))
         if i + di < len(XS) and j + dj < len(YS) and near_trunk((XS[i], YS[j]), (XS[i + di], YS[j + dj]))}
EXE = {}   # E-140: existing trays of the floor
for i in range(len(XS)):
    for j in range(len(YS)):
        for di, dj in ((1, 0), (0, 1)):
            if i + di < len(XS) and j + dj < len(YS):
                k_ = ex_edge((XS[i], YS[j]), (XS[i + di], YS[j + dj]))
                if k_: EXE[tuple(sorted(((i, j), (i + di, j + dj))))] = k_
print("planta: aristas sobre bandejas existentes bloqueadas", sum(1 for v in EXE.values() if v == 2), "| cruces en escuadra", sum(1 for v in EXE.values() if v == 1))
ENDS_N = {(XI[c["start"][0]], YI[c["start"][1]]) for c in conns.values()} | {(XI[c["end"][0]], YI[c["end"][1]]) for c in conns.values() if c["end"]}
for e in [e for e, v in EXE.items() if v == 2 and (e[0] in ENDS_N or e[1] in ENDS_N)]: EXE[e] = 3   # the first edge out of a board or riser stays open, dear
BLOCK |= {e for e, v in EXE.items() if v == 2}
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
for cid in [c_ for c_ in paths if os.environ.get("DEBUG_ROUTE") and os.environ["DEBUG_ROUTE"] in c_]:   # debug aid
    pts_ = [(XS[i], YS[j]) for i, j in paths[cid]]; keep_ = [pts_[0]] + [q for k, q in enumerate(pts_[1:-1], 1)
              if (pts_[k - 1][0] == q[0]) != (q[0] == pts_[k + 1][0])] + [pts_[-1]]
    print("DEBUG", cid, [(round(x, 2), round(y, 2)) for x, y in keep_])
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
                [f"{wtxt} - CIRCUITOS UE {uu[0]}"] if uu else [f"{wtxt} - CIRCUITOS UI {ui[0]}", "NPT +4.20"]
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
subidas = []; TSEGS = []; TRUNKS = {}   # E-117: terrace runs in ladder tray (no conduits): trunk along the riser arrival, one branch per module
for bid, b in boards.items():
    c = conns["UE " + bid]; r = c["end"]; rk = b["montante"]; bw = RISER[rk][2]
    us = [u for u in ue if u["tablero"] == bid]; nmod = nmod_of[bid]
    rw = RSW.get(bid, (300, 65))
    bm.add_lwpolyline(rect((r[0], r[1] - 0.2), (r[0], r[1] + 0.2), w=rw[0] / 1000), close=True, dxfattribs={"layer": L_FEED})
    riser_mark(cm, *r, L_FEED)
    label(cm, r[0], r[1], [f"MONTANTE ELÉCTRICO {bid} ({nmod} módulos UE) - BE {rw[0]}x{rw[1]} vertical", f"Junto a montante termomecánico {rk} (BPC {bw})", "Sube a terraza - ver lámina 2"])
    R = (r[0] + DX + ROOF_SHIFT[rk][0], r[1] + ROOF_SHIFT[rk][1]); riser_mark(tm, *R, L_FEED)   # E-140
    label(tm, R[0], R[1], [f"LLEGA MONTANTE ELÉCTRICO {bid}", f"Junto a {rk} ({nmod} módulos)"], dx=-2.0, dy=-1.6)
    Lr = 0; q3 = lambda p: (round(p[0], 3), round(p[1], 3)); R3 = q3(R)
    mods = [q3(m["punto_terraza"]) for u in us for m in u["modulos"]]
    xs_ = sorted({R3[0]} | {U[0] for U in mods})
    TRUNKS[bid] = (R3, rw, mods)   # E-138: trunk and branches laid out below, all boards together
    for U in mods:
        Lr = max(Lr, abs(R[0] - U[0]) + abs(R[1] - U[1]))
        tm.add_circle(U, 0.15, dxfattribs={"layer": L_EQPM})
    for u in us:
        x0_ = min(m["punto_terraza"][0] for m in u["modulos"]); y0_ = max(m["punto_terraza"][1] for m in u["modulos"])
        label(tm, x0_, y0_, [f"{u['id']} {u['modelo']} ({bid}, {u['plataforma']})", "LBS a pie de máquina por módulo"], dx=-1.5, dy=1.4)
    pc = pieces("UE " + bid)
    subidas.append({"tablero": bid, "montante_termomecanico": rk, "subida_planta": [round(r[0], 2), round(r[1], 2)], "llegada_terraza": [round(R[0], 2), round(R[1], 2)],
                    "bandeja_planta": segs_of_path("UE " + bid), "bandeja_planta_m": round(sum(p["largo_m"] for p in pc), 2), "tramos": pc,
                    "bandeja_terraza_max_m": round(Lr, 2), "sistemas": [u["id"] for u in us]})
# E-138: terrace trays laid out for the real parts. Boards whose trunks lie on one axis share one trunk (sized for all their
# circuits by bandejas_v6). Modules less than COL_TOL apart along the trunk share one branch (the tray end may move that much
# along the module). Branches are spread along the trunk so that two tees, or a tee and the end bend, always fit
# (2 x reach of the trunk part); the shift is the least possible (pool adjacent violators).
COL_TOL = 0.45
ROW_TOL = 0.60   # E-139: units whose connection points differ less than this in y form one row
SHARED = {tuple(sorted(x["tableros"])): (x["ancho_mm"], x["alto_mm"]) for x in SZ.get("terraza", [])}
TERR_SHARED = []; TERR_SHIFT = []


def spread(xs, d, lo=None):
    """Least squares shift of sorted xs so that consecutive ones are at least d apart and the first one not below lo."""
    y = [x - i * d for i, x in enumerate(xs)]; blocks = []
    for v in y:
        blocks.append([v, 1])
        while len(blocks) > 1 and blocks[-2][0] > blocks[-1][0]:
            v2, n2 = blocks.pop(); v1, n1 = blocks.pop(); blocks.append([(v1 * n1 + v2 * n2) / (n1 + n2), n1 + n2])
    out = [v for v, n in blocks for _ in range(n)]
    if lo is not None and out and out[0] < lo: out = [max(v, lo) for v in out]
    return [v + i * d for i, v in enumerate(out)]


EX_SHIFT = []; EX_SCORE = []
# a run only has to clear existing pieces that run along it or fittings; one it crosses square is passed at another level
EX_H = [b for b in EXIST if (b[2] - b[0]) >= 0.67 * (b[3] - b[1])]   # along x, or a fitting
EX_V = [b for b in EXIST if (b[3] - b[1]) >= 0.67 * (b[2] - b[0])]   # along y, or a fitting
groups = []   # E-139: boards share a network only when their units share a row (same y, overlapping along it)
def _rows_of(mods):
    out = []
    for U in sorted(mods, key=lambda U: U[1]):
        if out and U[1] - out[-1][-1][1] <= ROW_TOL: out[-1].append(U)
        else: out.append([U])
    return [(sum(U[1] for U in r) / len(r), min(U[0] for U in r), max(U[0] for U in r)) for r in out]
for bid, (R3, rw, mods) in TRUNKS.items():
    mine = _rows_of(mods)
    g = next((g for g in groups if any(abs(ya - yb) <= ROW_TOL and xa0 < xb1 + 1.0 and xb0 < xa1 + 1.0
                                       for ya, xa0, xa1 in mine for yb, xb0, xb1 in g["rows"])), None)
    if g is None: groups.append({"y": R3[1], "rows": mine, "bids": [bid]})
    else: g["bids"].append(bid); g["rows"] += mine
for g in groups:
    y = g["y"]; bids = sorted(g["bids"])
    if len(bids) > 1:
        w_, h_ = SHARED.get(tuple(bids), max(TRUNKS[b][1] for b in bids)); TERR_SHARED.append(bids)
    else:
        w_, h_ = TRUNKS[bids[0]][1]
    # E-139 (user): the fewest trays. Each row of outdoor units gets ONE straight run passing under its units; a spine at the
    # riser joins the rows with one bend or tee each. A row closer to the riser line than two fittings rides that line.
    d = 2 * reach(w_)
    R0 = min((TRUNKS[b][0] for b in bids), key=lambda p: p[0]); xr = R0[0]
    rows = []   # [y, [modules]]
    for U in sorted((U for b in bids for U in TRUNKS[b][2]), key=lambda U: U[1]):
        if rows and U[1] - rows[-1][1][-1][1] <= ROW_TOL: rows[-1][1].append(U)
        else: rows.append([U[1], [U]])
    owner = {U: b for b in bids for U in TRUNKS[b][2]}
    # E-140 (user, bandejas-en-clash*.png, solucion-2.png): our ladder never lies on the existing perforated trays (TM). Each
    # row run goes along its existing row, just beside it; the runs are joined by a spine either at the riser end of the rows
    # ("near") or past the far end of the rows, around them ("far", as the user drew it: no crossing, only bends). The riser
    # reaches the first run with a straight leg. Among the candidate places the layout kept has no piece on an existing one,
    # then the least cost: 2 per square crossing (passed at another level), the cable drop from the run to the units, 3 more
    # per metre of cable laid outside the tray beyond 1 m, and the tray length / 10.
    foot = d if len({round(TRUNKS[b][0][0], 3) for b in bids}) > 1 else reach(w_) + 0.05   # a single riser end has no fitting
    half, rch = w_ / 2000, reach(w_)
    base_rows = []
    for _, us_ in rows:
        yr_ = sum(U[1] for U in us_) / len(us_)
        base_rows.append((yr_ if abs(yr_ - y) >= foot else y, us_))
    xs_all = [U[0] for _, us_ in base_rows for U in us_]
    def near_sides(v, lo, hi, boxes, axis):
        out = {v}
        for b in boxes:
            a0, a1, c0, c1 = (b[0], b[2], b[1], b[3]) if axis == "x" else (b[1], b[3], b[0], b[2])
            if c0 < hi and lo < c1 and a0 - 2.5 < v < a1 + 2.5:
                out |= {a0 - EX_GAP - half, a1 + EX_GAP + half, a0 - EX_GAP - rch, a1 + EX_GAP + rch}   # beside it; or far enough for a fitting arm
        return sorted(out)
    y_lo, y_hi = min([y] + [r[0] for r in base_rows]) - 1.0, max([y] + [r[0] for r in base_rows]) + 1.0
    side = 1 if sum(xs_all) / len(xs_all) >= xr else -1   # the rows run from the riser towards +x or -x
    row_boxes = [b for b in EXIST if b[1] < y_hi and y_lo < b[3] and min(xs_all) - 3 < b[2] and b[0] < max(xs_all) + 3]
    ends = [U for U in xs_all] + [b[2] if side > 0 else b[0] for b in row_boxes if (b[0] + b[2]) / 2 * side > xr * side]
    x_far = (max(ends) if side > 0 else min(ends))
    x_cands = [("near", v) for v in near_sides(xr, y_lo, y_hi, EX_V, "x")] + \
        [("far", x_far + side * (EX_GAP + k)) for k in (half, rch, rch + 0.3)]
    row_cands = [near_sides(yr_, min(xs_all + [xr]) - rch, max(xs_all + [xr]) + rch, EX_H, "y") for yr_, _ in base_rows]
    f_cands = [v for v in near_sides(y, xr - rch, xr + rch, EXIST, "y") if abs(v - y) <= 0.35]
    def plan_of(mode, xs_, ys_, yf):
        merged_ = []
        for yr_, (_, us_) in sorted(zip(ys_, base_rows), key=lambda t: abs(t[0] - yf)):
            hit = next((m for m in merged_ if abs(m[0] - yr_) < d), None)
            if hit: hit[1] += us_
            else: merged_.append([yr_, list(us_)])
        S_ = []   # segments of the layout
        if mode == "near":
            yy = sorted({yf} | {m[0] for m in merged_})
            if abs(xs_ - xr) > 1e-3: S_.append(((min(xr, xs_), yf), (max(xr, xs_), yf)))
            if yy[-1] - yy[0] > 1e-3: S_.append(((xs_, yy[0]), (xs_, yy[-1])))
            for yr_, us_ in merged_:
                xx = [U[0] for U in us_] + [xs_]
                if max(xx) - min(xx) > 1e-3: S_.append(((min(xx), yr_), (max(xx), yr_)))
        else:
            y1 = merged_[0][0]   # the run nearest the riser: the riser reaches it straight
            if abs(y1 - yf) > 1e-3: S_.append(((xr, min(y1, yf)), (xr, max(y1, yf))))
            yy = sorted(m[0] for m in merged_)
            if yy[-1] - yy[0] > 1e-3: S_.append(((xs_, yy[0]), (xs_, yy[-1])))
            for k_, (yr_, us_) in enumerate(merged_):
                xx = [U[0] for U in us_] + [xs_] + ([xr] if k_ == 0 else [])
                if len(merged_) == 1: xx = [U[0] for U in us_] + [xr]   # one row: no spine, the run ends at its last unit
                if max(xx) - min(xx) > 1e-3: S_.append(((min(xx), yr_), (max(xx), yr_)))
        R = [(min(p[0], q[0]) - (half if p[0] == q[0] else 0), min(p[1], q[1]) - (half if p[1] == q[1] else 0),
              max(p[0], q[0]) + (half if p[0] == q[0] else 0), max(p[1], q[1]) + (half if p[1] == q[1] else 0), "run") for p, q in S_]
        nodes = {p for s in S_ for p in s}; fitted = set()
        for nx, ny in nodes:   # a fitting: the whole box of its arms (the corner sweeps fill between them)
            legs = set()
            for p, q in S_:
                if p[1] == q[1] == ny and min(p[0], q[0]) - 1e-6 <= nx <= max(p[0], q[0]) + 1e-6:
                    if min(p[0], q[0]) < nx - 1e-3: legs.add((-1, 0))
                    if max(p[0], q[0]) > nx + 1e-3: legs.add((1, 0))
                if p[0] == q[0] == nx and min(p[1], q[1]) - 1e-6 <= ny <= max(p[1], q[1]) + 1e-6:
                    if min(p[1], q[1]) < ny - 1e-3: legs.add((0, -1))
                    if max(p[1], q[1]) > ny + 1e-3: legs.add((0, 1))
            if len(legs) < 2 or legs in ({(-1, 0), (1, 0)}, {(0, -1), (0, 1)}): continue
            fitted.add((nx, ny))
            arms = [(nx - half, ny - half, nx + half, ny + half)] + \
                [(min(nx, nx + ux * rch) - (half if not ux else 0), min(ny, ny + uy * rch) - (half if not uy else 0),
                  max(nx, nx + ux * rch) + (half if not ux else 0), max(ny, ny + uy * rch) + (half if not uy else 0)) for ux, uy in legs]
            R.append((min(r[0] for r in arms), min(r[1] for r in arms), max(r[2] for r in arms), max(r[3] for r in arms), "fit"))
        short = sum(1 for p, q in S_ if math.dist(p, q) + 1e-3 < rch * sum(1 for n in (p, q) if n in fitted))   # a run shorter than its fittings
        return merged_, R, short, S_
    def cost(mode, xs_, ys_, yf):
        merged_, R, short, S_ = plan_of(mode, xs_, ys_, yf)
        clash, cross = short, 0
        for r in R:
            for b in EXIST:
                ox = min(r[2], b[2]) - max(r[0], b[0]); oy = min(r[3], b[3]) - max(r[1], b[1])
                if ox <= 0.03 or oy <= 0.03: continue
                long_r = "x" if r[2] - r[0] > r[3] - r[1] else "y"
                long_b = "x" if (b[2] - b[0]) > 1.5 * (b[3] - b[1]) else "y" if (b[3] - b[1]) > 1.5 * (b[2] - b[0]) else ""
                full = (r[0] <= b[0] + 0.03 and r[2] >= b[2] - 0.03) if long_r == "x" else (r[1] <= b[1] + 0.03 and r[3] >= b[3] - 0.03)
                if r[4] == "run" and long_b and long_b != long_r and full: cross += 1
                else: clash += 1
        drop = sum(abs(U[1] - m[0]) for m in merged_ for U in m[1])
        out_of_tray = sum(max(0.0, abs(U[1] - m[0]) - 1.0) for m in merged_ for U in m[1])   # cable laid outside the tray
        length = sum(math.dist(p, q) for p, q in S_)
        return (clash, round(2.0 * cross + drop + 3.0 * out_of_tray + length / 10 + 2 * abs(yf - y), 2), cross), (merged_, S_)
    import itertools
    best = min(((cost(mode, xs_, ys_, yf), mode, xs_) for yf in f_cands for mode, xs_ in x_cands
                for ys_ in itertools.product(*row_cands)), key=lambda t: t[0][0])
    (score, (merged, S_sel)), mode_sel, xs_sp = best
    EX_SCORE.append((bids, mode_sel, score))
    for p, q in S_sel:
        TSEGS.append(((round(p[0], 3), round(p[1], 3)), (round(q[0], 3), round(q[1], 3)), (w_ / 1000, h_)))
    for yr_, us_ in merged:
        for U in us_:
            TERR_SHIFT.append(round(abs(U[1] - yr_), 2))
            if abs(U[1] - yr_) > 1e-3: tm.add_line((U[0], yr_), U, dxfattribs={"layer": L_FEED})   # cable from the run to the unit
    xl = (min(xr, *(U[0] for _, us_ in merged for U in us_)) + max(xr, *(U[0] for _, us_ in merged for U in us_))) / 2
    label(tm, xl, merged[0][0] if merged else y,
          [f"BE {w_}x{h_} CON TAPA{' COMPARTIDA (un carril c/u)' if len(bids) > 1 else ''} - CIRCUITOS UE {' + '.join(bids)} (terraza)",
           "Tramo recto junto a las bandejas perforadas existentes, bajo las unidades"], dx=1.5, dy=-2.4)

print("terraza: (superpuestas, costo, cruces a otro nivel) por red", EX_SCORE)
print("terraza: troncales compartidas", TERR_SHARED, "| bajada máx de cable desde la bandeja a la unidad", max(TERR_SHIFT, default=0), "m")
alim = []; taps = defaultdict(int)
for bid, b in boards.items():
    cid = "ALIM " + bid; tap = P(paths[cid][-1]); k_ = taps[tap]; taps[tap] += 1
    x0r, x1r, yr = RUN_OF[bid]
    tx = tap[0] + 0.6 * k_   # boxes side by side when several feeders reach the busway at the same point
    if tx + 0.25 > x1r: tx = tap[0] - 0.6 * k_ - (0.25 if k_ == 0 else 0)   # E-129: never past the end of the busway
    if abs(tap[1] - yr) >= BUS_SLIDE:   # E-129 (E-138: a smaller gap is bridged by the plug-in box itself, no tray stub): the grid line merged with a board line; the box sits on the real busway, tray closes the gap
        add_tray((tap[0], tap[1]), (tap[0], yr), w=0.3)
    tap = (tap[0], yr)   # the box always sits on the busway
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


TSEGS = [(a_, b_, wh[0], wh[1]) for a_, b_, wh in union_runs(TSEGS, tol=0.01)]   # E-138: laid out above, only exact overlaps merge   # (width, rail) kept together through the union
print("bandeja escalera terraza:", draw_ladders(tm, TSEGS, [], covers=True))
json.dump([[list(a_), list(b_), w_] for a_, b_, w_, _h in TSEGS], open(DAT + "bandejas-segmentos-terraza-v6.json", "w", encoding="utf-8"))
json.dump([[list(a_), list(b_), w_] for a_, b_, w_, _h in SEGS], open(DAT + "bandejas-segmentos-v6.json", "w", encoding="utf-8"))   # check of overlaps
# E-135: parts of the whole tray network with the harness own codes (straights and covers in metres and 3 m sections)
_bom = []
for (code_, name_, unit_), qty in sorted(BOM.items()):
    row = {"codigo": code_, "descripcion": name_, "unidad": unit_, "cantidad": round(qty, 1) if unit_ == "m" else int(qty)}
    if unit_ == "m": row["tramos_3m"] = math.ceil(qty / SECTION_M)
    _bom.append(row)
json.dump({"nota": "E-137: piezas de bandeja escalera de toda la red (planta y terraza), contadas de los bloques insertados "
                   "(03_datos/bloques-bandeja, códigos propios). Rectos y tapas en metros y en tramos de 3 m (sin reserva de compra). "
                   "Solapes: tramos más cortos que lo que ocupan las piezas de sus extremos; ahí el recorrido necesita más lugar.",
           "piezas": _bom, "solapes": SOLAPES}, open(DAT + "bandejas-materiales-v6.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("piezas de bandeja:", "; ".join(f"{r['codigo']} {r['cantidad']}{' m' if r['unidad'] == 'm' else ''}" for r in _bom))
for nme, d in docs.items(): d.saveas(D + nme + ".dxf")
json.dump({"nota": "Canalizaciones v6 (E-110), tableros v6: manda el plano, cada plataforma es un sistema. Coordenadas de planta en metros; terraza = planta + 500 m en X. Script mejoras-harness/canalizaciones_v6.py.",
           "interiores": ids, "exteriores": ue, "bandejas_y_bajadas_ui": res, "subidas_terraza": subidas, "terraza_compartida": TERR_SHARED, "alimentadores": alim, "red_bandejas": red},
          open(DAT + "canalizaciones-v6.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for bid in boards:
    r = res.get(bid, {}); sb = [s for s in subidas if s["tablero"] == bid]; a = next((x for x in alim if x["tablero"] == bid), {"largo_bandeja_m": 0})
    print(bid, "| bandeja UI", round(sum(math.dist(*s) for s in r.get("bandejas_ui", [])), 1), "| bajadas", len(r.get("bajadas", [])),
          round(sum(x["largo_m"] for x in r.get("bajadas", [])), 1), "m max", max([x["largo_m"] for x in r.get("bajadas", [])] or [0]),
          "| UE", [(s["montante_termomecanico"], s["bandeja_planta_m"], s["bandeja_terraza_max_m"]) for s in sb], "| alim", a["largo_bandeja_m"], "m")
print("UI", len(ids), "UE", len(ue), "modulos", sum(len(u["modulos"]) for u in ue))
