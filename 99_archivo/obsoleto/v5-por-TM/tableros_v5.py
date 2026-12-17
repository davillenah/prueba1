"""Board split v5: one board per platform, loads from verified TM files (E-101..E-104)."""
import json, ezdxf, sys
PR = sys.argv[1]
# MCA per module / unit from TM wiring diagrams
SYS = {"RXYQ50THY1": [31, 31, 31], "RXYQ46THY1": [31, 31, 28], "RXYQ26THY1": [22, 16.1, 16.1], "RXYQ24THY1": [16.1, 16.1, 16.1]}
FXVQ, FXMQ = 13.6, 5.9
B = [  # id, center, size(w,h), platform, riser, systems (tm file, model, n), indoor (tm file, model, n), source
 ("TS-CDM-01", (6614.28, -1870.92), (0.3, 0.6), "A/6,6", "A/7", [("A5-B7", "RXYQ50THY1", 3)], [("A5-B7", "FXVQ500NY16", 6)], "existente"),
 ("TS-CDM-02", (6723.87, -1834.04), (0.3, 0.6), "J/8,7", "J/9", [("H7-J9", "RXYQ50THY1", 3)], [("H7-J9", "FXVQ500NY16", 6)], "existente"),
 ("TS-CDM-03", (6675.50, -1754.65), (0.6, 0.3), "E/14,2", "F/14,2", [], [], "existente; plataforma sin archivo TM (por determinar)"),
 ("TS-CDM-04", (6614.18, -1796.45), (0.3, 0.6), "A/11,6", "B/11", [("A12-B12,5", "RXYQ46THY1", 3)], [("A12-B12,5", "FXVQ500NY16", 4)], "existente"),
 ("TS-CDM-05", (6614.38, -1814.04), (0.3, 0.6), "A/10,0", "B/10,2", [("A9,5-B10,5", "RXYQ46THY1", 3)], [("A9,5-B10,5", "FXVQ500NY16", 4)], "existente"),
 ("TS-CDM-06", (6614.18, -1778.75), (0.3, 0.6), "A/12,4", "A/13", [("A11", "RXYQ50THY1", 1), ("A11", "RXYQ26THY1", 1)], [("A11", "FXVQ500NY16", 3)], "nuevo, posición propuesta"),
 ("TS-CDM-07", (6723.87, -1753.60), (0.3, 0.6), "J/14,4", "J/14,2", [("G15-J15,5", "RXYQ46THY1", 2), ("Cortina", "RXYQ24THY1", 1)], [("G15-J15,5", "FXVQ500NY16", 4), ("Cortina", "FXMQ250PVM", 2)], "nuevo, posición propuesta; suma la cortina de aire (tablero más cercano, pedido del usuario)"),
 ("TS-CDM-08", (6614.38, -1802.44), (0.3, 0.6), "A/10,8", None, [], [("A12-B12,5 en A/10,8", "FXVQ500NY16", 2), ("A9,5-B10,5 en A/10,8", "FXVQ500NY16", 2)], "nuevo, posición propuesta (E-109: un tablero por plataforma); solo las 4 UI de la plataforma, sus exteriores siguen en TS-04 y TS-05"),
]
STD = [10, 16, 20, 25, 32, 40, 50, 63]
LBS = [25, 32, 40, 63]
def mcb(ib): return next(v for v in STD if v >= 1.25 * ib)
def lbs(i): return next(v for v in LBS if v >= i)
out = []
for bid, c, sz, pl, mt, ss, ii, src in B:
    ext = sum(sum(SYS[m]) * n for _, m, n in ss)
    tri = sum(FXVQ * n for _, m, n in ii if m.startswith("FXVQ"))
    mono = [FXMQ] * sum(n for _, m, n in ii if m.startswith("FXMQ"))
    ib = round(ext + tri + (max(mono) if mono else 0), 1)  # 1ph loads on different phases: worst phase gets one
    out.append({"id": bid, "x_m": c[0], "y_m": c[1], "size_m": list(sz), "plataforma": pl, "montante": mt,
                "sistemas": [{"archivo_tm": f, "modelo": m, "cantidad": n, "modulos_a": SYS[m]} for f, m, n in ss],
                "interiores": [{"archivo_tm": f, "modelo": m, "cantidad": n, "mca_a": FXVQ if m.startswith("FXVQ") else FXMQ} for f, m, n in ii],
                "seccionadores_pie_de_maquina": [{"equipo": f"{m} ({f}) módulo {k+1}", "cantidad": n, "mcb_a": mcb(a), "lbs_a": lbs(mcb(a)), "polos": 4} for f, m, n in ss for k, a in enumerate(SYS[m])]
                    + [{"equipo": f"{m} ({f})", "cantidad": n, "mcb_a": mcb(FXVQ if m.startswith("FXVQ") else FXMQ), "lbs_a": lbs(mcb(FXVQ if m.startswith("FXVQ") else FXMQ)), "polos": 4 if m.startswith("FXVQ") else 2} for f, m, n in ii],
                "ib_a": ib, "estado": src})
