# Propuesta de división de tableros — versión 6 (2026-12-17)

Criterios (usuario, E-110): el proyecto VRV de TM está desactualizado; **mandan las cantidades de unidades del plano** (DWG del cliente).
Un tablero por plataforma y **cada plataforma es un sistema**: el tablero alimenta las interiores de su plataforma y los sistemas
exteriores que suben por el montante termomecánico de la plataforma (tantos como caños de cobre dice la multidirectriz del montante).
Corrientes MCA de los diagramas de cableado Daikin por modelo de módulo, simultaneidad 1,0.
Versiones anteriores: v5c en 99_archivo/respaldos/antes-de-E109-tablero-A10,8/, v4 en antes-de-v5-tableros/.

| Tablero | Plataforma | Montante (BPC, caños) | Exteriores (del plano) | Interiores (del plano) | Ib | Principal |
|---|---|---|---|---|---|---|
| TS-CDM-01 | A/6,6 | A/7 (450, 2) | 2 x RXYQ50THY1 | 4 FXVQ500NY16 | 240,4 A | MCCB 250 A |
| TS-CDM-02 | J/8,7 | J/9 (600, 3) | 3 x RXYQ50THY1 | 6 FXVQ500NY16 | 360,6 A | MCCB 400 A |
| TS-CDM-03 | E/14,2 | F/14,2 (450, 2) | 2 x RXYQ50THY1 | 4 FXVQ500NY16 | 240,4 A | MCCB 250 A |
| TS-CDM-04 | A/11,6 | B/11 norte (450, 2) | 2 x RXYQ50THY1 | 4 FXVQ500NY16 | 240,4 A | MCCB 250 A |
| TS-CDM-05 | A/10,0 | B/10,2 (450, 2) | 2 x RXYQ50THY1 | 4 FXVQ500NY16 | 240,4 A | MCCB 250 A |
| TS-CDM-06 | A/12,4 | A/13 (300, 1) | 1 x RXYQ50THY1 | 2 FXVQ500NY16 | 120,2 A | MCCB 125 A |
| TS-CDM-07 | J/14,4 | J/14,2 (450, 2) | 2 x RXYQ50THY1 | 4 FXVQ500NY16 | 240,4 A | MCCB 250 A |
| TS-CDM-08 | A/10,8 | B/11 sur (450, 2) | 2 x RXYQ50THY1 | 4 FXVQ500NY16 | 240,4 A | MCCB 250 A |
| TS-CDM-09 (nuevo) | F/12,2 | G/12,2 (600, 3) | 3 x RXYQ50THY1 | 6 FXVQ500NY16 | 360,6 A | MCCB 400 A |
| TS-CDM-10 (nuevo) | H/11 | H/11 (600, 3) | 3 x RXYQ50THY1 | 6 FXVQ500NY16 | 360,6 A | MCCB 400 A |
| TS-CDM-11 (nuevo) | J/12 (cortina de aire) | J/12,2 (300, 1) | 1 x RXYQ24THY1 | 2 FXMQ250PVM (1F) | 54,2 A | MCCB 63 A |
| **Total** | | **23 caños** | **23 sistemas (69 módulos)** | **46 UI** | **2698,6 A** | |

Notas
- Qué sistema de la terraza va a cada montante: asignación automática por menor recorrido, con la capacidad de cada montante
  (sus caños de cobre). Resultado en 03_datos/canalizaciones-v6.json ("exteriores") y en PTA-SISTEMAS-TM(-TERRAZA), un color por tablero.
- Módulos: RXYQ50THY1 = RXYQ16 + RXYQ16 + RXYQ18 (31 A cada uno); RXYQ24THY1 = 3 x RXYQ8 (16,1 A).
- F/12,2, H/11 y la plataforma de la cortina están en las capas PLATAFORMAS EXISTENTES / CORTINA DE AIRE del cliente; H/9, H/6 y C/16 no tienen unidades.
- Posiciones de TS-CDM-08 a 11: propuestas en el borde de la plataforma del lado del montante. A confirmar por el usuario.
- La suma (2698,6 A) supera una blindobarra de 400 A: cada tablero toma de su tramo (sigue abierto, E-094). Cortocircuito sin dato (se usa 6 kA del modelo).

Seccionadores (LBS) a pie de máquina en TODAS las unidades: módulos 31 A -> C40 / LBS 40 A 4P; módulos 16,1 A -> C25 / LBS 25 A 4P;
FXVQ500 13,6 A -> C20 / LBS 25 A 4P; FXMQ250 5,9 A 1F -> C10 / LBS 25 A 2P.
