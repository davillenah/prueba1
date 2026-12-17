"""Routing v5 (E-107): trays, drops, risers, terrace conduits and busway feeders for the 7 boards of tableros-TS-CDM.json v5c.

Rules kept from E-067/E-068/E-072/E-073:
- indoor: one straight tray along the platform axis at the board's x, drops in conduit perpendicular to each feed point;
  a platform shared by two systems hangs from the tray of each system's main board (E-106);
- outdoor: own BPC 150x50 tray from the board to the thermo riser of its platform, 0.3 m beside the thermo tray, up to the
  terrace, then one conduit per module in L;
- feeder: junction box on the nearest busway run and an L tray to the board (the L that overlaps fewer trays).
Usage: canalizaciones_v5.py <project folder>
"""
import json, math, re, sys
import ezdxf
from ezdxf.fonts import fonts

PR = sys.argv[1]; D = PR + "/02_planos/"; DAT = PR + "/03_datos/"
W = 0.15; DX = 500.0; H = 0.4; MARGIN = 0.10
font = fonts.make_font("arial.ttf", 1.0)
L_TRAY, L_JBOX, L_FEED, L_CNDT, L_CABL, L_EQPM, L_ANNO = ("291-E-CABL-TRAY-N", "291-E-POWR-JBOX-N", "291-E-POWR-FEED-N",
                                                        "291-E-POWR-CNDT-N", "291-E-POWR-CABL-N", "291-E-POWR-EQPM-N", "291-E-ANNO-IDEN")
PLAT = {"A/6,6": (6611.93, -1872.14, 6614.43, -1865.2), "A/10,0": (6611.83, -1820.58, 6614.53, -1812.76),
        "A/10,8": (6611.83, -1810.07, 6614.53, -1801.99), "A/11,6": (6611.83, -1797.66, 6614.33, -1789.58),
        "A/12,4": (6611.83, -1785.54, 6614.33, -1777.46), "J/8,7": (6719.54, -1842.19, 6724.02, -1832.94),
        "J/14,4": (6721.18, -1754.89, 6724.02, -1746.77)}
# feed point of each indoor unit (red mark of the unit). Platforms unchanged since the old DWG keep the points measured
# then (identificacion-ui.json, E-031/E-092); J/14,4 measured now on the new DWG (E-107).
UI = [  # board, platform (None = no platform), TM file, label in DWG, feed point
    ("TS-CDM-01", "A/6,6", "A5-B7", "UI_1", (6613.003, -1871.222)), ("TS-CDM-01", "A/6,6", "A5-B7", "UI_2", (6613.369, -1869.649)),
    ("TS-CDM-01", "A/6,6", "A5-B7", "UI_3", (6613.369, -1867.684)), ("TS-CDM-01", "A/6,6", "A5-B7", "UI_4", (6613.369, -1866.12)),
    ("TS-CDM-02", "J/8,7", "H7-J9", "UI_1", (6720.044, -1833.891)), ("TS-CDM-02", "J/8,7", "H7-J9", "UI_2", (6720.044, -1836.059)),
    ("TS-CDM-02", "J/8,7", "H7-J9", "Ind 6", (6720.044, -1839.06)), ("TS-CDM-02", "J/8,7", "H7-J9", "UI_4", (6720.044, -1841.03)),
    ("TS-CDM-02", "J/8,7", "H7-J9", "UI_3", (6721.04, -1841.5)), ("TS-CDM-02", "J/8,7", "H7-J9", "Ind 5", (6723.195, -1841.644)),
    ("TS-CDM-04", "A/11,6", "A12-B12,5", "UI_1", (6613.22, -1796.12)), ("TS-CDM-04", "A/11,6", "A12-B12,5", "UI_2", (6613.22, -1794.55)),
    ("TS-CDM-04", "A/11,6", "A12-B12,5", "UI_3", (6613.22, -1792.59)), ("TS-CDM-04", "A/11,6", "A12-B12,5", "UI_4", (6613.22, -1791.02)),
    ("TS-CDM-04", "A/10,8", "A12-B12,5", "UI_4", (6613.2, -1803.52)), ("TS-CDM-04", "A/10,8", "A12-B12,5", "UI_3", (6613.2, -1805.08)),
    ("TS-CDM-05", "A/10,0", "A9,5-B10,5", "UI_4", (6613.15, -1814.02)), ("TS-CDM-05", "A/10,0", "A9,5-B10,5", "UI_3", (6613.16, -1815.59)),
    ("TS-CDM-05", "A/10,0", "A9,5-B10,5", "UI_2", (6613.16, -1817.56)), ("TS-CDM-05", "A/10,0", "A9,5-B10,5", "UI_1", (6613.16, -1819.12)),
    ("TS-CDM-05", "A/10,8", "A9,5-B10,5", "UI_2", (6613.2, -1807.05)), ("TS-CDM-05", "A/10,8", "A9,5-B10,5", "UI_1", (6613.2, -1808.62)),
    ("TS-CDM-06", "A/12,4", "A11", "UI_1", (6613.02, -1784.06)), ("TS-CDM-06", "A/12,4", "A11", "UI_2", (6613.02, -1779.12)),
    ("TS-CDM-07", "J/14,4", "G15-J15,5", "UI_1", (6722.807, -1754.08)), ("TS-CDM-07", "J/14,4", "G15-J15,5", "UI_2", (6722.807, -1752.52)),
    ("TS-CDM-07", "J/14,4", "G15-J15,5", "UI_3", (6722.29, -1750.55)), ("TS-CDM-07", "J/14,4", "G15-J15,5", "UI_4", (6723.14, -1748.99)),
    ("TS-CDM-07", None, "Cortina", "Ind 1", (6721.87, -1779.44)), ("TS-CDM-07", None, "Cortina", "Ind 3", (6721.87, -1777.3)),
]
UI_MISSING = [("TS-CDM-01", "A5-B7", 2), ("TS-CDM-06", "A11", 1)]
# thermo risers: tip of the client multileaders "BPC ... TPR ... cañería de cobre" (BASE-PLANTA)
RISER = {"A/7": (6612.83, -1862.77, 450), "J/9": (6721.3, -1831.8, 600), "B/10,2": (6621.55, -1813.6, 450),
         "B/11 sur": (6618.68, -1803.38, 450), "B/11 norte": (6616.91, -1798.03, 450), "A/13": (6612.6, -1773.15, 300),
         "J/14,2": (6722.23, -1756.9, 450), "J/12,2": (6720.84, -1781.6, 300)}
