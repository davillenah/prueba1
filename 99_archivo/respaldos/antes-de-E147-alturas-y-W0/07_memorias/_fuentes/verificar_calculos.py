"""Verificación independiente de los cálculos BT de los tableros TS-CDM-01..11.

No usa el código del harness: recalcula con las tablas AEA 90364-7-771 (leídas,
sin modificar, de 291-lv-module/knowledge/standards) y compara con
03_datos/resultados-circuitos-v6.json, 03_datos/acometidas-v6.json y los unifilares.

Uso: python verificar_calculos.py  -> imprime hallazgos y escribe verificacion.json
"""
import json, math, re
from pathlib import Path
import ezdxf

ROOT = Path(__file__).resolve().parents[2]
STD = ROOT.parents[1] / "291-lv-module/knowledge/standards/aea-90364/tables"
U_LL, U_LN = 380.0, 220.0
STD_IN = [6, 10, 13, 16, 20, 25, 32, 40, 50, 63, 80, 100, 125, 160, 200, 250, 315, 400, 500, 630]

def J(p): return json.loads(Path(p).read_text(encoding="utf8"))
circ = J(ROOT / "03_datos/circuitos-tableros.json")
res = J(ROOT / "03_datos/resultados-circuitos-v6.json")
acom = {a["tablero"]: a for a in J(ROOT / "03_datos/acometidas-v6.json")["acometidas"]}
t3 = J(STD / "771-16-III-admissible-current.json")
grp = J(STD / "771-16-IV-grouping-air.json")["grids"][0]["rows"]
inputs = {x["circuit"]: x for x in res["inputs"]}
feeds = {x["circuit"]: x for x in res["feeders"]}
drops = {x["circuit"]: x for x in res["drops"]}

def grid(name):
    g = next(g for g in t3["grids"] if g["name"] == name)
    return g["columns"], {r[0]: r for r in g["rows"]}

def iz_base(material, insul, method, loaded, s):
    cols, rows = grid(f"{insul.lower()}_b2ce_{'aluminium' if material.startswith('al') else 'copper'}")
    return rows[s][cols.index(f"{method}_{loaded}x")]

def k_grp(item, n):
    row = next(r for r in grp if r[0] == item)
    circs, f = row[3], row[4]
    n = min(n, max(circs))
    return f[circs.index(n)] if n in circs else f[max(i for i, c in enumerate(circs) if c <= n)]

# resistencias a 20 °C (IEC 60228, clase 2) y temperatura de servicio
R20 = {("cu", 4): 4.61, ("cu", 16): 1.15, ("al", 16): 1.91, ("al", 25): 1.20, ("al", 50): 0.641,
       ("al", 35): 0.868, ("al", 70): 0.443, ("al", 95): 0.320, ("al", 120): 0.253, ("al", 150): 0.206,
       ("al", 185): 0.164, ("al", 240): 0.125, ("al", 300): 0.100, ("cu", 2.5): 7.41, ("cu", 6): 3.08}
ALPHA = {"cu": 0.00393, "al": 0.00403}
def r_op(mat, s, theta):
    return R20[(mat, s)] * (1 + ALPHA[mat] * (theta - 20))

# k adiabático (IEC 60364-5-54 tabla 43A / 54.2-54.3)
K_PHASE = {("cu", "PVC"): 115, ("al", "PVC"): 76, ("al", "XLPE"): 94, ("cu", "XLPE"): 143}
K_PE_SEP_CU = 143  # PE Cu unipolar separado, aislación PVC

import functools
@functools.lru_cache(None)
def unifilar(tag):
    out = {"circ": {}, "txt": []}
    for f in sorted((ROOT / "02_planos").glob(f"UNIFILAR-{tag}.dxf")):
        d = ezdxf.readfile(str(f))
        ids, specs = [], []
        for e in d.modelspace():
            if e.dxftype() == "TEXT":
                t = e.dxf.text.strip(); out["txt"].append(t)
                if re.fullmatch(r"\d\d-W\d\d", t): ids.append((e.dxf.insert.x, t))
                elif re.fullmatch(r"\dx\d+(?:/\d+)? \+ PE \d+", t): specs.append((e.dxf.insert.x, t))
            if e.dxftype() == "INSERT":
                for a in e.attribs:
                    out["txt"].append(f"[{a.dxf.tag}]{a.dxf.text}")
        for x, cid in ids:
            out["circ"][cid] = min(specs, key=lambda s: abs(s[0] - x))[1]
    return out

