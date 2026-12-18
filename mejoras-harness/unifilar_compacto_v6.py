"""v6 (E-110): boards of tableros-TS-CDM.json v6 (the DWG rules; one board and one system per platform); LBS at the foot of every unit.
Compact single-line diagrams of the TS-CDM boards in A3 (incomer, board header and circuits on the same sheet, as the client model), with the 291-dwg-module symbol library used as is.

Symbols: blocks built by the harness's own converter (add_symbol_block), inserted at scale 1, with the catalog
label slots as attributes at the catalog position and size (size x cap_height_ratio, as render._slot_texts does).
Frame and title block: the SHEET block of the harness single-line-diagram output (A3). Nothing in the harness is changed.
"""
import ezdxf, json, math, glob
from ezdxf.addons import Importer
from ezdxf.enums import TextEntityAlignment as TA

PR = "C:/Users/Daniel A Villena H/Documents/291-harnesses/00-projects/es-ford-cdm-logistica-hvac"
B = PR + "/04_calculo-bt/.lvharness/build/"
SC = "C:/Users/Daniel A Villena H/AppData/Local/Temp/claude/s/762171625966/scratchpad/"
HB = PR + "/05_dibujo/.drawingharness/build/single-line-diagram/assets/"
LIB = "C:/Users/Daniel A Villena H/Documents/291-harnesses/291-dwg-module/src/drawingharness/shared/symbols/library/sld-lv-symbol/catalog.json"
RATIO = 0.72          # spec.cap_height_ratio of the harness
LIM = 400
PER = 18              # circuits per sheet (compact layout, as the client model XXXX-111)
PITCH = 29.0          # one spacing for every circuit (equal table columns): two RCCBs side by side need 28 mm (12.5 right + 15.5 left)
SW = 450              # sheets side by side in the model space
fe = {f["circuit"]: f for f in json.load(open(PR + "/03_datos/resultados-circuitos-v6.json", encoding="utf-8"))["feeders"]}   # E-125: UE Al, UI Cu
vd = {v["circuit"]: v for v in json.load(open(PR + "/03_datos/resultados-circuitos-v6.json", encoding="utf-8"))["drops"]}
# feeders from the busway: Al XLPE, own calculation (acometidas_v6.py, E-114)
inc = {i["circuit"]: i for i in json.load(open(PR + "/04_calculo-bt-acometidas/.lvharness/build/board-incomers/results.json", encoding="utf-8"))["incomers"]}
aco = {a["tablero"]: a for a in json.load(open(PR + "/03_datos/acometidas-v6.json", encoding="utf-8"))["acometidas"]}
BB = {t: b["codigo"] for b in json.load(open(PR + "/03_datos/blindobarras-cliente.json", encoding="utf-8"))["blindobarras"] for t in b["tableros"]}   # E-120
BBT = {b["codigo"]: b["tableros"] for b in json.load(open(PR + "/03_datos/blindobarras-cliente.json", encoding="utf-8"))["blindobarras"]}
_ib = {t["id"]: t["ib_a"] or 0 for t in json.load(open(PR + "/03_datos/tableros-TS-CDM.json", encoding="utf-8"))["tableros"]}
BBI = {k: sum(_ib[t] for t in v) for k, v in BBT.items()}   # E-120: HVAC load on each busway
rows = json.load(open(PR + "/03_datos/circuitos-tableros.json", encoding="utf-8"))["circuitos"]   # with RCD groups (rcd_assign.py)
LIBD = LIB.rsplit("/", 1)[0] + "/"
TOTAL = json.load(open(PR + "/03_datos/tableros-TS-CDM.json", encoding="utf-8"))["total_ib_a"]
CAT = {c["id"]: c for c in json.load(open(LIB, encoding="utf-8"))["symbols"]}
BLK = lambda nm: CAT[nm]["file"].rsplit(".", 1)[0]   # master DXF block name (ADR 0008)
USED = ["lv_mcb", "lv_mccb_basic", "lv_switch_disconnector", "lv_fuse_disconnector_nh00", "lv_spd_varistor", "lv_fuse", "lv_rccb",
        "lv_pilot_lamp", "lv_network_analyzer_ar", "lv_ct", "lv_earth_pe", "lv_cable_arrow_out", "lv_three_phase_marker"]
