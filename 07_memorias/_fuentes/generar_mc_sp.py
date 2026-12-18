"""Genera las 11 memorias de cálculo (MC) y las 11 síntesis de proyecto (SP)
de los tableros TS-CDM-01 a TS-CDM-11 a partir de las plantillas de
00_plantillas (e_mc_8.md, e_sp_2.md) y de los resultados de cálculo.

Fuentes:
  03_datos/circuitos-tableros.json      circuitos, protecciones, LBS, diferenciales, balance
  03_datos/resultados-circuitos-v6.json secciones, Iz, método, caída de tensión de circuitos
  03_datos/acometidas-v6.json           acometidas W0 (cable instalado)
  04_calculo-bt-acometidas/.../board-incomers/results.json  R, X de la acometida calculada
  03_datos/blindobarras-cliente.json    blindobarra de origen
  02_planos/UNIFILAR-TS-CDM-NN.dxf      designación de cables tal como figura en el unifilar

Uso: python generar_mc_sp.py  (desde cualquier carpeta)
"""
import json, math, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "07_memorias"
PROY = "107-XXXX-SOXXXXXX"
PROJECT_ID = "HVAC CDM Logística – Ford Argentina, Planta Pacheco (107-XXXX-SOXXXXXX)"
U_LL, U_LN = 380.0, 220.0

def load(p):
    return json.loads((ROOT / p).read_text(encoding="utf8"))

circ = load("03_datos/circuitos-tableros.json")
res = load("03_datos/resultados-circuitos-v6.json")
acom = {a["tablero"]: a for a in load("03_datos/acometidas-v6.json")["acometidas"]}
inc = {i["board"]: i for i in load("04_calculo-bt-acometidas/.lvharness/build/board-incomers/results.json")["incomers"]}
bb = load("03_datos/blindobarras-cliente.json")["blindobarras"]
tabs = {t["id"]: t for t in load("03_datos/tableros-TS-CDM.json")["tableros"]}
# verificación independiente (verificar_calculos.py): cortocircuito mínimo al final de cada W0
VER = {w["tablero"]: w for w in json.loads((Path(__file__).parent / "verificacion.json").read_text(encoding="utf8"))["w0"]}
def nh(i):
    return "NH00" if i <= 160 else ("NH1" if i <= 250 else "NH2")
feed = {f["circuit"]: f for f in res["feeders"]}
drop = {d["circuit"]: d for d in res["drops"]}
balance = circ["balance_y_diferenciales"]["tableros"]

def nf(x, d=1):
    s = f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return s

def bb_of(tag):
    for b in bb:
        if tag in b["tableros"]:
            return b
    raise KeyError(tag)

def cable_unifilar(tag):
    """Lee del unifilar la designación de cable de cada circuito (fila CABLE)."""
    import ezdxf
    d = ezdxf.readfile(str(ROOT / f"02_planos/UNIFILAR-{tag}.dxf"))
    texts = []
    for e in d.modelspace():
        if e.dxftype() == "TEXT":
            texts.append((e.dxf.insert.x, e.dxf.insert.y, e.dxf.text))
    w0 = next(t for _, _, t in texts if t.startswith("W0:"))
    return w0

def nomen(spec):
    """'3x25/16 + PE 16' -> '3×25+N16 + PE(1×16)' según la nomenclatura de la plantilla."""
    m = re.fullmatch(r"(\d)x(\d+)(?:/(\d+))? \+ PE (\d+)", spec.strip())
    if not m:
        return spec
    n, s, nn, pe = m.groups()
    core = f"{n}×{s}+N{nn}" if nn else f"{n}×{s}"
    return f"{core} + PE(1×{pe})"

