"""Board-to-busway assignment (E-129): no client busway may carry more HVAC current than its rating.

User decision 2026-12-17: "debemos usar diferentes blindobarras para no exceder los 400A de cada una". Before, every board
took the busway its feeder route reached first, and two 400 A busways got 601 A and 896 A.
Here each board gets one busway so that the sum of the board design currents (Ib of tableros-TS-CDM.json) on every busway
stays within its rating (from its code, e.g. "L1 A C5 400 A/E11" -> 400 A), with the least total feeder length
(board to the nearest point of the run, Manhattan; the routing of canalizaciones_v6 then draws the real route).
Exact search (branch and bound over the 6 nearest runs of each board).
Busway codes are drawn as PDF geometry in 01_entrada/planos-cliente/Planta Electrica.dwg: read from images on 2026-12-17.
Writes 03_datos/blindobarras-cliente.json, read by canalizaciones_v6, unifilar_compacto_v6 and listado_cables_v6.
usage: asignacion_blindobarras_v6.py <project folder>
"""
import json, sys

PR = sys.argv[1]
B = {b["id"]: b for b in json.load(open(PR + "/03_datos/tableros-TS-CDM.json", encoding="utf-8"))["tableros"]}
# code, x from, x to, y (project coordinates; client = project + (0.03, 500.05))
RUNS = [("L1 A C8 400 E/J14", 6668.4, 6722.99, -1753.38), ("L1 B C12 400 A/D14", 6613.17, 6653.68, -1753.59),
        ("L1 A C6 400 E/J12", 6668.4, 6722.99, -1788.14), ("L1 A C5 400 A/E11", 6613.17, 6669.83, -1798.8),
        ("L1 A C6 400 E/J11", 6670.94, 6722.99, -1798.8), ("L1 A C3 400 B/E10", 6620.94, 6667.66, -1818.1),
        ("L1 A C7 400 E/J10", 6668.4, 6722.99, -1818.1), ("L1 A C3 400 B/E9", 6620.94, 6667.66, -1827.35),
        ("L1 A C7 400 E/J9", 6668.4, 6722.99, -1827.35), ("L1 A C3 400 A/E8", 6613.17, 6667.66, -1848.01),
        ("L1 A C7 400 E/J8", 6668.4, 6722.99, -1848.01), ("L1 A C3 400 A/E7", 6620.94, 6667.66, -1857.26),
        ("L1 A C7 400 E/J7", 6668.4, 6722.99, -1857.26), ("L1 A C7 400 E/J6", 6668.4, 6722.99, -1876.8),
        ("L1 A C3 400 A/E5-6", 6613.17, 6669.83, -1882.43), ("L1 B C11 630 A/D4", 6613.17, 6653.68, -1906.45),
        ("L1 B C16 630 D/G4", 6654.35, 6693.64, -1906.45), ("L1 B C13 630 B/F2", 6629.16, 6684.04, -1932.51),
        ("L1 B C13 630 A/H2", 6613.62, 6651.43, -1936.99), ("L1 B C13 630 A/H2", 6652.89, 6706.66, -1936.99)]
RATING = [float(r[0].split()[3]) for r in RUNS]
dist = lambda b, r: abs(B[b]["y_m"] - r[3]) + max(0.0, r[1] - B[b]["x_m"], B[b]["x_m"] - r[2])
ids = sorted(B, key=lambda b: -B[b]["ib_a"])
cand = {b: sorted(range(len(RUNS)), key=lambda k: dist(b, RUNS[k]))[:6] for b in ids}
best = [float("inf"), None]


def search(i, load, asg, cost):
    if cost >= best[0]: return
    if i == len(ids): best[:] = [cost, dict(asg)]; return
    b = ids[i]
    for k in cand[b]:
        if load[k] + B[b]["ib_a"] <= RATING[k] + 1e-9:
            load[k] += B[b]["ib_a"]; asg[b] = k
            search(i + 1, load, asg, cost + dist(b, RUNS[k]))
            load[k] -= B[b]["ib_a"]; del asg[b]


search(0, [0.0] * len(RUNS), {}, 0.0)
if best[1] is None: sys.exit("no assignment keeps every busway within its rating")
out = {"nota": "E-129: códigos de las blindobarras leídos de 01_entrada/planos-cliente/Planta Electrica.dwg (texto como geometría PDF, "
               "leído en imagen 2026-12-17). Coordenadas del cliente = proyecto + (0.03, 500.05). Asignación de tableros: suma de Ib HVAC "
               "por blindobarra <= su corriente nominal, con el menor recorrido total (mejoras-harness/asignacion_blindobarras_v6.py). "
               "No incluye otras cargas del cliente sobre las mismas blindobarras.",
       "blindobarras": []}
for k, (code, x0, x1, y) in enumerate(RUNS):
    tb = sorted(b for b, kk in best[1].items() if kk == k)
    out["blindobarras"].append({"codigo": code, "nominal_a": RATING[k], "y_proyecto_m": y, "x_desde_m": x0, "x_hasta_m": x1, "tableros": tb,
                                "ib_hvac_a": round(sum(B[b]["ib_a"] for b in tb), 1)})
json.dump(out, open(PR + "/03_datos/blindobarras-cliente.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"recorrido directo total {best[0]:.1f} m")
for r in out["blindobarras"]:
    if r["tableros"]: print(f"  {r['codigo']:20s} {r['ib_hvac_a']:6.1f} A / {r['nominal_a']:g} A  {', '.join(r['tableros'])}")
