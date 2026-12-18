"""Agrega el contenido eléctrico al pliego base del cliente (2.1 y la parte eléctrica del punto 4).

Uso: python edit_pet_electrico.py <docx_base> <docx_salida> <png_planta> <png_terraza> <png_unifilar>

Trabaja sobre word/document.xml a nivel de párrafos: solo reemplaza o agrega párrafos eléctricos;
el resto del documento (texto, imágenes, estilos) se copia sin cambios. La base no se modifica.
Datos: 07_memorias (SP/MC de los 11 tableros), 06_listados/listado-de-cables.xlsx, 03_datos y
errores-encontrados.log E-143 a E-149 (alturas E-147, plug-in con fusibles E-144).
"""
import re
import struct
import sys
import zipfile
from xml.sax.saxutils import escape

src, dst, png_planta, png_terraza, png_unif = sys.argv[1:6]
zin = zipfile.ZipFile(src)
doc = zin.read("word/document.xml").decode("utf8")
rels = zin.read("word/_rels/document.xml.rels").decode("utf8")
ctypes = zin.read("[Content_Types].xml").decode("utf8")

HL = '<w:highlight w:val="yellow"/>'

paras = list(re.finditer(r"<w:p[ >].*?</w:p>", doc, flags=re.S))


def txt(p):
    return "".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", p))


def find(start, nth=0, exact=False):
    hits = [k for k, m in enumerate(paras)
            if (txt(m.group(0)) == start if exact else txt(m.group(0)).startswith(start))]
    if len(hits) <= nth:
        raise SystemExit(f"NO ENCONTRADO: {start!r} (n={nth})")
    if len(hits) > 1:
        print(f"AVISO: {len(hits)} coincidencias para {start!r}; se usa la n.º {nth}: párrafos {hits}")
    return hits[nth]


def ppr(k):
    m = re.search(r"<w:pPr>.*?</w:pPr>", paras[k].group(0), flags=re.S)
    return m.group(0) if m else ""


def rpr_of_first_run(k):
    m = re.search(r"<w:r[ >](?:(?!</w:r>).)*?(<w:rPr>.*?</w:rPr>)", paras[k].group(0), flags=re.S)
    return m.group(1) if m else ""


def runs(text, bold_prefix=None, base_rpr=""):
    inner = base_rpr[len("<w:rPr>"):-len("</w:rPr>")] if base_rpr else ""
    out = ""
    if bold_prefix:
        out += f'<w:r><w:rPr>{inner}<w:b/><w:bCs/></w:rPr><w:t xml:space="preserve">{escape(bold_prefix)}</w:t></w:r>'
    out += f'<w:r>{base_rpr}<w:t xml:space="preserve">{escape(text)}</w:t></w:r>'
    return out


def P(text, bold_prefix=None):
    return f"<w:p>{runs(text, bold_prefix)}</w:p>"


def LIKE(k, text, bold_prefix=None):
    """Párrafo con el mismo formato (pPr y rPr) que el párrafo k: viñetas iguales a las vecinas."""
    return f"<w:p>{ppr(k)}{runs(text, bold_prefix, rpr_of_first_run(k))}</w:p>"


def TREE(text):
    return ('<w:p><w:pPr><w:pStyle w:val="FolderStructure"/><w:spacing w:line="276" w:lineRule="auto"/>'
            '<w:ind w:left="720"/></w:pPr>'
            f'<w:r><w:rPr>{HL}</w:rPr><w:t xml:space="preserve">{escape(text)}</w:t></w:r></w:p>')


def CAPTION(text):
    return f'<w:p><w:pPr><w:pStyle w:val="Caption"/></w:pPr><w:r><w:t xml:space="preserve">{escape(text)}</w:t></w:r></w:p>'


def cell(text, w, head=False, center=True):
    if not head:  # que no corte "TS-CDM-01" ni "250 A" en dos renglones
        text = text.replace("TS-CDM-", "TS‑CDM‑").replace(" A", " A")
    rpr = '<w:rPr>' + ('<w:b/><w:bCs/>' if head else '') + '<w:sz w:val="14"/><w:szCs w:val="14"/></w:rPr>'
    jc = '<w:jc w:val="center"/>' if center else '<w:jc w:val="left"/>'
    shade = '<w:shd w:val="clear" w:color="auto" w:fill="D9D9D9"/>' if head else ''
    return (f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/>{shade}<w:vAlign w:val="center"/></w:tcPr>'
            f'<w:p><w:pPr><w:spacing w:before="20" w:after="20" w:line="240" w:lineRule="auto"/>{jc}</w:pPr>'
            f'<w:r>{rpr}<w:t xml:space="preserve">{escape(text)}</w:t></w:r></w:p></w:tc>')


