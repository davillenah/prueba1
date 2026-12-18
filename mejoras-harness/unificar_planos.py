"""E-149: entregable de planos eléctricos en un solo archivo, sin referencias externas (pedido del usuario).

Parte de 02_planos/XREF_Master.dxf (láminas A0-01-PLANTA y A0-02-TERRAZA) y lo deja autocontenido:
  - las 9 XREF (bases de arquitectura y capas eléctricas) se insertan como bloques normales, igual que "Unir/Bind" de CAD:
    capas renombradas <XREF>$0$<capa>; el estado de cada capa en el maestro (encendida, inutilizada, bloqueada, color) se pasa
    a la capa nueva y se borran las capas dependientes "XREF|capa";
  - E-152: sin unifilares (se entregan aparte, un DWG por documento); el rótulo A0 lleva el número E-PL-001.
Al final no queda ninguna definición de XREF. Los archivos de 02_planos no se modifican.
Uso: python unificar_planos.py <carpeta del proyecto> <salida.dxf>
"""
import os, sys
import ezdxf
from ezdxf import xref

PR, OUT = sys.argv[1], sys.argv[2]
D = PR + "/02_planos/"
PLAN_NO = "107-XXXX-SOXXXXXX-E-PL-001-HVAC_Instalacion_Electrica"   # código del árbol 4.1 del pliego (a confirmar)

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

# ---- 2. E-152: los unifilares NO van en este archivo (pedido del usuario: un DWG por documento, ver generar_entregables.sh).
#      Número de plano del rótulo de las láminas A0: el maestro trae el de ejemplo; en el entregable va el del documento.
for lay in [l for l in doc.layouts if l.name != "Model"]:
    for t in lay.query("TEXT"):
        if "SOXXXXXX-E-DU-001" in t.dxf.text: t.dxf.text = PLAN_NO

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