# outdoor systems: label of the system on the terrace (terrace coordinates)
SYSL = [("TS-CDM-01", "A/7", "A5-B7", (7116.7, -1858.8)), ("TS-CDM-01", "A/7", "A5-B7", (7116.7, -1856.6)),
        ("TS-CDM-02", "J/9", "H7-J9", (7213.7, -1828.3)), ("TS-CDM-02", "J/9", "H7-J9", (7217.6, -1828.3)), ("TS-CDM-02", "J/9", "H7-J9", (7217.6, -1825.5)),
        ("TS-CDM-04", "B/11 norte", "A12-B12,5", (7123.6, -1799.0)), ("TS-CDM-04", "B/11 norte", "A12-B12,5", (7123.7, -1796.5)),
        ("TS-CDM-04", "B/11 norte", "A12-B12,5", (7127.7, -1796.5)),
        ("TS-CDM-05", "B/10,2", "A9,5-B10,5", (7127.6, -1799.0)), ("TS-CDM-05", "B/10,2", "A9,5-B10,5", (7129.7, -1818.0)),
        ("TS-CDM-05", "B/10,2", "A9,5-B10,5", (7133.7, -1818.0)),
        ("TS-CDM-06", "A/13", "A11", (7121.6, -1769.3)),
        ("TS-CDM-07", "J/14,2", "G15-J15,5", (7218.5, -1760.6)), ("TS-CDM-07", "J/14,2", "G15-J15,5", (7218.5, -1758.4)),
        ("TS-CDM-07", "J/12,2", "Cortina", (7218.7, -1787.2))]
SYS_MISSING = [("TS-CDM-01", "A5-B7", "RXYQ50THY1"), ("TS-CDM-06", "A11", "RXYQ26THY1")]
# modules of each TM system (Daikin TM reports: RXYQ46 = 16+16+14, RXYQ50 = 16+16+18, RXYQ24 = 3 x 8; E-103)
TM_MODULES = {"RXYQ46THY1": ["RXYQ16TY1", "RXYQ16TY1", "RXYQ14TY1"], "RXYQ50THY1": ["RXYQ16TY1", "RXYQ16TY1", "RXYQ18TY1"],
              "RXYQ24THY1": ["RXYQ8TY1", "RXYQ8TY1", "RXYQ8TY1"]}


def rect(a, b):
    if abs(a[0] - b[0]) < 1e-6:
        return [(a[0] - W / 2, min(a[1], b[1])), (a[0] + W / 2, min(a[1], b[1])), (a[0] + W / 2, max(a[1], b[1])), (a[0] - W / 2, max(a[1], b[1]))]
    return [(min(a[0], b[0]), a[1] - W / 2), (max(a[0], b[0]), a[1] - W / 2), (max(a[0], b[0]), a[1] + W / 2), (min(a[0], b[0]), a[1] + W / 2)]


