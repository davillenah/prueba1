# Estado del proyecto: alimentación eléctrica de HVAC, CDM Logística

Actualizado el 2026-12-15. Proyecto eléctrico: el HVAC es la carga. Sin datos eléctricos todavía: no hay cálculos hasta tenerlos. Los errores y dudas están en `errores-encontrados.log` y lo aprendido para el harness en `hallazgo.log`.

## Estructura de la carpeta
```
estado-del-proyecto.md   este resumen
errores-encontrados.log  errores y dudas (para el harness)
hallazgo.log             cómo se determinó cada cosa (features para el harness)
01_entrada/              lo que llegó: planos-cliente/ (DWG; Planta Electrica.dwg necesita el 107-...dwg en la misma carpeta),
                         TM/ (fabricante) e imagenes-guia/ (fotos de referencia)
02_planos/               planos de trabajo en metros: XREF_Master.dxf y PTA-*.dwg/.dxf; vistas/ con imágenes
03_datos/                datos extraídos (tableros, unidades, bandejas, canalizaciones, circuitos del diagrama)
99_archivo/              respaldos/ (copias previas y .bak) y obsoleto/ (primeros planos y vistas viejas)
```

## Planos (carpeta `02_planos/`, en metros, vistos todos en `XREF_Master.dxf`)
| Plano | Contenido | Estado |
|---|---|---|
| planta.dwg / techo.dwg (`01_entrada/planos-cliente/`) | Base del usuario; techo = planta + 500 m en X | Definido |
| PTA-BLINDOBARRA | 219 polilíneas azules de la blindobarra, círculo "centro" | Definido (re-exportado hoy desde el DXF editado) |
| PTA-TABLEROS | 11 tableros TS-CDM-01 a 11, uno por plataforma (v6, E-110); 01 a 05 puestos por el usuario | Todos ubicados por el usuario (E-111) |
| PTA-BANDEJAS | Red de bandejas compartida (E-113): alimentación desde blindobarra y circuitos UE hasta el montante a terraza en una bandeja donde coinciden, un carril por recorrido; 121 m instalados (157 m si fueran separadas). Terraza en bandeja escalera, sin caños (E-117): UE 3x25/16 Al PVC; interiores Cu PVC 3x4 / 2x2,5 (E-125, cálculo 04_calculo-bt-interiores); bandejas de 300 a 600, mínimo 300 (E-119); secciones verificadas con factor de escalera (E-118). Troncales UI dentro de la misma red, sin bandejas encimadas (E-115: 0 superposiciones, 7 T, 12 reducciones). Bandeja escalera Samet Smarttray (E-114) dibujada con curvas, T y reducciones; anchos 150 a 750 por diámetro de cable (bandejas_v6.py, 03_datos/bandejas-v6.json). Acometidas Al XLPE Retenax, cálculo propio en 04_calculo-bt-acometidas (03_datos/acometidas-v6.json) | PROVISORIO: sin aprobar |
| PTA-CANALIZACIONES | Tuberías en línea a 43 interiores (punto de alimentación) y 23 exteriores, rótulos UI/UE (sin cables) | PROVISORIO |
| PTA-GRAL, PTA-TECHOS | Primera versión, hecha sobre la fuente equivocada | OBSOLETOS, en `99_archivo/obsoleto/` |

## Qué está definido
- Posición de los 5 tableros y qué unidades interiores alimenta cada uno (óvalos del usuario): 3, 19, 7, 6 y 8.
- Punto de alimentación de cada unidad interior (círculo rojo de `unidad-interior.png`).
- Forma de dibujo: bandeja escalera en planta (largueros, peldaños, curvas, T; E-114), tubería = línea, rótulos como en el ejemplo (BE ancho x ala, NPT +2.95; unidad con NPT +2.60).
- Las bandejas van bajo la plataforma (aérea, sin columnas) y se acomete desde abajo con caño a cada equipo.
- Bajo las plataformas circulan autoelevadores, pero no afectan a las canalizaciones: no se aplica la altura de 4 m (decisión del usuario, E-065).

