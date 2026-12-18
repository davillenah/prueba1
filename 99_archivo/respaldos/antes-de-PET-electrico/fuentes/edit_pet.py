"""Edita el PET (secciones 4.1, 4.3 y 4.6.3) a nivel XML, sin tocar el resto del documento.
Uso: python edit_pet.py <docx_entrada> <docx_salida> <png_planta> <png_unifilar>
"""
import re, sys, zipfile, struct
from xml.sax.saxutils import escape

src, dst, png_planta, png_unif = sys.argv[1:5]
zin = zipfile.ZipFile(src)
doc = zin.read("word/document.xml").decode("utf8")
rels = zin.read("word/_rels/document.xml.rels").decode("utf8")

HL = '<w:highlight w:val="yellow"/>'
BUL_RPR = '<w:rPr><w:rFonts w:eastAsia="Times New Roman" w:cstheme="majorHAnsi"/><w:szCs w:val="20"/></w:rPr>'


def P(text, bold_prefix=None):
    runs = ""
    if bold_prefix:
        runs += f'<w:r><w:rPr><w:b/><w:bCs/></w:rPr><w:t xml:space="preserve">{escape(bold_prefix)}</w:t></w:r>'
    runs += f'<w:r><w:t xml:space="preserve">{escape(text)}</w:t></w:r>'
    return f"<w:p>{runs}</w:p>"


def B(text, bold_prefix=None, num=27):
    runs = ""
    if bold_prefix:
        runs += f'<w:r><w:rPr><w:rFonts w:eastAsia="Times New Roman" w:cstheme="majorHAnsi"/><w:b/><w:bCs/><w:szCs w:val="20"/></w:rPr><w:t xml:space="preserve">{escape(bold_prefix)}</w:t></w:r>'
    runs += f'<w:r>{BUL_RPR}<w:t xml:space="preserve">{escape(text)}</w:t></w:r>'
    return f'<w:p><w:pPr><w:numPr><w:ilvl w:val="0"/><w:numId w:val="{num}"/></w:numPr>{BUL_RPR}</w:pPr>{runs}</w:p>'


def TREE(text):
    return ('<w:p><w:pPr><w:pStyle w:val="FolderStructure"/><w:spacing w:line="276" w:lineRule="auto"/>'
            '<w:ind w:left="720"/></w:pPr>'
            f'<w:r><w:rPr>{HL}</w:rPr><w:t xml:space="preserve">{escape(text)}</w:t></w:r></w:p>')


def cell(text, w, bold=False, center=False):
    rpr = '<w:rPr>' + ('<w:b/><w:bCs/>' if bold else '') + '<w:sz w:val="16"/><w:szCs w:val="16"/></w:rPr>'
    jc = '<w:jc w:val="center"/>' if center else '<w:jc w:val="left"/>'
    shade = '<w:shd w:val="clear" w:color="auto" w:fill="D9D9D9"/>' if bold else ''
    return (f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/>{shade}<w:vAlign w:val="center"/></w:tcPr>'
            f'<w:p><w:pPr><w:spacing w:before="20" w:after="20" w:line="240" w:lineRule="auto"/>{jc}</w:pPr>'
            f'<w:r>{rpr}<w:t xml:space="preserve">{escape(text)}</w:t></w:r></w:p></w:tc>')


def TABLE(header, rows, widths):
    grid = "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)
    out = ('<w:tbl><w:tblPr><w:tblStyle w:val="Tablaconcuadrcula"/><w:tblW w:w="0" w:type="auto"/>'
           '<w:jc w:val="center"/><w:tblLook w:val="04A0" w:firstRow="1" w:lastRow="0" w:firstColumn="1" '
           'w:lastColumn="0" w:noHBand="0" w:noVBand="1"/></w:tblPr>'
           f'<w:tblGrid>{grid}</w:tblGrid>')
    out += '<w:tr><w:trPr><w:tblHeader/></w:trPr>' + "".join(cell(h, w, bold=True, center=True) for h, w in zip(header, widths)) + '</w:tr>'
    for r in rows:
        out += '<w:tr>' + "".join(cell(c, w, center=(k != 2 and k != 3)) for k, (c, w) in enumerate(zip(r, widths))) + '</w:tr>'
    return out + '</w:tbl>'


