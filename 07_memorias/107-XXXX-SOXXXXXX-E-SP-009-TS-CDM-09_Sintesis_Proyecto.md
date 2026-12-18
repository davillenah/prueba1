---
title: "Síntesis de Proyecto Eléctrico – Tablero TS-CDM-09"
subtitle: "HVAC CDM Logística – Ford Argentina, Planta Pacheco (107-XXXX-SOXXXXXX)"
documento: "107-XXXX-SOXXXXXX-E-SP-009-TS-CDM-09"
revision: "A – para revisión"
fecha: "2026-12-18"
---

# Objeto y Alcance

## Objeto

La presente síntesis de proyecto eléctrico corresponde al tablero **TS-CDM-09**, perteneciente al proyecto **HVAC CDM Logística – Ford Argentina, Planta Pacheco (107-XXXX-SOXXXXXX)**.

El documento presenta las características generales de alimentación, la demanda eléctrica, los dispositivos de protección y los conductores seleccionados para la acometida y los circuitos salientes del tablero.

## Alcance

La síntesis comprende:

- Características eléctricas generales del tablero.
- Identificación del tablero de alimentación aguas arriba.
- Potencia instalada y demanda máxima simultánea.
- Características de la acometida y su protección general.
- Identificación y destino de los circuitos salientes.
- Potencia aparente demandada por circuito.
- Dispositivos de protección seleccionados.
- Configuración y sección de los conductores.
- Métodos de instalación y longitudes.
- Caídas de tensión acumuladas.

Los resultados corresponden a los cálculos y verificaciones desarrollados en la documentación de ingeniería eléctrica del proyecto.

# Datos Generales del Tablero

La siguiente tabla resume las características eléctricas y constructivas principales del tablero.

| **Parámetro** | **Resultado** |
| :--- | :--- |
| Proyecto | HVAC CDM Logística – Ford Argentina, Planta Pacheco (107-XXXX-SOXXXXXX) |
| Tablero | **TS-CDM-09** |
| Tablero de origen | Blindobarra existente L1 A C6 400 E/J12 (In 400 A), derivación por plug-in con seccionador bajo carga con fusibles LBS-F 4P, NH2 gG 400 A |
| Tensión nominal | 3 × 380/220 V |
| Frecuencia nominal | 50 Hz |
| Sistema de alimentación | Trifásico con neutro y conductor de protección (3F+N+PE) |
| Esquema de conexión a tierra | TN-S |
| Potencia instalada | 237,3 kVA |
| Demanda máxima simultánea | 237,3 kVA (simultaneidad 1,0) |
| Factor de potencia equivalente | 1,00 (adoptado; equipos inverter Daikin VRV) |
| Corriente de proyecto de acometida | 360,6 A |
| Protección general | Interruptor automático en caja moldeada (MCCB) 4P, In 400 A, Icu 36 kA (protección contra sobrecarga del W0 y del tablero); aguas arriba LBS-F 4P con fusibles NH2 gG 400 A en el plug-in (protección contra cortocircuito del W0) |
| Conductores de acometida | W0: `3×300+N150 + PE(1×150)` – Al XLPE 0,6/1,1 kV (tetrapolar), PE Cu |
| Longitud de acometida | 11,9 m |
| Método de instalación de acometida | Método E: bandeja escalera, un solo circuito en su carril (sin agrupamiento), temperatura ambiente 40 °C |
| Corriente máxima de cortocircuito en barras | 6 kA (adoptado, sin dato del suministro; a confirmar) |
| Corriente mínima de cortocircuito en barras | 5,03 kA (fase-neutro, calculado con 6 kA adoptados en el plug-in; a confirmar) |
| Caída de tensión acumulada en barras | 0,25 % (desde el plug-in de la blindobarra) |
| Sistema de barras | Barras de potencia (BdP) In 400 A, 3F+N+PE, IEC 61439-2; Icw a declarar por el fabricante (≥ cortocircuito en barras) |
| Cantidad de circuitos salientes | 15 |

# Resultados de los Circuitos Salientes

La siguiente tabla presenta las características eléctricas de los circuitos salientes del tablero **TS-CDM-09**, identificando su destino, potencia demandada, dispositivos de protección, conductores y condiciones de instalación.

La caída de tensión indicada corresponde al valor acumulado desde el origen de la instalación hasta el punto de alimentación de cada carga.

