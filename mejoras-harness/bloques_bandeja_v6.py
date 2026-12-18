"""E-137: plan-view blocks of the ladder tray parts, taken from the manufacturer CAD library the user left in the project folder.

Only the geometry is kept. Per the user (2026-12-17): the blocks get the project's own names (the codes of the drawing harness,
BN-ESC-...), the manufacturer attribute is dropped and no manufacturer name appears in any block, layer or text.
Each part becomes 03_datos/bloques-bandeja/<own code>.dxf, in millimetres, every entity on layer 0 with colour BYBLOCK,
origin and orientation as in the library (run along +x for straights, fittings with their entry at the origin).
Usage: python bloques_bandeja_v6.py <project folder>
"""
import os, subprocess, sys
import ezdxf

PR = sys.argv[1]
LIB = os.path.join(PR, "Libreria CAD 2021", "02 - Smarttray Escalera")   # source folder name as the user left it
OUT = os.path.join(PR, "03_datos", "bloques-bandeja")
TMP = os.path.join(OUT, "_tmp")
OCS = r"C:\Program Files\Open CAD Studio\OpenCADStudio.exe"
WIDTHS, RAILS = (300, 450, 600), (65, 90)

# own code -> source file stem in the library (plan view)
parts = {}
for w in WIDTHS:
    for h in RAILS:
        parts[f"BN-ESC-{w}x{h}"] = f"TRES-{w}-{h:03d}-18-Z"
        parts[f"BN-ESC-C90-{w}x{h}"] = f"CS-{w}-90-{h:03d}-18-Z"
        parts[f"BN-ESC-T-{w}x{h}"] = f"TS-{w}-{h:03d}-18-Z"
        parts[f"BN-ESC-X-{w}x{h}"] = f"XS-{w}-{h:03d}-18-Z"
        for s in WIDTHS:
            if s < w: parts[f"BN-ESC-RC-{w}x{h}-R{s}"] = f"RCS-{w // 10}{s // 10}-{h:03d}-18-Z"
    g = "22" if w <= 300 else "20"
    parts[f"BN-ESC-TP-{w}"] = f"TTRS-{w}-Z"
    parts[f"BN-ESC-TP-C90-{w}"] = f"TCS-{w}-90-{g}-Z"
    parts[f"BN-ESC-TP-T-{w}"] = f"TTS-{w}-{g}-Z"
    parts[f"BN-ESC-TP-X-{w}"] = f"TXS-{w}-{g}-Z"

index = {}
for root, _, files in os.walk(LIB):
    for f in files:
        if f.endswith("_Planta.dwg"): index.setdefault(f[:-len("_Planta.dwg")], os.path.join(root, f))
os.makedirs(TMP, exist_ok=True)
made, missing = 0, []
for own, stem in sorted(parts.items()):
    dst = os.path.join(OUT, own + ".dxf")
    if os.path.exists(dst): continue
    if stem not in index: missing.append(own); continue
    raw = os.path.join(TMP, "parte.dxf")
    subprocess.run([OCS, "--export", index[stem], raw], capture_output=True)
    src = ezdxf.readfile(raw)
    doc = ezdxf.new("R2018", units=4)   # a clean drawing: no source layers, styles or attributes
    msp = doc.modelspace()
    for e in src.modelspace():
        if e.dxftype() in ("ATTDEF", "ATTRIB", "TEXT", "MTEXT", "INSERT", "DIMENSION"): continue
        c = e.copy()
        c.dxf.layer = "0"; c.dxf.color = 0; c.dxf.linetype = "BYBLOCK"
        msp.add_entity(c)
    doc.saveas(dst); made += 1
    os.remove(raw)
os.rmdir(TMP)
print("bloques nuevos", made, "| total", len([f for f in os.listdir(OUT) if f.endswith(".dxf")]), "| sin fuente", missing)
