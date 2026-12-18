"""LV calculation inputs v6 (E-110): circuits of the boards of tableros-TS-CDM.json v6 with the routes of canalizaciones-v6.json.

One circuit per outdoor module and one per indoor unit (client model TS-HVAC-CDM-01). The DWG rules quantities and
models (module texts of the roof); MCA per module model from the Daikin wiring diagrams. MCB = next standard rating
>= 1,25 x MCA; LBS at the foot of every unit (outdoor module and indoor), rating >= MCB; main MCCB In >= Ib.
Writes 04_calculo-bt/inputs/{load-schedule,feeder-sizing,board-incomers}.json and 03_datos/circuitos-tableros.json.
design-basis, voltage-drop and cable-list inputs are kept as they are.
usage: bt_inputs_v6.py <project folder>
"""
import itertools, json, math, sys

PR = sys.argv[1]; D = PR + "/03_datos/"; OUT = PR + "/04_calculo-bt/inputs/"
U, UF, DX = 380.0, 220.0, 500.0
# E-147 (user data): platform NPT +4.50, ladder tray hung under it at +4.20, boards and indoor units on the platform at +4.65,
# terrace +7.06 (TM risers), client busway +9.00
NPT_TRAY, NPT_EQ, NPT_ROOF, NPT_BUS = 4.20, 4.65, 7.06, 9.00
RISE = round(NPT_ROOF - NPT_TRAY, 2)    # riser from the plant tray to the terrace: 2.86 m
V_PLAT = round(NPT_EQ - NPT_TRAY, 2)    # from the tray under the platform up to a board or an indoor unit on it: 0.45 m
V_BUS = round(NPT_BUS - NPT_TRAY, 2)    # from the tray up to the plug-in on the busway: 4.80 m
SLACK = 2.0         # connection allowance at each end
MCB = [10, 16, 20, 25, 32, 40, 50, 63]
LBS = [25, 32, 40, 63]
MCCB = [63, 80, 100, 125, 160, 200, 250, 320, 400, 500, 630]
mcb = lambda a: next(r for r in MCB if r >= 1.25 * a)
lbs = lambda m: next(r for r in LBS if r >= m)
man = lambda a, b: abs(a[0] - b[0]) + abs(a[1] - b[1])
CUR = {"RXYQ14TY1": 28, "RXYQ16TY1": 31, "RXYQ18TY1": 31, "RXYQ8TY1": 16.1, "RXYQ10TY1": 22}
FXVQ, FXMQ = 13.6, 5.9

def no_backtrack(a):
    """E-146: the shortest path of canalizaciones_v6 can go up a spur and back (A->B->A); the cable does not run that tray twice.
    Returns the tray pieces of the feeder without those back-and-forth runs."""
    segs, pcs = a["bandeja"], [p["largo_m"] for p in a["tramos"]]
    bounds, idx, acc, k = list(itertools.accumulate(pcs)), [], 0.0, 0
    for p, q in segs:   # piece of every segment, by its position along the route
        L = math.dist(p, q)
        while k < len(bounds) - 1 and acc + L / 2 > bounds[k]: k += 1
        idx.append(k); acc += L
    cut, stack = [0.0] * len(pcs), [(tuple(segs[0][0]), None)]
    for (p, q), k in zip(segs, idx):
        v, L = tuple(q), math.dist(p, q)
        if len(stack) >= 2 and math.dist(stack[-2][0], v) < 1e-3:
            kk, LL = stack.pop()[1]; cut[kk] += LL; cut[k] += L
        else:
            stack.append((v, (k, L)))
    return [round(max(0.0, x - c), 2) for x, c in zip(pcs, cut)]


def merge_short(pieces, minimum=0.1):
    """Pieces shorter than the harness minimum join the neighbour with more circuits (the worse grouping)."""
    out = [list(x) for x in pieces if x[0] > 0]
    while len(out) > 1 and any(x[0] < minimum for x in out):
        i = next(k for k, x in enumerate(out) if x[0] < minimum)
        nb = [k for k in (i - 1, i + 1) if 0 <= k < len(out)]
        j = max(nb, key=lambda k: out[k][1]); out[j][0] += out[i][0]; out[j][1] = max(out[j][1], out[i][1]); out.pop(i)
    return [tuple(x) for x in out]


