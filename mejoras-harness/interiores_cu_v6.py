"""Indoor unit circuits in copper PVC (E-125): user decision "para todas las unidades interiores usemos PVC Cu".

The LV harness takes one conductor material for the whole project (design-basis conductor_material). The outdoor units stay
in aluminium PVC (04_calculo-bt); the indoor circuits get a calculation of their own, 04_calculo-bt-interiores, with the same
design basis in copper PVC and only the indoor circuits (same routes, protections and loads). The harness is not changed.
Writes 03_datos/resultados-circuitos-v6.json: the result and voltage drop of every final circuit (outdoor from the Al
calculation, indoor from the Cu one) and its route input. The project scripts read that file.
usage: interiores_cu_v6.py <project folder> <lv harness folder>
"""
import json, os, shutil, subprocess, sys

PR, LV = sys.argv[1], sys.argv[2]
SRC, CALC = PR + "/04_calculo-bt", PR + "/04_calculo-bt-interiores"
J = lambda p: json.load(open(p, encoding="utf-8"))
W = lambda o, p: json.dump(o, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
rows = J(PR + "/03_datos/circuitos-tableros.json")["circuitos"]
UI = {r["circuito"] for r in rows if r["tipo"] == "interior"}

os.makedirs(CALC + "/inputs", exist_ok=True)
shutil.copy(SRC + "/project.json", CALC + "/project.json")
db = J(SRC + "/inputs/design-basis.json"); db["criteria"]["conductor_material"], db["criteria"]["insulation"] = "copper", "PVC"
W(db, CALC + "/inputs/design-basis.json")
ls = J(SRC + "/inputs/load-schedule.json")
for b in ls["boards"]: b["circuits"] = [c for c in b["circuits"] if c["id"] in UI]
ls["boards"] = [b for b in ls["boards"] if b["circuits"]]
W(ls, CALC + "/inputs/load-schedule.json")
fs = J(SRC + "/inputs/feeder-sizing.json"); fs["feeders"] = [f for f in fs["feeders"] if f["circuit"] in UI]
W(fs, CALC + "/inputs/feeder-sizing.json")
shutil.copy(SRC + "/inputs/voltage-drop.json", CALC + "/inputs/voltage-drop.json")
p = subprocess.run([sys.executable, "-m", "lvharness", "run", "--offline", "--no-figures", CALC], cwd=LV, env={**os.environ, "PYTHONPATH": LV + "/src"},
                   capture_output=True, text=True, encoding="utf-8", errors="replace")
log = [l for l in (p.stdout + p.stderr).splitlines() if l.startswith("[")]
if p.returncode or any("[ok]" not in l for l in log): sys.exit("harness:\n" + p.stdout[-3000:] + p.stderr[-3000:])

out = {"nota": "E-125: resultados de todos los circuitos finales. Exteriores (UE): 04_calculo-bt, Al PVC. Interiores (UI): 04_calculo-bt-interiores, Cu PVC. Script mejoras-harness/interiores_cu_v6.py.",
       "feeders": [], "drops": [], "inputs": []}
for calc, keep in ((SRC, lambda c: c not in UI), (CALC, lambda c: c in UI)):
    b = calc + "/.lvharness/build/"
    out["feeders"] += [f for f in J(b + "feeder-sizing/results.json")["feeders"] if keep(f["circuit"])]
    out["drops"] += [v for v in J(b + "voltage-drop/results.json")["circuits"] if keep(v["circuit"])]
    out["inputs"] += [f for f in J(calc + "/inputs/feeder-sizing.json")["feeders"] if keep(f["circuit"])]
# E-126: project minimum 4 mm² for every cable (user decision). The harness applies a project minimum only to lighting and
# socket circuits, so it is applied here: section raised to 4, Iz = table 771.16.III x the harness factors of that circuit,
# resistance and drop scaled with the r20 of table conductor-resistance (same harness tables, unmodified).
MIN_PROJECT = 4.0
T = LV + "/knowledge/standards/aea-90364/tables/"
AMP = {g["name"]: g for g in J(T + "771-16-III-admissible-current.json")["grids"]}
R20 = {g["name"]: {r[0]: r[1] for r in g["rows"]} for g in J(T + "conductor-resistance.json")["grids"]}
rkey = {"copper": "copper_r20_ohm_per_km", "aluminium": "aluminium_class2_r20_ohm_per_km"}
drops = {v["circuit"]: v for v in out["drops"]}
for f in out["feeders"]:
    if f["section_mm2"] >= MIN_PROJECT: continue
    old = f["section_mm2"]; g = AMP["pvc_b2ce_" + f["material"]]
    col = g["columns"].index(f"{f['method']}_{'3x' if f['phases'] == 3 else '2x'}")
    base = next(r[col] for r in g["rows"] if r[0] == MIN_PROJECT)
    k = 1.0
    for v in f["factors"].values(): k *= v
    ratio = R20[rkey[f["material"]]][MIN_PROJECT] / R20[rkey[f["material"]]][old]
    f.update(section_mm2=MIN_PROJECT, neutral_mm2=max(f["neutral_mm2"], MIN_PROJECT), pe_mm2=max(f["pe_mm2"], MIN_PROJECT),
             base_ampacity_a=base, iz_a=round(base * k, 2), r_ohm_km=f["r_ohm_km"] * ratio, minimum_mm2=MIN_PROJECT,
             minimum_set_by="project (E-126)", bound_by="minimum", harness_section_mm2=old)
    d = drops[f["circuit"]]; d.update(section_mm2=MIN_PROJECT, drop_v=d["drop_v"] * ratio, drop_pct=d["drop_pct"] * ratio)
    print(f"  {f['circuit']}: {old:g} -> {MIN_PROJECT:g} mm² (mínimo del proyecto), Iz {f['iz_a']} A, caída {d['drop_pct']:.2f} %")
W(out, PR + "/03_datos/resultados-circuitos-v6.json")
from collections import Counter
print("circuitos", len(out["feeders"]), Counter((f["material"], f["insulation"], f["section_mm2"]) for f in out["feeders"]),
      "| caída máx", round(max(v["drop_pct"] for v in out["drops"]), 2), "%")
