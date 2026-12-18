---
title: "Síntesis de Proyecto Eléctrico – Tablero TS-CDM-03"
subtitle: "HVAC CDM Logística – Ford Argentina, Planta Pacheco (107-XXXX-SOXXXXXX)"
documento: "107-XXXX-SOXXXXXX-E-SP-003-TS-CDM-03"
revision: "A – para revisión"
fecha: "2026-12-18"
---

# Objeto y Alcance

## Objeto

La presente síntesis de proyecto eléctrico corresponde al tablero **TS-CDM-03**, perteneciente al proyecto **HVAC CDM Logística – Ford Argentina, Planta Pacheco (107-XXXX-SOXXXXXX)**.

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
| Tablero | **TS-CDM-03** |
| Tablero de origen | Blindobarra existente L1 B C12 400 A/D14 (In 400 A), derivación por plug-in con seccionador bajo carga con fusibles LBS-F 4P, NH1 gG 250 A |
| Tensión nominal | 3 × 380/220 V |
| Frecuencia nominal | 50 Hz |
| Sistema de alimentación | Trifásico con neutro y conductor de protección (3F+N+PE) |
| Esquema de conexión a tierra | TN-S |
| Potencia instalada | 158,2 kVA |
| Demanda máxima simultánea | 158,2 kVA (simultaneidad 1,0) |
| Factor de potencia equivalente | 1,00 (adoptado; equipos inverter Daikin VRV) |
| Corriente de proyecto de acometida | 240,4 A |
| Protección general | Interruptor automático en caja moldeada (MCCB) 4P, In 250 A, Icu 36 kA (protección contra sobrecarga del W0 y del tablero); aguas arriba LBS-F 4P con fusibles NH1 gG 250 A en el plug-in (protección contra cortocircuito del W0) |
| Conductores de acometida | W0: `3×185+N95 + PE(1×95)` – Al XLPE 0,6/1,1 kV (tetrapolar), PE Cu |
| Longitud de acometida | 25,6 m |
| Método de instalación de acometida | Método E: bandeja escalera, un solo circuito en su carril (sin agrupamiento), temperatura ambiente 40 °C |
| Corriente máxima de cortocircuito en barras | 6 kA (adoptado, sin dato del suministro; a confirmar) |
| Corriente mínima de cortocircuito en barras | 3,92 kA (fase-neutro, calculado con 6 kA adoptados en el plug-in; a confirmar) |
| Caída de tensión acumulada en barras | 0,60 % (desde el plug-in de la blindobarra) |
| Sistema de barras | Barras de potencia (BdP) In 250 A, 3F+N+PE, IEC 61439-2; Icw a declarar por el fabricante (≥ cortocircuito en barras) |
| Cantidad de circuitos salientes | 10 |

# Resultados de los Circuitos Salientes

La siguiente tabla presenta las características eléctricas de los circuitos salientes del tablero **TS-CDM-03**, identificando su destino, potencia demandada, dispositivos de protección, conductores y condiciones de instalación.

La caída de tensión indicada corresponde al valor acumulado desde el origen de la instalación hasta el punto de alimentación de cada carga.

