"""E-156: referencias y notas de las láminas A0 de XREF_Master.dxf, con los datos vigentes (E-144/E-147/E-155).

La leyenda vieja (capa X-LAYOUT-TEXTO) decía "Bandeja portacables perforada 150x50 mm (NPT +2,95)", caño a unidad exterior
"en revisión", recorridos de terraza provisorios, etc. Se borra todo lo de esa capa en cada lámina y se redibuja: símbolos con
los colores de las capas de los planos, texto ARIAL 2,0 mm en las mismas posiciones (x 1007 / 1033, paso 10 mm).
Uso: python leyenda_layouts_v6.py <carpeta 02_planos>
"""
import sys
import ezdxf

P = sys.argv[1] + "/XREF_Master.dxf"
doc = ezdxf.readfile(P)
LAY = "X-LAYOUT-TEXTO"


def tray(ps, y, cover=False):
    ps.add_lwpolyline([(1007, y - 1.5), (1027, y - 1.5), (1027, y + 1.5), (1007, y + 1.5)], close=True, dxfattribs={"layer": LAY, "color": 5})
    for x in range(1009, 1027, 2):   # travesaños de la bandeja escalera
        ps.add_line((x, y - 1.5), (x, y + 1.5), dxfattribs={"layer": LAY, "color": 5})
    if cover:   # tapa
        ps.add_lwpolyline([(1006.5, y - 2), (1027.5, y - 2), (1027.5, y + 2), (1006.5, y + 2)], close=True, dxfattribs={"layer": LAY, "color": 8})


def line(ps, y, color):
    ps.add_line((1007, y), (1027, y), dxfattribs={"layer": LAY, "color": color})


def board(ps, y):   # rectángulo con diagonal (dos triángulos), como en PTA-TABLEROS
    ps.add_lwpolyline([(1012, y - 1.5), (1022, y - 1.5), (1022, y + 1.5), (1012, y + 1.5)], close=True, dxfattribs={"layer": LAY, "color": 1})
    ps.add_line((1012, y - 1.5), (1022, y + 1.5), dxfattribs={"layer": LAY, "color": 1})


def riser(ps, y):   # montante: círculo con cruz
    ps.add_circle((1017, y), 1.75, dxfattribs={"layer": LAY, "color": 1})
    for a, b in (((-1.25, -1.25), (1.25, 1.25)), ((-1.25, 1.25), (1.25, -1.25))):
        ps.add_line((1017 + a[0], y + a[1]), (1017 + b[0], y + b[1]), dxfattribs={"layer": LAY, "color": 1})


def dot(ps, y, color, r):
    ps.add_circle((1017, y), r, dxfattribs={"layer": LAY, "color": color})


def plugin(ps, y):
    ps.add_lwpolyline([(1016, y - 1), (1018, y - 1), (1018, y + 1), (1016, y + 1)], close=True, dxfattribs={"layer": LAY, "color": 30})
    ps.add_line((1007, y), (1027, y), dxfattribs={"layer": LAY, "color": 30})


def system(ps, y):
    p = ps.add_lwpolyline([(1007, y - 1.5), (1027, y - 1.5), (1027, y + 1.5), (1007, y + 1.5)], close=True, dxfattribs={"layer": LAY, "color": 6})
    p.dxf.const_width = 0.6


PLANTA = [
    (tray, "Bandeja portacables tipo escalera (BE), bajo plataforma NPT +4,20; medida según rótulo (300x65 a 600x90)"),
    (lambda ps, y: line(ps, y, 2), "Caño desde la bandeja a la unidad interior"),
    (lambda ps, y: dot(ps, y, 1, 1.2), "Punto de alimentación de unidad interior (LBS a pie de máquina)"),
    (board, "Tablero seccional TS-CDM-XX, sobre plataforma NPT +4,65"),
    (riser, "Montante eléctrico: subida de circuitos de unidades exteriores a terraza (ver lámina 2)"),
    (plugin, "Blindobarra existente NPT +9,00 con plug-in seccionable con fusibles NH (alimentación W0 del tablero)"),
    (system, "Límite de sistema TS-CDM-XX (un color por sistema)"),
    (lambda ps, y: line(ps, y, 8), "Base de arquitectura (referencia)"),
]
NOTAS_PLANTA = [
    "1. Medidas en metros. Niveles referidos a NPT.",
    "2. Plataformas NPT +4,50. Bandejas por debajo de la plataforma, NPT +4,20, en una sola capa (AEA 90364-7-771, 771.12.3.9).",
    "3. Tableros y unidades interiores sobre la plataforma, NPT +4,65. Desde la bandeja, caño a cada punto de alimentación.",
    "4. Alimentación de cada tablero (W0) desde la blindobarra existente (NPT +9,00), por plug-in seccionable con fusibles NH.",
    "5. Circuitos de unidades exteriores: suben a terraza (NPT +7,06) por el montante de cada tablero; recorrido en lámina 2.",
    "6. Tramos de bandeja fuera de plataforma: soporte propio a definir.",
    "7. Secciones, protecciones y longitudes: ver diagramas unifilares E-DU-001 a E-DU-011 y listado de cables E-LC-001.",
    "8. Datos de equipos según documentación del fabricante (TM).",
]
TERRAZA = [
    (lambda ps, y: tray(ps, y, cover=True), "Bandeja portacables tipo escalera con tapa (BE), terraza NPT +7,06; medida según rótulo"),
    (riser, "Llegada del montante eléctrico desde el tablero TS-CDM-XX (planta, lámina 1)"),
    (lambda ps, y: line(ps, y, 1), "Derivación desde la bandeja al LBS de cada módulo"),
    (lambda ps, y: dot(ps, y, 6, 1.2), "Unidad exterior UE-XX: LBS a pie de máquina (uno por módulo)"),
    (system, "Límite de sistema TS-CDM-XX (un color por sistema)"),
    (lambda ps, y: line(ps, y, 8), "Base de arquitectura (referencia)"),
]
NOTAS_TERRAZA = [
    "1. Medidas en metros. Niveles referidos a NPT; terraza NPT +7,06.",
    "2. Los circuitos llegan desde los tableros de planta por el montante de cada tablero (lámina 1).",
    "3. Bandeja con tapa en tramo recto junto a las bandejas perforadas existentes, bajo las unidades.",
    "4. Cables expuestos al sol: factor 0,85 (AEA 90364-7-771, 771.16).",
    "5. LBS y cajas a la intemperie: IP54 mínimo (771.20.3.1).",
    "6. Datos de equipos según documentación del fabricante (TM).",
]


def text(ps, s, x, y):
    ps.add_text(s, height=2.0, dxfattribs={"layer": LAY, "style": "ARIAL", "insert": (x, y)})


for name, items, notes in (("A0-01-PLANTA", PLANTA, NOTAS_PLANTA), ("A0-02-TERRAZA", TERRAZA, NOTAS_TERRAZA)):
    ps = doc.layouts.get(name)
    old = [e for e in ps if e.dxf.layer == LAY]
    for e in old:
        ps.delete_entity(e)
    text(ps, "REFERENCIAS", 1007, 810)
    y = 796
    for draw, s in items:
        draw(ps, y + 0.5)
        text(ps, s, 1033, y)
        y -= 10
    y -= 10
    text(ps, "NOTAS", 1007, y)
    y -= 12
    for s in notes:
        text(ps, s, 1007, y)
        y -= 8
    print(name, "borradas", len(old), "| referencias", len(items), "| notas", len(notes))
doc.saveas(P)
