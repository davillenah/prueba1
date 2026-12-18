"""Ítems de la planilla de cotización para la instalación eléctrica de los tableros TS-CDM (E-145).

Lee los datos vigentes del proyecto y escribe items_cotizacion.json, que usa agregar_segmentos.ps1
para insertar segmentos nuevos en 04_Planillas_de_Cotizaciones sin modificar los existentes.
Uso: python items_cotizacion.py
"""
import json, collections
from pathlib import Path
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[2]
J = lambda p: json.loads((ROOT / p).read_text(encoding="utf8"))
circ = J("03_datos/circuitos-tableros.json")["circuitos"]
tabs = {t["id"]: t for t in J("03_datos/tableros-TS-CDM.json")["tableros"]}
acom = {a["tablero"]: a for a in J("03_datos/acometidas-v6.json")["acometidas"]}
bb = {t: b["codigo"] for b in J("03_datos/blindobarras-cliente.json")["blindobarras"] for t in b["tableros"]}
bal = J("03_datos/circuitos-tableros.json")["balance_y_diferenciales"]["tableros"]
res = J("03_datos/resultados-circuitos-v6.json")
lst = load_workbook(ROOT / "06_listados/listado-de-cables.xlsx", data_only=True)

def nh(i): return "NH00" if i <= 160 else ("NH1" if i <= 250 else "NH2")
def nf(x, d=1): return f"{x:.{d}f}".replace(".", ",")

segs = []
OBS = "Ingeniería E-144 (unifilares UNIFILAR-TS-CDM-01..11)"

# ---- 6A Plug-in y tableros
items = []
cnt = collections.Counter(a["proteccion_a"] for a in acom.values())
for i in sorted(cnt):
    tl = ", ".join(sorted(t for t, a in acom.items() if a["proteccion_a"] == i))
    items.append((f"Plug-in seccionable bajo carga con fusibles para blindobarra existente 400 A: LBS-F 4P {i} A con fusibles {nh(i)} gG {i} A, 380 V, incluye montaje sobre la blindobarra y conexionado ({tl})",
                  "un", cnt[i], "Blindobarras: ver tabla 4.6.3 del pliego"))
for t in sorted(tabs):
    cs = [c for c in circ if c["tablero"] == t]
    a = acom[t]
    mcb = collections.Counter((("4P" if c["fases"] == 3 else "2P"), c["in_a"]) for c in cs)
    rcd = {}
    for c in cs:
        d = c["diferencial"]; rcd[d["id"]] = (d["tipo"], d["polos"], d["in_a"], d["sensibilidad_ma"])
    rc = collections.Counter(rcd.values())
    txt_mcb = ", ".join(f"{n} MCB {p} C{i} 6 kA" for (p, i), n in sorted(mcb.items()))
    txt_rcd = ", ".join(f"{n} diferencial tipo {ty} {p}P {i} A {s} mA" for (ty, p, i, s), n in sorted(rc.items()))
    items.append((f"Tablero seccional {t} (plataforma {tabs[t]['plataforma']}), gabinete metálico IEC 61439-2 según unifilar: MCCB 4P {a['proteccion_a']} A 36 kA, "
                  f"barras {a['proteccion_a']} A 3F+N+PE, descargador TSH 20 kA con fusible NH00 63 A, pilotos RST con fusibles 2 A, medidor PM5000 con TI, "
                  f"{txt_rcd}, {txt_mcb}; reserva 20 %", "un", 1, f"Unifilar UNIFILAR-{t}; Ib {nf(a['ib_a'])} A"))
lbs = collections.Counter((c["lbs_a"], c["lbs_polos"], c["tipo"]) for c in circ)
for (i, p, ty), n in sorted(lbs.items()):
    dest = "módulos exteriores en cubierta, IP65" if ty == "exterior" else "unidades interiores bajo plataforma"
    items.append((f"Seccionador bajo carga a pie de máquina (LBS) {p}P {i} A en caja, bloqueable (LOTO), para {dest}", "un", n, OBS))
segs.append(("6A", "TABLEROS TS-CDM Y ALIMENTACIÓN DESDE BLINDOBARRA | Según documentación adjunta", items))

# ---- 6B Cables
items = []
DESC = {"Al XLPE": "Cable de aluminio 0,6/1,1 kV aislación XLPE IRAM 2178 (tipo Retenax Valio)",
        "Al PVC": "Cable de aluminio 0,6/1,1 kV aislación PVC IRAM 2178 (tipo Sintenax Valio)",
        "Cu PVC": "Cable de cobre 0,6/1,1 kV aislación PVC IRAM 2178 (tipo Sintenax Valio)",
        "PE unipolar": "Conductor de protección de cobre unipolar verde-amarillo IRAM NM 247-3"}
USO = {"3x185/95": "acometidas W0", "3x300/150": "acometidas W0", "3x95/50": "acometida W0 TS-CDM-06", "3x50/25": "acometida W0 TS-CDM-11",
       "3x25/16": "circuitos de módulos exteriores", "4x16": "circuitos de módulos exteriores TS-CDM-11",
       "4x4": "circuitos de unidades interiores FXVQ500NY16", "2x4": "circuitos de unidades interiores FXMQ250PVM"}