| **Circuito** | **Destino / Descripción** | **Potencia (kVA)** | **Protección** | **Datos Eléctricos** | **Conductores** | **Instalación** | **Caída de Tensión Acum. (%)** |
| :---: | :--- | :---: | :--- | :--- | :--- | :--- | :---: |
| 09-W01 | UE-17a – módulo exterior RXYQ16TY1 del sistema RXYQ50THY1, plataforma F/12,2; LBS a pie de máquina 40 A 4P | 20,40 | Interruptor termomagnético 4P; In 40 A; curva C; 6 kA; diferencial 09-ID01 tipo B, 4P 40 A, 300 mA (individual) | 380 V; trifásico 3F+N; Ib 31,0 A; FP 1,00 | `3×25+N16 + PE(1×16)`; Al (PE Cu); aislación PVC; 0,6/1,1 kV | Método E: bandeja escalera, expuesto al sol en cubierta; 26,2 m | **0,78** |
| 09-W02 | UE-17b – módulo exterior RXYQ16TY1 del sistema RXYQ50THY1, plataforma F/12,2; LBS a pie de máquina 40 A 4P | 20,40 | Interruptor termomagnético 4P; In 40 A; curva C; 6 kA; diferencial 09-ID02 tipo B, 4P 40 A, 300 mA (individual) | 380 V; trifásico 3F+N; Ib 31,0 A; FP 1,00 | `3×25+N16 + PE(1×16)`; Al (PE Cu); aislación PVC; 0,6/1,1 kV | Método E: bandeja escalera, expuesto al sol en cubierta; 24,9 m | **0,76** |
| 09-W03 | UE-17c – módulo exterior RXYQ18TY1 del sistema RXYQ50THY1, plataforma F/12,2; LBS a pie de máquina 40 A 4P | 20,40 | Interruptor termomagnético 4P; In 40 A; curva C; 6 kA; diferencial 09-ID03 tipo B, 4P 40 A, 300 mA (individual) | 380 V; trifásico 3F+N; Ib 31,0 A; FP 1,00 | `3×25+N16 + PE(1×16)`; Al (PE Cu); aislación PVC; 0,6/1,1 kV | Método E: bandeja escalera, expuesto al sol en cubierta; 23,6 m | **0,73** |
| 09-W04 | UE-18a – módulo exterior RXYQ16TY1 del sistema RXYQ50THY1, plataforma F/12,2; LBS a pie de máquina 40 A 4P | 20,40 | Interruptor termomagnético 4P; In 40 A; curva C; 6 kA; diferencial 09-ID04 tipo B, 4P 40 A, 300 mA (individual) | 380 V; trifásico 3F+N; Ib 31,0 A; FP 1,00 | `3×25+N16 + PE(1×16)`; Al (PE Cu); aislación PVC; 0,6/1,1 kV | Método E: bandeja escalera, expuesto al sol en cubierta; 22,2 m | **0,70** |
| 09-W05 | UE-18b – módulo exterior RXYQ16TY1 del sistema RXYQ50THY1, plataforma F/12,2; LBS a pie de máquina 40 A 4P | 20,40 | Interruptor termomagnético 4P; In 40 A; curva C; 6 kA; diferencial 09-ID05 tipo B, 4P 40 A, 300 mA (individual) | 380 V; trifásico 3F+N; Ib 31,0 A; FP 1,00 | `3×25+N16 + PE(1×16)`; Al (PE Cu); aislación PVC; 0,6/1,1 kV | Método E: bandeja escalera, expuesto al sol en cubierta; 20,9 m | **0,68** |
| 09-W06 | UE-18c – módulo exterior RXYQ18TY1 del sistema RXYQ50THY1, plataforma F/12,2; LBS a pie de máquina 40 A 4P | 20,40 | Interruptor termomagnético 4P; In 40 A; curva C; 6 kA; diferencial 09-ID06 tipo B, 4P 40 A, 300 mA (individual) | 380 V; trifásico 3F+N; Ib 31,0 A; FP 1,00 | `3×25+N16 + PE(1×16)`; Al (PE Cu); aislación PVC; 0,6/1,1 kV | Método E: bandeja escalera, expuesto al sol en cubierta; 19,6 m | **0,65** |
| 09-W07 | UE-19a – módulo exterior RXYQ16TY1 del sistema RXYQ50THY1, plataforma F/12,2; LBS a pie de máquina 40 A 4P | 20,40 | Interruptor termomagnético 4P; In 40 A; curva C; 6 kA; diferencial 09-ID07 tipo B, 4P 40 A, 300 mA (individual) | 380 V; trifásico 3F+N; Ib 31,0 A; FP 1,00 | `3×25+N16 + PE(1×16)`; Al (PE Cu); aislación PVC; 0,6/1,1 kV | Método E: bandeja escalera, expuesto al sol en cubierta; 23,3 m | **0,73** |
| 09-W08 | UE-19b – módulo exterior RXYQ16TY1 del sistema RXYQ50THY1, plataforma F/12,2; LBS a pie de máquina 40 A 4P | 20,40 | Interruptor termomagnético 4P; In 40 A; curva C; 6 kA; diferencial 09-ID08 tipo B, 4P 40 A, 300 mA (individual) | 380 V; trifásico 3F+N; Ib 31,0 A; FP 1,00 | `3×25+N16 + PE(1×16)`; Al (PE Cu); aislación PVC; 0,6/1,1 kV | Método E: bandeja escalera, expuesto al sol en cubierta; 22,0 m | **0,70** |
| 09-W09 | UE-19c – módulo exterior RXYQ18TY1 del sistema RXYQ50THY1, plataforma F/12,2; LBS a pie de máquina 40 A 4P | 20,40 | Interruptor termomagnético 4P; In 40 A; curva C; 6 kA; diferencial 09-ID09 tipo B, 4P 40 A, 300 mA (individual) | 380 V; trifásico 3F+N; Ib 31,0 A; FP 1,00 | `3×25+N16 + PE(1×16)`; Al (PE Cu); aislación PVC; 0,6/1,1 kV | Método E: bandeja escalera, expuesto al sol en cubierta; 20,7 m | **0,67** |
| 09-W10 | UI-33 – unidad interior FXVQ500NY16, plataforma F/12,2; LBS a pie de máquina 25 A 4P | 8,95 | Interruptor termomagnético 4P; In 20 A; curva C; 6 kA; diferencial 09-ID10 tipo A, 4P 40 A, 30 mA (compartido con 09-W11) | 380 V; trifásico 3F+N; Ib 13,6 A; FP 1,00 | `4×4 + PE(1×4)`; Cu (PE Cu); aislación PVC; 0,6/1,1 kV | Método E: bandeja escalera y caño a la vista en la bajada; 7,8 m | **0,52** |
| 09-W11 | UI-34 – unidad interior FXVQ500NY16, plataforma F/12,2; LBS a pie de máquina 25 A 4P | 8,95 | Interruptor termomagnético 4P; In 20 A; curva C; 6 kA; diferencial 09-ID10 tipo A, 4P 40 A, 30 mA (compartido con 09-W10) | 380 V; trifásico 3F+N; Ib 13,6 A; FP 1,00 | `4×4 + PE(1×4)`; Cu (PE Cu); aislación PVC; 0,6/1,1 kV | Método E: bandeja escalera y caño a la vista en la bajada; 7,0 m | **0,49** |
| 09-W12 | UI-35 – unidad interior FXVQ500NY16, plataforma F/12,2; LBS a pie de máquina 25 A 4P | 8,95 | Interruptor termomagnético 4P; In 20 A; curva C; 6 kA; diferencial 09-ID11 tipo A, 4P 40 A, 30 mA (compartido con 09-W13) | 380 V; trifásico 3F+N; Ib 13,6 A; FP 1,00 | `4×4 + PE(1×4)`; Cu (PE Cu); aislación PVC; 0,6/1,1 kV | Método E: bandeja escalera y caño a la vista en la bajada; 7,0 m | **0,49** |
| 09-W13 | UI-36 – unidad interior FXVQ500NY16, plataforma F/12,2; LBS a pie de máquina 25 A 4P | 8,95 | Interruptor termomagnético 4P; In 20 A; curva C; 6 kA; diferencial 09-ID11 tipo A, 4P 40 A, 30 mA (compartido con 09-W12) | 380 V; trifásico 3F+N; Ib 13,6 A; FP 1,00 | `4×4 + PE(1×4)`; Cu (PE Cu); aislación PVC; 0,6/1,1 kV | Método E: bandeja escalera y caño a la vista en la bajada; 10,2 m | **0,60** |
| 09-W14 | UI-37 – unidad interior FXVQ500NY16, plataforma F/12,2; LBS a pie de máquina 25 A 4P | 8,95 | Interruptor termomagnético 4P; In 20 A; curva C; 6 kA; diferencial 09-ID12 tipo A, 4P 40 A, 30 mA (compartido con 09-W15) | 380 V; trifásico 3F+N; Ib 13,6 A; FP 1,00 | `4×4 + PE(1×4)`; Cu (PE Cu); aislación PVC; 0,6/1,1 kV | Método E: bandeja escalera y caño a la vista en la bajada; 10,1 m | **0,60** |
| 09-W15 | UI-38 – unidad interior FXVQ500NY16, plataforma F/12,2; LBS a pie de máquina 25 A 4P | 8,95 | Interruptor termomagnético 4P; In 20 A; curva C; 6 kA; diferencial 09-ID12 tipo A, 4P 40 A, 30 mA (compartido con 09-W14) | 380 V; trifásico 3F+N; Ib 13,6 A; FP 1,00 | `4×4 + PE(1×4)`; Cu (PE Cu); aislación PVC; 0,6/1,1 kV | Método E: bandeja escalera y caño a la vista en la bajada; 11,7 m | **0,65** |

