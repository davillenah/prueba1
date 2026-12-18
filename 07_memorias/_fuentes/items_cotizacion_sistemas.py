"""Ítems de la planilla de cotización, un segmento por sistema CDM-01..CDM-11 (E-148, pedido del usuario).

Cada sistema es un tablero TS-CDM con todo lo que alimenta: plug-in, tablero, seccionadores a pie de máquina, cables (W0, circuitos y PE),
bandejas, caños y ensayos. Las piezas de bandeja se asignan leyendo los bloques insertados en PTA-BANDEJAS (planta) y PTA-TERRAZA
(terraza) y ubicando cada uno sobre el recorrido del tablero más cercano; una pieza de un tramo compartido por dos tableros queda en el
de número menor (se indica en observaciones). Escribe items_cotizacion_sistemas.json para agregar_segmentos.ps1.
Uso: python items_cotizacion_sistemas.py
"""
import collections, json, math
from pathlib import Path
import ezdxf
from ezdxf import bbox
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[2]
J = lambda p: json.loads((ROOT / p).read_text(encoding="utf8"))
circ = J("03_datos/circuitos-tableros.json")["circuitos"]
tabs = {t["id"]: t for t in J("03_datos/tableros-TS-CDM.json")["tableros"]}
acom = {a["tablero"]: a for a in J("03_datos/acometidas-v6.json")["acometidas"]}
bb = {t: b["codigo"] for b in J("03_datos/blindobarras-cliente.json")["blindobarras"] for t in b["tableros"]}
res = J("03_datos/resultados-circuitos-v6.json")
can = J("03_datos/canalizaciones-v6.json")
lst = load_workbook(ROOT / "06_listados/listado-de-cables.xlsx", data_only=True)
B = sorted(tabs)

def nh(i): return "NH00" if i <= 160 else ("NH1" if i <= 250 else "NH2")
def nf(x, d=1): return f"{x:.{d}f}".replace(".", ",")
def board_of(cable_id): return cable_id[:9] if cable_id.startswith("TS-CDM-") else "TS-CDM-" + cable_id[:2]

# ---------------- tray pieces per board
def seg_dist(p, a, b):
    ax, ay, bx, by = *a, *b; dx, dy = bx - ax, by - ay; L2 = dx * dx + dy * dy
    t = 0 if L2 == 0 else max(0, min(1, ((p[0] - ax) * dx + (p[1] - ay) * dy) / L2))
    return math.dist(p, (ax + t * dx, ay + t * dy))

own_plan = []   # (a, b, [boards])
for s in can["red_bandejas"]:
    own_plan.append((s["desde"], s["hasta"], sorted({c.split()[-1] for c in s["conexiones"]})))
for t, r in can["bandejas_y_bajadas_ui"].items():
    for a, b in r["bandejas_ui"]: own_plan.append((a, b, [t]))
for s in can["subidas_terraza"]:
    for a, b in s["bandeja_planta"]: own_plan.append((a, b, [s["tablero"]]))
for a in can["alimentadores"]:
    for p, q in a["bandeja"]: own_plan.append((p, q, [a["tablero"]]))
own_roof = [(tuple(s["llegada_terraza"]), s["tablero"]) for s in can["subidas_terraza"]] + \
           [(tuple(m["punto_terraza"]), u["tablero"]) for u in can["exteriores"] for m in u["modulos"]]

# terrace: each connected tray run belongs to the board whose riser arrives on it (no shared terrace runs, E-139)
tsegs = [(tuple(a), tuple(b)) for a, b, _w in J("03_datos/bandejas-segmentos-terraza-v6.json")]
parent = list(range(len(tsegs)))
def find(i):
    while parent[i] != i: parent[i] = parent[parent[i]]; i = parent[i]
    return i
