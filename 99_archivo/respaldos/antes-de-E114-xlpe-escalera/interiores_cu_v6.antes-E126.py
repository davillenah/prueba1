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
W(out, PR + "/03_datos/resultados-circuitos-v6.json")
from collections import Counter
print("circuitos", len(out["feeders"]), Counter((f["material"], f["insulation"], f["section_mm2"]) for f in out["feeders"]),
      "| caída máx", round(max(v["drop_pct"] for v in out["drops"]), 2), "%")
