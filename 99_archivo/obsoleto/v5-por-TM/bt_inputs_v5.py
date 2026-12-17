"""LV calculation inputs v5 (E-108): circuits of the boards of tableros-TS-CDM.json v5c with the routes of canalizaciones-v5.json.

One circuit per outdoor module and one per indoor unit (client model TS-HVAC-CDM-01). Loads: TM (Daikin wiring
diagrams, MCA). Model of each system: TM (not the roof text of the client DWG). MCB = next standard rating >= 1,25 x MCA;
LBS at the foot of every unit (outdoor module and indoor), rating >= MCB. Units that TM has and the DWG does not draw
(E-101) keep a circuit with the length of the longest drawn unit of the same board (estimated, flagged).
Writes 04_calculo-bt/inputs/{load-schedule,feeder-sizing,board-incomers}.json and 03_datos/circuitos-tableros.json.
design-basis, voltage-drop and cable-list inputs are kept as they are.
usage: bt_inputs_v5.py <project folder>
"""
import json, math, sys

PR = sys.argv[1]; D = PR + "/03_datos/"; OUT = PR + "/04_calculo-bt/inputs/"
U, UF, DX = 380.0, 220.0, 500.0
RISE = 4.1          # plant tray level to the terrace (NPT +2.95 -> +7.06)
SLACK = 2.0         # connection allowance at each end
MCB = [10, 16, 20, 25, 32, 40, 50, 63]
LBS = [25, 32, 40, 63]
MCCB = [63, 80, 100, 125, 160, 200, 250, 320, 400, 500, 630]
mcb = lambda a: next(r for r in MCB if r >= 1.25 * a)
lbs = lambda m: next(r for r in LBS if r >= m)
man = lambda a, b: abs(a[0] - b[0]) + abs(a[1] - b[1])
MODS = {"RXYQ46THY1": ["RXYQ16TY1", "RXYQ16TY1", "RXYQ14TY1"], "RXYQ50THY1": ["RXYQ16TY1", "RXYQ16TY1", "RXYQ18TY1"],
        "RXYQ24THY1": ["RXYQ8TY1"] * 3, "RXYQ26THY1": ["RXYQ10TY1", "RXYQ8TY1", "RXYQ8TY1"]}
CUR = {"RXYQ14TY1": 28, "RXYQ16TY1": 31, "RXYQ18TY1": 31, "RXYQ8TY1": 16.1, "RXYQ10TY1": 22}
FXVQ, FXMQ = 13.6, 5.9