FORD_A3 = ezdxf.readfile(SC + "rot/rotA3.dxf")
FORD_BLOCK = "291-BLK-Titleblock-Ford"
# Project fix of library symbols drawn at another scale (extracted from external drawings): the body is brought to the
# grid of the symbols drawn by the harness (fuse body 2 x 7, lamp and CT circle 10). Texts and attributes keep their size.
# See errores-encontrados.log E-087. The library files are not changed.
FIX = {"lv_fuse_disconnector_nh00": 0.69,   # body 3.3 x 10.2 -> 2.3 x 7.0 (as lv_fuse)
       "lv_spd_varistor": 0.60,             # body 4.1 x 16.6 -> 2.5 x 10.0
       "lv_earth_pe": 0.72}                 # circle 13.9 -> 10.0 (as lamp and CT)
ALIGN = {"end": TA.RIGHT, "start": TA.LEFT, "middle": TA.CENTER}


MAT = {"aluminium": "Al", "copper": "Cu"}


def cable_txt(r, f, v):
    """E-116: cores x section, then material and insulation, as the harness cable list (cores x S mm2 material insulation);
    the PE is a separate copper single core. Two lines: cores/sections, then material + insulation."""
    s, n, pe = f"{f['section_mm2']:g}", f"{f['neutral_mm2']:g}", f"{f['pe_mm2']:g}"
    # E-144: three-phase circuits carry a neutral (Daikin Y1 = 3N~): "4xS" when the neutral equals the phase, "3xS/N" when reduced
    core = ((f"3x{s}/{n}" if n != s else f"4x{s}") if f["phases"] == 3 else f"2x{s}")
    par = f"{f['parallel']}x" if f.get("parallel", 1) > 1 else ""
    return [f"{par}{core} + PE {pe}", f"{MAT[f['material']]} {f['insulation']} / PE Cu"]


def short(r):
    """Destination (unit id, * when the DWG does not place it) and equipment model."""
    eq = next(w for w in r["descripcion"].replace("(", " ").replace(",", " ").split() if w.startswith(("RXYQ", "FX")))
    return r["unidad"] + ("*" if r.get("largo_estimado") else ""), eq