def png_size(path):
    with open(path, "rb") as f:
        head = f.read(24)
    return struct.unpack(">II", head[16:24])


def DRAWING(rid, docpr, name, path, width_emu):
    w, h = png_size(path)
    cx, cy = width_emu, int(width_emu * h / w)
    return ('<w:r><w:rPr><w:noProof/></w:rPr><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0">'
            f'<wp:extent cx="{cx}" cy="{cy}"/><wp:effectExtent l="0" t="0" r="0" b="0"/>'
            f'<wp:docPr id="{docpr}" name="{name}"/><wp:cNvGraphicFramePr>'
            '<a:graphicFrameLocks xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" noChangeAspect="1"/>'
            '</wp:cNvGraphicFramePr><a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
            '<a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
            '<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">'
            f'<pic:nvPicPr><pic:cNvPr id="{docpr}" name="{name}"/><pic:cNvPicPr><a:picLocks noChangeAspect="1" noChangeArrowheads="1"/></pic:cNvPicPr></pic:nvPicPr>'
            f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
            f'<pic:spPr bwMode="auto"><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
            '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/></pic:spPr></pic:pic></a:graphicData></a:graphic>'
            '</wp:inline></w:drawing></w:r>')


paras = list(re.finditer(r"<w:p[ >].*?</w:p>", doc, flags=re.S))


def txt(p):
    return "".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", p))


def find(start_text, nth=0, exact=False):
    hits = [k for k, m in enumerate(paras)
            if (txt(m.group(0)) == start_text if exact else txt(m.group(0)).startswith(start_text))]
    if len(hits) <= nth:
        raise SystemExit(f"NO ENCONTRADO: {start_text!r}")
    return hits[nth]


edits = {}  # index -> (replacement_xml or None, insert_after_xml)


def replace(k, xml):
    old = edits.get(k, (None, ""))
    edits[k] = (xml, old[1])


def after(k, xml):
    old = edits.get(k, (None, ""))
    edits[k] = (old[0], old[1] + xml)


def unhighlight(k):
    p = paras[k].group(0)
    replace(k, p.replace(HL, ""))


# ---------- 4.1 estructura documental ----------
k_mem = find("│ ├───02_Memorias", exact=True)
after(k_mem, TREE("│ │ 107-XXXX-SOXXXXXX-E-MC-001-HVAC_Memoria_Calculo_BT.pdf")
      + TREE("│ │ 107-XXXX-SOXXXXXX-E-LC-001-HVAC_Listado_de_Cables.xlsx"))
k_pl = find("│ │ 107-XXXX-SOXXXXXX-E-PL-001-HVAC_Instalacion_Electrica.pdf", exact=True)
after(k_pl, TREE("│ │ 107-XXXX-SOXXXXXX-E-PL-002-HVAC_Instalacion_Electrica_Cubierta.dwg")
      + TREE("│ │ 107-XXXX-SOXXXXXX-E-PL-002-HVAC_Instalacion_Electrica_Cubierta.pdf"))
k_du = find("│ │ 107-XXXX-SOXXXXXX-DU-001-TS-CDM.pdf", exact=True)
after(k_du, TREE("│ │ 107-XXXX-SOXXXXXX-E-DU-002-TS-CDM-01_a_TS-CDM-11.dwg")
      + TREE("│ │ 107-XXXX-SOXXXXXX-E-DU-002-TS-CDM-01_a_TS-CDM-11.pdf"))