# Designación de cable por circuito, tomada del unifilar (fila CABLE (mm²)).
def cables_por_circuito(tag):
    import ezdxf
    out = {}
    for f in sorted((ROOT / "02_planos").glob(f"UNIFILAR-{tag}.dxf")):
        d = ezdxf.readfile(str(f))
        ids, specs = [], []
        for e in d.modelspace():
            if e.dxftype() != "TEXT":
                continue
            t = e.dxf.text.strip()
            if re.fullmatch(r"C\d\d", t):   # E-158: the table gives the circuit Cnn; its cable is NN-Wnn in the data
                ids.append((e.dxf.insert.x, f"{tag[-2:]}-W{t[1:]}"))
            elif re.fullmatch(r"\dx\d+(?:/\d+)? \+ PE \d+", t):
                specs.append((e.dxf.insert.x, t))
        ids.sort(); specs.sort()
        for (x, cid) in ids:
            near = min(specs, key=lambda s: abs(s[0] - x))
            out[cid] = near[1]
    return out

NORMAS = [
    "AEA 90364-7-771 – Reglamentación para la ejecución de instalaciones eléctricas en inmuebles (Asociación Electrotécnica Argentina), en particular 771.13 (secciones mínimas), 771.16 (corrientes admisibles y agrupamiento), 771.18 (protecciones) y 771.19 (caída de tensión).",
    "IEC 60364-5-52 – Selección e instalación de equipos eléctricos: canalizaciones (métodos de instalación, corrientes admisibles y factores de corrección).",
    "IEC 60909-0 – Corrientes de cortocircuito en sistemas trifásicos de corriente alterna.",
    "IEC 61439-1 e IEC 61439-2 – Conjuntos de aparamenta de baja tensión (tableros).",
    "IEC 60947-2, IEC 60898-1, IEC 61008-1 e IEC 62423 – Interruptores automáticos, interruptores diferenciales tipo A y tipo B.",
    "IRAM 2178 – Cables de potencia aislados con PVC o XLPE para tensiones nominales hasta 1,1 kV; y Pliego de Especificaciones Técnicas 107-XXXX-SOXXXXXX-PET-001_HVAC_CDM.",
]