def label(msp, x, y, lines, dx=2.0, dy=-1.6):
    w = max(font.text_width(s) for s in lines) * H + 0.2; ex, ey = x + dx, y + dy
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


def add_tray(a, b, msp=None):
    if math.dist(a, b) < 1e-6: return
    (msp or bm).add_lwpolyline(rect(a, b), close=True, dxfattribs={"layer": L_TRAY}); trays.append((a, b))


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
ids = []; n = 0
for bid in boards:
    for u in [u for u in UI if u[0] == bid]:
        n += 1; ids.append({"id": f"UI-{n:02d}", "tablero": bid, "plataforma": u[1], "archivo_tm": u[2], "rotulo_dwg": u[3], "punto": list(u[4])})
    for b2, f, k in UI_MISSING:
        if b2 == bid:
            for _ in range(k):
                n += 1; ids.append({"id": f"UI-{n:02d}", "tablero": bid, "plataforma": None, "archivo_tm": f, "rotulo_dwg": None, "punto": None,
                                    "nota": "Está en TM y no en el DWG: sin ubicación, no se dibuja (E-101)."})
res = {}
for bid, b in boards.items():
    us = [u for u in ids if u["tablero"] == bid and u["punto"]]
    if not us: continue
    bx, by = b["x_m"], b["y_m"]; r = {"bandejas_ui": [], "bajadas": []}
    plat_units = [u for u in us if u["plataforma"]]
    if plat_units:
        lo, hi = PLAT[plat_units[0]["plataforma"]][0] + MARGIN + W / 2, PLAT[plat_units[0]["plataforma"]][2] - MARGIN - W / 2
        x = min(max(bx, lo), hi); ys = [u["punto"][1] for u in plat_units] + [by]
        a, c = (x, min(ys)), (x, max(ys)); add_tray(a, c); r["bandejas_ui"].append([list(a), list(c)])
        if abs(x - bx) > 1e-6: add_tray((bx, by), (x, by))
        for u in plat_units:
            p = tuple(u["punto"]); s = (x - W / 2 if p[0] < x else x + W / 2, p[1])
            cm.add_lwpolyline([s, p], dxfattribs={"layer": L_CNDT}); r["bajadas"].append({"unidad": u["id"], "desde": [round(v, 3) for v in s], "hasta": list(p), "largo_m": round(math.dist(s, p), 2)})
        mx, my = x, (a[1] + c[1]) / 2
        label(bm, mx, my, [f"BPC 150x50 - CIRCUITOS UI {bid}", "NPT +2.95"], dx=2.0, dy=1.2)
    res[bid] = r
    for u in us:
        p = tuple(u["punto"]); cm.add_circle(p, 0.08, dxfattribs={"layer": L_CABL})
        label(cm, p[0], p[1], [f"{u['id']} {u['rotulo_dwg']} ({u['archivo_tm']})", "NPT +2.60"], dx=-1.2, dy=0.9)

# ---------- outdoor: modules on the terrace, tray board -> riser, riser, conduits
tt = ezdxf.readfile(D + "BASE-TECHO.dxf").modelspace()
MOD = [(e.dxf.insert.x, e.dxf.insert.y, e.dxf.text.strip()) for e in tt.query("TEXT") if re.fullmatch(r"RXYQ\d+TY1", e.dxf.text.strip())]
SYST = [(e.dxf.insert.x, e.dxf.insert.y, e.dxf.text.strip()) for e in tt.query("TEXT") if re.fullmatch(r"RXYQ\d+THY1", e.dxf.text.strip())]
ue = []; k = 0
for bid, rk, f, (sx, sy) in SYSL:
    st = min(SYST, key=lambda s: math.hypot(s[0] - sx, s[1] - sy))
    ms = sorted([m for m in MOD if abs(m[1] - (st[1] - 0.1)) < 0.3 and abs(m[0] - st[0]) < 2.2], key=lambda m: abs(m[0] - st[0]))[:3]
    ms = sorted(ms, key=lambda m: m[0]); k += 1
    # TM rules (E-108): the model is the one of the TM file of this board, not the roof text of the client DWG
    # (the DWG writes RXYQ50THY1 where TM says RXYQ46THY1). Each DWG module keeps its name when TM has it; the rest take
    # the TM modules left, in order.
    tm_model = next(s["modelo"] for s in boards[bid]["sistemas"] if s["archivo_tm"] == f)   # first TM system of the file: the drawn one
    left = list(TM_MODULES[tm_model]); names = []
    for m in ms:
        names.append(m[2] if m[2] in left else None)
        if m[2] in left: left.remove(m[2])
    names = [n if n else left.pop(0) for n in names]
    ue.append({"id": f"UE-{k:02d}", "tablero": bid, "montante": rk, "archivo_tm": f, "modelo": tm_model, "modelo_dwg": st[2], "texto_sistema": [round(st[0], 2), round(st[1], 2)],
               "modulos": [{"id": f"UE-{k:02d}{'abc'[i]}", "modelo": names[i], "modelo_dwg": m[2], "punto_terraza": [round(m[0] + 0.45, 2), round(m[1] - 0.45, 2)]} for i, m in enumerate(ms)]})
