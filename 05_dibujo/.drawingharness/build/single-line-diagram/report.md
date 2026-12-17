# Introducción

Esta memoria emite los diagramas unifilares de los tableros de la instalación. Los dibujos se producen con los circuitos, los dispositivos de protección y las secciones de cable que publica la disciplina de baja tensión; esta memoria los dibuja y no calcula ingeniería. El rótulo, la lámina y los símbolos provienen de las bases de dibujo y de la biblioteca de símbolos.

# Datos de diseño

## Disposición

| Parámetro | Valor |
|---|---|
| Formato de lámina | A3 |
| Distancia entre columnas de circuito | 30 mm |
| Margen al borde del área de dibujo | 15 mm |
| Columnas de circuito por lámina | 11 |
| Prefijo del código de plano | CDM-HVAC-SLD |

## Tableros y circuitos

| Tableros | Circuitos | Láminas |
|---|---|---|
| 5 | 110 | 12 |

# Metodología general de cálculo

Cada tablero es una barra horizontal de la que cuelga una columna por circuito: dispositivo de protección, cable y carga, unidos puerto a puerto. Las columnas se separan a una distancia fija y el tablero continúa en otra lámina cuando las columnas no caben a lo ancho del área de dibujo. Cada símbolo se toma por identificador de la biblioteca, las capas del catálogo de estilos y la lámina de los datos IRAM.

# Desarrollo del cálculo

Las únicas verificaciones son geométricas: cada circuito tiene un símbolo asignado para su protección, su cable y su carga, y su columna cabe en la altura del área de dibujo.

# Resultados

| Lámina | Tablero | Página | Circuitos |
|---|---|---|---|
| CDM-HVAC-SLD-TS-CDM-01-01 | TS-CDM-01 | 1 / 1 | 01-W01, 01-W02, 01-W03, 01-W04, 01-W05, 01-W06, 01-W07, 01-W08, 01-W09 |
| CDM-HVAC-SLD-TS-CDM-02-01 | TS-CDM-02 | 1 / 5 | 02-W01, 02-W02, 02-W03, 02-W04, 02-W05, 02-W06, 02-W07, 02-W08, 02-W09, 02-W10, 02-W11 |
| CDM-HVAC-SLD-TS-CDM-02-02 | TS-CDM-02 | 2 / 5 | 02-W12, 02-W13, 02-W14, 02-W15, 02-W16, 02-W17, 02-W18, 02-W19, 02-W20, 02-W21, 02-W22 |
| CDM-HVAC-SLD-TS-CDM-02-03 | TS-CDM-02 | 3 / 5 | 02-W23, 02-W24, 02-W25, 02-W26, 02-W27, 02-W28, 02-W29, 02-W30, 02-W31, 02-W32, 02-W33 |
| CDM-HVAC-SLD-TS-CDM-02-04 | TS-CDM-02 | 4 / 5 | 02-W34, 02-W35, 02-W36, 02-W37, 02-W38, 02-W39, 02-W40, 02-W41, 02-W42, 02-W43, 02-W44 |
| CDM-HVAC-SLD-TS-CDM-02-05 | TS-CDM-02 | 5 / 5 | 02-W45, 02-W46 |
| CDM-HVAC-SLD-TS-CDM-03-01 | TS-CDM-03 | 1 / 2 | 03-W01, 03-W02, 03-W03, 03-W04, 03-W05, 03-W06, 03-W07, 03-W08, 03-W09, 03-W10, 03-W11 |
| CDM-HVAC-SLD-TS-CDM-03-02 | TS-CDM-03 | 2 / 2 | 03-W12, 03-W13, 03-W14, 03-W15, 03-W16, 03-W17, 03-W18, 03-W19, 03-W20 |
| CDM-HVAC-SLD-TS-CDM-04-01 | TS-CDM-04 | 1 / 2 | 04-W01, 04-W02, 04-W03, 04-W04, 04-W05, 04-W06, 04-W07, 04-W08, 04-W09, 04-W10, 04-W11 |
| CDM-HVAC-SLD-TS-CDM-04-02 | TS-CDM-04 | 2 / 2 | 04-W12, 04-W13, 04-W14, 04-W15, 04-W16, 04-W17, 04-W18, 04-W19, 04-W20, 04-W21 |
| CDM-HVAC-SLD-TS-CDM-05-01 | TS-CDM-05 | 1 / 2 | 05-W01, 05-W02, 05-W03, 05-W04, 05-W05, 05-W06, 05-W07, 05-W08, 05-W09, 05-W10, 05-W11 |
| CDM-HVAC-SLD-TS-CDM-05-02 | TS-CDM-05 | 2 / 2 | 05-W12, 05-W13, 05-W14 |

# Conclusiones

Todos los circuitos tienen dispositivo de protección en los datos recibidos.

# Referencias

- Circuitos, dispositivos de protección y secciones de cable: disciplina de baja tensión, a través del contrato de comunicación.
- Datos de lámina IRAM 4504 y 4508 (valores pendientes de revisión); símbolos IEC 60617.

# Anexos

## Anexo A - Datos de entrada

Los datos de entrada son los de la sección de datos de diseño.