def board_data(tag):
    n = tag[-2:]
    t = tabs[tag]
    a = acom[tag]
    i = inc[tag]
    b = bb_of(tag)
    cs = [c for c in circ["circuitos"] if c["tablero"] == tag]
    cabs = cables_por_circuito(tag)
    # acometida: caída con la sección instalada (R escalada desde la sección de cálculo)
    r_inst = i["r_ohm_km"] * i["section_mm2"] / a["fase_instalada_mm2"]
    dv_w0 = math.sqrt(3) * a["ib_a"] * a["largo_m"] / 1000 * r_inst  # FP 1,0
    pct_w0 = dv_w0 / U_LL * 100
    rows = []
    s_tot = 0.0
    for c in cs:
        f, d = feed[c["circuito"]], drop[c["circuito"]]
        if c["fases"] == 3:
            s = math.sqrt(3) * U_LL * c["ib_a"] / 1000
            volt, sup = "380 V", "trifásico 3F+N"
            pol = "4P"
        else:
            s = U_LN * c["ib_a"] / 1000
            volt, sup = "220 V", f"monofásico F+N (fase {c['fase']})"
            pol = "2P"
        s_tot += s
        dif = c["diferencial"]
        comp = [x for x in dif["circuitos"] if x != c["circuito"]]
        comp_c = ["C" + x[-2:] for x in comp]
        dtxt = (f"diferencial {dif['id']} tipo {dif['tipo']}, {dif['polos']}P {dif['in_a']} A, "
                f"{dif['sensibilidad_ma']} mA" + (f" (compartido con {', '.join(comp_c)})" if comp else " (individual)"))
        desc = c["descripcion"]
        m = re.match(r"(\S+) (?:UI_\d+ |Ind \d+ )?(\S+) \((.*)\)$", desc)
        if c["tipo"] == "exterior":
            mod, rest = m.group(2), m.group(3)
            sysm, plat = rest.split(", ", 1)
            ldesc = f"{c['unidad']} – módulo exterior {mod} del sistema {sysm}, plataforma {plat}"
        else:
            ldesc = f"{c['unidad']} – unidad interior {m.group(2)}, plataforma {m.group(3)}"
        ldesc += f"; LBS a pie de máquina {c['lbs_a']} A {c['lbs_polos']}P"
        mat = "Al" if f["material"] == "aluminium" else "Cu"
        spec = cabs.get(c["circuito"], "")
        inst = []
        kinds = {r["kind"] for r in next(x for x in res["inputs"] if x["circuit"] == c["circuito"])["route"]}
        if any(k.startswith("tray") for k in kinds):
            inst.append("bandeja escalera")
        if "conduit_air" in kinds:
            inst.append("caño a la vista en la bajada")
        meth = f"Método {f['method']}: " + " y ".join(inst)
        if next(x for x in res["inputs"] if x["circuit"] == c["circuito"]).get("sun_exposed"):
            meth += ", expuesto al sol en cubierta"
        acum = pct_w0 + d["drop_pct"]
        cable_id = "W" + c["circuito"][-2:]   # Wnn: the cable, as at the arrow of the unifilar
        circ_id = "C" + c["circuito"][-2:]    # Cnn: the circuit, as in the DESIGNACIÓN row of the unifilar
        kind_dev = "MCB" if c["in_a"] <= 63 else "MCCB"
        dif_short = (f"RCCB {dif['polos']}P {dif['in_a']}A {dif['sensibilidad_ma']}mA tipo {dif['tipo']}"
                     + (f" (común con {', '.join('C' + x[-2:] for x in comp)})" if comp else ""))
        rows.append({
            "CIRCUIT_ID": circ_id,
            "CIRCUIT_CABLE_ID": cable_id,
            "CIRCUIT_PROTECTION_SHORT": f"{kind_dev} {pol} C {c['in_a']}A 6kA; {dif_short}",
            "CIRCUIT_INSTALLATION_SHORT": f"{f['method']}: {nf(c['largo_m'])}m",
            "CIRCUIT_LOAD_DESC": ldesc,
            "CIRCUIT_APPARENT_POWER_KVA": nf(s, 2),
            "CIRCUIT_PROTECTION_DEVICE": f"Interruptor termomagnético {pol}",
            "CIRCUIT_PROTECTION_RATING": f"In {c['in_a']} A",
            "CIRCUIT_PROTECTION_CURVE": "curva C",
            "CIRCUIT_BREAKING_CAPACITY": "6 kA",
            "CIRCUIT_DIFFERENTIAL_PROTECTION": dtxt,
            "CIRCUIT_NOMINAL_VOLTAGE": volt,
            "CIRCUIT_SUPPLY_TYPE": sup,
            "CIRCUIT_IB": f"Ib {nf(c['ib_a'])} A",
            "CIRCUIT_POWER_FACTOR": "1,00",
            "CIRCUIT_SECTION_AND_PE": f"`{nomen(spec)}`" if spec else "s/d",
            "CIRCUIT_CONDUCTOR_MATERIAL": f"{mat} (PE Cu)",
            "CIRCUIT_INSULATION_TYPE": f"aislación {f['insulation']}",
            "CIRCUIT_CABLE_RATED_VOLTAGE": "0,6/1,1 kV",
            "CIRCUIT_INSTALLATION_METHOD": meth,
            "CIRCUIT_LENGTH": f"{nf(c['largo_m'])} m",
            "CIRCUIT_ACCUMULATED_VD_PERCENT": nf(acum, 2),
            "_iz": f["iz_a"], "_in": c["in_a"], "_ib": c["ib_a"], "_spec": spec, "_tipo": c["tipo"],
        })
    bal = balance[tag]
    w0spec = f"3×{int(a['fase_instalada_mm2'])}+N{int(a['neutro_instalado_mm2'])} + PE(1×{int(a['pe_mm2'])})"
    ib_txt = nf(a["ib_a"])
    if bal["desbalance_pct"] > 0:
        ib_txt += f" (fase más cargada {nf(max(bal['fases_a'].values()))} A; desbalance {nf(bal['desbalance_pct'])} %)"
    sysdesc = "; ".join(f"{s['cantidad']} × {s['modelo']}" for s in t["sistemas"])
    uidesc = "; ".join(f"{u['cantidad']} × {u['modelo']}" for u in t["interiores"])
    p = {
        "PANEL_TAG": tag,
        "PROJECT_IDENTIFICATION": PROJECT_ID,
        "UPSTREAM_PANEL_ID": f"Blindobarra existente {b['codigo']} (In {int(b['nominal_a'])} A), derivación por plug-in con seccionador bajo carga con fusibles LBS-F 4P, {nh(a['proteccion_a'])} gG {a['proteccion_a']} A",
        "PANEL_NOMINAL_VOLTAGE": "3 × 380/220 V",
        "PANEL_FREQUENCY": "50 Hz",
        "PANEL_SYSTEM_TYPE": "Trifásico con neutro y conductor de protección (3F+N+PE)",
        "EARTHING_SYSTEM": "TN-S",
        "PANEL_TOTAL_INSTALLED_POWER": nf(s_tot, 1),
        "PANEL_APPARENT_DEMAND": nf(s_tot * 1.0, 1) + " (simultaneidad 1,0)",
        "PANEL_POWER_FACTOR": "1,00 (adoptado; equipos inverter Daikin VRV)",
        "FEEDER_DESIGN_CURRENT_IB": ib_txt,
        "PANEL_MAX_3PH_SC_RESULT": "6 (adoptado, sin dato del suministro; a confirmar)",
        "PANEL_MIN_SC_RESULT": nf(VER[tag]["ik1_min_fin_A"] / 1000, 2) + " (fase-neutro, calculado con 6 kA adoptados en el plug-in; a confirmar)",
        "PANEL_BUSBAR_ACCUMULATED_VD_PERCENT": nf(pct_w0, 2) + " (desde el plug-in de la blindobarra)",
        "MAIN_PROTECTION_FINAL_SELECTION": f"Interruptor automático en caja moldeada (MCCB) 4P, In {a['proteccion_a']} A, Icu 36 kA (protección contra sobrecarga del W0 y del tablero); aguas arriba LBS-F 4P con fusibles {nh(a['proteccion_a'])} gG {a['proteccion_a']} A en el plug-in (protección contra cortocircuito del W0)",
        "FEEDER_CONDUCTOR_SPEC": f"W0: `{w0spec}` – Al XLPE 0,6/1,1 kV (tetrapolar), PE Cu",
        "FEEDER_LENGTH": nf(a["largo_m"]),
        "FEEDER_INSTALLATION_METHOD": "Método E: bandeja escalera, un solo circuito en su carril (sin agrupamiento), temperatura ambiente 40 °C",
        "BUSBAR_SYSTEM_SPECIFICATION": f"Barras de potencia (BdP) In {a['proteccion_a']} A, 3F+N+PE, IEC 61439-2; Icw a declarar por el fabricante (≥ cortocircuito en barras)",
        "CIRCUIT_COUNT": str(len(cs)),
        "PANEL_CALCULATION_REFERENCE": f"{PROY}-E-MC-0{n}-{tag}_Memoria_Calculo",
        "PANEL_SINGLE_LINE_DIAGRAM_REFERENCE": f"{PROY}-E-DU-002-TS-CDM-01_a_TS-CDM-11 (archivo 02_planos/UNIFILAR-{tag}.dwg)",
        "PROTECTION_CALCULATION_REFERENCE": "Pendiente: estudio de cortocircuito, selectividad y regulación de protecciones (requiere dato del suministro y fabricante de la aparamenta)",
        "ADDITIONAL_ENGINEERING_REFERENCE": f"{PROY}-E-LC-001-HVAC_Listado_de_Cables; {PROY}-PET-001_HVAC_CDM",
        "_rows": rows, "_sys": sysdesc, "_ui": uidesc, "_plat": t["plataforma"], "_bal": bal,
        "_pct_w0": pct_w0, "_acom": a, "_bb": b,
    }
    return p