hall = []   # (nivel, tablero/circuito, texto)
tabla = []
for c in circ["circuitos"]:
    cid, tag = c["circuito"], c["tablero"]
    f, inp, dr = feeds[cid], inputs[cid], drops[cid]
    mat = "al" if f["material"] == "aluminium" else "cu"
    s = int(f["section_mm2"])
    loaded = 3 if c["fases"] == 3 else 2
    # 1) protección: In = calibre normalizado siguiente a 1,25 x MCA
    in_req = next(x for x in STD_IN if x >= 1.25 * c["ib_a"] - 1e-9)
    if c["in_a"] != in_req:
        hall.append(("ERROR", cid, f"In {c['in_a']} A distinto del calibre 1,25xMCA = {in_req} A"))
    # 2) Iz por tramo: bandeja -> método E (tabla 771.16.IV ítem 4 perforada, conservador; ítem 5 escalera)
    iz_seg, iz_seg_lad = [], []
    for seg in inp["route"]:
        if seg["kind"].startswith("tray"):
            base = iz_base(mat, f["insulation"], "E", loaded, s)
            kg, kgl = k_grp("4", seg["circuits"]), k_grp("5", seg["circuits"])
        else:  # caño a la vista: método B2, un circuito
            base = iz_base(mat, f["insulation"], "B2", loaded, s)
            kg = kgl = k_grp("1", seg["circuits"])
        ks = 0.85 if inp.get("sun_exposed") else 1.0
        iz_seg.append(base * kg * ks); iz_seg_lad.append(base * kgl * ks)
    iz, iz_lad = min(iz_seg), min(iz_seg_lad)
    if abs(iz - f["iz_a"]) > 0.6:
        hall.append(("DIFERENCIA", cid, f"Iz recalculada {iz:.1f} A contra {f['iz_a']:.1f} A del cálculo"))
    if not (c["ib_a"] <= c["in_a"] <= iz + 1e-6):
        hall.append(("ERROR", cid, f"no cumple Ib {c['ib_a']} <= In {c['in_a']} <= Iz {iz:.1f}"))
    # 1,45: MCB I2 = 1,45 In -> se cumple con In <= Iz
    # 3) caída de tensión, FP 1,0 y FP 0,9 (X = 0,08 ohm/km)
    r = r_op(mat, s, 70)
    L = c["largo_m"] / 1000
    if c["fases"] == 3:
        dv1 = math.sqrt(3) * c["ib_a"] * L * r; dv9 = math.sqrt(3) * c["ib_a"] * L * (r * 0.9 + 0.08 * 0.436); u = U_LL
    else:
        dv1 = 2 * c["ib_a"] * L * r; dv9 = 2 * c["ib_a"] * L * (r * 0.9 + 0.08 * 0.436); u = U_LN
    p1, p9 = dv1 / u * 100, dv9 / u * 100
    if abs(p1 - dr["drop_pct"]) > 0.02:
        hall.append(("DIFERENCIA", cid, f"caída recalculada {p1:.3f} % contra {dr['drop_pct']:.3f} %"))
    # 4) PE (tabla 54.2 con equivalencia de material) y verificación adiabática
    pe = f["pe_mm2"]
    s_eq = s if s <= 16 else (16 if s <= 35 else s / 2)
    pe_min = s_eq * K_PHASE[(mat, f["insulation"])] / K_PE_SEP_CU if mat == "al" else s_eq
    if pe + 1e-9 < pe_min:
        hall.append(("ERROR", cid, f"PE {pe} mm² < mínimo {pe_min:.1f} mm²"))
    # I2t de un MCB clase 3 a 6 kA (catálogos: C<=20 A ~ 35 kA²s, C25-40 ~ 60 kA²s)
    i2t = 35e3 if c["in_a"] <= 20 else 60e3
    if K_PHASE[(mat, f["insulation"])] ** 2 * s ** 2 < i2t:
        hall.append(("ERROR", cid, "conductor no soporta el I2t del MCB a 6 kA"))
    # 5) unifilar
    uf = unifilar(tag)["circ"].get(cid, "")
    m = re.fullmatch(r"(\d)x(\d+)(?:/(\d+))? \+ PE (\d+)", uf or "")
    if not m or int(m.group(2)) != s or int(m.group(4)) != int(pe):
        hall.append(("ERROR", cid, f"unifilar '{uf}' no coincide con sección {s} / PE {pe}"))
    elif c["tipo"] == "exterior" and c["fases"] == 3 and not m.group(3) and m.group(1) == "3":
        hall.append(("DUDA", cid, f"unifilar '{uf}' sin neutro en módulo exterior 3N~"))
    tabla.append({"circuito": cid, "ib": c["ib_a"], "in": c["in_a"], "iz": round(iz, 1), "iz_escalera": round(iz_lad, 1),
                  "s": s, "pe": pe, "dv_fp1": round(p1, 3), "dv_fp09": round(p9, 3)})