for bid, f, mdl in SYS_MISSING:
    k += 1; ue.append({"id": f"UE-{k:02d}", "tablero": bid, "montante": None, "archivo_tm": f, "modelo": mdl, "modulos": [],
                       "nota": "Está en TM y no en el DWG: sin ubicación, no se dibuja (E-101)."})
subidas = []
for bid, b in boards.items():
    q = (b["x_m"], b["y_m"])
    for rk in sorted({u["montante"] for u in ue if u["tablero"] == bid and u["montante"]}):
        us = [u for u in ue if u["tablero"] == bid and u["montante"] == rk]; mx_, my_, bw = RISER[rk]
        off = bw / 2000 + 0.3 + W / 2
        if abs(q[0] - mx_) >= abs(q[1] - my_): r = (mx_ + math.copysign(off, q[0] - mx_), my_)
        else: r = (mx_, my_ + math.copysign(off, q[1] - my_))
        path = best_L(q, r)
        for s in path: add_tray(*s)
        bm.add_lwpolyline(rect((r[0], r[1] - 0.2), (r[0], r[1] + 0.2)), close=True, dxfattribs={"layer": L_FEED})
        riser_mark(cm, *r, L_FEED)
        nmod = sum(len(u["modulos"]) for u in us)
        label(cm, r[0], r[1], [f"MONTANTE ELÉCTRICO {bid} ({nmod} módulos UE)", f"Junto a montante termomecánico {rk} (BPC {bw})", "Sube a terraza - ver lámina 2"])
        if path:
            s = max(path, key=lambda s: math.dist(*s)); label(bm, (s[0][0] + s[1][0]) / 2, (s[0][1] + s[1][1]) / 2, [f"BPC 150x50 - CIRCUITOS UE {bid}"], dx=1.5, dy=-1.2)
        R = (r[0] + DX, r[1]); riser_mark(tm, *R, L_FEED)
        label(tm, R[0], R[1], [f"LLEGA MONTANTE ELÉCTRICO {bid}", f"Junto a {rk} ({nmod} módulos)"], dx=-2.0, dy=-1.6)
        Lr = 0
        for u in us:
            for m in u["modulos"]:
                U = tuple(m["punto_terraza"]); tm.add_lwpolyline([R, (U[0], R[1]), U], dxfattribs={"layer": L_CNDT}); Lr += abs(R[0] - U[0]) + abs(R[1] - U[1])
                tm.add_circle(U, 0.15, dxfattribs={"layer": L_EQPM})
            x0 = min(m["punto_terraza"][0] for m in u["modulos"]); y0 = max(m["punto_terraza"][1] for m in u["modulos"])
            label(tm, x0, y0, [f"{u['id']} {u['modelo']} ({u['archivo_tm']})", "LBS a pie de máquina por módulo"]
                  + ([f"DWG cliente: {u['modelo_dwg']} (manda TM)"] if u['modelo_dwg'] != u['modelo'] else []), dx=-1.5, dy=1.4)
        subidas.append({"tablero": bid, "montante_termomecanico": rk, "subida_planta": [round(r[0], 2), round(r[1], 2)], "llegada_terraza": [round(R[0], 2), round(R[1], 2)],
                        "bandeja_planta": [[list(map(lambda v: round(v, 3), p)) for p in s] for s in path], "bandeja_planta_m": round(length(path), 2),
                        "canos_terraza_m": round(Lr, 2), "sistemas": [u["id"] for u in us]})