def TABLE(header, rows, widths, left_cols=()):
    grid = "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)
    out = ('<w:tbl><w:tblPr><w:tblStyle w:val="TableGrid"/><w:tblW w:w="0" w:type="auto"/><w:jc w:val="center"/>'
           '<w:tblBorders><w:top w:val="single" w:sz="4" w:space="0" w:color="auto"/>'
           '<w:left w:val="single" w:sz="4" w:space="0" w:color="auto"/>'
           '<w:bottom w:val="single" w:sz="4" w:space="0" w:color="auto"/>'
           '<w:right w:val="single" w:sz="4" w:space="0" w:color="auto"/>'
           '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="auto"/>'
           '<w:insideV w:val="single" w:sz="4" w:space="0" w:color="auto"/></w:tblBorders>'
           '<w:tblLook w:val="04A0" w:firstRow="1" w:lastRow="0" w:firstColumn="1" w:lastColumn="0" '
           'w:noHBand="0" w:noVBand="1"/></w:tblPr>'
           f'<w:tblGrid>{grid}</w:tblGrid>')
    out += '<w:tr><w:trPr><w:tblHeader/></w:trPr>' + "".join(cell(h, w, head=True) for h, w in zip(header, widths)) + '</w:tr>'
    for r in rows:
        out += '<w:tr><w:trPr><w:cantSplit/></w:trPr>' + "".join(
            cell(c, w, center=(i not in left_cols)) for i, (c, w) in enumerate(zip(r, widths))) + '</w:tr>'
    # párrafo vacío después de la tabla, para que no se pegue al texto siguiente
    return out + '</w:tbl><w:p/>'


def png_size(path):
    with open(path, "rb") as f:
        head = f.read(24)
    return struct.unpack(">II", head[16:24])


def IMAGE(rid, docpr, name, path, width_emu):
    w, h = png_size(path)
    cx, cy = width_emu, int(width_emu * h / w)
    return ('<w:p><w:pPr><w:keepNext/><w:jc w:val="center"/></w:pPr>'
            '<w:r><w:rPr><w:noProof/></w:rPr><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0">'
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
            '</wp:inline></w:drawing></w:r></w:p>')


edits = {}  # índice de párrafo -> (reemplazo o None, xml agregado después)


def replace(k, xml):
    old = edits.get(k, (None, ""))
    edits[k] = (xml, old[1])


def after(k, xml):
    old = edits.get(k, (None, ""))
    edits[k] = (old[0], old[1] + xml)


def unhighlight(k):
    replace(k, paras[k].group(0).replace(HL, ""))


def reword(k, old, new):
    p = paras[k].group(0)
    assert p.count(old) == 1, (k, old)
    replace(k, p.replace(old, new))


# =====================================================================================
# 2.1 ALCANCE (Especificaciones Generales)
# =====================================================================================
k = find("Identificación y rotulado de los equipos e instalaciones ejecutadas.", exact=True)
after(k,
      P("En lo que respecta a la instalación eléctrica, el alcance comprende además, como mínimo, los siguientes trabajos:")
      + LIKE(k, "Relevamiento de las blindobarras existentes asignadas a la alimentación de los tableros (nueve "
                "blindobarras de 400 A), de su carga actual y del nivel de cortocircuito disponible en cada punto de "
                "conexión, previo al desarrollo de la ingeniería de detalle.")
      + LIKE(k, "Provisión, montaje y conexión de once (11) derivaciones tipo plug-in sobre las blindobarras existentes, "
                "una por tablero, con seccionador bajo carga tetrapolar con fusibles NH gG (LBS-F 4P).")
      + LIKE(k, "Provisión, montaje, conexionado y puesta en servicio de once (11) tableros seccionales TS-CDM-01 a "
                "TS-CDM-11, uno por plataforma, ubicados sobre las plataformas metálicas suspendidas.")
      + LIKE(k, "Provisión, tendido y conexionado de los alimentadores de los tableros (W0), de aluminio con aislamiento "
                "XLPE y conductor de protección de cobre, desde cada plug-in hasta su tablero.")
      + LIKE(k, "Provisión, tendido y conexionado de los ciento quince (115) circuitos de alimentación de las unidades, que son "
                "sesenta y nueve (69) módulos exteriores VRV y cuarenta y seis (46) unidades interiores, incluidas las "
                "de las cortinas de aire.")
      + LIKE(k, "Provisión e instalación de un seccionador bajo carga a pie de máquina, bloqueable en posición abierta "
                "(LOTO), por cada módulo exterior y por cada unidad interior.")
      + LIKE(k, "Provisión y montaje de la red de bandejas portacables tipo escalera, que comprende los tramos bajo las "
                "plataformas, once (11) montantes a cubierta, once (11) subidas a las blindobarras y la distribución en "
                "cubierta con tapa, además de los caños de las bajadas a las unidades interiores.")
      + LIKE(k, "Conductores de protección de cada circuito y conductor de cobre desnudo de continuidad a lo largo de "
                "toda la red de bandejas, con su vinculación al sistema de puesta a tierra existente.")
      + LIKE(k, "Estudio de cortocircuito, coordinación y selectividad de protecciones, y cálculo de energía incidente "
                "para el rotulado de riesgo por arco eléctrico de los tableros.")
      + LIKE(k, "Coordinación con Ford Argentina de los cortes y maniobras sobre las blindobarras en servicio "
                "necesarios para la conexión de los plug-in.")
      + LIKE(k, "Ensayos eléctricos con sus protocolos, documentación de ingeniería eléctrica (memorias de cálculo y "
                "síntesis por tablero, diagramas unifilares, planos y listado de cables) y documentación Conforme a "
                "Obra."))

# =====================================================================================
# 4.1 DOCUMENTACIÓN DE LICITACIÓN: árbol documental (códigos propuestos, en amarillo)
# =====================================================================================
k = find("│ ├───02_Memorias", exact=True)
after(k, "".join(TREE(f"│ │ 107-XXXX-SOXXXXXX-E-{c}-0{n:02d}-TS-CDM-{n:02d}_{t}.pdf")
                 for c, t in (("MC", "Memoria_Calculo"), ("SP", "Sintesis_Proyecto")) for n in range(1, 12))
      + TREE("│ │ 107-XXXX-SOXXXXXX-E-LC-001-HVAC_Listado_de_Cables.xlsx"))