def build(bid):
    C = [r for r in rows if r["tablero"] == bid]
    n = len(C)
    ib = sum(r["ib_a"] for r in C if r["fases"] == 3) + sum(r["ib_a"] for r in C if r["fases"] == 1) / 3
    d = ezdxf.new("R2018", units=4)
    d.styles.add("ARIAL", font="arial.ttf")
    ms = d.modelspace()
    for nm, c in (("U-TEXTO", 7), ("U-BARRA", 7), ("U-CONDUCTOR", 7), ("U-LIMITE", 8), ("U-ALERTA", 1), ("U-TABLA", 7), ("U-ATRIBUTO", 7)):
        d.layers.add(nm, color=c)
    if "DASHED" not in d.linetypes:   # metric dashed (mm on paper, sheet at 1:1); it was missing in the file
        d.linetypes.add("DASHED", pattern=[4.5, 3.0, -1.5], description="Dashed __ __ __ (3 mm / 1,5 mm)")
    d.layers.get("U-LIMITE").dxf.linetype = "DASHED"
    for nm in USED:   # master DXF blocks of the harness library, imported as they are
        src = ezdxf.readfile(LIBD + BLK(nm) + ".dxf")
        imp = Importer(src, d)
        imp.import_block(BLK(nm))
        imp.import_tables("*")
        imp.finalize()
    for nm, f in FIX.items():   # project copy with the body rescaled about the top port
        src, dst = d.blocks.get(BLK(nm)), d.blocks.new(BLK(nm) + "-CDM")
        for e in src:
            c = e.copy()
            if e.dxftype() not in ("TEXT", "ATTDEF", "MTEXT"):
                c.scale_uniform(f)
            dst.add_entity(c)
    # E-122: project copies of two library blocks (the library itself is not touched):
    for e in d.blocks.get(BLK("lv_rccb")):   # the delta was written as the escape code "\U+0394": real character
        if e.dxftype() == "TEXT" and e.dxf.text.upper() == "\\U+0394": e.dxf.text = "\u0394"
    blk = d.blocks.get(BLK("lv_cable_arrow_out"))   # no "CABLE OUT" label: the circuit is in the table (DESIGNACIÓN)
    for e in [e for e in blk if e.dxftype() == "TEXT" and e.dxf.text == "CABLE OUT"]: blk.delete_entity(e)
    # E-123: one name per symbol. Where the sheet gives the device a name (TAG), the fixed type label of the block
    # (SW, FUSE, H, SPD, CT, AR) is dropped in the project copy, so "TI" is not followed by "CT" and so on.
    for nm in ("lv_switch_disconnector", "lv_fuse", "lv_pilot_lamp", "lv_spd_varistor", "lv_ct", "lv_network_analyzer_ar"):
        for bn in (BLK(nm), BLK(nm) + "-CDM"):
            if bn not in d.blocks: continue
            blk = d.blocks.get(bn); tag = next(e for e in blk.query("ATTDEF") if e.dxf.tag == "TAG")
            for e in [e for e in blk if e.dxftype() == "TEXT" and abs(e.dxf.insert.x - tag.dxf.insert.x) < 0.05 and abs(e.dxf.insert.y + 6.0) < 0.05]:
                blk.delete_entity(e)
    # E-144: plug-in = load-break switch with NH gG fuses (short-circuit protection of W0 at its origin). Project copy of the
    # rescaled NH fuse-disconnector without the fixed "NH00" text: the fuse size goes in the rating attribute.
    src, dst = d.blocks.get(BLK("lv_fuse_disconnector_nh00") + "-CDM"), d.blocks.new(BLK("lv_fuse_disconnector_nh00") + "-CDM-BB")
    for e in src:
        if not (e.dxftype() == "TEXT" and e.dxf.text.strip().upper() == "NH00"):
            dst.add_entity(e.copy())
    imp = Importer(FORD_A3, d)   # client title block (00_plantillas/Ford-RotuloA3-Standard-Rev3.dwg)
    imp.import_block(FORD_BLOCK)
    imp.import_tables("*")
    imp.finalize()
    # E-155: each single-line diagram is a document of its own (one DWG each): E-DU-001 (TS-CDM-01) .. E-DU-011 (TS-CDM-11)
    # (E-156: own series, separate from E-PL). The client title block brings the fixed sample number: replaced in this file's copy.
    for e in d.blocks.get(FORD_BLOCK).query("TEXT"):
        if "SOXXXXXX-E-DU-" in e.dxf.text:
            e.dxf.text = f"107-XXXX-SOXXXXXX-E-DU-{int(bid[-2:]):03d}-{bid}"
    for st in d.styles:
        if st.dxf.name.upper() == "STANDARD":
            st.dxf.font = "arial.ttf"
    d.header["$LTSCALE"] = 1.0   # library dashes are in mm (SVG_3_1: 3 mm / 1 mm); sheet at 1:1
    d.header["$PSLTSCALE"] = 1

    def T(s, x, y, h=2.0, al=TA.LEFT, lay="U-TEXTO", rot=0):
        t = ms.add_text(s, dxfattribs={"height": h, "style": "ARIAL", "layer": lay, "rotation": rot})
        t.set_placement((x, y), align=al)

    def L(pts, lay="U-CONDUCTOR", w=None):
        p = ms.add_lwpolyline(pts, dxfattribs={"layer": lay})
        if w:
            p.dxf.const_width = w

    def box(x1, y1, x2, y2, lay="U-LIMITE"):
        ms.add_lwpolyline([(x1, y1), (x2, y1), (x2, y2), (x1, y2)], close=True, dxfattribs={"layer": lay})

    def sym(name, x, y, values=None, suffix=""):
        """Harness block at scale 1, top port at (x, y); returns the y of the bottom port."""
        bn = BLK(name) + ("-CDM" if name in FIX else "") + suffix
        ref = ms.add_blockref(bn, (x, y))
        given = {k.upper(): v for k, v in (values or {}).items()}
        ref.add_auto_attribs({t.dxf.tag: given.get(t.dxf.tag, "") for t in d.blocks.get(bn).query("ATTDEF")})
        bot = [p for p in CAT[name]["ports"] if p["id"] == "bottom"]
        return y - bot[0]["y"] * FIX.get(name, 1.0) if bot else y

    bus = inc[bid]["protection_in_a"] if bid in inc else None
    YB = 208          # main busbar
    X1, XMAX = 62, 400
    # columns: the first circuit of each RCD group carries the RCD; wider spacing only between two RCD columns
    cols, seen = [], set()
    for r in C:
        g = r["diferencial"]
        cols.append(dict(r=r, rcd=g["id"] not in seen, g=g))
        seen.add(g["id"])
    pages_cols, cur, x, prev = [], [], X1, None
    for i, c in enumerate(cols):
        if cur:
            x += PITCH
        size = len(c["g"]["circuitos"]) if c["rcd"] else 1
        x_end = x + (size - 1) * PITCH
        if c["rcd"] and x_end > XMAX:
            pages_cols.append(cur); cur, x = [], X1
        c["x"] = x
        cur.append(c); prev = c
    pages_cols.append(cur)
    pages = len(pages_cols)
    bal = json.load(open(PR + "/03_datos/circuitos-tableros.json", encoding="utf-8"))["balance_y_diferenciales"]["tableros"][bid]
    num = {r["circuito"]: i + 1 for i, r in enumerate(C)}
    for k, pc in enumerate(pages_cols, 1):
        ox = (k - 1) * SW
        first, last = num[pc[0]["r"]["circuito"]], num[pc[-1]["r"]["circuito"]]
        ref = ms.add_blockref(FORD_BLOCK, (ox, 0), dxfattribs={"layer": "0-TitleBlocks"})
        ref.add_auto_attribs({"APPROVED_DATE": "DD/MM/AAAA", "DRAWING_DESCRIPTION": f"DIAGRAMA UNIFILAR {bid}",
                              "DRAWING_TYPE": f"CIRCUITOS {first} A {last}" if k > 1 else f"ENTRADA, CABECERA Y CIRCUITOS {first} A {last}",
                              "SCALE": "S/E", "CURRENT_PAGE/TOTAL_PAGE": f"{k:02d}/{pages:02d}"})
        box(ox + 26, 120.5, ox + 405, 263.5)
        T(bid, ox + 29, 255, h=4); T("TABLERO SECCIONAL", ox + 29, 250); T("DE HVAC CDM LOGÍSTICA", ox + 29, 246.5)
        if k == 1:
            # ---- incomer from the busway (top band)
            x0 = ox + 175
            box(ox + 26, 265, ox + 405, 286.8)
            for i, s in enumerate(["ALIMENTACIÓN DIRECTAMENTE DESDE LA", "BLINDOBARRA POR MEDIO DE PLUG-IN", "SECCIONABLE BAJO CARGA CON FUSIBLES NH gG"]):
                T(s, ox + 29, 281.5 - i * 3.6)
            L([(x0 - 30, 285.8), (x0 + 60, 285.8)], "U-BARRA", 1.2)
            T(f"BLINDOBARRA {BB[bid]}", x0 + 64, 282.5); T(f"{LIM} A", x0 + 64, 279, h=1.8)   # E-120
            box(x0 - 30, 267.5, x0 + 20, 284.9)
            T("PLUG-IN EN BB", x0 + 18, 281.5, h=1.8, al=TA.RIGHT)
            if bid in inc:
                I = inc[bid]
                L([(x0, 285.8), (x0, 284)])
                nh = "NH00" if I["protection_in_a"] <= 160 else ("NH1" if I["protection_in_a"] <= 250 else "NH2")   # E-144
                yb = sym("lv_fuse_disconnector_nh00", x0, 284, {"tag": "LBS-F 4P", "rated_current": f"{nh} gG {I['protection_in_a']} A",
                                                               "breaking_capacity": "120 kA", "voltage": "380 V"}, suffix="-BB")
                L([(x0, yb), (x0, 261)])
                A = aco[bid]
                cab = (f"3x{A['cable_catalogo']}" if "/" in A["cable_catalogo"] else f"4x{A['cable_catalogo']}") if A["paralelo"] == 1 else f"{A['paralelo']}x(3x{A['seccion_mm2']:g}/{A['neutro_mm2']:g})"
                T(f"W0: {cab} + PE {I['pe_mm2']:g} mm² - Al XLPE / PE Cu", x0 + 24, 270, h=1.8)   # E-116: same order as the circuits
                lay = "U-CONDUCTOR"
            else:
                L([(x0, 285.8), (x0, 261)], "U-ALERTA")
                T("ENTRADA A DEFINIR", x0 + 24, 274, lay="U-ALERTA")
                T(f"Ib = {ib:.0f} A: supera la blindobarra de {LIM} A (nota 1)", x0 + 24, 270, h=1.8, lay="U-ALERTA")
                lay = "U-ALERTA"
            # ---- board header
            T(f"Ib total = {ib:.0f} A", ox + 29, 241, h=1.8)
            fa = bal["fases_a"]
            T("BALANCE DE FASES (Ib):", ox + 29, 236, h=1.6)
            T(f"R {fa['R']:g} A - S {fa['S']:g} A - T {fa['T']:g} A".replace(".", ","), ox + 29, 233, h=1.6)
            T(f"desbalance {bal['desbalance_pct']:g} %".replace(".", ","), ox + 29, 230, h=1.6)
            xf, xr = ox + 105, ox + 135
            L([(xf, 261), (x0, 261)])
            L([(xf, 261), (xf, 259)]); y = sym("lv_fuse_disconnector_nh00", xf, 259, {"manufacturer": "FTH", "rated_current": "63 A", "breaking_capacity": "40 kA"})
            L([(xf, y), (xf, y - 6)]); y = sym("lv_spd_varistor", xf, y - 6, {"tag": "TSH", "impulse_current": "20 kA"})
            sym("lv_earth_pe", xf, y, {})   # E-122: the block already says PE
            L([(xr, 261), (xr, 259)]); y = sym("lv_fuse", xr, 259, {"tag": "FI", "rated_current": "2 A"})   # pilot lamps always behind fuses
            sym("lv_pilot_lamp", xr, y, {"tag": "RST", "voltage": "220 V"})
            if bid in inc:
                L([(x0, 261), (x0, 259.5)]); y = sym("lv_mccb_basic", x0, 259.5, {"rated_current": f"{inc[bid]['protection_in_a']} A", "breaking_capacity": "36 kA"})
            else:
                y = 259.5; L([(x0, 261), (x0, y)], "U-ALERTA")
            L([(x0, y), (x0, 223)], lay)
            sym("lv_ct", x0, 223, {"tag": "TI"})
            L([(x0 + 12.5, 215.5), (x0 + 45, 215.5)])
            sym("lv_network_analyzer_ar", x0 + 52, 222, {})   # E-123: the model is written once, beside it
            T("MEDIDOR DE ENERGÍA", x0 + 60, 218, h=1.6); T("tipo PM5000", x0 + 60, 215, h=1.6)
            if bid not in inc:   # E-122: no internal notes on the sheet; only an open input would be marked
                T(f"ENTRADA A DEFINIR: {ib:.0f} A supera la blindobarra de {LIM} A.", ox + 268, 258, h=2.2, lay="U-ALERTA")
        else:
            T(f"CONTINUACIÓN DE LA BARRA DE LA HOJA {k - 1:02d}", ox + 29, 236, h=2.2)
        # ---- busbar, RCDs and circuits
        L([(ox + 29, YB), (ox + 402, YB)], "U-BARRA", 1.2)
        T(f"BdP = {bus} A" if bus else "BdP = a definir", ox + 29, YB + 2, h=1.8)
        if k < pages:
            T(f"continúa en hoja {k + 1:02d}", ox + 402, YB + 2, h=1.6, al=TA.RIGHT)
        if pc:
            T("UBICADO A", ox + 29, 114, h=1.8); T("PIE DE", ox + 29, 111, h=1.8); T("MÁQUINA", ox + 29, 108, h=1.8)
        xs = [ox + c["x"] for c in pc]
        for c, x in zip(pc, xs):
            r, g = c["r"], c["g"]
            if c["rcd"]:
                L([(x, YB), (x, 205)])
                y = sym("lv_rccb", x, 205, {"tag": f"Tipo {g['tipo']}", "poles": "4P", "rated_current": f"{g['in_a']} A", "sensitivity": f"{g['sensibilidad_ma']} mA"})
                if len(g["circuitos"]) > 1:
                    x2 = x + (len(g["circuitos"]) - 1) * PITCH
                    L([(x, y), (x, 170)]); L([(x, 170), (x2, 170)])
                else:
                    L([(x, y), (x, 168)])
            L([(x, 170), (x, 168)])
            y = sym("lv_mcb", x, 168, {"poles": "4P" if r["fases"] == 3 else "2P", "curve_rating": f"C{r['in_a']}", "breaking_capacity": "6 kA"})
            L([(x, y), (x, 118.5)])   # E-140 (user): the conductor stops at the top port of the LBS ...
            if r["fases"] == 3:
                sym("lv_three_phase_marker", x, 133.5, {})
            nn = r["circuito"][-2:]   # E-158 (user): circuit Cnn, cable Wnn, load-break switch LBS-nn
            ys = sym("lv_switch_disconnector", x, 118.5, {"tag": f"LBS-{nn}", "rated_current": f"{r['lbs_a']} A {r['lbs_polos']}P"})   # LBS at every unit (E-105)
            L([(x, ys), (x, 100)])   # ... and starts again at its bottom port: no white line inside the symbol
            box(x - 18, 102, x + 3.5, 119.5)   # E-158: room for the LBS-nn tag
            sym("lv_cable_arrow_out", x, 100, {"tag": f"W{nn}"})   # E-158: the cable number at the arrow
        rowsT = [("DESIGNACIÓN", lambda r, f, v: "C" + r["circuito"][-2:], 4),   # E-158: the circuit is Cnn (Wnn is its cable)
                 ("DESTINO / EQUIPO", None, 7),
                 ("CABLE (mm²)", cable_txt, 7),
                 ("FASE", lambda r, f, v: "RST" if r["fases"] == 3 else r["fase"], 4)]   # Ib, In and drop: calculation memo
        bounds = [xs[0] - PITCH / 2] + [(a + b) / 2 for a, b in zip(xs, xs[1:])] + [xs[-1] + PITCH / 2]
        y = 92
        for name, fn, hgt in rowsT:
            y0 = y - hgt
            box(ox + 26, y0, bounds[-1], y, "U-TABLA")
            T(name, ox + 28, y0 + hgt / 2 - 0.7, h=1.4)
            for x, c in zip(xs, pc):
                r = c["r"]
                if fn is None:
                    dst, eq = short(r)
                    T(dst, x, y0 + hgt / 2 + 0.5, h=1.4, al=TA.BOTTOM_CENTER)
                    T(eq, x, y0 + hgt / 2 - 2.0, h=1.4, al=TA.BOTTOM_CENTER)
                else:
                    t_ = fn(r, fe[r["circuito"]], vd[r["circuito"]])
                    if isinstance(t_, list):
                        T(t_[0], x, y0 + hgt / 2 + 0.5, h=1.4, al=TA.BOTTOM_CENTER); T(t_[1], x, y0 + hgt / 2 - 2.0, h=1.4, al=TA.BOTTOM_CENTER)
                    else:
                        T(t_, x, y0 + hgt / 2 - 0.7, h=1.4, al=TA.BOTTOM_CENTER)
            y = y0
        for b in bounds[:-1]:
            L([(b, y), (b, 92)], "U-TABLA")
    # one A3 paper space layout per sheet, 1:1
    for k in range(1, pages + 1):
        lay = d.layouts.new(f"A3-{k:02d}")
        lay.page_setup(size=(420, 297), margins=(0, 0, 0, 0), units="mm")
        lay.add_viewport(center=(210, 148.5), size=(420, 297), view_center_point=((k - 1) * SW + 210, 148.5), view_height=297)
    if "Layout1" in d.layouts.names():
        d.layouts.delete("Layout1")
    out = PR + f"/02_planos/UNIFILAR-{bid}.dxf"
    d.saveas(out)
    print(bid, n, "circuitos |", pages, "hojas A3 | Ib", round(ib), "A |", "entrada OK" if bid in inc else "ENTRADA A DEFINIR")


for b in sorted({r["tablero"] for r in rows}):
    build(b)
