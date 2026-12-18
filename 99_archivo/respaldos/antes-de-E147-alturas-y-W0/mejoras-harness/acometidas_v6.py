"""Board feeders (acometidas) v6 (E-114): aluminium XLPE, sized by the LV harness in a calculation of their own.

The user asked for the feeders from the busway in aluminium XLPE (Prysmian Retenax Valio) while the final circuits stay in
aluminium PVC. The harness takes material and insulation from the project design basis, one for all, so the feeders get their
own calculation folder 04_calculo-bt-acometidas with the same design basis but insulation XLPE; the harness is not changed.
Order of solutions for each board, as the user set it:
  1. one four-core cable (method E on the tray), if its section exists as four-core in the catalogue (Al up to 300/150);
  2. otherwise single-core sets (ternas) in parallel, always in pairs: 2 sets, then 4 sets, never more (method F, symmetric
     layout of 771.12.3.13.1: no symmetry reduction with 2 or 4 sets per phase).
Reads 04_calculo-bt/inputs/{design-basis,load-schedule,board-incomers}.json (board-incomers is written by bt_inputs_v6.py) and
03_datos/cables-diametros-prysmian.json; runs the harness; writes 03_datos/acometidas-v6.json.
usage: acometidas_v6.py <project folder> <lv harness folder>
"""
import copy, json, os, shutil, subprocess, sys

PR, LV = sys.argv[1], sys.argv[2]
SRC, CALC = PR + "/04_calculo-bt", PR + "/04_calculo-bt-acometidas"
PY = sys.executable
dia = json.load(open(PR + "/03_datos/cables-diametros-prysmian.json", encoding="utf-8"))
FOUR_CORE = {float(k.split("/")[0]) for k in dia["aluminio_xlpe"]["tetrapolar_mm"]}   # four-core sections Retenax Valio makes in Al
SETS = (2, 4)                                                                         # single-core sets in parallel: pairs only, at most 4

os.makedirs(CALC + "/inputs", exist_ok=True)
prj = json.load(open(SRC + "/project.json", encoding="utf-8"))
prj["modules"] = ["design-basis", "load-schedule", "board-incomers"]
json.dump(prj, open(CALC + "/project.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
db = json.load(open(SRC + "/inputs/design-basis.json", encoding="utf-8"))
db["criteria"]["conductor_material"], db["criteria"]["insulation"] = "aluminium", "XLPE"
json.dump(db, open(CALC + "/inputs/design-basis.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
shutil.copy(SRC + "/inputs/load-schedule.json", CALC + "/inputs/load-schedule.json")
base = {i["circuit"]: i for i in json.load(open(SRC + "/inputs/board-incomers.json", encoding="utf-8"))["incomers"]}


def as_sets(item, n):
    """The feeder as n single-core sets in parallel on the tray (method F), one symmetric group."""
    x = copy.deepcopy(item)
    x["length_m"] = round(sum(s["length_m"] for s in x.pop("route")), 1)
    x.update(method="F", parallel=n, parallel_layout="single_core_symmetric", grouped_circuits=1)
    return x


def run():
    p = subprocess.run([PY, "-m", "lvharness", "run", "--offline", "--no-figures", CALC], cwd=LV, env={**os.environ, "PYTHONPATH": LV + "/src"},
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    out = p.stdout + p.stderr
    if p.returncode or "error" in out.lower():
        return None, out
    return {f["circuit"]: f for f in json.load(open(CALC + "/.lvharness/build/board-incomers/results.json", encoding="utf-8"))["incomers"]}, out


def acceptable(r, how):
    if r["material"] != "aluminium" or r["insulation"] != "XLPE" or not all(r.get("overload", {"x": True}).values()):
        return False
    return r["section_mm2"] in FOUR_CORE if how == 1 else str(int(r["section_mm2"])) in dia["aluminio_xlpe"]["unipolar_mm"]


choice = {b: 1 for b in base}   # 1: one four-core cable; 2 or 4: sets in parallel
while True:
    items = [base[b] if choice[b] == 1 else as_sets(base[b], choice[b]) for b in base]
    json.dump({"incomers": items}, open(CALC + "/inputs/board-incomers.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    res, log = run()
    if res is None:   # the harness found no section for some feeder: move every feeder that has no result yet one step on
        bad = [b for b in base if f"{b}:" in log]
        if not bad: sys.exit("harness error:\n" + log)
    else:
        bad = [b for b in base if not acceptable(res[b], choice[b])]
    if not bad: break
    for b in bad:
        nxt = [n for n in SETS if n > choice[b]]
        if not nxt: sys.exit(f"{b}: neither one four-core cable nor 2 or 4 single-core sets in aluminium XLPE carry it")
        choice[b] = nxt[0]

def catalogue_cable(r, n):
    """The cable to buy: the catalogue four-core whose phase and neutral are both at least the calculated ones (Retenax Valio makes
    reduced neutrals, e.g. 150/70, smaller than the neutral of the calculation), or the single-core size of the sets."""
    if n > 1:
        return f"{n} x (3 x 1 x {r['section_mm2']:g} + 1 x {r['neutral_mm2']:g})", r["section_mm2"], r["neutral_mm2"]
    def parts(k): return (float(k.split("/")[0]), float(k.split("/")[1]) if "/" in k else float(k))
    ok = sorted((parts(k), k) for k in dia["aluminio_xlpe"]["tetrapolar_mm"] if parts(k)[0] >= r["section_mm2"] and parts(k)[1] >= r["neutral_mm2"])
    if not ok: sys.exit(f"{r['circuit']}: no four-core Retenax Valio Al holds {r['section_mm2']:g}/{r['neutral_mm2']:g}")
    (ph, ne), k = ok[0]
    return k, ph, ne


out = {"nota": "Acometidas desde blindobarra (E-114): aluminio XLPE (Prysmian Retenax Valio), calculadas por el harness en "
               "04_calculo-bt-acometidas (mismo design-basis con aislación XLPE). Un tetrapolar si existe la sección; si no, ternas "
               "unipolares en paralelo de a pares (2 o 4), método F, disposición simétrica.", "acometidas": []}
for b, r in res.items():
    n = choice[b]
    cab, ph, ne = catalogue_cable(r, n)
    out["acometidas"].append({"tablero": b, "conformacion": "tetrapolar" if n == 1 else f"{n} ternas unipolares", "paralelo": r["parallel"],
                              "cable_catalogo": cab, "fase_instalada_mm2": ph, "neutro_instalado_mm2": ne,
                              "seccion_mm2": r["section_mm2"], "neutro_mm2": r["neutral_mm2"], "pe_mm2": r["pe_mm2"], "ib_a": round(r["ib_a"], 1),
                              "iz_a": r["iz_a"], "metodo": r["method"], "material": r["material"], "aislacion": r["insulation"],
                              "largo_m": r["length_m"], "proteccion_a": r["protection_in_a"]})
    print(f"{b} {out['acometidas'][-1]['conformacion']:22s} calc {r['section_mm2']:g}/{r['neutral_mm2']:g} cable {cab} PE {r['pe_mm2']:g}  Ib {r['ib_a']:.0f}  Iz {r['iz_a']:.0f}  In {r['protection_in_a']}  {r['method']}")
json.dump(out, open(PR + "/03_datos/acometidas-v6.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