k = find("│ │ 107-XXXX-SOXXXXXX-DU-001-TS-CDM.pdf", exact=True)
# un documento por unifilar, como los entregables de 02_planos/entregable (E-DU-001 = TS-CDM-01 ... E-DU-011 = TS-CDM-11);
# las entradas genéricas DU-001-TS-CDM y E-DU-001_TS-HVAC (dwg y pdf) quedan reemplazadas por estos once documentos
replace(find("│ │ 107-XXXX-SOXXXXXX-DU-001-TS-CDM.dwg", exact=True), "")
replace(find("│ │ 107-XXXX-SOXXXXXX-E-DU-001_TS-HVAC_Sistema_Climatizacion.dwg", exact=True), "")
replace(find("│ │ 107-XXXX-SOXXXXXX-E-DU-001_TS-HVAC_Sistema_Climatizacion.pdf", exact=True), "")
replace(k, "")
after(k, "".join(TREE(f"│ │ 107-XXXX-SOXXXXXX-E-DU-{n:03d}-TS-CDM-{n:02d}_Diagrama_Unifilar.{ext}")
                 for n in range(1, 12) for ext in ("dwg", "pdf")))

# =====================================================================================
# 4.2 OBJETIVO DE LOS TRABAJOS
# =====================================================================================
k = find("Alimentación eléctrica y distribución de potencia necesaria desde los tableros")
after(k, LIKE(k, "Derivaciones tipo plug-in sobre las blindobarras existentes, once (11) tableros seccionales "
                 "TS-CDM, alimentadores, circuitos de alimentación y seccionadores bajo carga a pie de máquina de "
                 "cada unidad exterior e interior."))

# =====================================================================================
# 4.3 MEMORIA DESCRIPTIVA: figuras de planta y cubierta + descripción
# =====================================================================================
k_intro = find("La distribución general prevista de canalizaciones y recorridos principales")
unhighlight(k_intro)
k_img = k_intro + 1
assert txt(paras[k_img].group(0)) == "" and "<w:drawing" not in paras[k_img].group(0), "se esperaba párrafo vacío"
replace(k_img, IMAGE("rIdPetE1", 1978439501, "Planta electrica", png_planta, 5900000))
k_cap = find("Propuesta de planta eléctrica: distribución general de canalizaciones.")
assert k_cap == k_img + 1
replace(k_cap, paras[k_cap].group(0).replace(HL, "").replace(
    "Propuesta de planta eléctrica: distribución general de canalizaciones.",
    "Propuesta de planta eléctrica con tableros, blindobarras y bandejas bajo las plataformas."))
after(k_cap,
      IMAGE("rIdPetE2", 1978439502, "Cubierta electrica", png_terraza, 5900000)
      + CAPTION("Propuesta de planta eléctrica de cubierta con montantes y bandejas hacia las unidades exteriores.")
      + P("La ingeniería base prevé alimentar los sistemas HVAC desde once (11) tableros seccionales TS-CDM, uno por "
          "plataforma, ubicados sobre las plataformas metálicas suspendidas (NPT +4,50), con los tableros y las "
          "unidades interiores a NPT +4,65. Cada tablero se alimenta desde una blindobarra existente de 400 A (a NPT +9,00 aproximadamente) "
          "mediante un plug-in seccionable bajo carga con fusibles NH gG y un alimentador de aluminio XLPE que baja por "
          "una subida vertical de bandeja hasta el nivel de las bandejas.")
      + P("La distribución hacia las unidades interiores se desarrolla en bandejas portacables tipo escalera colgadas "
          "por debajo de las plataformas (NPT +4,20), con bajada en caño a cada punto de alimentación. El ascenso a "
          "cubierta se realiza mediante una montante de bandeja escalera por tablero, ubicada junto a la montante "
          "termomecánica de su sistema. En cubierta (NPT +7,06), la distribución hacia las unidades exteriores continúa "
          "en bandeja escalera con tapa, con un tramo bajo cada fila de unidades."))

# =====================================================================================
# 4.4 MARCO NORMATIVO
# =====================================================================================
k = find("IEC 61008 e IEC 61009, para dispositivos diferenciales.")
after(k,
      LIKE(k, "AEA 90364-7-771, en particular 771.13 (secciones mínimas), 771.16 (corrientes admisibles y "
              "agrupamiento), 771.18 (protecciones) y 771.19 (caída de tensión).")
      + LIKE(k, "IEC 60364-4-41, IEC 60364-4-43 e IEC 60364-5-52, para protección contra contactos indirectos, "
                "protección contra sobrecorrientes y métodos de instalación.")
      + LIKE(k, "IEC 60364-6, para verificación inicial de las instalaciones.")
      + LIKE(k, "IEC 60909-0, para cálculo de corrientes de cortocircuito.")
      + LIKE(k, "IEC 61439-1 e IEC 61439-2, para conjuntos de aparamenta de potencia.")
      + LIKE(k, "IEC 62423, para interruptores diferenciales tipo B.")
      + LIKE(k, "IEC 60947-3, para seccionadores bajo carga.")
      + LIKE(k, "IEC 60269-1 e IEC 60269-2, para fusibles NH.")
      + LIKE(k, "IEC 61643-11, para dispositivos de protección contra sobretensiones (SPD).")
      + LIKE(k, "IEEE 1584 y NFPA 70E, para el cálculo de energía incidente y el rotulado de riesgo por arco eléctrico.")
      + LIKE(k, "Normas corporativas Ford FAS08-100, FAS08-102 y FAS08-160, y especificación W-ES20, según el anexo de "
                "Normas Generales de Salud, Seguridad y Medio Ambiente."))
