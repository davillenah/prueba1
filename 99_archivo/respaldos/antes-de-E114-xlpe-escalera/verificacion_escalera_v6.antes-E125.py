"""Ladder tray check v6 (E-118): the LV harness only knows perforated and solid trays (771.16.IV item 4); the project uses
ladder trays (item 5). For every circuit this recomputes the admissible current of each route segment with item 5 for the tray
pieces (conduits unchanged, table 771.16.II.b as the harness), the same tables 771.16.III and solar factor, and finds the
smallest section that keeps Ib <= In <= Iz with the project minimum. Reads the harness tables unmodified.
Writes 03_datos/verificacion-escalera-v6.json and prints any circuit whose section would change.
usage: verificacion_escalera_v6.py <project folder> <LV harness folder>
"""
import json, sys

PR, LV = sys.argv[1], sys.argv[2]
T = LV + "/knowledge/standards/aea-90364/tables/"
amp = next(g for g in json.load(open(T + "771-16-III-admissible-current.json", encoding="utf-8"))["grids"] if g["name"] == "pvc_b2ce_aluminium")
air = {r[0]: r for r in json.load(open(T + "771-16-IV-grouping-air.json", encoding="utf-8"))["grids"][0]["rows"]}
cond = {r[0]: r[2] for r in json.load(open(T + "771-16-II-b-grouping-conduit.json", encoding="utf-8"))["grids"][0]["rows"]}
rules = json.load(open(T + "771-16-method-rules.json", encoding="utf-8"))
SOLAR = 0.85   # 771-16-method-rules.json "solar_radiation"
B = PR + "/04_calculo-bt/.lvharness/build/"
res = {f["circuit"]: f for f in json.load(open(B + "feeder-sizing/results.json", encoding="utf-8"))["feeders"]}
inp = {f["circuit"]: f for f in json.load(open(PR + "/04_calculo-bt/inputs/feeder-sizing.json", encoding="utf-8"))["feeders"]}
MIN = 16.0   # aluminium minimum (harness result "minimum_mm2")
col = lambda m, ph: amp["columns"].index(f"{m}_{'3x' if ph == 3 else '2x'}")


def ladder(n):
    r = air["5"]; n = min(n, 9)
    return 1.0 if n <= 1 else r[4][r[3].index(n)]


def conduit(n, ph):
    if n <= 1: return 1.0
    return cond[f"{n} {'three-phase' if ph == 3 else 'single-phase'}"]


out, changes = [], []
for cid, f in res.items():
    ph = f["phases"]; In = f["protection_in_a"]; sun = SOLAR if inp[cid].get("sun_exposed") else 1.0
    segs = []
    for s in inp[cid]["route"]:
        if s["kind"].startswith("tray"):
            segs.append(("E", ladder(s["circuits"]), s))
        else:
            segs.append(("B2", conduit(s["circuits"], ph), s))
    best = None
    for row in amp["rows"]:
        S = row[0]
        if S < max(MIN, f["minimum_mm2"]): continue
        iz = min(row[col(m, ph)] * k * sun for m, k, _ in segs)
        if iz >= In:
            best = (S, iz); break
    gov = min(segs, key=lambda t: next(r for r in amp["rows"] if r[0] == f["section_mm2"])[col(t[0], ph)] * t[1])
    iz_now = min(next(r for r in amp["rows"] if r[0] == f["section_mm2"])[col(m, ph)] * k * sun for m, k, _ in segs)
    o = {"circuito": cid, "ib_a": round(f["ib_a"], 1), "in_a": In, "seccion_harness_mm2": f["section_mm2"], "iz_harness_a": round(f["iz_a"], 1),
         "iz_escalera_a": round(iz_now, 1), "tramo_que_manda": f"{gov[0]} k={gov[1]}", "solar": sun,
         "seccion_escalera_mm2": best[0], "cumple": iz_now >= In}
    out.append(o)
    if best[0] != f["section_mm2"] or not o["cumple"]: changes.append(o)
json.dump({"nota": "E-118: verificación con bandeja escalera (AEA 771.16.IV fila 5); el harness usa fila 4 (perforada). Script mejoras-harness/verificacion_escalera_v6.py.",
           "circuitos": out, "cambios": changes}, open(PR + "/03_datos/verificacion-escalera-v6.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from collections import Counter
print("circuitos", len(out), "| secciones harness", dict(Counter(o["seccion_harness_mm2"] for o in out)), "| con escalera", dict(Counter(o["seccion_escalera_mm2"] for o in out)))
print("cambios:", changes or "ninguno")
for k in sorted({(o["seccion_harness_mm2"], o["in_a"]) for o in out}):
    x = [o for o in out if (o["seccion_harness_mm2"], o["in_a"]) == k]
    print(f"  {k[0]:g} mm² In {k[1]} A: Iz harness min {min(o['iz_harness_a'] for o in x)} A, Iz escalera min {min(o['iz_escalera_a'] for o in x)} A ({len(x)} circuitos)")
