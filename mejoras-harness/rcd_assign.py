"""Residual current devices of the TS-CDM boards and phase balance (written into 03_datos/circuitos-tableros.json).

Outdoor VRV modules (inverter compressors): one RCD per module, type B, 300 mA, fast (Daikin manuals: high-frequency leakage
of the inverter, 200-300 mA high-speed protector; 03_datos/investigacion-canalizacion.json). Indoor units: type A, 30 mA,
two consecutive circuits of the same kind per RCD (the single-phase units together, on different phases). RCD rating >= sum of the downstream MCB ratings,
rounded up to a standard rating. Phase balance per board: three-phase loads add to the three phases, single-phase to their phase.
"""
import json, sys
path = sys.argv[1]
data = json.load(open(path, encoding="utf-8"))
rows = data["circuitos"]
STD = [25, 40, 63, 80, 100]
up = lambda a: next(s for s in STD if s >= a)
summary = {}
for b in sorted({r["tablero"] for r in rows}):
    C = [r for r in rows if r["tablero"] == b]
    groups, k = [], 0
    for r in C:
        if r["tipo"] == "exterior":
            groups.append(([r], "B", 300))
    # indoor: pairs of consecutive circuits of the same kind (three-phase or single-phase), so each RCD feeds neighbours
    run = []
    for r in C + [None]:
        if r is not None and r["tipo"] == "interior" and (not run or (run[-1]["fases"] == r["fases"] and len(run) < 2)):
            run.append(r)
            continue
        if run:
            groups.append((run, "A", 30))
        run = [r] if r is not None and r["tipo"] == "interior" else []
    groups.sort(key=lambda g: g[0][0]["circuito"])
    for i, (g, typ, ma) in enumerate(groups, 1):
        tag = f"{b[-2:]}-ID{i:02d}"
        for r in g:
            r["diferencial"] = {"id": tag, "polos": 4, "in_a": up(sum(x["in_a"] for x in g)), "sensibilidad_ma": ma, "tipo": typ,
                                "circuitos": [x["circuito"] for x in g]}
    ph = {"R": 0.0, "S": 0.0, "T": 0.0}
    for r in C:
        for p in ("RST" if r["fases"] == 3 else r["fase"]):
            ph[p] += r["ib_a"]
    avg = sum(ph.values()) / 3
    summary[b] = {"fases_a": {p: round(v, 1) for p, v in ph.items()}, "desbalance_pct": round(100 * (max(ph.values()) - min(ph.values())) / avg, 2),
                  "diferenciales": len(groups), "tipo_B_300mA": sum(1 for g in groups if g[1] == "B"), "tipo_A_30mA": sum(1 for g in groups if g[1] == "A")}
data["balance_y_diferenciales"] = {"criterio": __doc__.strip(), "tableros": summary}
json.dump(data, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for b, s in summary.items():
    print(b, s)
