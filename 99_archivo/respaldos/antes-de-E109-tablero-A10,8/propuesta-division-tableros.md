# Propuesta de división de tableros — versión 5c (2026-12-16)

Criterios: manda TM (solo archivos verificados, E-101 a E-103); un tablero por plataforma (no se baja para volver a subir, E-097);
cada tablero alimenta los sistemas exteriores de su archivo TM por el montante de su plataforma. Corrientes MCA de Daikin, simultaneidad 1,0.
Versiones anteriores: v4 en 99_archivo/respaldos/antes-de-v5-tableros/, v1 a v3 en el scratchpad.

| Tablero | Plataforma | Montante | Archivo TM | Exteriores | Interiores | Ib |
|---|---|---|---|---|---|---|
| TS-CDM-01 | A/6,6 | A/7 | A5-B7 | 3 x RXYQ50THY1 | 6 FXVQ500NY16 | 360,6 A |
| TS-CDM-02 | J/8,7 | J/9 | H7-J9 | 3 x RXYQ50THY1 | 6 FXVQ500NY16 | 360,6 A |
| TS-CDM-03 | E/14,2 | F/14,2 | — (sin archivo TM) | — | — | 0 A |
| TS-CDM-04 | A/11,6 | B/11 | A12-B12,5 | 3 x RXYQ46THY1 | 4 FXVQ500NY16 + 2 en A/10,8 | 351,6 A |
| TS-CDM-05 | A/10,0 | B/10,2 | A9,5-B10,5 | 3 x RXYQ46THY1 | 4 FXVQ500NY16 + 2 en A/10,8 | 351,6 A |
| TS-CDM-06 (nuevo) | A/12,4 | A/13 | A11 | RXYQ50THY1 + RXYQ26THY1 | 3 FXVQ500NY16 | 188,0 A |
| TS-CDM-07 (nuevo) | J/14,4 | J/14,2 | G15-J15,5 + Cortina de aire | 2 x RXYQ46THY1 + RXYQ24THY1 | 4 FXVQ500NY16 + 2 FXMQ250PVM (1F) | 288,6 A |
| **Total** | | | | **17 sistemas** | **33 UI** | **1901,0 A** |

Notas
- La cortina de aire no lleva tablero propio (usuario): va al más cercano, TS-CDM-07 (25 m; TS-CDM-02 queda a 55 m).
- A/10,8 no lleva tablero (usuario): tiene 2 UI de A12-B12,5 y 2 de A9,5-B10,5; cada UI se alimenta desde el tablero principal de su sistema (TS-CDM-04 y TS-CDM-05). Excepción a la regla de E-097.
- TS-CDM-05 alimenta un sistema exterior que está en B/11 (no se sabe cuál de los 4): llega por el montante B/10,2 y sigue por la terraza.
- TS-CDM-03 queda sin carga hasta que se defina E/14,2. Tampoco tienen archivo TM F/12,2 ni H/11 (sin tablero).
- Faltan en el DWG unidades que TM sí tiene: A5-B7 1 sistema (3 módulos) y 2 UI; A11 el RXYQ26THY1 (3 módulos) y 1 UI.
  Se calculan igual (manda TM); en planos se dibujan cuando se sepa su ubicación.
- Posiciones de TS-CDM-06 y 07: propuestas en el borde de la plataforma del lado del montante, igual que los existentes. A confirmar por el usuario.
- La suma (1901 A) supera una sola blindobarra de 400 A: cada tablero toma de su tramo (sigue abierto, E-094).

Seccionadores (LBS) a pie de máquina, en TODAS las unidades exteriores (uno por módulo) y TODAS las interiores (pedido del usuario).
Calibre: LBS >= MCB del circuito (MCB = calibre siguiente a 1,25 x MCA): módulos 31/28 A -> C40 / LBS 40 A 4P; módulo 22 A -> C32 / LBS 32 A 4P;
módulos 16,1 A -> C25 / LBS 25 A 4P; FXVQ500 13,6 A -> C20 / LBS 25 A 4P; FXMQ250 5,9 A 1F -> C10 / LBS 25 A 2P.
Cantidades: TS-01 9+6; TS-02 9+6; TS-04 9+6; TS-05 9+6; TS-06 4+5 (3 x 40, 1 x 32 y 5 x 25); TS-07 6 x 40 + 7 x 25 4P + 2 x 25 2P. Total 81 LBS.
