"""Thermo-mechanical risers read from the HVAC plan (E-134): where every electric riser has to stand beside.

The user marked one riser symbol on layer "montante-tm" of 01_entrada/TM/107-XXXX-SOXXXXXX-M-PL-001-HVAC_Sistema_Climatizacion.dwg
so that the others can be found: block "Montante_Perforada_300" (a perforated riser tray of 300 mm; the insert scale gives the
width: 1 -> 300, 1.5 -> 450, 2 -> 600 mm). The plan draws the floor and, 500 m to the right, the roof; the floor inserts are
the risers (the roof ones are the same risers seen from above). Each riser name of tableros-TS-CDM.json ("montante") gets the
floor insert nearest to the position used so far, with the same width (optimal assignment).
Writes 03_datos/montantes-tm.json: name -> centre, width, extents of the symbol (project coordinates = TM plan coordinates).
usage: montantes_tm_v6.py <project folder> <TM plan exported to DXF>
"""
import json, math, sys
import ezdxf
from ezdxf import bbox
from scipy.optimize import linear_sum_assignment

PR, TMDXF = sys.argv[1], sys.argv[2]
BLOCK, SAMPLE_LAYER, ROOF_DX = "Montante_Perforada_300", "montante-tm", 500.0
# positions used until E-133 (canalizaciones_v6 RISER), only to tell which insert is which riser
OLD = {"A/7": (6612.83, -1862.77, 450), "J/9": (6721.3, -1831.8, 600), "B/10,2": (6621.55, -1813.6, 450),
       "B/11 sur": (6618.68, -1803.38, 450), "B/11 norte": (6616.91, -1798.03, 450), "A/13": (6612.6, -1773.15, 300),
       "J/14,2": (6722.23, -1756.9, 450), "J/12,2": (6720.84, -1781.6, 300), "F/14,2": (6679.45, -1756.37, 450),
       "G/12,2": (6691.13, -1785.46, 600), "H/11": (6700.81, -1801.28, 600)}

doc = ezdxf.readfile(TMDXF)
ins = [e for e in doc.modelspace().query("INSERT") if e.dxf.name == BLOCK]
assert any(e.dxf.layer == SAMPLE_LAYER for e in ins), f"no {BLOCK} on layer {SAMPLE_LAYER}"
floor = []
for e in ins:
    b = bbox.extents([e])
    c = ((b.extmin.x + b.extmax.x) / 2, (b.extmin.y + b.extmax.y) / 2)
    if c[0] < min(v[0] for v in OLD.values()) + ROOF_DX - 50:   # the roof copies stand 500 m to the right
        floor.append({"centro_m": [round(c[0], 3), round(c[1], 3)], "ancho_mm": round(300 * abs(e.dxf.xscale)),
                      "extension_m": [round(b.extmin.x, 3), round(b.extmin.y, 3), round(b.extmax.x, 3), round(b.extmax.y, 3)],
                      "rotacion_deg": e.dxf.rotation, "capa": e.dxf.layer, "handle": e.dxf.handle})
names = list(OLD)
assert len(floor) == len(names), (len(floor), len(names))
cost = [[math.dist(OLD[n][:2], f["centro_m"]) + (0 if OLD[n][2] == f["ancho_mm"] else 1e3) for f in floor] for n in names]
r, c = linear_sum_assignment(cost)
out = {"nota": "E-134: montantes termomecánicas leídas del plano TM (bloque Montante_Perforada_300; el usuario marcó una en la capa "
               "montante-tm). Ancho = 300 mm x escala del bloque. Script mejoras-harness/montantes_tm_v6.py.",
       "montantes": {}}
for i, j in zip(r, c):
    f = floor[j]; n = names[i]
    assert f["ancho_mm"] == OLD[n][2], (n, f["ancho_mm"], OLD[n][2])
    out["montantes"][n] = dict(f, movida_m=round(math.dist(OLD[n][:2], f["centro_m"]), 2))
# the thermo-mechanical trays that reach each riser (inserts on the tray layer of the HVAC plan): the electric riser keeps clear
TRAY_LAYER, NEAR = "ES-E-LV-CMS-W-AE-1PH", 3.0
boxes = []
for e in doc.modelspace().query("INSERT"):
    if e.dxf.layer != TRAY_LAYER: continue
    try: b = bbox.extents([e])
    except Exception: continue
    if b.has_data and b.size.x < 60 and b.size.y < 60: boxes.append([round(b.extmin.x, 3), round(b.extmin.y, 3), round(b.extmax.x, 3), round(b.extmax.y, 3)])
for n, f in out["montantes"].items():
    cx, cy = f["centro_m"]
    f["bandejas_tm_cerca"] = [b for b in boxes if b[2] > cx - NEAR and b[0] < cx + NEAR and b[3] > cy - NEAR and b[1] < cy + NEAR]
out["capa_bandejas_tm"] = TRAY_LAYER
json.dump(out, open(PR + "/03_datos/montantes-tm.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for n, f in out["montantes"].items():
    print(f"  {n:11s} {f['ancho_mm']} mm  centro {f['centro_m']}  (antes a {f['movida_m']} m)")
