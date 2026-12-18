"""E-149: entregable de planos eléctricos en un solo archivo, sin referencias externas (pedido del usuario).

Parte de 02_planos/XREF_Master.dxf (láminas A0-01-PLANTA y A0-02-TERRAZA) y lo deja autocontenido:
  - las 9 XREF (bases de arquitectura y capas eléctricas) se insertan como bloques normales, igual que "Unir/Bind" de CAD:
    capas renombradas <XREF>$0$<capa>; el estado de cada capa en el maestro (encendida, inutilizada, bloqueada, color) se pasa
    a la capa nueva y se borran las capas dependientes "XREF|capa";
  - los 11 unifilares (dibujados en mm) entran como bloques a escala 0,001 en el espacio modelo (en m), en una fila debajo
    de la planta, y sus 14 láminas A3 se copian con las ventanas corregidas (centro y altura de vista).
Al final no queda ninguna definición de XREF. Los archivos de 02_planos no se modifican.
Uso: python unificar_planos.py <carpeta del proyecto> <salida.dxf>
"""
import os, sys
import ezdxf
from ezdxf import xref

PR, OUT = sys.argv[1], sys.argv[2]
D = PR + "/02_planos/"
U_X0, U_Y0, U_DX, MM = 0.0, -300.0, 1.2, 0.001   # unifilares: fila en y = -300 m, 1,2 m entre tableros, mm -> m

doc = ezdxf.readfile(D + "XREF_Master.dxf")
to_dxf = lambda p: ezdxf.readfile(os.path.join(D, os.path.splitext(os.path.basename(p))[0] + ".dxf"))

# ---- 1. bind de las XREF del maestro
names = [b.name for b in doc.blocks if b.block and b.block.is_xref]
for n in names:
    xref.embed(doc.blocks.get(n), load_fn=to_dxf, conflict_policy=xref.ConflictPolicy.XREF_PREFIX)
# estado de capas del maestro (capas dependientes "XR|capa") -> capas unidas "XR$0$capa"
moved, removed = 0, []
for lay in list(doc.layers):
    nm = lay.dxf.name
    if "|" not in nm: continue
    xr, base = nm.split("|", 1)
    new = f"{xr}$0${base}"
    if new in doc.layers:
        t = doc.layers.get(new)
        t.dxf.color = lay.dxf.color                   # color negativo = apagada
        t.dxf.flags = (t.dxf.flags & ~0b101) | (lay.dxf.flags & 0b101)   # inutilizada / bloqueada
        if lay.dxf.hasattr("plot"): t.dxf.plot = lay.dxf.plot
        moved += 1
    removed.append(nm)
for nm in removed:
    doc.layers.remove(nm)

# ---- 2. unifilares: bloque a escala 0,001 + sus láminas A3
for k in range(1, 12):
    tag = f"UNIFILAR-TS-CDM-{k:02d}"
    x0 = U_X0 + (k - 1) * U_DX
    xref.attach(doc, block_name=tag, filename=D + tag + ".dwg", insert=(x0, U_Y0), scale=MM)
    xref.embed(doc.blocks.get(tag), load_fn=to_dxf, conflict_policy=xref.ConflictPolicy.KEEP)
    src = ezdxf.readfile(D + tag + ".dxf")
    for lay in [l for l in src.layouts if l.name != "Model"]:
        new_name = f"{tag}-{lay.name}"
        src.layouts.rename(lay.name, new_name)
        before = set(doc.layouts.names())
        xref.load_paperspace(src.layouts.get(new_name), doc, conflict_policy=xref.ConflictPolicy.KEEP)
        added = [n for n in doc.layouts.names() if n not in before]
        assert len(added) == 1, added
        tl = doc.layouts.get(added[0])
        if tl.name != new_name: doc.layouts.rename(tl.name, new_name)
        for vp in tl.query("VIEWPORT"):
            if vp.dxf.id == 1: continue
            c = vp.dxf.view_center_point
            vp.dxf.view_center_point = (x0 + c[0] * MM, U_Y0 + c[1] * MM)
            vp.dxf.view_height = vp.dxf.view_height * MM

# ---- 3. sin XREF: borrar definiciones de XREF que hayan quedado (anidadas sin insertar)
left = [b.name for b in doc.blocks if b.block and b.block.is_xref]
used = {i.dxf.name for l in list(doc.layouts) + [b for b in doc.blocks] for i in l.query("INSERT")}
for n in left:
    assert n not in used, f"XREF {n} sigue insertada"
    doc.blocks.delete_block(n, safe=False)
assert not [b.name for b in doc.blocks if b.block and b.block.is_xref]
doc.header["$PROJECTNAME"] = ""
doc.saveas(OUT)
print("XREF unidas:", names, "| capas con estado del maestro:", moved, "| capas dependientes borradas:", len(removed),
      "| XREF anidadas sin uso borradas:", left, "| láminas:", [l.name for l in doc.layouts if l.name != "Model"])
