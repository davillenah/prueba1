"""Tray sizes v6 (E-113): width of every tray from the cables the LV calculation gives and the manufacturer diameters.

Each route in a tray has its own lane (single layer of cables in contact); lanes are more than two cable diameters apart,
so no grouping factor applies between them (AEA 90364-7-771, note of Table 771.16.IV). Width = lanes + gaps, rounded up to the
standard tray widths; fill = cable area / (width x height) must stay within the project limit (design-basis
raceway_fill_max_pct), the same formula as the harness raceway-fill module (that module takes final circuits only, so the
board feeders could not be checked there: E-113).
Reads 03_datos/canalizaciones-v6.json, 03_datos/cables-diametros-prysmian.json and the LV results; writes 03_datos/bandejas-v6.json.
Run canalizaciones_v6.py again afterwards to draw the widths.
usage: bandejas_v6.py <project folder> [samet cable_trays.json of the LV harness]
"""
import json, math, sys

PR = sys.argv[1]; DAT = PR + "/03_datos/"; B = PR + "/04_calculo-bt/.lvharness/build/"
# E-114: ladder tray Samet Smarttray TRES, from the harness catalogue (291-lv-module knowledge/catalogs/manufacturers/samet/cable_trays.json)
TRAY = next(p for p in json.load(open(sys.argv[2] if len(sys.argv) > 2 else
            "C:/Users/Daniel A Villena H/Documents/291-harnesses/291-lv-module/knowledge/catalogs/manufacturers/samet/cable_trays.json",
            encoding="utf-8"))["products"] if p["id"] == "samet-smarttray-tres")
STOCK = sorted({w for a in TRAY["availability"] for w in a["widths_mm"]})            # widths offered in every finish: 150 to 600
WIDTHS = STOCK + [w for w in TRAY["widths_mm"] if w > STOCK[-1]]                     # 750 and 900 are in the range but not in the availability table
MIN_W = 300   # E-119: user decision, no tray narrower than 300 mm in this project
STOCK = [w for w in STOCK if w >= MIN_W]; WIDTHS = [w for w in WIDTHS if w >= MIN_W]
ALAS = sorted((r["ala"], r["inner_height_mm"]) for r in TRAY["rail_profiles"] if r["ala"] <= 115)   # ala 150 only in 14 gauge
can = json.load(open(DAT + "canalizaciones-v6.json", encoding="utf-8"))
dia = json.load(open(DAT + "cables-diametros-prysmian.json", encoding="utf-8"))
limit = json.load(open(PR + "/04_calculo-bt/inputs/design-basis.json", encoding="utf-8"))["criteria"]["raceway_fill_max_pct"]
fs = {f["circuit"]: f for f in json.load(open(PR + "/03_datos/resultados-circuitos-v6.json", encoding="utf-8"))["feeders"]}   # E-125: UE Al, UI Cu
inc = {f["circuit"]: f for f in json.load(open(PR + "/04_calculo-bt-acometidas/.lvharness/build/board-incomers/results.json", encoding="utf-8"))["incomers"]}
aco = {a["tablero"]: a for a in json.load(open(DAT + "acometidas-v6.json", encoding="utf-8"))["acometidas"]}   # E-114: Al XLPE
rows = json.load(open(DAT + "circuitos-tableros.json", encoding="utf-8"))["circuitos"]
num = lambda v: str(int(v)) if float(v).is_integer() else str(v)


def cable(f):
    """Outer diameters of one circuit: the multicore cable (or single cores) and the PE (copper single core)."""
    mat = "aluminio" if f["material"] == "aluminium" else "cobre"; t = dia[mat]; s = num(f["section_mm2"]); n = num(f["neutral_mm2"])
    if f["phases"] == 1:
        main = [t["bipolar_mm"][s]]
    else:
        key = s if s == n else f"{s}/{n}"
        main = [t["tetrapolar_mm"][key]] if key in t["tetrapolar_mm"] else [t["unipolar_mm"][s]] * 3 + [t["unipolar_mm"][n]]
    pe = dia["cobre"]["unipolar_mm"][num(f["pe_mm2"])]
    par = f.get("parallel", 1)
    return [d for _ in range(par) for d in main + [pe]], f"{par} x " if par > 1 else "", f"{mat} {key if f['phases'] == 3 else s} + PE {num(f['pe_mm2'])} Cu"


