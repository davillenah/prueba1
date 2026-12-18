"""Board split v6 (E-110): the DWG rules the quantities (the TM VRV project is out of date) and every platform is one system
with its own board: its indoor units and the outdoor systems that rise through its riser.

Quantities read from the client DWG (BASE-PLANTA / BASE-TECHO):
- indoor units per platform: units drawn on the platform (canalizaciones_v6.py checks the count against its feed point list);
- outdoor systems per platform: copper pipes written in the multileader of its riser ("n x CAÑERIA DE COBRE"), 23 in all;
- model of each outdoor system: roof text (22 x RXYQ50THY1 + 1 x RXYQ24THY1 for the air curtain).
MCA per model from the Daikin wiring diagrams of the TM folder (manufacturer data per model, still valid).
Board positions: the list below, or, when a DXF exported from the board plan the user edited is given, the board rectangles
of that file (layer 291-E-POWR-PANL-N), each one matched to the platform it lies on ("deja los tableros donde los ubique").
usage: tableros_v6.py <project folder> [boards dxf edited by the user]
"""
import json, ezdxf, sys
PR = sys.argv[1]
SYS = {"RXYQ50THY1": [31, 31, 31], "RXYQ24THY1": [16.1, 16.1, 16.1]}
FXVQ, FXMQ = 13.6, 5.9
B = [  # id, center, size (w, h), platform, riser, outdoor (model, n), indoor (model, n), state
 ("TS-CDM-01", (6614.28, -1870.92), (0.3, 0.6), "A/6,6", "A/7", ("RXYQ50THY1", 2), ("FXVQ500NY16", 4), "existente"),
 ("TS-CDM-02", (6723.87, -1834.04), (0.3, 0.6), "J/8,7", "J/9", ("RXYQ50THY1", 3), ("FXVQ500NY16", 6), "existente"),
 ("TS-CDM-03", (6675.50, -1754.65), (0.6, 0.3), "E/14,2", "F/14,2", ("RXYQ50THY1", 2), ("FXVQ500NY16", 4), "existente"),
 ("TS-CDM-04", (6614.18, -1796.45), (0.3, 0.6), "A/11,6", "B/11 norte", ("RXYQ50THY1", 2), ("FXVQ500NY16", 4), "existente"),
 ("TS-CDM-05", (6614.38, -1814.04), (0.3, 0.6), "A/10,0", "B/10,2", ("RXYQ50THY1", 2), ("FXVQ500NY16", 4), "existente"),
 ("TS-CDM-06", (6614.18, -1778.75), (0.3, 0.6), "A/12,4", "A/13", ("RXYQ50THY1", 1), ("FXVQ500NY16", 2), "posición propuesta"),
 ("TS-CDM-07", (6723.87, -1753.60), (0.3, 0.6), "J/14,4", "J/14,2", ("RXYQ50THY1", 2), ("FXVQ500NY16", 4), "posición propuesta"),
 ("TS-CDM-08", (6614.38, -1802.44), (0.3, 0.6), "A/10,8", "B/11 sur", ("RXYQ50THY1", 2), ("FXVQ500NY16", 4), "posición propuesta"),
 ("TS-CDM-09", (6684.00, -1785.45), (0.6, 0.3), "F/12,2", "G/12,2", ("RXYQ50THY1", 3), ("FXVQ500NY16", 6), "posición propuesta (lugar libre de la plataforma)"),
 ("TS-CDM-10", (6702.60, -1802.90), (0.6, 0.3), "H/11", "H/11", ("RXYQ50THY1", 3), ("FXVQ500NY16", 6), "posición propuesta (lugar libre de la plataforma)"),
 ("TS-CDM-11", (6722.80, -1780.30), (0.6, 0.3), "J/12 (cortina)", "J/12,2", ("RXYQ24THY1", 1), ("FXMQ250PVM", 2), "posición propuesta (lugar libre de la plataforma)"),
]
PLAT = {"A/6,6": (6611.93, -1872.14, 6614.43, -1865.2), "A/10,0": (6611.83, -1820.58, 6614.53, -1812.76),
        "A/10,8": (6611.83, -1810.07, 6614.53, -1801.99), "A/11,6": (6611.83, -1797.66, 6614.33, -1789.58),
        "A/12,4": (6611.83, -1785.54, 6614.33, -1777.46), "J/8,7": (6719.54, -1842.19, 6724.02, -1832.94),
        "J/14,4": (6721.18, -1754.89, 6724.02, -1746.77), "E/14,2": (6667.92, -1755.85, 6675.92, -1753.35),
        "F/12,2": (6681.92, -1785.85, 6689.92, -1783.35), "H/11": (6701.92, -1803.34, 6709.92, -1800.84),
        "J/12 (cortina)": (6722.24, -1780.6, 6725.06, -1776.04)}
