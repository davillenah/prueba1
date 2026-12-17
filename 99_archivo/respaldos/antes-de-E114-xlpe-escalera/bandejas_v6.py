"""Tray sizes v6 (E-113): width of every tray from the cables the LV calculation gives and the manufacturer diameters.

Each route in a tray has its own lane (single layer of cables in contact); lanes are more than two cable diameters apart,
so no grouping factor applies between them (AEA 90364-7-771, note of Table 771.16.IV). Width = lanes + gaps, rounded up to the
standard tray widths; fill = cable area / (width x height) must stay within the project limit (design-basis
raceway_fill_max_pct), the same formula as the harness raceway-fill module (that module takes final circuits only, so the
board feeders could not be checked there: E-113).
Reads 03_datos/canalizaciones-v6.json, 03_datos/cables-diametros-prysmian.json and the LV results; writes 03_datos/bandejas-v6.json.
Run canalizaciones_v6.py again afterwards to draw the widths.
usage: bandejas_v6.py <project folder>
"""
import json, math, sys

PR = sys.argv[1]; DAT = PR + "/03_datos/"; B = PR + "/04_calculo-bt/.lvharness/build/"
WIDTHS = [150, 300, 450, 600, 750, 900]   # standard tray widths (Samet catalogue of the harness: 150 to 900)
HEIGHT, HEIGHT_BIG = 50, 100              # side height; 100 when a cable is thicker than the 50 mm side
can = json.load(open(DAT + "canalizaciones-v6.json", encoding="utf-8"))
dia = json.load(open(DAT + "cables-diametros-prysmian.json", encoding="utf-8"))
limit = json.load(open(PR + "/04_calculo-bt/inputs/design-basis.json", encoding="utf-8"))["criteria"]["raceway_fill_max_pct"]
fs = {f["circuit"]: f for f in json.load(open(B + "feeder-sizing/results.json", encoding="utf-8"))["feeders"]}
inc = {f["circuit"]: f for f in json.load(open(B + "board-incomers/results.json", encoding="utf-8"))["incomers"]}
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
        d, p_, txt = cable(inc[bid]); return {"recorrido": f"Alimentación {bid}", "cables": d, "detalle": [f"{p_}{txt}"]}
    cs = [r["circuito"] for r in rows if r["tablero"] == bid and r["tipo"] == which]
    ds = []; det = []
    for c in cs:
        d, p_, txt = cable(fs[c]); ds += d; det.append(txt)
    return {"recorrido": f"Circuitos {'UE' if which == 'exterior' else 'UI'} {bid}", "cables": ds,
            "detalle": [f"{det.count(x)} x {x}" for x in sorted(set(det))]}


def size(lanes):
    lanes = sorted(lanes, key=lambda l: -max(l["cables"]))
    need = sum(sum(l["cables"]) for l in lanes) + sum(2 * max(max(a["cables"]), max(b["cables"])) + 5 for a, b in zip(lanes, lanes[1:]))
    h = HEIGHT if max(max(l["cables"]) for l in lanes) <= HEIGHT else HEIGHT_BIG
    area = sum(math.pi * d * d / 4 for l in lanes for d in l["cables"])
    w = next(w for w in WIDTHS if w >= need and 100 * area / (w * h) <= limit)
    return {"ancho_mm": w, "alto_mm": h, "ancho_necesario_mm": round(need), "ocupacion_pct": round(100 * area / (w * h), 1), "limite_pct": limit,
            "carriles": [{"recorrido": l["recorrido"], "cables": len(l["cables"]), "ancho_mm": round(sum(l["cables"])), "detalle": l["detalle"]} for l in lanes]}


out = {"nota": "Ancho de bandejas (E-113): un carril por recorrido, cables en una capa, carriles separados más de dos diámetros "
               "(AEA 771.16.IV, sin factor de agrupamiento entre carriles); ocupación = área de cables / (ancho x alto), límite del proyecto. "
               "Diámetros: 03_datos/cables-diametros-prysmian.json (Prysmian Sintenax Valio). Script mejoras-harness/bandejas_v6.py.",
       "tramos": [], "montantes": [], "bandejas_ui": []}
for t in can["red_bandejas"]:
    lanes = [lane(*c.split(" ", 1)) for c in t["conexiones"]]
    out["tramos"].append({"id": t["id"], "desde": t["desde"], "hasta": t["hasta"], "largo_m": t["largo_m"], **size(lanes)})
for s in can["subidas_terraza"]:
    out["montantes"].append({"tablero": s["tablero"], "montante": s["montante_termomecanico"], **size([lane("UE", s["tablero"])])})
for bid in can["bandejas_y_bajadas_ui"]:
    out["bandejas_ui"].append({"tablero": bid, **size([lane("UI", bid, "interior")])})
json.dump(out, open(DAT + "bandejas-v6.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from collections import Counter
for k in ("tramos", "montantes", "bandejas_ui"):
    print(k, Counter((x["ancho_mm"], x["alto_mm"]) for x in out[k]), "ocupación máx", max(x["ocupacion_pct"] for x in out[k]), "%")
for t in out["tramos"]:
    if len(t["carriles"]) > 1: print(" ", t["id"], t["largo_m"], "m", f"{t['ancho_mm']}x{t['alto_mm']}", t["ancho_necesario_mm"], "mm", t["ocupacion_pct"], "%", [c["recorrido"] for c in t["carriles"]])