tab = json.load(open(D + "tableros-TS-CDM.json", encoding="utf-8"))
can = json.load(open(D + "canalizaciones-v6.json", encoding="utf-8"))
sub = {(s["tablero"], s["montante_termomecanico"]): s for s in can["subidas_terraza"]}
ali = {a["tablero"]: a for a in can["alimentadores"]}
boards, feeders, incomers, rows = [], [], [], []
for b in tab["tableros"]:
    bid = b["id"]
    if not b["ib_a"]:
        print(bid, "sin carga: sin circuitos ni alimentador"); continue
    bp = (b["x_m"], b["y_m"]); circ = []
    ues = [u for u in can["exteriores"] if u["tablero"] == bid]
    nmod = sum(len(u["modulos"]) for u in ues)
    s = sub[(bid, b["montante"])]; R = tuple(s["llegada_terraza"]); lt = V_PLAT + s["bandeja_planta_m"] + RISE
    for u in ues:
        for m in u["modulos"]:
            lr = man(R, m["punto_terraza"]) + SLACK
            circ.append(dict(unidad=m["id"], desc=f"{m['id']} {m['modelo']} ({u['modelo']}, {u['plataforma']})", tipo="exterior", phases=3, ib=CUR[m["modelo"]],
                             lt=round(lt, 1), lr=round(lr, 1), ntray=min(nmod, 9), ncond=len(u["modulos"]), nterr=nmod, sun=True,
                             tray=[(V_PLAT, nmod)] + [(p["largo_m"], nmod) for p in s["tramos"]] + [(RISE, nmod)]))
            # E-113: in a shared tray each route has its own lane, more than two cable diameters from the next one
            # (AEA 771.16.IV note: no reduction factor), so the outdoor circuits are grouped only among themselves
    uis = [u for u in can["interiores"] if u["tablero"] == bid]
    bj = {d["unidad"]: d for d in can["bandejas_y_bajadas_ui"][bid]["bajadas"]}
    for u in uis:
        one = u["modelo"].startswith("FXMQ")
        d = bj[u["id"]]; lt_i = V_PLAT + man(bp, d["desde"]) + SLACK; ld = d["largo_m"] + V_PLAT + SLACK   # E-147: up through the platform at both ends
        circ.append(dict(unidad=u["id"], desc=f"{u['id']} {u['rotulo_dwg']} {u['modelo']} ({u['plataforma']})", tipo="interior", phases=1 if one else 3, ib=FXMQ if one else FXVQ,
                         lt=round(lt_i, 1), lr=round(ld, 1), ntray=min(len(uis), 9), ncond=1, sun=False, tray=[(lt_i, len(uis))]))
    ph = iter("RST" * 10); bc = []
    for n, c in enumerate(circ, 1):
        cid = f"{bid[-2:]}-W{n:02d}"; p = c["phases"]
        pw = round(math.sqrt(3) * U * c["ib"]) if p == 3 else round(UF * c["ib"])
        phase = "" if p == 3 else next(ph)
        bc.append({"id": cid, "description": c["desc"], "kind": "hvac", "phases": p, "phase": phase, "power_w": pw, "power_factor": 1.0, "utilization": 1.0})
        route = [{"kind": "tray_perforated", "length_m": round(L_, 2), "circuits": min(n_, 9), "ambient_c": 40} for L_, n_ in merge_short(c["tray"])] + \
                [{"kind": "tray_perforated" if c["sun"] else "conduit_air", "length_m": c["lr"], "circuits": min(c["nterr"], 9) if c["sun"] else c["ncond"], "ambient_c": 40}]
        # E-117: outdoor units: terrace run in ladder tray (all the modules of the board on the trunk); indoor drops stay in conduit
        In = mcb(c["ib"])
        feeders.append({"circuit": cid, "section_type": "specific_use", "length_m": round(c["lt"] + c["lr"], 1), "method": "E", "grouped_circuits": 1, "parallel": 1,
                        "conductor_class": 2, "neutral": True, "protection_in_a": In, "protection_type": "mcb", "spacing": "", "d2_column": "", "third_harmonic_pct": 0,
                        "sun_exposed": c["sun"], "route": route})
        rows.append({"tablero": bid, "circuito": cid, "unidad": c["unidad"], "descripcion": c["desc"], "tipo": c["tipo"], "fases": p, "fase": phase, "ib_a": c["ib"],
                     "in_a": In, "seccionador": True, "lbs_a": lbs(In), "lbs_polos": 2 if p == 1 else 4, "largo_m": round(c["lt"] + c["lr"], 1)})
    boards.append({"id": bid, "name": f"Tablero seccional HVAC {bid}", "simultaneity": 1.0, "circuits": bc})
    a = ali[bid]; tr = no_backtrack(a)   # E-146
    L = round(sum(tr) + 4.0 + V_BUS + V_PLAT, 1)   # E-147: 2 m per end + rise to the busway at +9.00 + up to the board on the platform
    incomers.append({"circuit": bid, "section_type": "sectional", "length_m": L, "method": "E", "grouped_circuits": 1, "parallel": 1, "conductor_class": 2,
                     "neutral": True, "spacing": "", "d2_column": "", "third_harmonic_pct": 0,
                     "route": [{"kind": "tray_perforated", "length_m": round(L_, 2), "circuits": min(n_, 9), "ambient_c": 40}
                               for L_, n_ in merge_short([(V_PLAT, 1)] + [(x + (2.0 if i in (0, len(tr) - 1) else 0.0) + (2.0 if len(tr) == 1 else 0.0),
                                                           1) for i, x in enumerate(tr)] + [(V_BUS, 1)])], "fed_together": 1,   # own lane (E-113)
                     "protection_in_a": next(r for r in MCCB if r >= b["ib_a"]), "protection_type": "mccb"})   # main MCCB of the board, In >= Ib
    print(bid, "circuitos", len(bc), "ext", sum(c["tipo"] == "exterior" for c in circ), "int", sum(c["tipo"] == "interior" for c in circ),
          "alimentador", L, "m")
W = lambda n, o: json.dump(o, open(OUT + n + ".json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
W("load-schedule", {"main_simultaneity": 1.0, "boards": boards}); W("feeder-sizing", {"feeders": feeders}); W("board-incomers", {"incomers": incomers})
json.dump({"nota": "Versión 6 (E-110): tableros v6 y canalizaciones v6. Manda el plano: cantidades y modelos del DWG; cada plataforma es un sistema con su tablero. MCA por modelo de los diagramas de cableado Daikin. "
                   "Un circuito por módulo exterior y uno por interior. MCB = calibre siguiente a 1,25 x MCA; LBS a pie de máquina en todas las unidades, In LBS >= In MCB. "
                   "Largo = bandeja + bajada/montante + caño + 2 m por extremo; alturas (E-147): bandeja NPT +4,20 bajo la plataforma, tableros e interiores sobre ella a +4,65, terraza +7,06, blindobarra +9,00. Bandejas compartidas (E-113): cada recorrido en su carril, separado más de dos diámetros del vecino (AEA 771.16.IV, sin factor de agrupamiento entre carriles).",
           "circuitos": rows}, open(D + "circuitos-tableros.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("total circuitos", len(rows))