# ---------- 4.3 memoria descriptiva: figura de planta eléctrica ----------
k_intro = find("La distribución general prevista de canalizaciones y recorridos principales")
unhighlight(k_intro)
k_img1 = k_intro + 1
assert txt(paras[k_img1].group(0)) == "" and "<w:drawing" not in paras[k_img1].group(0)
replace(k_img1, '<w:p><w:pPr><w:jc w:val="center"/></w:pPr>'
        + DRAWING("rIdPetE1", 9101, "Planta electrica", png_planta, 5600000) + '</w:p>')
k_cap1 = find("Propuesta de planta eléctrica: distribución general de canalizaciones.")
assert k_cap1 == k_img1 + 1
unhighlight(k_cap1)
k_pb = k_intro - 1
if "<w:br w:type=\"page\"/>" in paras[k_pb].group(0):
    unhighlight(k_pb)
after(k_cap1, P(
    "La ingeniería base prevé alimentar los sistemas HVAC desde once (11) tableros seccionales TS-CDM, uno por "
    "plataforma, ubicados sobre las plataformas metálicas suspendidas. Cada tablero se alimenta mediante un plug-in "
    "seccionable bajo carga conectado a una blindobarra existente de 400 A. La distribución hacia las unidades "
    "interiores se desarrolla en bandejas portacables tipo escalera instaladas por debajo de las plataformas; el "
    "ascenso a cubierta se realiza mediante una montante de bandeja escalera por tablero, ubicada junto a la montante "
    "termomecánica de su sistema, y en cubierta la distribución hacia las unidades exteriores continúa en bandeja "
    "escalera con tapa."))

# ---------- 4.6.3 Tableros TS-CDM ----------
k_res = find("Reserva física para futuras ampliaciones")
tabla = [
    ("TS-CDM-01", "A/6,6", "2 x RXYQ50THY1", "4 x FXVQ500NY16", "240,4", "250 A", "3x185/95 + PE 95", "L1 A C3 400 A/E5-6"),
    ("TS-CDM-02", "J/8,7", "3 x RXYQ50THY1", "6 x FXVQ500NY16", "360,6", "400 A", "3x300/150 + PE 150", "L1 A C7 400 E/J9"),
    ("TS-CDM-03", "E/14,2", "2 x RXYQ50THY1", "4 x FXVQ500NY16", "240,4", "250 A", "3x185/95 + PE 95", "L1 B C12 400 A/D14"),
    ("TS-CDM-04", "A/11,6", "2 x RXYQ50THY1", "4 x FXVQ500NY16", "240,4", "250 A", "3x185/95 + PE 95", "L1 A C5 400 A/E11"),
    ("TS-CDM-05", "A/10,0", "2 x RXYQ50THY1", "4 x FXVQ500NY16", "240,4", "250 A", "3x185/95 + PE 95", "L1 A C3 400 B/E9"),
    ("TS-CDM-06", "A/12,4", "1 x RXYQ50THY1", "2 x FXVQ500NY16", "120,2", "125 A", "3x70/35 + PE 35", "L1 A C5 400 A/E11"),
    ("TS-CDM-07", "J/14,4", "2 x RXYQ50THY1", "4 x FXVQ500NY16", "240,4", "250 A", "3x185/95 + PE 95", "L1 A C8 400 E/J14"),
    ("TS-CDM-08", "A/10,8", "2 x RXYQ50THY1", "4 x FXVQ500NY16", "240,4", "250 A", "3x185/95 + PE 95", "L1 A C3 400 B/E10"),
    ("TS-CDM-09", "F/12,2", "3 x RXYQ50THY1", "6 x FXVQ500NY16", "360,6", "400 A", "3x300/150 + PE 150", "L1 A C6 400 E/J12"),
    ("TS-CDM-10", "H/11", "3 x RXYQ50THY1", "6 x FXVQ500NY16", "360,6", "400 A", "3x300/150 + PE 150", "L1 A C6 400 E/J11"),
    ("TS-CDM-11", "J/12 (cortina)", "1 x RXYQ24THY1", "2 x FXMQ250PVM (1F)", "54,2", "63 A", "3x50/25 + PE 25", "L1 A C8 400 E/J14"),
    ("Total", "", "23 sistemas (69 módulos)", "46 unidades", "2.698,6", "", "", ""),
]
after(k_res,
      P("La ingeniería base asigna las cargas y el punto de alimentación de cada tablero según la siguiente tabla. "
        "Las corrientes de diseño (Ib) surgen de las corrientes MCA de los diagramas de cableado del fabricante, con "
        "simultaneidad 1,0. Los alimentadores son de aluminio con aislamiento XLPE y conductor de protección de cobre.")
      + TABLE(["Tablero", "Plataforma", "Unidades exteriores", "Unidades interiores", "Ib (A)",
               "Interruptor general", "Alimentador (mm²)", "Blindobarra de origen"],
              tabla, [1050, 1050, 1450, 1500, 750, 1000, 1450, 1670])
      + P("La cabecera de cada tablero prevista en la ingeniería base comprende, como mínimo:")
      + B("Plug-in a blindobarra con seccionador bajo carga tetrapolar (LBS 4P), de corriente nominal no inferior a la del interruptor general.")
      + B("Interruptor automático general de caja moldeada (MCCB) con protección contra sobrecarga y cortocircuito, de poder de corte no inferior a 36 kA.")
      + B("Protector contra sobretensiones transitorias (SPD) de 20 kA, protegido por seccionador fusible NH00 de 63 A y 40 kA.")
      + B("Medidor de energía y variables eléctricas tipo PM5000 o equivalente, con transformadores de intensidad.")
      + B("Señalización de presencia de fase (pilotos R, S, T) protegida con fusibles de 2 A.")
      + B("Un interruptor diferencial y un interruptor automático por circuito de salida, según el apartado Protecciones y Seccionamiento.")
      + P("La asignación de tableros a blindobarras de la ingeniería base considera exclusivamente la carga HVAC "
          "(máximo 360,6 A por blindobarra de 400 A). Antes de ejecutar las conexiones, el Contratista deberá relevar la "
          "carga existente de cada blindobarra y verificar que la suma con la nueva carga no supere su corriente nominal. "
          "De no cumplirse, deberá proponer una reasignación para aprobación de la Dirección de Obra."))