for i, (a, b) in enumerate(tsegs):
    for j, (c_, d_) in enumerate(tsegs[:i]):
        if min(seg_dist(a, c_, d_), seg_dist(b, c_, d_), seg_dist(c_, a, b), seg_dist(d_, a, b)) < 1e-3: parent[find(i)] = find(j)
comp_owner = collections.defaultdict(set)
for p_, t_ in own_roof[:len(can["subidas_terraza"])]:
    k = min(range(len(tsegs)), key=lambda i: seg_dist(p_, *tsegs[i]))
    if seg_dist(p_, *tsegs[k]) < 0.5: comp_owner[find(k)].add(t_)
assert all(len(v) == 1 for v in comp_owner.values()), comp_owner

trays = {t: collections.Counter() for t in B}          # (code, unit) -> qty (m for straights and covers)
shared = {t: set() for t in B}
shared_k = {t: collections.defaultdict(set) for t in B}   # piece code -> boards it shares the run with
far = []
for plano in ("PTA-BANDEJAS", "PTA-TERRAZA"):
    doc = ezdxf.readfile(ROOT / "02_planos" / f"{plano}.dxf"); cache = bbox.Cache()
    for ins in doc.modelspace().query("INSERT"):
        n = ins.dxf.name
        if not n.startswith("BN-ESC-"): continue
        e = bbox.extents([ins], cache=cache); c = ((e.extmin.x + e.extmax.x) / 2, (e.extmin.y + e.extmax.y) / 2)
        if plano == "PTA-BANDEJAS":
            d = min(seg_dist(c, a, b) for a, b, o in own_plan)
            ow = sorted({t_ for a, b, o in own_plan if seg_dist(c, a, b) < d + 0.05 for t_ in o})
        else:
            d, k = min((seg_dist(c, *tsegs[i]), i) for i in range(len(tsegs))); ow = sorted(comp_owner[find(k)])
            if not ow: d, o1 = min((math.dist(c, p), t) for p, t in own_roof); ow = [o1]
        far.append(d)
        t = ow[0]
        if len(ow) > 1: shared[t].update(ow[1:])
        base = n.rsplit("-L", 1)[0] if "-L" in n else n
        straight = base.count("-") == 2 or (base.startswith("BN-ESC-TP-") and base.count("-") == 3)
        if len(ow) > 1: shared_k[t][base].update(ow[1:])
        trays[t][(base, "m" if straight else "un")] += (int(n.rsplit("-L", 1)[1]) / 1000 if "-L" in n else 3.0) if straight else 1
glob_bom = {r["codigo"]: r for r in J("03_datos/bandejas-materiales-v6.json")["piezas"]}
NAME = {k: v["descripcion"] for k, v in glob_bom.items()}
chk = collections.Counter()
for t in B:
    for (k, u), q in trays[t].items(): chk[k] += q
bad = [k for k in glob_bom if abs(chk[k] - glob_bom[k]["cantidad"]) > 0.15]
assert not bad, f"las piezas leídas del plano no coinciden con bandejas-materiales-v6.json: {bad}"

# ---------------- cables per board (cable list, +10 %)
DESC = {"Al XLPE": "Cable de aluminio 0,6/1,1 kV aislación XLPE IRAM 2178 (tipo Retenax Valio)",
        "Al PVC": "Cable de aluminio 0,6/1,1 kV aislación PVC IRAM 2178 (tipo Sintenax Valio)",
        "Cu PVC": "Cable de cobre 0,6/1,1 kV aislación PVC IRAM 2178 (tipo Sintenax Valio)",
        "PE": "Conductor de protección de cobre unipolar verde-amarillo IRAM NM 247-3"}
cab = {t: collections.defaultdict(float) for t in B}
pe = {t: collections.defaultdict(float) for t in B}
use = {t: collections.defaultdict(set) for t in B}
for r in list(lst["Listado de cables"].iter_rows(values_only=True))[1:]:
    if not r[0] or not isinstance(r[12], (int, float)): continue
    t = board_of(r[0]); L = r[12]
    cab[t][(r[9], r[10])] += L; pe[t][r[11].replace(" Cu", "")] += L
    use[t][(r[9], r[10])].add("acometida W0 desde blindobarra" if r[0].endswith("-W0") else
                              ("circuitos de módulos exteriores" if r[10] == "Al PVC" else "circuitos de unidades interiores"))
