"""Put the client's A0 title block (00_plantillas/Ford-RotuloA0-Standard-Rev3.dwg) on the two A0 layouts of the master.

Replaces the harness SHEET and the own panel; keeps the plan viewport (now the client's drawing area, 1:200) and moves
the legend and notes into the client's REFERENCES box. The five title block fields become a block with attributes.
"""
import sys, ezdxf
from ezdxf import bbox
from ezdxf.addons import Importer

master_path, template_path = sys.argv[1], sys.argv[2]
m = ezdxf.readfile(master_path)
t = ezdxf.readfile(template_path)
tl = t.layouts.get("Pag.01")

# template entities kept: outer frame, drawing-area frame and everything of the right column (x >= 1000)
keep = []
for e in tl:
    if e.dxftype() in ("VIEWPORT", "ATTDEF"):
        continue
    if e.dxftype() == "INSERT" and e.dxf.name == "xREF_Ford_C-PL-General":
        keep.append(e)
        continue
    b = bbox.extents([e])
    if not b.has_data:
        continue
    frame = e.dxftype() == "LWPOLYLINE" and (b.extmax.x - b.extmin.x) > 900
    if frame or b.extmin.x >= 1000:
        keep.append(e)
attdefs = list(tl.query("ATTDEF"))
print("entidades de la plantilla:", len(keep), "campos:", [a.dxf.tag for a in attdefs])

FIELDS = {
    "A0-01-PLANTA": {"DRAWING_DESCRIPTION": "CANALIZACIONES ELÉCTRICAS - PLANTA", "DRAWING_TYPE": "VISTA SUPERIOR DE PLANTA",
                     "SCALE": "1:200", "APPROVED_DATE": "DD/MM/AAAA", "CURRENT_PAGE/TOTAL_PAGE": "01/02"},
    "A0-02-TERRAZA": {"DRAWING_DESCRIPTION": "CANALIZACIONES ELÉCTRICAS - TERRAZA", "DRAWING_TYPE": "VISTA SUPERIOR DE TERRAZA",
                      "SCALE": "1:200", "APPROVED_DATE": "DD/MM/AAAA", "CURRENT_PAGE/TOTAL_PAGE": "02/02"},
}

# block with the five fields of the client title block
if "FORD-A0-CAMPOS" not in m.blocks:
    blk = m.blocks.new("FORD-A0-CAMPOS")
    for a in attdefs:
        c = a.copy()
        blk.add_entity(c)
for st in t.styles:
    if st.dxf.name not in m.styles:
        m.styles.add(st.dxf.name, font=st.dxf.font)

for name, values in FIELDS.items():
    lay = m.layouts.get(name)
    for e in list(lay):
        if (e.dxftype() == "INSERT" and e.dxf.name.startswith("SHEET")) or e.dxf.layer == "X-LAYOUT-MARCO":
            lay.delete_entity(e)
    imp = Importer(t, m)
    imp.import_entities(keep, target_layout=lay)
    imp.import_tables("*")
    imp.finalize()
    ref = lay.add_blockref("FORD-A0-CAMPOS", (0, 0), dxfattribs={"layer": "0-TitleBlocks"})
    ref.add_auto_attribs(values)
    for x in lay.query("TEXT"):
        if x.dxf.layer == "0-TitleBlocks" and x.dxf.text == "C" and abs(x.dxf.insert.x - 1163) < 3:
            x.dxf.text = "E"   # discipline: electrical, as in the client's A3 title block and the plan number (-E-)
    # plan viewport = client's drawing area, 1:200 (model in metres)
    for vp in lay.query("VIEWPORT"):
        if vp.dxf.layer == "X-LAYOUT-VIEWPORT":
            vp.dxf.center = (512.5, 420.5)
            vp.dxf.width, vp.dxf.height = 973.0, 819.0
            vp.dxf.view_height = 819.0 * 0.2
    # legend and notes into the REFERENCES box (x 1003..1178, y 209..818)
    own = [e for e in lay if e.dxf.layer == "X-LAYOUT-TEXTO"]
    box = bbox.extents(own)
    dx, dy = 1007 - box.extmin.x, 812 - box.extmax.y
    for e in own:
        e.translate(dx, dy, 0)
    for x in [e for e in own if e.dxftype() == "TEXT"]:
        b = bbox.extents([x])
        if b.extmax.x > 1175:
            x.dxf.width = max(0.6, (1175 - b.extmin.x) / (b.extmax.x - b.extmin.x))
    print(name, "referencias movidas", round(dx, 1), round(dy, 1), "alto", round(box.extmax.y - box.extmin.y, 1))
m.saveas(master_path)
print("guardado")