k = find("Requisitos de instalación establecidos por AEA 90364 para las condiciones")
after(k,
      LIKE(k, "IRAM 2178, para cables de potencia con aislamiento de PVC o XLPE, 0,6/1,1 kV.")
      + LIKE(k, "IEC 61537, para sistemas de bandejas portacables.")
      + LIKE(k, "IEC 61386, para sistemas de caños."))

# =====================================================================================
# 4.6.3 TABLEROS TS-CDM
# =====================================================================================
k = find("Reserva física para futuras ampliaciones")
tabla = [
    ("TS-CDM-01", "A/6,6", "2 x RXYQ50THY1", "4 x FXVQ500NY16", "158,2", "240,4", "250 A", "NH1 250 A", "3x185/95 + PE 95", "L1 A C3 400 A/E5-6"),
    ("TS-CDM-02", "J/8,7", "3 x RXYQ50THY1", "6 x FXVQ500NY16", "237,3", "360,6", "400 A", "NH2 400 A", "3x300/150 + PE 150", "L1 A C7 400 E/J9"),
    ("TS-CDM-03", "E/14,2", "2 x RXYQ50THY1", "4 x FXVQ500NY16", "158,2", "240,4", "250 A", "NH1 250 A", "3x185/95 + PE 95", "L1 B C12 400 A/D14"),
    ("TS-CDM-04", "A/11,6", "2 x RXYQ50THY1", "4 x FXVQ500NY16", "158,2", "240,4", "250 A", "NH1 250 A", "3x185/95 + PE 95", "L1 A C5 400 A/E11"),
    ("TS-CDM-05", "A/10,0", "2 x RXYQ50THY1", "4 x FXVQ500NY16", "158,2", "240,4", "250 A", "NH1 250 A", "3x185/95 + PE 95", "L1 A C3 400 B/E9"),
    ("TS-CDM-06", "A/12,4", "1 x RXYQ50THY1", "2 x FXVQ500NY16", "79,1", "120,2", "125 A", "NH00 125 A", "3x95/50 + PE 50", "L1 A C5 400 A/E11"),
    ("TS-CDM-07", "J/14,4", "2 x RXYQ50THY1", "4 x FXVQ500NY16", "158,2", "240,4", "250 A", "NH1 250 A", "3x185/95 + PE 95", "L1 A C8 400 E/J14"),
    ("TS-CDM-08", "A/10,8", "2 x RXYQ50THY1", "4 x FXVQ500NY16", "158,2", "240,4", "250 A", "NH1 250 A", "3x185/95 + PE 95", "L1 A C3 400 B/E10"),
    ("TS-CDM-09", "F/12,2", "3 x RXYQ50THY1", "6 x FXVQ500NY16", "237,3", "360,6", "400 A", "NH2 400 A", "3x300/150 + PE 150", "L1 A C6 400 E/J12"),
    ("TS-CDM-10", "H/11", "3 x RXYQ50THY1", "6 x FXVQ500NY16", "237,3", "360,6", "400 A", "NH2 400 A", "3x300/150 + PE 150", "L1 A C6 400 E/J11"),
    ("TS-CDM-11", "J/12 (cortina)", "1 x RXYQ24THY1", "2 x FXMQ250PVM (1F)", "34,4", "52,2 (1)", "63 A", "NH00 63 A", "3x50/25 + PE 25", "L1 A C8 400 E/J14"),
    ("Total", "", "23 sistemas (69 módulos)", "46 unidades", "1.774,6", "", "", "", "", ""),
]
after(k,
      P("La ingeniería base adopta para todos los tableros una tensión de 3 x 380/220 V y 50 Hz, un sistema trifásico "
        "con neutro y conductor de protección (3F+N+PE), el esquema de conexión a tierra TN-S y la construcción según "
        "IEC 61439-2, con montaje sobre la plataforma a NPT +4,65. Las cargas, el punto de alimentación "
        "y la cabecera de cada tablero se indican en la siguiente tabla. Las corrientes de diseño (Ib) surgen de las "
        "corrientes MCA de los diagramas de cableado del fabricante, con simultaneidad 1,0 y factor de potencia 1,0 "
        "(equipos inverter).")
      + TABLE(["Tablero", "Plataforma", "Unidades exteriores", "Unidades interiores", "Potencia (kVA)", "Ib (A)",
               "Interruptor general", "Fusibles plug-in", "Alimentador W0 (mm²)", "Blindobarra de origen"],
              tabla, [1000, 800, 1150, 1250, 700, 650, 780, 950, 1450, 1190], left_cols=())
      + P("(1) TS-CDM-11 alimenta dos unidades interiores monofásicas conectadas en fases distintas, por lo que 52,2 A "
          "corresponde al promedio trifásico y la fase más cargada lleva 54,2 A. Los alimentadores W0 son de aluminio "
          "con aislamiento XLPE 0,6/1,1 kV, tetrapolares con neutro reducido, con conductor de protección de cobre "
          "unipolar.")
      + P("La cabecera de cada tablero prevista en la ingeniería base comprende, como mínimo:")
      + LIKE(k, "Plug-in a blindobarra con seccionador bajo carga tetrapolar con fusibles NH gG (LBS-F 4P), de calibre "
                "igual al del interruptor general. Los fusibles protegen contra cortocircuito el alimentador W0 desde su "
                "origen, y el interruptor general del tablero, ubicado en el extremo del W0 y sin derivaciones "
                "intermedias, lo protege contra sobrecarga.")
      + LIKE(k, "Interruptor automático general tetrapolar de caja moldeada (MCCB) con protección contra sobrecarga y "
                "cortocircuito, de poder de corte no inferior a 36 kA.")
      + LIKE(k, "Barras de potencia de corriente nominal igual a la del interruptor general, con barras independientes "
                "de neutro y de tierra y una corriente de corta duración admisible (Icw), a declarar por el fabricante, "
                "no inferior al cortocircuito en barras.")
      + LIKE(k, "Protector contra sobretensiones transitorias (SPD) de 20 kA, protegido por seccionador fusible NH00 de "
                "63 A y 40 kA.")
      + LIKE(k, "Medidor de energía y variables eléctricas tipo PM5000 o equivalente, con transformadores de intensidad.")
      + LIKE(k, "Señalización de presencia de fase (pilotos R, S, T) protegida con fusibles de 2 A.")
      + LIKE(k, "Un interruptor automático por circuito de salida y los interruptores diferenciales indicados en el "
                "apartado Protecciones y Seccionamiento.")
      + P("La asignación de tableros a blindobarras de la ingeniería base considera exclusivamente la carga HVAC, con "
          "la cual ninguna blindobarra supera 360,6 A de carga HVAC (TS-CDM-04 y TS-CDM-06 comparten la blindobarra "
          "L1 A C5 400 A/E11, y TS-CDM-07 y TS-CDM-11 la blindobarra L1 A C8 400 E/J14). Antes de ejecutar las "
          "conexiones, el Contratista deberá relevar la carga existente de cada blindobarra y verificar que la suma "
          "con la nueva carga no supere su corriente nominal. De no cumplirse, deberá proponer una reasignación para "
          "aprobación de la Dirección de Obra."))

