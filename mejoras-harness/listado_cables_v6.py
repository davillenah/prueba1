"""Cable list v6 (E-121): every cable of the project, busway -> board -> unit, with its load, cable, route, protection and drop.
Reads the LV results (04_calculo-bt, 04_calculo-bt-acometidas) and the project data; writes 06_listados/listado-de-cables.xlsx.
Cable text follows the harness cable list order (cores x section mm2, material, insulation); no brand names (E-120).
usage: listado_cables_v6.py <project folder>
"""
import json, math, sys
from collections import defaultdict
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter

PR = sys.argv[1]; D = PR + "/03_datos/"; B = PR + "/04_calculo-bt/.lvharness/build/"
J = lambda p: json.load(open(p, encoding="utf-8"))
rows = J(D + "circuitos-tableros.json")["circuitos"]
RC = J(D + "resultados-circuitos-v6.json")   # E-125: UE Al, UI Cu
fe = {f["circuit"]: f for f in RC["feeders"]}
vd = {v["circuit"]: v for v in RC["drops"]}
fin = {f["circuit"]: f for f in RC["inputs"]}
pw = {c["id"]: c["power_w"] for b in J(PR + "/04_calculo-bt/inputs/load-schedule.json")["boards"] for c in b["circuits"]}
inc = {i["board"]: i for i in J(PR + "/04_calculo-bt-acometidas/.lvharness/build/board-incomers/results.json")["incomers"]}
aco = {a["tablero"]: a for a in J(D + "acometidas-v6.json")["acometidas"]}
tab = {t["id"]: t for t in J(D + "tableros-TS-CDM.json")["tableros"]}
BB = {t: b["codigo"] for b in J(D + "blindobarras-cliente.json")["blindobarras"] for t in b["tableros"]}
MAT = {"aluminium": "Al", "copper": "Cu"}; U = 380
g = lambda v: f"{v:g}"


def cable(f):
    s, n = g(f["section_mm2"]), g(f["neutral_mm2"])
    core = (f"3x{s}/{n}" if n != s else f"4x{s}") if f["phases"] == 3 else f"2x{s}"   # E-144: 3N~ loads carry a neutral
    return core, f"{MAT[f['material']]} {f['insulation']}", f"1x{g(f['pe_mm2'])} Cu"


def route_txt(cid):
    k = defaultdict(float)
    for s in fin[cid]["route"]:
        k["bandeja escalera" if s["kind"].startswith("tray") else "caño"] += s["length_m"]
    return " + ".join(f"{n} {v:.1f} m" for n, v in k.items())


feeders, circuits = [], []
for bid in sorted(tab):
    if bid not in aco: continue
    a, i = aco[bid], inc[bid]
    # drop of the installed section: resistance scaled from the calculated one (R ~ 1/S, same material)
    r = i["r_ohm_km"] * i["section_mm2"] / a["fase_instalada_mm2"]
    du = 100 * math.sqrt(3) * a["ib_a"] * a["largo_m"] / 1000 * r / U
    core = f"3x{a['cable_catalogo']}" if "/" in a["cable_catalogo"] else f"4x{a['cable_catalogo']}"
    bc = [r_ for r_ in rows if r_["tablero"] == bid]
    feeders.append(dict(id=f"{bid}-W0", desde=f"Blindobarra {BB[bid]} (plug-in)", hasta=f"{bid} (plataforma {tab[bid]['plataforma']})",
                        carga=f"{len(bc)} circuitos HVAC", p_kw=round(sum(pw[r_['circuito']] for r_ in bc) / 1000, 1), fases="RST", ib=round(a["ib_a"], 1),
                        prot=f"Plug-in LBS-F gG {a['proteccion_a']} A + MCCB {a['proteccion_a']} A", dif="", cable=core, ais="Al XLPE", pe=f"1x{g(a['pe_mm2'])} Cu",
                        largo=round(a["largo_m"], 1), ruta=f"bandeja escalera {a['largo_m']:.1f} m", iz=round(a["iz_a"], 1), du=round(du, 2)))
for r_ in rows:
    f = fe[r_["circuito"]]; core, ais, pe = cable(f); dif = r_.get("diferencial") or {}
    circuits.append(dict(id=r_["circuito"], desde=r_["tablero"], hasta=r_["descripcion"], tipo=r_["tipo"], carga=r_["unidad"],
                         p_kw=round(pw[r_["circuito"]] / 1000, 1), fases="RST" if r_["fases"] == 3 else r_["fase"], ib=round(r_["ib_a"], 1),
                         prot=f"MCB C{r_['in_a']} + LBS {r_['lbs_a']} A", dif=f"{dif.get('id', '')} {dif.get('sensibilidad_ma', '')} mA tipo {dif.get('tipo', '')}".strip(),
                         cable=core, ais=ais, pe=pe, largo=round(r_["largo_m"], 1), ruta=route_txt(r_["circuito"]), iz=round(f["iz_a"], 1),
                         du=round(vd[r_["circuito"]]["drop_pct"], 2)))

wb = Workbook(); H = Font(bold=True, color="FFFFFF"); HF = PatternFill("solid", fgColor="1F4E78"); thin = Side(style="thin", color="999999")


def sheet(ws, head, data, widths):
    ws.append(head)
    for c in ws[1]: c.font = H; c.fill = HF; c.alignment = Alignment(wrap_text=True, vertical="center")
    for d in data: ws.append(d)
    for row in ws.iter_rows():
        for c in row: c.border = Border(top=thin, bottom=thin, left=thin, right=thin)
    for k, w in enumerate(widths, 1): ws.column_dimensions[get_column_letter(k)].width = w
    ws.freeze_panes = "A2"; ws.auto_filter.ref = ws.dimensions