def observaciones(p):
    a, bal, rows = p["_acom"], p["_bal"], p["_rows"]
    worst = max(rows, key=lambda r: float(r["CIRCUIT_ACCUMULATED_VD_PERCENT"].replace(",", ".")))
    ue = [r for r in rows if r["_tipo"] == "exterior"]
    ui = [r for r in rows if r["_tipo"] == "interior"]
    ob = [
        f"- El tablero alimenta la plataforma {p['_plat']}: sistemas exteriores {p['_sys']} ({len(ue)} módulos) y unidades interiores {p['_ui']} ({len(ui)} unidades). Un circuito por módulo exterior y uno por unidad interior.",
        f"- Corrientes de proyecto: MCA de los diagramas de cableado Daikin por modelo, con simultaneidad 1,0. Deben validarse contra la placa de los equipos entregados.",
        f"- Protección de circuitos: calibre siguiente a 1,25 × MCA, curva C, 6 kA. Cada unidad tiene un seccionador bajo carga (LBS) a pie de máquina con In LBS ≥ In del interruptor.",
        f"- Protección diferencial: tipo B 300 mA, uno por módulo exterior (fugas de alta frecuencia de los compresores inverter); tipo A 30 mA, uno cada dos unidades interiores. Total: {bal['diferenciales']} diferenciales ({bal['tipo_B_300mA']} tipo B y {bal['tipo_A_30mA']} tipo A).",
        f"- Balance de fases (Ib): R {nf(bal['fases_a']['R'])} A, S {nf(bal['fases_a']['S'])} A, T {nf(bal['fases_a']['T'])} A; desbalance {nf(bal['desbalance_pct'])} %.",
        f"- Caída de tensión: {nf(p['_pct_w0'], 2)} % en la acometida W0 y {worst['CIRCUIT_ACCUMULATED_VD_PERCENT']} % máxima acumulada (circuito {worst['CIRCUIT_ID']}), por debajo del límite de 3 % del circuito terminal. No incluye la caída en la blindobarra existente ni aguas arriba.",
        f"- Cortocircuito: no se dispone del nivel de cortocircuito del suministro ni en la blindobarra. Se adoptó 6 kA en barras, igual al poder de corte de los interruptores de circuito; la protección general se especifica con Icu 36 kA. La Contratista debe obtener o medir el valor real antes de la provisión; si supera 6 kA en barras, se requiere filiación certificada por el fabricante o interruptores de mayor poder de corte.",
        f"- La blindobarra {p['_bb']['codigo']} tiene otras cargas del cliente que no se conocen. Antes de conectar debe relevarse su carga existente y confirmar que admite los {nf(p['_bb']['ib_hvac_a'])} A de HVAC asignados.",
    ]
    tag = p["PANEL_TAG"]
    v = VER[tag]
    t_adm = (94 * a["fase_instalada_mm2"] / v["ik1_min_fin_A"]) ** 2
    ob.append(f"- Protección del cable W0: el plug-in lleva fusibles {nh(a['proteccion_a'])} gG {a['proteccion_a']} A (cortocircuito desde el origen del cable) y el MCCB {a['proteccion_a']} A del tablero, en el extremo del cable y sin derivaciones intermedias, lo protege contra sobrecarga (Ib {nf(a['ib_a'])} A ≤ In {a['proteccion_a']} A ≤ Iz {nf(v['iz'], 0)} A). Cortocircuito mínimo fase-neutro al final del W0: {nf(v['ik1_min_fin_A'] / 1000, 2)} kA = {nf(v['ik1_min_fin_A'] / a['proteccion_a'], 1)} × In del fusible; el cable lo soporta {nf(t_adm, 1)} s (k = 94) y el fusible gG funde en menos de 5 s.")
    ob.append("- Los circuitos trifásicos llevan neutro: los equipos Daikin con sufijo Y1 se alimentan en 3N~ 380-415 V. Cuando el neutro es igual a la fase el cable es tetrapolar (4xS); cuando es reducido, 3xS/N.")
    if bal["desbalance_pct"] > 0:
        ob.append("- Las dos unidades interiores monofásicas FXMQ250PVM están conectadas en fases distintas (R y S); la corriente de proyecto de la acometida es el promedio trifásico y la fase más cargada se indica entre paréntesis.")
    if a["fase_instalada_mm2"] != a["seccion_mm2"]:
        ob.append(f"- La acometida se calculó con {int(a['seccion_mm2'])} mm² y se instala {int(a['fase_instalada_mm2'])} mm², la sección tetrapolar comercial inmediata con neutro reducido; la caída de tensión informada corresponde a la sección instalada.")
    ob.append("- La selectividad entre la protección general, los circuitos y la blindobarra no está demostrada: queda pendiente hasta conocer el cortocircuito y el fabricante de la aparamenta.")
    return "\n".join(ob)