# cortina indoor units: drops from the TS-CDM-07 tray that goes to riser J/12,2
cort = [u for u in ids if u["archivo_tm"] == "Cortina"]
sub = next(s for s in subidas if s["montante_termomecanico"] == "J/12,2")
for u in cort:
    p = tuple(u["punto"]); best = None
    for a, c in sub["bandeja_planta"]:
        if abs(a[0] - c[0]) < 1e-6 and min(a[1], c[1]) <= p[1] <= max(a[1], c[1]): s = (a[0] - W / 2 if p[0] < a[0] else a[0] + W / 2, p[1])
        elif abs(a[1] - c[1]) < 1e-6 and min(a[0], c[0]) <= p[0] <= max(a[0], c[0]): s = (p[0], a[1] - W / 2 if p[1] < a[1] else a[1] + W / 2)
        else: continue
        if best is None or math.dist(s, p) < math.dist(best, p): best = s
    cm.add_lwpolyline([best, p], dxfattribs={"layer": L_CNDT})
    res["TS-CDM-07"]["bajadas"].append({"unidad": u["id"], "desde": [round(v, 3) for v in best], "hasta": list(p), "largo_m": round(math.dist(best, p), 2), "nota": "desde la bandeja de TS-CDM-07 al montante J/12,2"})

# ---------- feeders from the busway
bb = ezdxf.readfile(D + "PTA-BLINDOBARRA.dxf"); OX, OY = 0.03, -500.05
runs = []
for e in bb.modelspace().query("LWPOLYLINE"):
    p = [(x + OX, y + OY) for x, y, *_ in e.get_points("xy")]
    if sum(math.dist(a, c) for a, c in zip(p, p[1:])) > 5 and len(p) <= 3: runs.append(p)


def near(q, p):
    best = (9e9, None)
    for a, c in zip(p, p[1:]):
        dx, dy = c[0] - a[0], c[1] - a[1]; t = max(0, min(1, ((q[0] - a[0]) * dx + (q[1] - a[1]) * dy) / (dx * dx + dy * dy or 1)))
        pt = (a[0] + t * dx, a[1] + t * dy); best = min(best, (math.dist(q, pt), pt))
    return best


alim = []
for bid, b in boards.items():
    if not b["ib_a"]: continue  # board without load (TS-CDM-03): no feeder until its platform is defined
    q = (b["x_m"], b["y_m"]); dist, tap = min((near(q, r) for r in runs), key=lambda r: r[0])
    path = best_L(tap, q)
    for s in path: add_tray(*s)
    bm.add_lwpolyline([(tap[0] - 0.25, tap[1] - 0.2), (tap[0] + 0.25, tap[1] - 0.2), (tap[0] + 0.25, tap[1] + 0.2), (tap[0] - 0.25, tap[1] + 0.2)], close=True, dxfattribs={"layer": L_JBOX})
    if path:
        s = max(path, key=lambda s: math.dist(*s)); label(bm, (s[0][0] + s[1][0]) / 2, (s[0][1] + s[1][1]) / 2,
                                                          [f"BPC 150x50 - ALIMENTACIÓN {bid}", "Desde caja de derivación en blindobarra"], dx=-2.0, dy=-1.5)
    alim.append({"tablero": bid, "ib_a": b["ib_a"], "caja_derivacion": [round(tap[0], 2), round(tap[1], 2)], "distancia_directa_m": round(dist, 2),
                 "bandeja": [[[round(v, 2) for v in p] for p in s] for s in path], "largo_bandeja_m": round(length(path), 2)})

for nme, d in docs.items(): d.saveas(D + nme + ".dxf")
json.dump({"nota": "Canalizaciones v5 (E-107), tableros v5c. Coordenadas de planta en metros; terraza = planta + 500 m en X. Script mejoras-harness/canalizaciones_v5.py.",
           "interiores": ids, "exteriores": ue, "bandejas_y_bajadas_ui": res, "subidas_terraza": subidas, "alimentadores": alim},
          open(DAT + "canalizaciones-v5.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for bid in boards:
    r = res.get(bid, {}); sb = [s for s in subidas if s["tablero"] == bid]; a = next((x for x in alim if x["tablero"] == bid), {"largo_bandeja_m": 0})
    print(bid, "| bandeja UI", round(sum(math.dist(*s) for s in r.get("bandejas_ui", [])), 1), "| bajadas", len(r.get("bajadas", [])),
          round(sum(x["largo_m"] for x in r.get("bajadas", [])), 1), "m max", max([x["largo_m"] for x in r.get("bajadas", [])] or [0]),
          "| UE", [(s["montante_termomecanico"], s["bandeja_planta_m"], s["canos_terraza_m"]) for s in sb], "| alim", a["largo_bandeja_m"], "m")
print("UI", len(ids), "UE", len(ue), "modulos", sum(len(u["modulos"]) for u in ue))