# Observaciones Técnicas

- El tablero alimenta la plataforma F/12,2: sistemas exteriores 3 × RXYQ50THY1 (9 módulos) y unidades interiores 6 × FXVQ500NY16 (6 unidades). Un circuito por módulo exterior y uno por unidad interior.
- Corrientes de proyecto: MCA de los diagramas de cableado Daikin por modelo, con simultaneidad 1,0. Deben validarse contra la placa de los equipos entregados.
- Protección de circuitos: calibre siguiente a 1,25 × MCA, curva C, 6 kA. Cada unidad tiene un seccionador bajo carga (LBS) a pie de máquina con In LBS ≥ In del interruptor.
- Protección diferencial: tipo B 300 mA, uno por módulo exterior (fugas de alta frecuencia de los compresores inverter); tipo A 30 mA, uno cada dos unidades interiores. Total: 12 diferenciales (9 tipo B y 3 tipo A).
- Balance de fases (Ib): R 360,6 A, S 360,6 A, T 360,6 A; desbalance 0,0 %.
- Caída de tensión: 0,25 % en la acometida W0 y 0,78 % máxima acumulada (circuito 09-W01), por debajo del límite de 3 % del circuito terminal. No incluye la caída en la blindobarra existente ni aguas arriba.
- Cortocircuito: no se dispone del nivel de cortocircuito del suministro ni en la blindobarra. Se adoptó 6 kA en barras, igual al poder de corte de los interruptores de circuito; la protección general se especifica con Icu 36 kA. La Contratista debe obtener o medir el valor real antes de la provisión; si supera 6 kA en barras, se requiere filiación certificada por el fabricante o interruptores de mayor poder de corte.
- La blindobarra L1 A C6 400 E/J12 tiene otras cargas del cliente que no se conocen. Antes de conectar debe relevarse su carga existente y confirmar que admite los 360,6 A de HVAC asignados.
- Protección del cable W0: el plug-in lleva fusibles NH2 gG 400 A (cortocircuito desde el origen del cable) y el MCCB 400 A del tablero, en el extremo del cable y sin derivaciones intermedias, lo protege contra sobrecarga (Ib 360,6 A ≤ In 400 A ≤ Iz 429 A). Cortocircuito mínimo fase-neutro al final del W0: 5,03 kA = 12,6 × In del fusible; el cable lo soporta 31,5 s (k = 94) y el fusible gG funde en menos de 5 s.
- Los circuitos trifásicos llevan neutro: los equipos Daikin con sufijo Y1 se alimentan en 3N~ 380-415 V. Cuando el neutro es igual a la fase el cable es tetrapolar (4xS); cuando es reducido, 3xS/N.
- La selectividad entre la protección general, los circuitos y la blindobarra no está demostrada: queda pendiente hasta conocer el cortocircuito y el fabricante de la aparamenta.

# Referencias de Ingeniería

| **Documento** | **Referencia** |
| :--- | :--- |
| Memoria de Cálculo Eléctrico del Tablero | 107-XXXX-SOXXXXXX-E-MC-009-TS-CDM-09_Memoria_Calculo |
| Diagrama Unifilar | 107-XXXX-SOXXXXXX-E-DU-002-TS-CDM-01_a_TS-CDM-11 (archivo 02_planos/UNIFILAR-TS-CDM-09.dwg) |
| Documentación de Protecciones | Pendiente: estudio de cortocircuito, selectividad y regulación de protecciones (requiere dato del suministro y fabricante de la aparamenta) |
| Documentación Técnica Complementaria | 107-XXXX-SOXXXXXX-E-LC-001-HVAC_Listado_de_Cables; 107-XXXX-SOXXXXXX-PET-001_HVAC_CDM |