k_ref = find("Como referencia para el desarrollo de la ingeniería de detalle se presenta el siguiente esquema conceptual")
unhighlight(k_ref)
k_img = k_ref + 1
assert txt(paras[k_img].group(0)) == "" and "<w:drawing" not in paras[k_img].group(0), "se esperaba párrafo vacío"
replace(k_img, IMAGE("rIdPetE3", 1978439503, "Unifilar TS-CDM-02", png_unif, 6300000))
k_cap = find("Propuesta de diagrama unifilar orientativo para los Tableros TS-CDM.")
assert k_cap == k_img + 1
replace(k_cap, paras[k_cap].group(0).replace(HL, "").replace(
    "Propuesta de diagrama unifilar orientativo para los Tableros TS-CDM.",
    "Propuesta de diagrama unifilar orientativo para los Tableros TS-CDM, con el ejemplo de TS-CDM-02 (hoja 1 de 2)."))

# =====================================================================================
# 4.6.3 PROTECCIONES Y SECCIONAMIENTO
# =====================================================================================
k = find("La totalidad de las unidades exteriores VRV ubicadas en cubierta/azotea")
replace(k, P(
    "La totalidad de las unidades exteriores e interiores comprendidas en el proyecto deberá contar con dispositivos "
    "de seccionamiento local bajo carga ubicados a pie de máquina, bloqueables en posición abierta mediante candado "
    "(sistema LOTO — Lockout), conforme a los requerimientos de la norma corporativa Ford FAS08-100 (Energy Control & "
    "Power Lockout). Los dispositivos de las unidades exteriores ubicadas en cubierta/azotea deberán ser aptos para "
    "intemperie, con grado de protección mínimo IP 65. Los mismos deberán ubicarse en las proximidades de cada equipo, "
    "en una posición segura y accesible para operación y mantenimiento."))
k_b = find("Capacidad de aislamiento seguro para tareas de operación y")
after(k,
      P("La ingeniería base prevé un circuito y un seccionador por cada módulo exterior y por cada unidad interior. El "
        "interruptor automático de cada circuito es de curva C y 6 kA, con calibre inmediato superior a 1,25 veces la "
        "corriente MCA del equipo, y el seccionador tiene una corriente nominal no inferior a la del interruptor. Los "
        "valores adoptados son los siguientes:")
      + LIKE(k_b, "Módulos exteriores RXYQ16TY1 y RXYQ18TY1 (66 módulos de 31,0 A), con interruptor 4P C40 y "
                  "seccionador de 40 A 4P.")
      + LIKE(k_b, "Módulos exteriores RXYQ8TY1 de la cortina de aire (3 módulos de 16,1 A), con interruptor 4P C25 y "
                  "seccionador de 25 A 4P.")
      + LIKE(k_b, "Unidades interiores FXVQ500NY16 (44 unidades de 13,6 A), con interruptor 4P C20 y seccionador de "
                  "25 A 4P.")
      + LIKE(k_b, "Unidades interiores monofásicas FXMQ250PVM (2 unidades de 5,9 A), con interruptor 2P C10 y "
                  "seccionador de 25 A 2P."))