if len(sys.argv) > 2:   # positions drawn by the user
    rects = []
    for e in ezdxf.readfile(sys.argv[2]).modelspace().query("LWPOLYLINE"):
        if e.dxf.layer == "291-E-POWR-PANL-N" and e.closed:
            xs, ys = [p[0] for p in e.get_points()], [p[1] for p in e.get_points()]
            rects.append(((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, round(max(xs) - min(xs), 2), round(max(ys) - min(ys), 2)))
    nb = []
    for row in B:
        x0, y0, x1, y1 = PLAT[row[3]]
        mine = [r for r in rects if x0 - 0.5 <= r[0] <= x1 + 0.5 and y0 - 0.5 <= r[1] <= y1 + 0.5]
        assert len(mine) == 1, (row[0], mine)   # one board per platform
        r = mine[0]; moved = abs(r[0] - row[1][0]) > 0.01 or abs(r[1] - row[1][1]) > 0.01
        if moved: print("movido por el usuario:", row[0], row[1], "->", (round(r[0], 3), round(r[1], 3)))
        nb.append((row[0], (round(r[0], 3), round(r[1], 3)), (r[2], r[3])) + row[3:7] + ("ubicado por el usuario" if moved else row[7],))
    B = nb
STD = [10, 16, 20, 25, 32, 40, 50, 63]
LBS = [25, 32, 40, 63]
mcb = lambda a: next(v for v in STD if v >= 1.25 * a)
lbs = lambda i: next(v for v in LBS if v >= i)
out = []
for bid, c, sz, pl, mt, (om, on), (im, inn), st in B:
    one = im.startswith("FXMQ")
    ia = FXMQ if one else FXVQ
    ib = round(sum(SYS[om]) * on + (max(ia for _ in range(1)) if one else ia * inn), 1)   # 1ph units on different phases: worst phase gets one
    out.append({"id": bid, "x_m": c[0], "y_m": c[1], "size_m": list(sz), "plataforma": pl, "montante": mt,
                "sistemas": [{"modelo": om, "cantidad": on, "modulos_a": SYS[om]}],
                "interiores": [{"modelo": im, "cantidad": inn, "mca_a": ia}],
                "seccionadores_pie_de_maquina": [{"equipo": f"{om} módulo {k + 1}", "cantidad": on, "mcb_a": mcb(a), "lbs_a": lbs(mcb(a)), "polos": 4} for k, a in enumerate(SYS[om])]
                + [{"equipo": im, "cantidad": inn, "mcb_a": mcb(ia), "lbs_a": lbs(mcb(ia)), "polos": 2 if one else 4}],
                "ib_a": ib, "estado": st})
json.dump({"nota": "Versión 6 (2026-12-17, E-110): manda el plano (el proyecto VRV de TM está desactualizado); cada plataforma es un sistema con su tablero "
                   "(sus interiores y los exteriores que suben por su montante). Cantidades del DWG: interiores dibujados en cada plataforma, sistemas exteriores "
                   "según las cañerías de cobre del multileader de cada montante, modelo según el texto del techo. Corrientes MCA de los diagramas de cableado "
                   "Daikin por modelo, simultaneidad 1,0. LBS a pie de máquina en cada módulo exterior y cada interior (In LBS >= In MCB, MCB = calibre siguiente "
                   "a 1,25 x MCA). Cargas monofásicas en fases distintas: la fase más cargada suma una.",
           "tableros": out, "total_ib_a": round(sum(b["ib_a"] for b in out), 1)},
          open(PR + "/03_datos/tableros-TS-CDM.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
p = PR + "/02_planos/PTA-TABLEROS.dxf"; d = ezdxf.readfile(p); m = d.modelspace()
for e in list(m): m.delete_entity(e)
for b in out:
    x, y = b["x_m"], b["y_m"]; w, h = b["size_m"]
    m.add_lwpolyline([(x + w/2, y + h/2), (x - w/2, y + h/2), (x - w/2, y - h/2), (x + w/2, y - h/2)], close=True, dxfattribs={"layer": "291-E-POWR-PANL-N"})
    m.add_line((x - w/2, y - h/2), (x + w/2, y + h/2), dxfattribs={"layer": "291-E-POWR-PANL-N"})   # E-156: diagonal (dos triángulos)
    tw = len(b["id"]) * 0.4 * 0.62 + 0.2; ex, ey = x + w/2 + 1.0, y + 0.9   # name on a leader, movable by declutter_xref.py (E-108)
    m.add_lwpolyline([(x + w/2, y), (ex, ey), (ex + tw, ey)], dxfattribs={"layer": "291-E-ANNO-IDEN"})
    m.add_text(b["id"], height=0.4, dxfattribs={"layer": "291-E-ANNO-IDEN", "style": "ARIAL", "insert": (ex + 0.1, ey + 0.08)})
d.saveas(p)
for b in out: print(b["id"], b["plataforma"], b["montante"], b["ib_a"])
print("total", round(sum(b["ib_a"] for b in out), 1))