tot_list = sum(r[2] for r in list(lst["Cantidades"].iter_rows(values_only=True))[1:] if r[0] and isinstance(r[2], (int, float)))
tot_mine = sum(sum(v.values()) for v in cab.values()) + sum(sum(v.values()) for v in pe.values())
assert abs(tot_list - tot_mine) < 1.0, (tot_list, tot_mine)

# ---------------- conduit per board
cond = collections.defaultdict(float); ncond = collections.Counter()
for x in res["inputs"]:
    L = sum(s["length_m"] for s in x["route"] if s["kind"] == "conduit_air")
    if L: cond[board_of(x["circuit"])] += L; ncond[board_of(x["circuit"])] += 1

# ---------------- segments
segs = []
for t in B:
    cs = [c for c in circ if c["tablero"] == t]; a = acom[t]; i = a["proteccion_a"]; items = []
    items.append((f"Plug-in seccionable bajo carga con fusibles para blindobarra existente {bb[t]}: LBS-F 4P {i} A con fusibles {nh(i)} gG {i} A, 380 V, "
                  "incluye montaje sobre la blindobarra y conexionado", "un", 1, "Pliego 4.6.3; blindobarra a NPT +9,00 aprox."))
    mcb = collections.Counter((("4P" if c["fases"] == 3 else "2P"), c["in_a"]) for c in cs)
    rcd = {c["diferencial"]["id"]: (c["diferencial"]["tipo"], c["diferencial"]["polos"], c["diferencial"]["in_a"], c["diferencial"]["sensibilidad_ma"]) for c in cs}
    rc = collections.Counter(rcd.values())
    items.append((f"Tablero seccional {t} (plataforma {tabs[t]['plataforma']}), gabinete metálico IEC 61439-2 según unifilar: MCCB 4P {i} A 36 kA, "
                  f"barras {i} A 3F+N+PE, descargador TSH 20 kA con fusible NH00 63 A, pilotos RST con fusibles 2 A, medidor PM5000 con TI, "
                  + ", ".join(f"{n} diferencial tipo {ty} {p}P {ii} A {s} mA" for (ty, p, ii, s), n in sorted(rc.items())) + ", "
                  + ", ".join(f"{n} MCB {p} C{ii} 6 kA" for (p, ii), n in sorted(mcb.items())) + "; reserva 20 %",
                  "un", 1, f"Unifilar UNIFILAR-{t}; Ib {nf(a['ib_a'])} A"))
    for (ia, p, ty), n in sorted(collections.Counter((c["lbs_a"], c["lbs_polos"], c["tipo"]) for c in cs).items()):
        dest = "módulos exteriores en cubierta, IP65" if ty == "exterior" else "unidades interiores sobre plataforma"
        items.append((f"Seccionador bajo carga a pie de máquina (LBS) {p}P {ia} A en caja, bloqueable (LOTO), para {dest}", "un", n, f"Unifilar UNIFILAR-{t}"))
    for (s, m), L in sorted(cab[t].items(), key=lambda kv: (kv[0][1] != "Al XLPE", kv[0][1], kv[0][0])):
        items.append((f"{DESC[m]} {s} mm², {' y '.join(sorted(use[t][(s, m)]))}", "m", round(L * 1.1, 1), f"Largo calculado {nf(L)} m + 10 % (listado de cables)"))
    for s, L in sorted(pe[t].items(), key=lambda kv: -float(kv[0].split("x")[1])):
        items.append((f"{DESC['PE']} {s} mm²", "m", round(L * 1.1, 1), f"Largo calculado {nf(L)} m + 10 % (listado de cables)"))
    items.append(("Terminales, manguitos, precintos, identificación de cables en ambos extremos y materiales menores de conexionado", "gl", 1, f"Sistema {t}"))
    tray_m = 0.0
    for (k, u), q in sorted(trays[t].items()):
        obs_sh = f"; incluye tramo compartido con {', '.join(sorted(shared_k[t][k]))}" if shared_k[t][k] else ""
        if u == "m":
            items.append((f"{NAME[k]} (bandeja escalera galvanizada en caliente, tramos de 3 m) - {k}", "un", math.ceil(q / 3 - 1e-6), f"{nf(q)} m netos{obs_sh}"))
            if "-TP-" not in k: tray_m += q
        else:
            items.append((f"{NAME[k]} (bandeja escalera galvanizada en caliente) - {k}", "un", int(q), f"Cómputo de los planos de bandejas{obs_sh}"))
    items.append(("Montante vertical de bandeja escalera junto a la montante termomecánica, desde la bandeja bajo plataforma hasta la cubierta "
                  "(NPT +4,20 a +7,06, 2,86 m), con curvas verticales, soportes y tapa en el tramo exterior; ancho igual al de su bandeja", "un", 1,
                  f"Junto a la montante TM {tabs[t]['montante']}; a verificar in situ"))
    items.append(("Subida vertical de bandeja escalera para la acometida W0, desde la bandeja bajo plataforma hasta el plug-in de la blindobarra "
                  "(NPT +4,20 a +9,00, 4,80 m), con curvas verticales y soportes; ancho igual al de su bandeja de alimentación", "un", 1,
                  "Altura de blindobarra informada por el usuario, a verificar in situ"))
    items.append(("Conductor de cobre desnudo 16 mm² para continuidad y puesta a tierra de bandejas, con morsetos de unión", "m", round(tray_m * 1.1 + 8),
                  f"Bandejas {nf(tray_m)} m + 10 % + 8 m (montante y subida a blindobarra)"))
    items.append(("Ménsulas, soportes, varillas roscadas, anclajes y bulonería para bandejas escalera (planta, montantes y cubierta)", "gl", 1, f"Sistema {t}"))
    if cond[t]:
        items.append(("Caño metálico semipesado RS32 a la vista, con cajas, curvas, conectores y fijaciones, para bajadas de bandeja a unidades interiores",
                      "m", round(cond[t] * 1.1), f"{ncond[t]} bajadas, {nf(cond[t])} m netos + 10 %"))
    items.append((f"Relevamiento de la carga existente de la blindobarra {bb[t]} y medición u obtención del nivel de cortocircuito en el plug-in", "gl", 1,
                  "Pliego 4.6.3; dato requerido antes de la provisión"))
    items.append(("Estudio de selectividad y regulación de protecciones del sistema con la aparamenta adquirida", "gl", 1, "Pendiente en memorias MC/SP"))
    items.append(("Ensayos eléctricos: resistencia de aislación, continuidad de PE, disparo de diferenciales, resistencia de puesta a tierra y "
                  "verificación de secuencia de fases, con protocolos", "gl", 1, "AEA 90364-7-771 / pliego 4.7"))
    segs.append((f"CDM-{t[-2:]}", f"SISTEMA CDM-{t[-2:]} | Tablero {t} - plataforma {tabs[t]['plataforma']} - blindobarra {bb[t]}", items))

out = Path(__file__).parent / "items_cotizacion_sistemas.json"
out.write_text(json.dumps([{"num": n, "titulo": ti, "items": [dict(desc=d, un=u, cant=c, obs=o) for d, u, c, o in its]} for n, ti, its in segs],
                          ensure_ascii=False, indent=1), encoding="utf8")
print("pieza de bandeja más lejana a su recorrido:", round(max(far), 2), "m | compartidas:", {t: sorted(s) for t, s in shared.items() if s})
for n, ti, its in segs:
    print(n, ti, len(its))