k = find("Los dispositivos diferenciales, cuando resulten aplicables")
after(k,
      P("La ingeniería base adopta el siguiente criterio de protección diferencial, que el Contratista deberá respetar "
        "o mejorar con aprobación de la Dirección de Obra, con un total de 92 diferenciales (69 de tipo B y 23 de "
        "tipo A):")
      + LIKE(k_b, "En las unidades exteriores VRV, un interruptor diferencial tetrapolar tipo B de 300 mA por módulo, de "
                  "calibre no inferior al del interruptor automático del circuito y apto para las corrientes de fuga de "
                  "alta frecuencia de los compresores inverter. No se admitirán diferenciales de 30 mA en estos "
                  "circuitos.")
      + LIKE(k_b, "En las unidades interiores, un interruptor diferencial tipo A de 30 mA cada dos circuitos como "
                  "máximo, de calibre no inferior a la suma de los interruptores automáticos aguas abajo.")
      + P("La documentación de licitación no informa el nivel de cortocircuito disponible en las blindobarras. La "
          "ingeniería base adopta 6 kA en barras de cada tablero, un poder de corte de 36 kA para el interruptor "
          "general y de 6 kA para los interruptores de los circuitos de salida. El Contratista deberá obtener o medir "
          "la corriente de cortocircuito presunta en cada punto de conexión antes de la provisión de la aparamenta. Si "
          "la corriente supera 6 kA en barras, deberá emplear interruptores de mayor poder de corte o una combinación (filiación) "
          "certificada por el fabricante.")
      + P("La selectividad entre los fusibles del plug-in, el interruptor general y los interruptores de los circuitos "
          "no está demostrada en la ingeniería base, porque depende del nivel de cortocircuito real y del fabricante de "
          "la aparamenta. Su verificación forma parte de la memoria de coordinación y selectividad exigida a "
          "continuación."))

# =====================================================================================
# 4.6.3 BANDEJAS PORTACABLES Y CANALIZACIONES
# =====================================================================================
k = find("Se deberá ejecutar una montante vertical de bandeja portacables")
replace(k, P(
    "Se deberá ejecutar una montante vertical de bandeja portacables tipo escalera por cada tablero TS-CDM (once en "
    "total), ubicada junto a la montante termomecánica del sistema correspondiente, destinada al ascenso ordenado y "
    "protegido de los conductores desde el nivel de bandejas (NPT +4,20) hasta el nivel de cubierta (NPT +7,06), "
    "incluyendo soportes estructurales, accesorios de transición, protección mecánica y los sellados herméticos "
    "correspondientes en el pase de cubierta. Asimismo, se ejecutará por cada tablero una subida vertical de bandeja "
    "para el alimentador W0, desde el nivel de bandejas hasta el plug-in de la blindobarra (NPT +9,00 "
    "aproximadamente, a verificar en campo)."))
k_t = find("En la totalidad de los recorridos exteriores sobre cubierta")
replace(k_t, P(
    "En la totalidad de los recorridos exteriores sobre cubierta, la distribución eléctrica deberá ejecutarse mediante "
    "bandeja portacables tipo escalera con tapa, apta para intemperie, con un tramo troncal bajo cada fila de unidades "
    "y ramales en bandeja hasta cada módulo, sin tramos en caño, montada sobre soportes elevados que eviten el "
    "contacto directo con la membrana o superficie de cubierta y preserven el escurrimiento pluvial."))
k_b2 = find("Accesibilidad para operación y mantenimiento.", exact=True)
after(k_t,
      P("La ingeniería base adopta además los siguientes criterios, que forman parte de los requisitos mínimos:")
      + LIKE(k_b2, "Bandeja tipo escalera en toda la red, de 300, 450 y 600 mm de ancho y 65 o 90 mm de ala según la "
                   "ocupación, con un ancho mínimo de 300 mm. Bajo las plataformas, las bandejas van colgadas a NPT +4,20, por "
                   "encima de los 4 m libres requeridos donde circulan autoelevadores (AEA 90364-7-771, 771.12).")
      + LIKE(k_b2, "Una red de bandejas compartida por cada tablero para el alimentador W0 y los circuitos de las "
                   "unidades exteriores e interiores, con curvas, uniones T y reducciones normalizadas del mismo "
                   "sistema. No se admitirán cortes improvisados ni empalmes sin accesorio.")
      + LIKE(k_b2, "Cuando una bandeja transporte circuitos de distintos recorridos o tableros, cada recorrido se tenderá "
                   "en un carril propio, separado del vecino más de dos diámetros del cable mayor. Las secciones de la "
                   "ingeniería base se calcularon con esta condición (AEA 90364-7-771, tabla 771.16.IV) y no son "
                   "válidas si los circuitos se agrupan.")
      + LIKE(k_b2, "Las bandejas nuevas no deberán montarse sobre las bandejas portacables perforadas existentes. Se "
                   "instalarán a su costado y, donde deban cruzarlas, lo harán a otro nivel y en ángulo recto.")
      + LIKE(k_b2, "Las bajadas desde la bandeja hasta cada unidad interior se ejecutarán en caño metálico de 32 mm (RS32) "
                   "a la vista, con ocupación no mayor al 40 % de su sección interior.")
      + LIKE(k_b2, "Los cables de transmisión del sistema VRV se tenderán separados al menos 25 mm de los cables de "
                   "potencia. Podrán cruzarse, pero no correr en paralelo, salvo mayor exigencia del fabricante."))