| **Circuito** | **Destino / Descripción** | **Potencia (kVA)** | **Protección** | **Datos Eléctricos** | **Conductores** | **Instalación** | **Caída de Tensión Acum. (%)** |
| :---: | :--- | :---: | :--- | :--- | :--- | :--- | :---: |
| 03-W01 | UE-06a – módulo exterior RXYQ16TY1 del sistema RXYQ50THY1, plataforma E/14,2; LBS a pie de máquina 40 A 4P | 20,40 | Interruptor termomagnético 4P; In 40 A; curva C; 6 kA; diferencial 03-ID01 tipo B, 4P 40 A, 300 mA (individual) | 380 V; trifásico 3F+N; Ib 31,0 A; FP 1,00 | `3×25+N16 + PE(1×16)`; Al (PE Cu); aislación PVC; 0,6/1,1 kV | Método E: bandeja escalera, expuesto al sol en cubierta; 28,7 m | **1,18** |
| 03-W02 | UE-06b – módulo exterior RXYQ16TY1 del sistema RXYQ50THY1, plataforma E/14,2; LBS a pie de máquina 40 A 4P | 20,40 | Interruptor termomagnético 4P; In 40 A; curva C; 6 kA; diferencial 03-ID02 tipo B, 4P 40 A, 300 mA (individual) | 380 V; trifásico 3F+N; Ib 31,0 A; FP 1,00 | `3×25+N16 + PE(1×16)`; Al (PE Cu); aislación PVC; 0,6/1,1 kV | Método E: bandeja escalera, expuesto al sol en cubierta; 30,0 m | **1,21** |
| 03-W03 | UE-06c – módulo exterior RXYQ18TY1 del sistema RXYQ50THY1, plataforma E/14,2; LBS a pie de máquina 40 A 4P | 20,40 | Interruptor termomagnético 4P; In 40 A; curva C; 6 kA; diferencial 03-ID03 tipo B, 4P 40 A, 300 mA (individual) | 380 V; trifásico 3F+N; Ib 31,0 A; FP 1,00 | `3×25+N16 + PE(1×16)`; Al (PE Cu); aislación PVC; 0,6/1,1 kV | Método E: bandeja escalera, expuesto al sol en cubierta; 31,4 m | **1,24** |
| 03-W04 | UE-07a – módulo exterior RXYQ16TY1 del sistema RXYQ50THY1, plataforma E/14,2; LBS a pie de máquina 40 A 4P | 20,40 | Interruptor termomagnético 4P; In 40 A; curva C; 6 kA; diferencial 03-ID04 tipo B, 4P 40 A, 300 mA (individual) | 380 V; trifásico 3F+N; Ib 31,0 A; FP 1,00 | `3×25+N16 + PE(1×16)`; Al (PE Cu); aislación PVC; 0,6/1,1 kV | Método E: bandeja escalera, expuesto al sol en cubierta; 31,0 m | **1,23** |
| 03-W05 | UE-07b – módulo exterior RXYQ16TY1 del sistema RXYQ50THY1, plataforma E/14,2; LBS a pie de máquina 40 A 4P | 20,40 | Interruptor termomagnético 4P; In 40 A; curva C; 6 kA; diferencial 03-ID05 tipo B, 4P 40 A, 300 mA (individual) | 380 V; trifásico 3F+N; Ib 31,0 A; FP 1,00 | `3×25+N16 + PE(1×16)`; Al (PE Cu); aislación PVC; 0,6/1,1 kV | Método E: bandeja escalera, expuesto al sol en cubierta; 32,3 m | **1,26** |
| 03-W06 | UE-07c – módulo exterior RXYQ18TY1 del sistema RXYQ50THY1, plataforma E/14,2; LBS a pie de máquina 40 A 4P | 20,40 | Interruptor termomagnético 4P; In 40 A; curva C; 6 kA; diferencial 03-ID06 tipo B, 4P 40 A, 300 mA (individual) | 380 V; trifásico 3F+N; Ib 31,0 A; FP 1,00 | `3×25+N16 + PE(1×16)`; Al (PE Cu); aislación PVC; 0,6/1,1 kV | Método E: bandeja escalera, expuesto al sol en cubierta; 33,6 m | **1,28** |
| 03-W07 | UI-11 – unidad interior FXVQ500NY16, plataforma E/14,2; LBS a pie de máquina 25 A 4P | 8,95 | Interruptor termomagnético 4P; In 20 A; curva C; 6 kA; diferencial 03-ID07 tipo A, 4P 40 A, 30 mA (compartido con 03-W08) | 380 V; trifásico 3F+N; Ib 13,6 A; FP 1,00 | `4×4 + PE(1×4)`; Cu (PE Cu); aislación PVC; 0,6/1,1 kV | Método B2: bandeja escalera y caño a la vista en la bajada; 7,0 m | **0,84** |
| 03-W08 | UI-12 – unidad interior FXVQ500NY16, plataforma E/14,2; LBS a pie de máquina 25 A 4P | 8,95 | Interruptor termomagnético 4P; In 20 A; curva C; 6 kA; diferencial 03-ID07 tipo A, 4P 40 A, 30 mA (compartido con 03-W07) | 380 V; trifásico 3F+N; Ib 13,6 A; FP 1,00 | `4×4 + PE(1×4)`; Cu (PE Cu); aislación PVC; 0,6/1,1 kV | Método B2: bandeja escalera y caño a la vista en la bajada; 8,5 m | **0,89** |
| 03-W09 | UI-13 – unidad interior FXVQ500NY16, plataforma E/14,2; LBS a pie de máquina 25 A 4P | 8,95 | Interruptor termomagnético 4P; In 20 A; curva C; 6 kA; diferencial 03-ID08 tipo A, 4P 40 A, 30 mA (compartido con 03-W10) | 380 V; trifásico 3F+N; Ib 13,6 A; FP 1,00 | `4×4 + PE(1×4)`; Cu (PE Cu); aislación PVC; 0,6/1,1 kV | Método B2: bandeja escalera y caño a la vista en la bajada; 10,5 m | **0,96** |
| 03-W10 | UI-14 – unidad interior FXVQ500NY16, plataforma E/14,2; LBS a pie de máquina 25 A 4P | 8,95 | Interruptor termomagnético 4P; In 20 A; curva C; 6 kA; diferencial 03-ID08 tipo A, 4P 40 A, 30 mA (compartido con 03-W09) | 380 V; trifásico 3F+N; Ib 13,6 A; FP 1,00 | `4×4 + PE(1×4)`; Cu (PE Cu); aislación PVC; 0,6/1,1 kV | Método B2: bandeja escalera y caño a la vista en la bajada; 12,1 m | **1,01** |