k_ref = find("Como referencia para el desarrollo de la ingeniería de detalle se presenta el siguiente esquema conceptual")
unhighlight(k_ref)
k_img2 = k_ref + 1
assert txt(paras[k_img2].group(0)) == "" and "<w:drawing" not in paras[k_img2].group(0)
replace(k_img2, '<w:p><w:pPr><w:jc w:val="center"/></w:pPr>'
        + DRAWING("rIdPetE2", 9102, "Unifilar TS-CDM-02", png_unif, 6299200) + '</w:p>')
k_cap2 = find("Propuesta de diagrama unifilar orientativo para los Tableros TS-CDM.")
assert k_cap2 == k_img2 + 1
replace(k_cap2, paras[k_cap2].group(0).replace(HL, "").replace(
    "Propuesta de diagrama unifilar orientativo para los Tableros TS-CDM.",
    "Propuesta de diagrama unifilar orientativo para los Tableros TS-CDM (ejemplo: TS-CDM-02, hoja 1 de 2)."))

# ---------- 4.6.3 Protecciones y Seccionamiento ----------
k_loto = find("La totalidad de las unidades exteriores VRV ubicadas en cubierta/azotea")
replace(k_loto, P(
    "La totalidad de las unidades exteriores e interiores comprendidas en el proyecto deberá contar con dispositivos "
    "de seccionamiento local bajo carga ubicados a pie de máquina, bloqueables en posición abierta mediante candado "
    "(sistema LOTO — Lockout), conforme a los requerimientos de la norma corporativa Ford FAS08-100 (Energy Control & "
    "Power Lockout). Los dispositivos de las unidades exteriores ubicadas en cubierta/azotea deberán ser aptos para "
    "intemperie, con grado de protección mínimo IP 65. Los mismos deberán ubicarse en las proximidades de cada equipo, "
    "en una posición segura y accesible para operación y mantenimiento."))