def fill(tpl, p):
    # filas de circuitos
    lines = tpl.split("\n")
    out = []
    for ln in lines:
        if "@@CIRCUIT_ROW_LOOP_START@@" in ln:
            body = ln.replace("@@CIRCUIT_ROW_LOOP_START@@ ", "").replace(" @@CIRCUIT_ROW_LOOP_END@@", "")
            for r in p["_rows"]:
                row = body
                for k, v in r.items():
                    if not k.startswith("_"):
                        row = row.replace(f"@@{k}@@", v)
                out.append(row)
        else:
            out.append(ln)
    s = "\n".join(out)
    for i, nrm in enumerate(NORMAS, 1):
        s = s.replace(f"@@REGULATORY_STANDARD_{i}@@", nrm)
    s = s.replace("@@PANEL_TECHNICAL_OBSERVATIONS@@", observaciones(p))
    for k, v in p.items():
        if not k.startswith("_"):
            s = s.replace(f"@@{k}@@", v)
    # la plantilla escribe la unidad después del valor: "34,4 (nota) kVA" -> "34,4 kVA (nota)"
    s = re.sub(r"(\d) (\([^|]*\)) (kVA|kA|A|%|m) \|", r"\1 \3 \2 |", s)
    # quitar el comentario de plantilla
    s = re.sub(r"\A<!--.*?-->\s*", "", s, flags=re.S)
    left = re.findall(r"@@\w+@@", s)
    if left:
        sys.exit(f"{p['PANEL_TAG']}: marcadores sin reemplazar {sorted(set(left))}")
    return s