# Observaciones Técnicas

- El tablero alimenta la plataforma E/14,2: sistemas exteriores 2 × RXYQ50THY1 (6 módulos) y unidades interiores 4 × FXVQ500NY16 (4 unidades). Un circuito por módulo exterior y uno por unidad interior.
- Corrientes de proyecto: MCA de los diagramas de cableado Daikin por modelo, con simultaneidad 1,0. Deben validarse contra la placa de los equipos entregados.
- Protección de circuitos: calibre siguiente a 1,25 × MCA, curva C, 6 kA. Cada unidad tiene un seccionador bajo carga (LBS) a pie de máquina con In LBS ≥ In del interruptor.
- Protección diferencial: tipo B 300 mA, uno por módulo exterior (fugas de alta frecuencia de los compresores inverter); tipo A 30 mA, uno cada dos unidades interiores. Total: 8 diferenciales (6 tipo B y 2 tipo A).
- Balance de fases (Ib): R 240,4 A, S 240,4 A, T 240,4 A; desbalance 0,0 %.
- Caída de tensión: 0,60 % en la acometida W0 y 1,28 % máxima acumulada (circuito 03-W06), por debajo del límite de 3 % del circuito terminal. No incluye la caída en la blindobarra existente ni aguas arriba.
- Cortocircuito: no se dispone del nivel de cortocircuito del suministro ni en la blindobarra. Se adoptó 6 kA en barras, igual al poder de corte de los interruptores de circuito; la protección general se especifica con Icu 36 kA. La Contratista debe obtener o medir el valor real antes de la provisión; si supera 6 kA en barras, se requiere filiación certificada por el fabricante o interruptores de mayor poder de corte.
- La blindobarra L1 B C12 400 A/D14 tiene otras cargas del cliente que no se conocen. Antes de conectar debe relevarse su carga existente y confirmar que admite los 240,4 A de HVAC asignados.
- Protección del cable W0: el plug-in lleva fusibles NH1 gG 250 A (cortocircuito desde el origen del cable) y el MCCB 250 A del tablero, en el extremo del cable y sin derivaciones intermedias, lo protege contra sobrecarga (Ib 240,4 A ≤ In 250 A ≤ Iz 316 A). Cortocircuito mínimo fase-neutro al final del W0: 3,92 kA = 15,7 × In del fusible; el cable lo soporta 19,7 s (k = 94) y el fusible gG funde en menos de 5 s.
- Los circuitos trifásicos llevan neutro: los equipos Daikin con sufijo Y1 se alimentan en 3N~ 380-415 V. Cuando el neutro es igual a la fase el cable es tetrapolar (4xS); cuando es reducido, 3xS/N.
- La acometida se calculó con 150 mm² y se instala 185 mm², la sección tetrapolar comercial inmediata con neutro reducido; la caída de tensión informada corresponde a la sección instalada.
- La selectividad entre la protección general, los circuitos y la blindobarra no está demostrada: queda pendiente hasta conocer el cortocircuito y el fabricante de la aparamenta.

# Referencias de Ingeniería

| **Documento** | **Referencia** |
| :--- | :--- |
| Memoria de Cálculo Eléctrico del Tablero | 107-XXXX-SOXXXXXX-E-MC-003-TS-CDM-03_Memoria_Calculo |
| Diagrama Unifilar | 107-XXXX-SOXXXXXX-E-DU-002-TS-CDM-01_a_TS-CDM-11 (archivo 02_planos/UNIFILAR-TS-CDM-03.dwg) |
| Documentación de Protecciones | Pendiente: estudio de cortocircuito, selectividad y regulación de protecciones (requiere dato del suministro y fabricante de la aparamenta) |
| Documentación Técnica Complementaria | 107-XXXX-SOXXXXXX-E-LC-001-HVAC_Listado_de_Cables; 107-XXXX-SOXXXXXX-PET-001_HVAC_CDM |