after(k_loto,
      P("La ingeniería base prevé un seccionador por cada módulo exterior y uno por cada unidad interior, con corriente "
        "nominal no inferior a la del interruptor automático del circuito:")
      + B("Módulos exteriores RXYQ16TY1 / RXYQ18TY1 (31 A): interruptor C40, seccionador 40 A 4P.")
      + B("Módulos exteriores RXYQ8TY1 (16,1 A, cortina de aire): interruptor C25, seccionador 25 A 4P.")
      + B("Unidades interiores FXVQ500NY16 (13,6 A): interruptor C20, seccionador 25 A 4P.")
      + B("Unidades interiores FXMQ250PVM monofásicas (5,9 A): interruptor C10 2P, seccionador 25 A 2P."))

k_rcd = find("Los dispositivos diferenciales, cuando resulten aplicables")
after(k_rcd,
      P("La ingeniería base adopta el siguiente criterio de protección diferencial, que el Contratista deberá respetar "
        "o mejorar con aprobación de la Dirección de Obra:")
      + B("un interruptor diferencial tetrapolar tipo B, 300 mA, por módulo, de calibre no inferior al del interruptor "
          "automático del circuito, apto para las corrientes de fuga de alta frecuencia de los compresores inverter. "
          "No se admitirán diferenciales de 30 mA en estos circuitos.", bold_prefix="Unidades exteriores VRV: ")
      + B("interruptor diferencial tipo A, 30 mA, uno cada dos circuitos como máximo, de calibre no inferior a la suma "
          "de los interruptores automáticos aguas abajo.", bold_prefix="Unidades interiores: ")
      + P("La documentación de licitación no informa el nivel de cortocircuito disponible en las blindobarras. La "
          "ingeniería base adopta un poder de corte de 36 kA para el interruptor general y de 6 kA para los "
          "interruptores de los circuitos de salida. El Contratista deberá obtener o medir la corriente de cortocircuito "
          "presunta en cada punto de conexión y verificar el poder de corte y la coordinación de todos los dispositivos."))

# ---------- 4.6.3 Bandejas Portacables y Canalizaciones ----------
k_mont = find("Se deberá ejecutar una montante vertical de bandeja portacables")
replace(k_mont, P(
    "Se deberá ejecutar una montante vertical de bandeja portacables tipo escalera por cada tablero TS-CDM (once en "
    "total), ubicada junto a la montante termomecánica del sistema correspondiente, destinada al ascenso ordenado y "
    "protegido de los conductores desde el interior de la planta hasta el nivel de cubierta, incluyendo soportes "
    "estructurales, accesorios de transición, protección mecánica y los sellados herméticos correspondientes en el "
    "pase de cubierta."))
k_terr = find("En la totalidad de los recorridos exteriores sobre cubierta")
replace(k_terr, P(
    "En la totalidad de los recorridos exteriores sobre cubierta, la distribución eléctrica deberá ejecutarse mediante "
    "bandeja portacables tipo escalera con tapa, apta para intemperie, con un tramo troncal bajo cada fila de unidades "
    "y ramales en bandeja hasta cada módulo, sin tramos en caño, montada sobre soportes elevados que eviten el "
    "contacto directo con la membrana o superficie de cubierta y preserven el escurrimiento pluvial."))