# Acometidas W0 (Al XLPE tetrapolar, método E, sin agrupamiento, 40 °C)
w0 = []
for tag, a in acom.items():
    s = int(a["fase_instalada_mm2"])
    iz = iz_base("al", "XLPE", "E", 3, s)
    r = r_op("al", s, 90)
    L = a["largo_m"] / 1000
    p1 = math.sqrt(3) * a["ib_a"] * L * r / U_LL * 100
    p9 = math.sqrt(3) * a["ib_a"] * L * (r * 0.9 + 0.08 * 0.436) / U_LL * 100
    inn = a["proteccion_a"]
    ok_ol = a["ib_a"] <= inn <= iz and 1.3 * inn <= 1.45 * iz   # MCCB IEC 60947-2: I2 = 1,3 In
    # Cortocircuito al final del W0 con 6 kA adoptados en el plug-in (Ik3), defecto F-N (N = PE reducido aprox.)
    z_up = 1.05 * U_LN / 6000
    rn = r_op("al", int(a["neutro_instalado_mm2"]), 20)
    ik1_min = 0.95 * U_LN / math.hypot(z_up + 1.5 * L * (r_op("al", s, 20) + rn), 2 * L * 0.08)
    pe = a["pe_mm2"]
    s_eq = s / 2
    pe_min = s_eq * 94 / 143
    w0.append({"tablero": tag, "s": s, "iz": iz, "in": inn, "ib": a["ib_a"], "ok_sobrecarga": ok_ol,
               "dv_fp1": round(p1, 3), "dv_fp09": round(p9, 3), "ik1_min_fin_A": round(ik1_min),
               "pe": pe, "pe_min": round(pe_min, 1), "kS2": (94 * s) ** 2})
    if not ok_ol:
        hall.append(("ERROR", tag, f"W0 {s} mm² Iz {iz} A no protegido por In {inn} A"))
    if p9 > 1.0:
        hall.append(("ERROR", tag, f"W0 caída {p9:.2f} % > 1 % con FP 0,9"))
    if pe < pe_min:
        hall.append(("ERROR", tag, f"W0 PE {pe} < {pe_min:.1f}"))
    # Unifilar: cabecera
    uf = unifilar(tag)
    txt = " | ".join(uf["txt"])
    want = f"W0: 3x{s}/{int(a['neutro_instalado_mm2'])} + PE {int(pe)} mm²"
    if want not in txt:
        hall.append(("ERROR", tag, f"unifilar no dice '{want}'"))
    if f"BdP = {inn} A" not in txt:
        hall.append(("ERROR", tag, f"BdP del unifilar distinto de {inn} A"))
    # Protección del W0 contra cortocircuito: el plug-in solo tiene LBS
    if "[TAG]LBS 4P" in txt:
        hall.append(("ERROR", tag, f"W0 sin protección contra cortocircuito en su origen: el plug-in tiene solo LBS 4P {inn} A; "
                     f"la protección de la blindobarra (>= 400 A) no asegura el disparo con Ik1 mín. {ik1_min:.0f} A al final del cable"))

for nivel, quien, txt in hall:
    print(f"{nivel:10s} {quien:10s} {txt}")
print("\nW0:")
for w in w0: print(w)
worst = max(tabla, key=lambda x: x["dv_fp09"])
print("\nPeor caída de circuito (FP 0,9):", worst)
print("Menor margen Iz/In:", min(tabla, key=lambda x: x["iz"] / x["in"]))
(Path(__file__).parent / "verificacion.json").write_text(json.dumps({"hallazgos": hall, "circuitos": tabla, "w0": w0}, ensure_ascii=False, indent=1), encoding="utf8")