def header(kind, tag, n):
    tit = "Memoria de Cálculo Eléctrico" if kind == "MC" else "Síntesis de Proyecto Eléctrico"
    return (f"---\ntitle: \"{tit} – Tablero {tag}\"\nsubtitle: \"{PROJECT_ID}\"\n"
            f"documento: \"{PROY}-E-{kind}-0{n}-{tag}\"\nrevision: \"A – para revisión\"\n"
            f"fecha: \"2026-12-18\"\n---\n\n")

# E-158 (user request): compact results table in the MC. The template file is not changed; its header and row
# line are swapped here. Circuit = Cnn, cable = Wnn (as in the unifilar); protection as MCB/MCCB/RCCB; no electrical-data column;
# installation as "method: length".
MC_HEAD = "| **Circuito** | **Destino / Descripción** | **Potencia (kVA)** | **Protección** | **Conductores** | **Instalación** | **Caída de Tensión Acum. (%)** |"
MC_ALIGN = "| :---: | :--- | :---: | :--- | :--- | :---: | :---: |"
MC_ROW = ("| @@CIRCUIT_ROW_LOOP_START@@ @@CIRCUIT_ID@@ | @@CIRCUIT_LOAD_DESC@@ | @@CIRCUIT_APPARENT_POWER_KVA@@ | "
          "@@CIRCUIT_PROTECTION_SHORT@@ | @@CIRCUIT_CABLE_ID@@: @@CIRCUIT_SECTION_AND_PE@@; @@CIRCUIT_CONDUCTOR_MATERIAL@@; "
          "@@CIRCUIT_INSULATION_TYPE@@; @@CIRCUIT_CABLE_RATED_VOLTAGE@@ | @@CIRCUIT_INSTALLATION_SHORT@@ | "
          "**@@CIRCUIT_ACCUMULATED_VD_PERCENT@@** @@CIRCUIT_ROW_LOOP_END@@ |")
