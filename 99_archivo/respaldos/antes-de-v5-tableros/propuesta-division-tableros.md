# Propuesta: división de tableros HVAC, versión 4 (2026-12-16)

Estado: PROPUESTA, pendiente de confirmación. Único cambio aplicado: TS-CDM-03 movido a su plataforma E/14,2 (pedido del usuario).
Decisiones del usuario: manda TM (no el DWG); un tablero por plataforma; TS-CDM-03 sobre su plataforma.

## Sistemas según TM (archivos vigentes, sin "x")
Corrientes MCA de TM: RXYQ50 = 93 A, RXYQ46 = 90 A, RXYQ26 = 54,2 A, RXYQ30 = 62,1 A, FXVQ500NY16 = 13,6 A.
La ubicación sale del nombre del archivo, que indica un rango de ejes (por ejemplo G15-J15,5 = de G a J, filas 15 a 15,5).

| Archivo TM | Sistemas | Interiores | Ib (A) |
|---|---|---|---|
| A5-B7 | 3 × RXYQ50 | 6 | 360,6 |
| H7-J9 | 3 × RXYQ50 | 6 | 360,6 |
| G15-J15,5 | 2 × RXYQ46 | 4 | 234,4 |
| A12-B12,5 | 2 × RXYQ46 | 4 | 234,4 |
| A11 | RXYQ50 + RXYQ26 | 3 | 188,0 |
| Cortina de aire | RXYQ30 | 1 | 75,7 |
| Total | 13 sistemas, 39 módulos | 24 | 1453,7 |

## Reparto: un tablero por plataforma
| Tablero | Plataforma | Archivo TM | Ib (A) |
|---|---|---|---|
| TS-CDM-01 (existente) | A/6,6 | A5-B7 | 360,6 |
| TS-CDM-02 (existente) | J/8,7 | H7-J9 | 360,6 |
| TS-CDM-03 (movido a E/14,2) | E/14,2 (lado G) | G15-J15,5 Out 1 + 2 interiores | 117,2 |
| TS-CDM-04 (existente) | A/11,6 | A11 | 188,0 |
| TS-CDM-05 (existente) | A/10,0 | ninguno (su archivo xA9,5-B10,5 está descartado) | 0 |
| TS-CDM-06 (nuevo) | A/12,4 | A12-B12,5 | 234,4 |
| TS-CDM-07 (nuevo) | J/14,4 (lado J) | G15-J15,5 Out 2 + 2 interiores | 117,2 |
| TS-CDM-08 (nuevo) | junto a J/12 | Cortina de aire | 75,7 |

Máximo 361 A. Total 1454 A (antes 2649 A).

## Supuestos a confirmar
1. G15-J15,5 tiene 2 sistemas y en el DWG hay montantes en los dos extremos (F/14,2 y J/14,2). Se supone un sistema en cada extremo. Si los dos van juntos en J, TS-CDM-03 queda sin carga y TS-CDM-07 lleva 234,4 A.
2. TS-CDM-05 (A/10,0) queda sin carga, igual que las plataformas A/10,8, F/12,2 (grupo D) y H/11, porque no tienen archivo TM vigente.
3. El tramo de blindobarra de cada tablero y la derivación (interruptor, no seccionador).