# =====================================================================================
# 4.6.3 CONDUCTORES Y CABLES
# =====================================================================================
k = find("Para la alimentación de las cargas finales se utilizarán conductores de")
replace(k,
        '<w:p><w:r><w:t xml:space="preserve">Para la alimentación de las cargas finales se utilizarán conductores '
        'multipolares 0,6/1,1 kV con aislamiento de </w:t></w:r>'
        '<w:r><w:rPr><w:b/><w:bCs/></w:rPr><w:t>PVC</w:t></w:r>'
        '<w:r><w:t xml:space="preserve">, de </w:t></w:r><w:r><w:rPr><w:b/><w:bCs/></w:rPr><w:t>aluminio</w:t></w:r>'
        '<w:r><w:t xml:space="preserve"> para las unidades exteriores y de </w:t></w:r>'
        '<w:r><w:rPr><w:b/><w:bCs/></w:rPr><w:t>cobre</w:t></w:r>'
        '<w:r><w:t xml:space="preserve"> para las unidades interiores. El conductor de protección (PE) será de cobre, '
        'unipolar, tendido junto a cada circuito. La sección mínima de cualquier conductor de potencia será de '
        '4 mm².</w:t></w:r></w:p>')
k_w0 = find("Para la alimentación principal de cada uno de los once (11)")
k_b3 = find("Corriente de diseño.", exact=True)
after(k_w0,
      P("Como referencia, la ingeniería base obtuvo las siguientes secciones, calculadas con temperatura ambiente de "
        "40 °C, instalación en bandeja escalera (método E) y factor 0,85 por exposición al sol en cubierta:")
      + LIKE(k_b3, "Módulos exteriores de 31,0 A, con cable 3x25/16 mm² Al PVC y PE de 16 mm² Cu.")
      + LIKE(k_b3, "Módulos exteriores de 16,1 A de la cortina de aire (TS-CDM-11), con cable 4x16 mm² Al PVC y PE de "
                   "16 mm² Cu.")
      + LIKE(k_b3, "Unidades interiores FXVQ500NY16, con cable 4x4 mm² Cu PVC y PE de 4 mm² Cu.")
      + LIKE(k_b3, "Unidades interiores monofásicas FXMQ250PVM, con cable 2x4 mm² Cu PVC y PE de 4 mm² Cu.")
      + LIKE(k_b3, "Alimentadores de los tableros, según la tabla del apartado Tableros TS-CDM.")
      + P("Los equipos con alimentación trifásica (sufijo Y1) se alimentan en 3N~ 380-415 V, por lo que todos los "
          "circuitos trifásicos llevan neutro. La caída de tensión calculada es de 0,84 % como máximo en los "
          "alimentadores W0 y de 1,38 % como máximo acumulada desde el plug-in hasta la unidad, por debajo del límite "
          "de 3 % del circuito terminal. Estos valores no incluyen la caída en la blindobarra existente ni aguas "
          "arriba, que el Contratista deberá considerar con los datos del relevamiento.")
      + P("Las longitudes de cálculo incluyen el recorrido por bandeja, las subidas y bajadas verticales y la reserva de "
          "conexión en cada extremo. El detalle por circuito se indica en el listado de cables. El cómputo de cables, "
          "bandejas y accesorios queda a cargo del oferente según planos y listado de cables, y deberá verificarse en "
          "campo antes de la compra."))

# =====================================================================================
# 4.6.3 PUESTA A TIERRA Y EQUIPOTENCIALIDAD
# =====================================================================================
k = find("Cualquier otro elemento conductor que deba formar parte del sistema de")
after(k,
      P("La ingeniería base prevé, como mínimo:")
      + LIKE(k, "Un conductor de protección de cobre unipolar con cada circuito y con cada alimentador W0, de la sección "
                "indicada en el apartado Conductores y Cables.")
      + LIKE(k, "La barra de tierra de cada tablero vinculada al conductor de protección de su alimentador y, por éste, "
                "al conductor de protección de la blindobarra y al sistema de puesta a tierra de la planta.")
      + LIKE(k, "Un conductor de cobre desnudo de 16 mm² a lo largo de toda la red de bandejas, montantes y subidas, "
                "vinculado a cada tramo y a la barra de tierra del tablero correspondiente.")
      + LIKE(k, "La vinculación de las plataformas metálicas, de las estructuras de soporte de las unidades exteriores y "
                "de las carcasas de los equipos al conductor de protección de su circuito o al sistema equipotencial."))

# =====================================================================================
# 4.6.3 IDENTIFICACIÓN Y ROTULADO
# =====================================================================================
k = find("La nomenclatura utilizada deberá ser consistente con la definida en la")
after(k,
      P("La ingeniería base utiliza la siguiente nomenclatura, que deberá mantenerse en campo salvo aprobación de la "
        "Dirección de Obra:")
      + LIKE(k_b, "Tableros TS-CDM-NN.")
      + LIKE(k_b, "Alimentador de cada tablero W0.")
      + LIKE(k_b, "Circuitos NN-Wxx (por ejemplo, 02-W01).")
      + LIKE(k_b, "Interruptores diferenciales NN-IDxx.")
      + LIKE(k_b, "Módulos exteriores UE-xxa, UE-xxb y UE-xxc, y unidades interiores UI-xx.")
      + LIKE(k_b, "En cada plug-in, el código de la blindobarra del cliente (por ejemplo, L1 A C7 400 E/J9)."))