tab = json.load(open(D + "tableros-TS-CDM.json", encoding="utf-8"))
can = json.load(open(D + "canalizaciones-v5.json", encoding="utf-8"))
sub = {(s["tablero"], s["montante_termomecanico"]): s for s in can["subidas_terraza"]}
ali = {a["tablero"]: a for a in can["alimentadores"]}
boards, feeders, incomers, rows = [], [], [], []
for b in tab["tableros"]:
    bid = b["id"]
    if not b["ib_a"]:
        print(bid, "sin carga: sin circuitos ni alimentador"); continue
    bp = (b["x_m"], b["y_m"]); circ = []
    ues = [u for u in can["exteriores"] if u["tablero"] == bid]
    nmod = sum(len(MODS[u["modelo"]]) for u in ues)
    drawn = []
    for u in ues:
        if u["modulos"]:
            s = sub[(bid, u["montante"])]; R = tuple(s["llegada_terraza"]); lt = s["bandeja_planta_m"] + RISE
            for k, m in enumerate(u["modulos"]):
                lr = man(R, m["punto_terraza"]) + SLACK
                drawn.append((lt, lr))
                circ.append(dict(unidad=m["id"], desc=f"{m['id']} {m['modelo']} ({u['modelo']}, {u['archivo_tm']})", tipo="exterior", phases=3, ib=CUR[m["modelo"]],
                                 lt=round(lt, 1), lr=round(lr, 1), ntray=min(nmod, 9), ncond=len(u["modulos"]), sun=True, est=False))
        else:
            for k, mm in enumerate(MODS[u["modelo"]]):
                circ.append(dict(unidad=f"{u['id']}{'abc'[k]}", desc=f"{u['id']}{'abc'[k]} {mm} ({u['modelo']}, {u['archivo_tm']}) - sin ubicación en DWG", tipo="exterior",
                                 phases=3, ib=CUR[mm], lt=None, lr=None, ntray=min(nmod, 9), ncond=3, sun=True, est=True))
    lt_max = max((d[0] for d in drawn), default=10.0); lr_max = max((d[1] for d in drawn), default=10.0)
    for c in circ:
        if c["est"]: c["lt"], c["lr"] = round(lt_max, 1), round(lr_max, 1)
    uis = [u for u in can["interiores"] if u["tablero"] == bid]
    bj = {d["unidad"]: d for d in can["bandejas_y_bajadas_ui"].get(bid, {}).get("bajadas", [])}
    di = []
    for u in uis:
        one = u["archivo_tm"] == "Cortina"
        mdl = "FXMQ250PVM" if one else "FXVQ500NY16"
        if u["punto"]:
            d = bj[u["id"]]; lt = man(bp, d["desde"]) + SLACK; ld = d["largo_m"] + SLACK; di.append((lt, ld))
            circ.append(dict(unidad=u["id"], desc=f"{u['id']} {u['rotulo_dwg']} {mdl} ({u['archivo_tm']})", tipo="interior", phases=1 if one else 3, ib=FXMQ if one else FXVQ,
                             lt=round(lt, 1), lr=round(ld, 1), ntray=min(len(uis), 9), ncond=1, sun=False, est=False))
        else:
            circ.append(dict(unidad=u["id"], desc=f"{u['id']} {mdl} ({u['archivo_tm']}) - sin ubicación en DWG", tipo="interior", phases=3, ib=FXVQ,
                             lt=None, lr=None, ntray=min(len(uis), 9), ncond=1, sun=False, est=True))
    for c in circ:
        if c["est"] and c["tipo"] == "interior":
            c["lt"], c["lr"] = round(max(d[0] for d in di), 1), round(max(d[1] for d in di), 1)
    ph = iter("RST" * 10); bc = []
    for n, c in enumerate(circ, 1):
        cid = f"{bid[-2:]}-W{n:02d}"; p = c["phases"]
        pw = round(math.sqrt(3) * U * c["ib"]) if p == 3 else round(UF * c["ib"])
        phase = "" if p == 3 else next(ph)
        bc.append({"id": cid, "description": c["desc"], "kind": "hvac", "phases": p, "phase": phase, "power_w": pw, "power_factor": 1.0, "utilization": 1.0})
        route = [{"kind": "tray_perforated", "length_m": c["lt"], "circuits": c["ntray"], "ambient_c": 40},
                 {"kind": "conduit_air", "length_m": c["lr"], "circuits": c["ncond"], "ambient_c": 40}]
        In = mcb(c["ib"])
        feeders.append({"circuit": cid, "section_type": "specific_use", "length_m": round(c["lt"] + c["lr"], 1), "method": "E", "grouped_circuits": 1, "parallel": 1,
                        "conductor_class": 2, "neutral": True, "protection_in_a": In, "protection_type": "mcb", "spacing": "", "d2_column": "", "third_harmonic_pct": 0,
                        "sun_exposed": c["sun"], "route": route})
        rows.append({"tablero": bid, "circuito": cid, "unidad": c["unidad"], "descripcion": c["desc"], "tipo": c["tipo"], "fases": p, "fase": phase, "ib_a": c["ib"],
                     "in_a": In, "seccionador": True, "lbs_a": lbs(In), "lbs_polos": 2 if p == 1 else 4, "largo_m": round(c["lt"] + c["lr"], 1),
                     "largo_estimado": c["est"]})
    boards.append({"id": bid, "name": f"Tablero seccional HVAC {bid}", "simultaneity": 1.0, "circuits": bc})
    a = ali[bid]; L = round(a["largo_bandeja_m"] + 4.0, 1)
    incomers.append({"circuit": bid, "section_type": "sectional", "length_m": L, "method": "E", "grouped_circuits": 1, "parallel": 1, "conductor_class": 2,
                     "neutral": True, "spacing": "", "d2_column": "", "third_harmonic_pct": 0,
                     "route": [{"kind": "tray_perforated", "length_m": L, "circuits": 1, "ambient_c": 40}], "fed_together": 1,
                     "protection_in_a": next(r for r in MCCB if r >= b["ib_a"]), "protection_type": "mccb"})   # main MCCB of the board, In >= Ib
    print(bid, "circuitos", len(bc), "ext", sum(c["tipo"] == "exterior" for c in circ), "int", sum(c["tipo"] == "interior" for c in circ),
          "estimados", sum(c["est"] for c in circ), "alimentador", L, "m")
W = lambda n, o: json.dump(o, open(OUT + n + ".json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
W("load-schedule", {"main_simultaneity": 1.0, "boards": boards}); W("feeder-sizing", {"feeders": feeders}); W("board-incomers", {"incomers": incomers})
json.dump({"nota": "Versión 5 (E-108): tableros v5c y canalizaciones v5. Cargas de TM (MCA de los diagramas de cableado Daikin); modelo de cada sistema según TM. "
                   "Un circuito por módulo exterior y uno por interior. MCB = calibre siguiente a 1,25 x MCA; LBS a pie de máquina en todas las unidades, In LBS >= In MCB. "
                   "Largo = bandeja + bajada/montante + caño + 2 m por extremo; las unidades sin ubicación en el DWG toman el largo de la más lejana del tablero (largo_estimado).",
           "circuitos": rows}, open(D + "circuitos-tableros.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("total circuitos", len(rows))