for r in list(lst["Cantidades"].iter_rows(values_only=True))[1:]:
    if not r[0] or not isinstance(r[3], (int, float)):
        continue
    cab, mat, net, buy = r
    if mat == "PE unipolar":
        d = f"{DESC[mat]} {cab.replace(' Cu', '')} mm²"
    else:
        d = f"{DESC[mat]} {cab} mm²" + (f", {USO[cab]}" if cab in USO else "")
    items.append((d, "m", round(buy, 1), f"Largo calculado {nf(net)} m + 10 % (listado de cables)"))
items.append(("Terminales, manguitos, precintos, identificación de cables en ambos extremos y materiales menores de conexionado", "gl", 1, OBS))
segs.append(("6B", "CONDUCTORES ELÉCTRICOS | Según listado de cables 107-XXXX-SOXXXXXX-E-LC-001", items))

# ---- 6C Canalizaciones
items = []
for r in list(lst["Bandejas"].iter_rows(values_only=True))[1:]:
    if not r[0] or not str(r[0]).startswith("BN-"):
        continue
    cod, pieza, un, cant, tramos = r
    if un == "m":
        items.append((f"{pieza} (bandeja escalera galvanizada en caliente, tramos de 3 m) - {cod}", "un", tramos, f"{nf(cant)} m netos"))
    else:
        items.append((f"{pieza} (bandeja escalera galvanizada en caliente) - {cod}", "un", cant, "Cómputo de los planos de bandejas"))
# E-147 (user data): ladder tray under the platform at NPT +4.20, terrace +7.06, busway +9.00
items.append(("Montante vertical de bandeja escalera junto a la montante termomecánica, desde la bandeja bajo plataforma hasta la cubierta (NPT +4,20 a +7,06, 2,86 m), con curvas verticales, soportes y tapa en el tramo exterior; ancho igual al de su bandeja",
              "un", len(tabs), "Una por tablero (circuitos UE); longitud a verificar in situ"))
items.append(("Subida vertical de bandeja escalera para la acometida W0, desde la bandeja bajo plataforma hasta el plug-in de la blindobarra (NPT +4,20 a +9,00, 4,80 m), con curvas verticales y soportes; ancho igual al de su bandeja de alimentación",
              "un", len(tabs), "Una por tablero; altura de blindobarra NPT +9,00 informada por el usuario, a verificar in situ"))
tray_m = sum(r[3] for r in list(lst["Bandejas"].iter_rows(values_only=True))[1:] if r[0] and str(r[0]).startswith("BN-ESC-") and r[2] == "m" and "-TP-" not in r[0])
items.append(("Conductor de cobre desnudo 16 mm² para continuidad y puesta a tierra de bandejas, con morsetos de unión", "m", round(tray_m * 1.1 + len(tabs) * 8, 0),
              f"Recorrido de bandejas {nf(tray_m)} m + 10 % + 8 m por tablero (montante 2,86 m y subida a blindobarra 4,80 m)"))
items.append(("Ménsulas, soportes, varillas roscadas, anclajes y bulonería para bandejas escalera (planta, montantes y cubierta)", "gl", 1, OBS))
cond = sum(s["length_m"] for x in res["inputs"] for s in x["route"] if s["kind"] == "conduit_air")
ncond = sum(1 for x in res["inputs"] if any(s["kind"] == "conduit_air" for s in x["route"]))
items.append(("Caño metálico semipesado RS32 a la vista, con cajas, curvas, conectores y fijaciones, para bajadas de bandeja a unidades interiores", "m", round(cond * 1.1, 0),
              f"{ncond} bajadas, {nf(cond)} m netos + 10 %; RS32: ocupación 36 % con 4x4 + PE 4"))
segs.append(("6C", "CANALIZACIONES ELÉCTRICAS | Bandejas escalera según planos PTA-BANDEJAS / PTA-CANALIZACIONES", items))

# ---- 6D Ensayos y relevamientos
items = [
    ("Relevamiento de la carga existente de cada blindobarra y medición u obtención del nivel de cortocircuito en los puntos de conexión (plug-in)", "gl", 1, "Pliego 4.6.3; dato requerido antes de la provisión"),
    ("Estudio de selectividad y regulación de protecciones con la aparamenta adquirida", "gl", 1, "Pendiente en memorias MC/SP"),
    ("Ensayos eléctricos: resistencia de aislación, continuidad de PE, disparo de diferenciales, resistencia de puesta a tierra y verificación de secuencia de fases, con protocolos", "gl", 1, "AEA 90364-7-771 / pliego 4.7"),
]
segs.append(("6D", "VERIFICACIONES Y ENSAYOS ELÉCTRICOS", items))

out = Path(__file__).parent / "items_cotizacion.json"
out.write_text(json.dumps([{"num": n, "titulo": t, "items": [dict(desc=d, un=u, cant=c, obs=o) for d, u, c, o in its]} for n, t, its in segs],
                          ensure_ascii=False, indent=1), encoding="utf8")
for n, t, its in segs:
    print(n, t, len(its))
    for d, u, c, o in its: print("   ", u, c, "|", d[:110])