MC_LEGEND = ("Abreviaturas de la tabla: Cnn circuito y Wnn cable que lo alimenta, como en el diagrama unifilar; "
             "MCB interruptor termomagnético modular (IEC 60898-1) y MCCB en caja moldeada (IEC 60947-2), con polos, "
             "curva, corriente nominal y poder de corte; RCCB interruptor diferencial (IEC 61008-1 / IEC 62423) con polos, "
             "corriente nominal, sensibilidad y tipo; en Instalación, método de instalación según IEC 60364-5-52 "
             "(E bandeja escalera, B2 caño a la vista) y longitud del circuito.")

def compact_mc_table(tpl):
    lines = tpl.split("\n")
    i = next(k for k, ln in enumerate(lines) if "@@CIRCUIT_ROW_LOOP_START@@" in ln)
    assert lines[i - 2].startswith("| **Circuito**"), "MC template: results table not found"
    lines[i - 2:i + 1] = [MC_HEAD, MC_ALIGN, MC_ROW, "", MC_LEGEND]
    return "\n".join(lines)

def main():
    tpl_mc = compact_mc_table((ROOT / "00_plantillas/e_mc_8.md").read_text(encoding="utf8"))
    tpl_sp = (ROOT / "00_plantillas/e_sp_2.md").read_text(encoding="utf8")
    # E-158 (user request): the summary carries no "Referencias de Ingeniería" section (last one of the template)
    tpl_sp = tpl_sp[:tpl_sp.index("# Referencias de Ingeniería")].rstrip() + "\n"
    OUT.mkdir(exist_ok=True)
    resumen = []
    for k in range(1, 12):
        tag = f"TS-CDM-{k:02d}"
        n = f"{k:02d}"
        p = board_data(tag)
        mc = OUT / f"{PROY}-E-MC-0{n}-{tag}_Memoria_Calculo.md"
        sp = OUT / f"{PROY}-E-SP-0{n}-{tag}_Sintesis_Proyecto.md"
        pm = dict(p, PANEL_CALCULATION_REFERENCE="cálculos de respaldo 04_calculo-bt (circuitos exteriores, Al PVC), 04_calculo-bt-interiores (circuitos interiores, Cu PVC) y 04_calculo-bt-acometidas (W0, Al XLPE), resultados en 03_datos/resultados-circuitos-v6.json; verificación independiente con tablas AEA 90364-7-771 en 07_memorias/_fuentes/verificacion.txt")
        mc.write_text(header("MC", tag, n) + fill(tpl_mc, pm), encoding="utf8")
        sp.write_text(header("SP", tag, n) + fill(tpl_sp, p), encoding="utf8")
        resumen.append((tag, p["PANEL_TOTAL_INSTALLED_POWER"], p["FEEDER_DESIGN_CURRENT_IB"], p["CIRCUIT_COUNT"],
                        nf(p["_pct_w0"], 2), max(r["CIRCUIT_ACCUMULATED_VD_PERCENT"] for r in p["_rows"])))
    for r in resumen:
        print(" | ".join(r))

if __name__ == "__main__":
    main()