def lane(kind, bid, which="exterior"):
    if kind == "ALIM":
        a = aco[bid]; x = dia["aluminio_xlpe"]; pe = dia["cobre"]["unipolar_mm"][num(a["pe_mm2"])]
        if a["paralelo"] == 1:
            d = [x["tetrapolar_mm"][a["cable_catalogo"]], pe]
        else:
            d = ([x["unipolar_mm"][num(a["seccion_mm2"])]] * 3 + [x["unipolar_mm"][num(a["neutro_mm2"])]]) * a["paralelo"] + [pe]
        return {"recorrido": f"Alimentación {bid}", "cables": d, "detalle": [f"Al XLPE {a['cable_catalogo']} + PE {num(a['pe_mm2'])} Cu"]}
    cs = [r["circuito"] for r in rows if r["tablero"] == bid and r["tipo"] == which]
    ds = []; det = []
    for c in cs:
        d, p_, txt = cable(fs[c]); ds += d; det.append(txt)
    return {"recorrido": f"Circuitos {'UE' if which == 'exterior' else 'UI'} {bid}", "cables": ds,
            "detalle": [f"{det.count(x)} x {x}" for x in sorted(set(det))]}


def size(lanes):
    lanes = sorted(lanes, key=lambda l: -max(l["cables"]))
    need = sum(sum(l["cables"]) for l in lanes) + sum(2 * max(max(a["cables"]), max(b["cables"])) + 5 for a, b in zip(lanes, lanes[1:]))
    ala, h = next(a for a in ALAS if a[1] >= max(max(l["cables"]) for l in lanes))   # the inner height holds the thickest cable
    area = sum(math.pi * d * d / 4 for l in lanes for d in l["cables"])
    w = next(w for w in WIDTHS if w >= need and 100 * area / (w * h) <= limit)
    return {"tipo": "escalera", "codigo": f"BN-ESC-{w}x{ala}", "ancho_mm": w, "alto_mm": ala, "alto_util_mm": h,
            "consultar_disponibilidad": w not in STOCK,
            "ancho_necesario_mm": round(need), "ocupacion_pct": round(100 * area / (w * h), 1), "limite_pct": limit,
            "carriles": [{"recorrido": l["recorrido"], "cables": len(l["cables"]), "ancho_mm": round(sum(l["cables"])), "detalle": l["detalle"]} for l in lanes]}


out = {"nota": "Bandeja escalera (E-114; alto = ala, ocupación sobre el alto útil). Ancho de bandejas (E-113): un carril por recorrido, cables en una capa, carriles separados más de dos diámetros "
               "(AEA 771.16.IV, sin factor de agrupamiento entre carriles); ocupación = área de cables / (ancho x alto), límite del proyecto. "
               "Diámetros: 03_datos/cables-diametros-prysmian.json (Prysmian Sintenax Valio). Script mejoras-harness/bandejas_v6.py.",
       "tramos": [], "montantes": [], "bandejas_ui": []}
for t in can["red_bandejas"]:
    lanes = [lane("UI", c[3:], "interior") if c.startswith("UI ") else lane(*c.split(" ", 1)) for c in t["conexiones"]]   # E-115: indoor trunks in the network
    out["tramos"].append({"id": t["id"], "desde": t["desde"], "hasta": t["hasta"], "largo_m": t["largo_m"], **size(lanes)})
for s in can["subidas_terraza"]:
    out["montantes"].append({"tablero": s["tablero"], "montante": s["montante_termomecanico"], **size([lane("UE", s["tablero"])])})
out["terraza"] = []   # E-138: terrace trunks shared by several boards, one lane per board
for bids in can.get("terraza_compartida", []):
    out["terraza"].append({"tableros": bids, **size([lane("UE", b) for b in bids])})
for bid in can["bandejas_y_bajadas_ui"]:
    out["bandejas_ui"].append({"tablero": bid, **size([lane("UI", bid, "interior")])})
json.dump(out, open(DAT + "bandejas-v6.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from collections import Counter
for k in [k_ for k_ in ("tramos", "montantes", "bandejas_ui", "terraza") if out[k_]]:
    print(k, Counter(x["codigo"] + ("*" if x["consultar_disponibilidad"] else "") for x in out[k]), "ocupación máx", max(x["ocupacion_pct"] for x in out[k]), "%")
for t in out["tramos"]:
    if len(t["carriles"]) > 1: print(" ", t["id"], t["largo_m"], "m", f"{t['ancho_mm']}x{t['alto_mm']}", t["ancho_necesario_mm"], "mm", t["ocupacion_pct"], "%", [c["recorrido"] for c in t["carriles"]])