# =====================================================================================
# 4.7 VERIFICACIONES Y ENSAYOS (partes eléctricas)
# =====================================================================================
k = find("Correcta conexión de la barra de tierra de los tableros TS-CDM.")
after(k,
      LIKE(k, "Medición de la impedancia del lazo de falla en cada tablero y en el extremo del circuito más alejado, "
              "verificando la desconexión automática de la alimentación (IEC 60364-4-41 y AEA 90364-7-771).")
      + LIKE(k, "Continuidad del conductor de cobre desnudo de las bandejas y su vinculación a cada tablero."))
k = find("Resultado de aceptación.", exact=True)
after(k,
      P("Adicionalmente, deberán ejecutarse y documentarse como mínimo los siguientes ensayos eléctricos:")
      + LIKE(k, "Resistencia de aislación con 500 V de corriente continua en todos los circuitos de potencia, con un "
                "valor mínimo de 1 MΩ (IEC 60364-6), desconectando los equipos electrónicos que puedan dañarse.")
      + LIKE(k, "Ensayo de cada interruptor diferencial, con medición de la corriente y del tiempo de disparo a IΔn y, "
                "en los de tipo B, también con corriente continua lisa.")
      + LIKE(k, "Verificación de la secuencia de fases en cada tablero y en cada unidad exterior.")
      + LIKE(k, "Verificación del ajuste de torque de las conexiones de potencia según el fabricante.")
      + LIKE(k, "Medición de la corriente de cortocircuito presunta en cada punto de conexión a blindobarra y "
                "comparación con el poder de corte de los dispositivos instalados.")
      + LIKE(k, "Termografía de tableros y plug-in con la instalación bajo carga, durante el Commissioning."))

# =====================================================================================
# 4.13 DOCUMENTACIÓN TÉCNICA: documentación de ingeniería eléctrica
# =====================================================================================
k = find("Procedimientos de puesta en servicio.", exact=True)
after(k,
      P("En lo que respecta a la instalación eléctrica, la documentación de ingeniería deberá incluir además:")
      + LIKE(k, "Memoria de cálculo y síntesis de proyecto de cada tablero TS-CDM (demanda, conductores, caída de "
                "tensión, cortocircuito, protecciones y conductor de protección).")
      + LIKE(k, "Estudio de cortocircuito, coordinación y selectividad de protecciones, con los valores relevados en "
                "las blindobarras.")
      + LIKE(k, "Cálculo de energía incidente y etiquetas de riesgo por arco eléctrico de cada tablero.")
      + LIKE(k, "Plano de la instalación eléctrica 107-XXXX-SOXXXXXX-E-PL-001, con la planta de plataformas (lámina "
                "A0 1/2) y la cubierta (lámina A0 2/2), que muestra tableros, bandejas con sus piezas y alturas, "
                "montantes, subidas a las blindobarras y canalizaciones.")
      + LIKE(k, "Diagramas unifilares de los once tableros, uno por documento, desde 107-XXXX-SOXXXXXX-E-DU-001 "
                "(TS-CDM-01) hasta 107-XXXX-SOXXXXXX-E-DU-011 (TS-CDM-11), en láminas A3.")
      + LIKE(k, "Listado de cables 107-XXXX-SOXXXXXX-E-LC-001, con origen, destino, sección y longitud de cada "
                "circuito."))

# =====================================================================================
# armado
# =====================================================================================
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

# sin fondo de color en el texto (pedido del usuario): se quitan los resaltados (amarillo, verde...) y el sombreado
# de texto y de párrafo en todo el documento; el sombreado de celdas de tabla (encabezados) se conserva
n_hl = len(re.findall(r"<w:highlight [^>]*/>", new_doc))
new_doc = re.sub(r"<w:highlight [^>]*/>", "", new_doc)
n_shd = 0


def _no_shd(m):
    global n_shd
    n_shd += len(re.findall(r"<w:shd [^>]*/>", m.group(0)))
    return re.sub(r"<w:shd [^>]*/>", "", m.group(0))


new_doc = re.sub(r"<w:rPr>.*?</w:rPr>|<w:pPr>.*?</w:pPr>", _no_shd, new_doc, flags=re.S)
new_doc = new_doc.replace("<w:rPr></w:rPr>", "")
print("fondos quitados: resaltados", n_hl, "| sombreados de texto o párrafo", n_shd)

imgs = (("rIdPetE1", "pet_e_planta_electrica.png", png_planta),
        ("rIdPetE2", "pet_e_planta_cubierta.png", png_terraza),
        ("rIdPetE3", "pet_e_unifilar_ts_cdm_02.png", png_unif))
for rid, _, _ in imgs:
    assert f'Id="{rid}"' not in rels
new_rels = rels.replace("</Relationships>", "".join(
    f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" '
    f'Target="media/{name}"/>' for rid, name, _ in imgs) + "</Relationships>")
new_ct = ctypes
if 'Extension="png"' not in new_ct:
    new_ct = new_ct.replace("<Default ", '<Default Extension="png" ContentType="image/png"/><Default ', 1)

with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as zout:
    for item in zin.infolist():
        data = zin.read(item.filename)
        if item.filename == "word/document.xml":
            data = new_doc.encode("utf8")
        elif item.filename == "word/_rels/document.xml.rels":
            data = new_rels.encode("utf8")
        elif item.filename == "[Content_Types].xml":
            data = new_ct.encode("utf8")
        zout.writestr(item, data)
    for _, name, path in imgs:
        zout.write(path, f"word/media/{name}")
print("párrafos editados:", len(edits), "| document.xml", len(doc), "->", len(new_doc))
