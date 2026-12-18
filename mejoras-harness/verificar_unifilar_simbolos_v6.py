"""E-140: no conductor line may run inside a symbol (between its top and bottom ports). Exit 1 if one does."""
import ezdxf, glob, json, sys
PR = sys.argv[1]
LIB = "C:/Users/Daniel A Villena H/Documents/291-harnesses/291-dwg-module/src/drawingharness/shared/symbols/library/sld-lv-symbol/catalog.json"
CAT = json.load(open(LIB, encoding="utf-8"))["symbols"]
SPAN = {c["file"].rsplit(".", 1)[0]: next(p["y"] for p in c["ports"] if p["id"] == "bottom") for c in CAT
        if any(p["id"] == "bottom" for p in c.get("ports", []))}
FIX = {"lv_fuse_disconnector_nh00": 0.69}
bad = 0
for f in sorted(glob.glob(PR + "/02_planos/UNIFILAR-TS-CDM-??.dxf")):
    ms = ezdxf.readfile(f).modelspace()
    segs = []
    for pl in ms.query("LWPOLYLINE"):
        if pl.dxf.layer not in ("U-CONDUCTOR", "U-ALERTA"): continue
        v = [p[:2] for p in pl.get_points()]
        segs += [(a, b) for a, b in zip(v, v[1:]) if abs(a[0] - b[0]) < 1e-6]
    n = 0
    for ref in ms.query("INSERT"):
        nm = ref.dxf.name.removesuffix("-CDM")
        if nm not in SPAN: continue
        k = 0.69 if ref.dxf.name.endswith("-CDM") else 1.0
        x, top = ref.dxf.insert.x, ref.dxf.insert.y; bot = top - SPAN[nm] * k
        for a, b in segs:
            lo, hi = sorted((a[1], b[1]))
            if abs(a[0] - x) < 1e-6 and min(hi, top) - max(lo, bot) > 0.05: n += 1
    print(f.rsplit("/", 1)[-1].rsplit("\\", 1)[-1], "líneas dentro de símbolos:", n); bad += n
sys.exit(1 if bad else 0)