## Qué NO está definido
1. Trazado de las bandejas (lo calculó el prototipo; faltan alturas y confirmar recorrido).
2. Unidades exteriores: sin bandeja, solo conduit por cercanía; falta decidir montante del techo o muro.
3. Grupos centrales (x 6683-6708): a 50-90 m de su tablero.
4. UI_2 y UI_3 de TS-CDM-03: solo salen cruzando una pared.
5. Esquina inferior izquierda del Corte C-C: bandeja a 0,14 m de la escalera y 0,15 m bajo la losa.
6. Tamaño de bandeja y circuitos por bandeja (8 tramos pasan de 9).
7. Tabla de TM (sistemas) contra las etiquetas `Out n`; corrientes reales de las exteriores.
8. Numeración final de UI/UE y códigos del cliente (XXXX).

## Harness
Los proyectos de prueba en los harness de dibujo y de baja tensión se eliminaron el 2026-12-15 porque se basaban en datos ficticios. No queda ningún cálculo. El código de los harness no se modificó.

## Siguiente
Definir las bandejas (puntos 1 a 6) y recién entonces calcular con el harness de baja tensión, con datos reales.

## Actualización 2026-12-17
Proyecto consistente: cálculos (UE Al PVC 3x25/16, UI Cu PVC 3x4/2x4, mínimo 4 mm², W0 Al XLPE), bandejas escalera mín. 300 (terraza con tapa), plug-in con código de blindobarra del cliente en planos y unifilares, listado de cables 06_listados/listado-de-cables.xlsx. Mejoras pendientes del harness: resumen al final de errores-encontrados.log (E-115 a E-128).
E-129: tableros repartidos en 9 blindobarras del cliente, ninguna pasa 400 A con la carga HVAC (03_datos/blindobarras-cliente.json, mejoras-harness/asignacion_blindobarras_v6.py, se corre antes de canalizaciones_v6).
E-130: rótulos de los 6 planos de planta como MULTILEADER con el estilo del ejemplo del usuario (Planta Electrica.dwg, capa Multileader_ejemplo); mejoras-harness/multileader_v6.py corre al final.
E-134: montantes eléctricas pegadas a las montantes termomecánicas reales (leídas del plano TM, bloque Montante_Perforada_300; 03_datos/montantes-tm.json).
E-135: bandejas dibujadas con el módulo de bandejas del harness de dibujo (piezas, tapas en terraza); piezas en 03_datos/bandejas-materiales-v6.json y hoja "Bandejas" del listado.
E-136: multileaders todos a 45° y alineados en filas de 0,5 m.
E-137: bandejas con bloques de piezas reales (curva, T, cruz, reducción, tapas) en 03_datos/bloques-bandeja, nombres propios, sin fabricante; 26 solapes listados para optimizar el recorrido.
E-138: recorrido sin choques entre piezas (troncal compartida TS-04+TS-08 en terraza 600x65, ramales por columna separados para que entren las T, router evita desvíos cortos); 1 roce de 7 cm en TS-CDM-01.
E-139: terraza con un tramo recto bajo cada fila de unidades (6 T, 11 curvas, 0 reducciones, 78 piezas); unifilares 09-11 pendientes porque el DXF 09 estaba abierto.
E-140: reglas nuevas del usuario. Escalera nunca sobre bandeja perforada existente (al costado, unión por fuera de las filas, solucion-2.png). Unifilar: línea cortada en los bornes del símbolo. Planta pendiente.
E-140 (18/12): terraza sin choques ni cruces (patrón solucion-2.png); planta 34->6 piezas sobre perforadas existentes, quedan J/14,2 y J/12,2 + roce TS-01; unifilares corregidos.
E-141: rectos cortados se recortan (vista del harness, views.cut), nunca se escalan; todas las piezas dibujadas desde las vistas del harness.
E-142: TS-CDM-01 y TS-CDM-09 con una sola recta compartida + T (troncal UI sobre la línea de la montante); escaleras de acceso como obstáculo.