# 1. summary per board
ws = wb.active; ws.title = "Resumen por tablero"
res = []
for f_ in feeders:
    bid = f_["hasta"].split(" ")[0]; bc = [c for c in circuits if c["desde"] == bid]
    tot = max((f_["du"] + c["du"] for c in bc), default=0)
    res.append([bid, tab[bid]["plataforma"], BB[bid], sum(c["tipo"] == "exterior" for c in bc), sum(c["tipo"] == "interior" for c in bc),
                f_["p_kw"], f_["ib"], f_["prot"], f"{f_['cable']} {f_['ais']} + PE {f_['pe'][2:-3]} mm² Cu", f_["largo"], f_["du"], round(tot, 2)])
sheet(ws, ["Tablero", "Plataforma", "Blindobarra (código cliente)", "Circuitos UE", "Circuitos UI", "Potencia [kW]", "Ib [A]", "Protección entrada",
           "Acometida W0", "Largo W0 [m]", "Caída W0 [%]", "Caída máx. blindobarra→unidad [%]"], res, [11, 10, 22, 9, 9, 10, 8, 14, 32, 10, 9, 14])
ws.append([]); ws.append(["Total", "", "", sum(r[3] for r in res), sum(r[4] for r in res), round(sum(r[5] for r in res), 1), round(sum(r[6] for r in res), 1)])
for c in ws[ws.max_row]: c.font = Font(bold=True)

# 2. cable list
ws = wb.create_sheet("Listado de cables")
data = [[x["id"], x["desde"], x["hasta"], x["carga"], x["p_kw"], x["fases"], x["ib"], x["prot"], x["dif"], x["cable"], x["ais"], x["pe"], x["largo"], x["ruta"], x["iz"], x["du"]]
        for x in feeders + circuits]
sheet(ws, ["Cable", "Desde", "Hasta", "Carga", "P [kW]", "Fases", "Ib [A]", "Protección", "Diferencial", "Conductores [mm²]", "Material / aislación",
           "PE [mm²]", "Largo [m]", "Recorrido", "Iz [A]", "Caída [%]"], data, [12, 30, 44, 16, 8, 6, 8, 22, 22, 13, 12, 10, 9, 36, 8, 9])

# 3. quantities
ws = wb.create_sheet("Cantidades")
q = defaultdict(float)
for x in feeders + circuits:
    q[(x["cable"], x["ais"])] += x["largo"]; q[(x["pe"], "PE unipolar")] += x["largo"]
data = [[k[0], k[1], round(v, 1), round(v * 1.10, 1)] for k, v in sorted(q.items(), key=lambda t: (t[0][1], t[0][0]))]
sheet(ws, ["Cable [mm²]", "Material / aislación", "Largo calculado [m]", "Largo a proveer +10 % [m]"], data, [16, 22, 18, 22])
ws.append([]); ws.append(["Largos de cálculo: recorrido por bandeja + 2 m por extremo (W0) o + reserva de conexión (circuitos). El +10 % es reserva de compra."])

# 4. tray parts (E-135): from canalizaciones_v6, codes of the drawing harness
_bm = json.load(open(PR + "/03_datos/bandejas-materiales-v6.json", encoding="utf-8"))
ws = wb.create_sheet("Bandejas")
data = [[r["codigo"], r["descripcion"], r["unidad"], r["cantidad"], r.get("tramos_3m", "")] for r in _bm["piezas"]]
sheet(ws, ["Código", "Pieza", "Unidad", "Cantidad", "Tramos de 3 m"], data, [26, 40, 8, 10, 14])
ws.append([]); ws.append([_bm["nota"]])
if _bm.get("solapes"):
    ws.append([]); ws.append(["Solapes de piezas (plano, desde, hasta, ancho mm, falta m)"])
    for x in _bm["solapes"]: ws.append([x["plano"], f"{x['desde'][0]:.2f}, {x['desde'][1]:.2f}", f"{x['hasta'][0]:.2f}, {x['hasta'][1]:.2f}", x["ancho_mm"], x["falta_m"]])

ws = wb.create_sheet("Notas")
for t in ["Listado de cables - HVAC CDM Logística (tableros TS-CDM-01 a 11).",
          "Cálculo: 291-lv-module, AEA 90364-7-771, ambiente 40 °C; secciones verificadas con bandeja escalera (fila 5 de 771.16.IV).",
          "Circuitos de unidades exteriores: Al PVC multipolar; de unidades interiores: Cu PVC multipolar; PE Cu unipolar aparte. Acometidas W0: Al XLPE multipolar + PE Cu unipolar.",
          "Protección de cada circuito: MCB en tablero + LBS a pie de máquina. Diferenciales: ver columna; UE tipo B 300 mA, UI tipo A 30 mA.",
          "Caída de W0 calculada con la sección instalada; caída total = W0 + circuito. No incluye la caída de la blindobarra.",
          "Blindobarras: código del plano del cliente (Planta Eléctrica).",
          "Sección mínima de todos los cables: 4 mm² (criterio del proyecto).",
          "Terraza: bandejas escalera con tapa (troncales y ramales a cada módulo)."]:
    ws.append([t])
ws.column_dimensions["A"].width = 120
import os
os.makedirs(PR + "/06_listados", exist_ok=True)
out = PR + "/06_listados/listado-de-cables.xlsx"; wb.save(out)
print(out, "| W0", len(feeders), "| circuitos", len(circuits), "| potencia total", round(sum(f_["p_kw"] for f_ in feeders), 1), "kW | Ib total", round(sum(f_["ib"] for f_ in feeders), 1), "A")
for k, v in sorted(q.items(), key=lambda t: (t[0][1], t[0][0])): print(f"  {k[0]:>14} {k[1]:<18} {v:7.1f} m")