after(k_terr,
      P("La ingeniería base adopta además los siguientes criterios, que forman parte de los requisitos mínimos:")
      + B("Ancho mínimo de bandeja: 300 mm en todo el proyecto.")
      + B("Cuando una bandeja transporte circuitos de distintos recorridos o tableros, cada recorrido se tenderá en un "
          "carril propio, separado del vecino más de dos diámetros del cable mayor. Las secciones de la ingeniería base "
          "se calcularon con esta condición (AEA 90364-7-771, tabla 771.16.IV) y no son válidas si los circuitos se agrupan.")
      + B("Las bandejas nuevas no deberán montarse sobre las bandejas portacables perforadas existentes; se instalarán a su costado.")
      + B("Los cables de transmisión del sistema VRV se tenderán separados al menos 25 mm de los cables de potencia; "
          "podrán cruzarse, pero no correr en paralelo, salvo mayor exigencia del fabricante."))

# ---------- 4.6.3 Conductores y Cables ----------
k_cu = find("Para la alimentación de las cargas finales se utilizarán conductores de")
replace(k_cu,
        '<w:p><w:r><w:t xml:space="preserve">Para la alimentación de las cargas finales se utilizarán conductores con aislamiento de </w:t></w:r>'
        '<w:r><w:rPr><w:b/><w:bCs/></w:rPr><w:t>PVC</w:t></w:r>'
        '<w:r><w:t xml:space="preserve">: de </w:t></w:r><w:r><w:rPr><w:b/><w:bCs/></w:rPr><w:t>aluminio</w:t></w:r>'
        '<w:r><w:t xml:space="preserve"> para las unidades exteriores y de </w:t></w:r><w:r><w:rPr><w:b/><w:bCs/></w:rPr><w:t>cobre</w:t></w:r>'
        '<w:r><w:t xml:space="preserve"> para las unidades interiores. El conductor de protección (PE) será de cobre, unipolar, '
        'tendido junto a cada circuito. La sección mínima de cualquier conductor de potencia será de 4 mm².</w:t></w:r></w:p>')
k_w0 = find("Para la alimentación principal de cada uno de los once (11)")
after(k_w0,
      P("Como referencia, la ingeniería base obtuvo las siguientes secciones:")
      + B("Módulos exteriores de 31 A: 3x25/16 mm² Al PVC + PE 16 mm² Cu.")
      + B("Módulos exteriores de 16,1 A (cortina de aire, TS-CDM-11): 3x16 mm² Al PVC + PE 16 mm² Cu.")
      + B("Unidades interiores FXVQ500NY16: 3x4 mm² Cu PVC + PE 4 mm² Cu.")
      + B("Unidades interiores FXMQ250PVM (monofásicas): 2x4 mm² Cu PVC + PE 4 mm² Cu.")
      + B("Alimentadores de tableros: ver la tabla del apartado Tableros TS-CDM.")
      + P("La caída de tensión máxima calculada en los circuitos finales de la ingeniería base es de 0,8 %."))

# ---------- armado ----------
out, pos = [], 0
for k, m in enumerate(paras):
    if k not in edits:
        continue
    rep, add = edits[k]
    out.append(doc[pos:m.start()])
    out.append(rep if rep is not None else m.group(0))
    out.append(add)
    pos = m.end()
out.append(doc[pos:])
new_doc = "".join(out)

new_rels = rels.replace("</Relationships>",
                        '<Relationship Id="rIdPetE1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/pet_e_planta_electrica.png"/>'
                        '<Relationship Id="rIdPetE2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/pet_e_unifilar_ts_cdm_02.png"/>'
                        "</Relationships>")

with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as zout:
    for item in zin.infolist():
        data = zin.read(item.filename)
        if item.filename == "word/document.xml":
            data = new_doc.encode("utf8")
        elif item.filename == "word/_rels/document.xml.rels":
            data = new_rels.encode("utf8")
        zout.writestr(item, data)
    zout.write(png_planta, "word/media/pet_e_planta_electrica.png")
    zout.write(png_unif, "word/media/pet_e_unifilar_ts_cdm_02.png")
print("ediciones en", len(edits), "párrafos; document.xml", len(doc), "->", len(new_doc))