json.dump({"nota": "Versión 5d (2026-12-17, E-109): un tablero por cada plataforma propuesta del DWG (capa PLATAFORMA PROPUESTA, 8 plataformas), decisión final del usuario; A/10,8 tiene tablero propio (TS-CDM-08) para sus 4 UI, y los exteriores de sus 2 sistemas siguen con TS-04 y TS-05; las plataformas de la capa PLATAFORMAS EXISTENTES no son de este proyecto; la cortina de aire va a TS-CDM-07 (más cercano); LBS a pie de máquina en cada módulo exterior y cada interior (In LBS >= In MCB, MCB = calibre siguiente a 1,25 x MCA); cargas solo de los archivos TM verificados (E-101 a E-104). Corrientes MCA de los diagramas de cableado Daikin, simultaneidad 1,0. Las cargas monofásicas (FXMQ, 5,9 A) van en fases distintas: la fase más cargada suma una.",
           "sin_archivo_tm": ["E/14,2 (2 sistemas, 4 UI en DWG)", "F/12,2 (3 sistemas, 6 UI)", "H/11 (3 sistemas, 6 UI)"],
           "tableros": out, "total_ib_a": round(sum(b["ib_a"] for b in out), 1)},
          open(PR + "/03_datos/tableros-TS-CDM.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
# plan: redraw boards, drop the old unit circles (old 23-system design, wrong after the new base)
p = PR + "/02_planos/PTA-TABLEROS.dxf"; d = ezdxf.readfile(p); m = d.modelspace()
for e in list(m): m.delete_entity(e)
for b in out:
    x, y = b["x_m"], b["y_m"]; w, h = b["size_m"]
    m.add_lwpolyline([(x + w/2, y + h/2), (x - w/2, y + h/2), (x - w/2, y - h/2), (x + w/2, y - h/2)], close=True, dxfattribs={"layer": "291-E-POWR-PANL-N"})
    # name on a leader (anchor on the board, elbow, shelf) so that declutter_xref.py can move it off other xrefs (E-108)
    tw = len(b["id"]) * 0.4 * 0.62 + 0.2; ex, ey = x + w/2 + 1.0, y + 0.9
    m.add_lwpolyline([(x + w/2, y), (ex, ey), (ex + tw, ey)], dxfattribs={"layer": "291-E-ANNO-IDEN"})
    m.add_text(b["id"], height=0.4, dxfattribs={"layer": "291-E-ANNO-IDEN", "style": "ARIAL", "insert": (ex + 0.1, ey + 0.08)})
d.saveas(p)
for b in out: print(b["id"], b["plataforma"], b["ib_a"])
print("total", round(sum(b["ib_a"] for b in out), 1))
