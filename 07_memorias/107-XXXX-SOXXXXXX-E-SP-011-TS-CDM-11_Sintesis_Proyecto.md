---
title: "Síntesis de Proyecto Eléctrico – Tablero TS-CDM-11"
subtitle: "HVAC CDM Logística – Ford Argentina, Planta Pacheco (107-XXXX-SOXXXXXX)"
documento: "107-XXXX-SOXXXXXX-E-SP-011-TS-CDM-11"
revision: "A – para revisión"
fecha: "2026-12-18"
---

# Objeto y Alcance

## Objeto

La presente síntesis de proyecto eléctrico corresponde al tablero **TS-CDM-11**, perteneciente al proyecto **HVAC CDM Logística – Ford Argentina, Planta Pacheco (107-XXXX-SOXXXXXX)**.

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
| Tablero | **TS-CDM-11** |
| Tablero de origen | Blindobarra existente L1 A C8 400 E/J14 (In 400 A), derivación por plug-in con seccionador bajo carga con fusibles LBS-F 4P, NH00 gG 63 A |
| Tensión nominal | 3 × 380/220 V |
| Frecuencia nominal | 50 Hz |
| Sistema de alimentación | Trifásico con neutro y conductor de protección (3F+N+PE) |
| Esquema de conexión a tierra | TN-S |
| Potencia instalada | 34,4 kVA |
| Demanda máxima simultánea | 34,4 kVA (simultaneidad 1,0) |
| Factor de potencia equivalente | 1,00 (adoptado; equipos inverter Daikin VRV) |
| Corriente de proyecto de acometida | 52,2 A (fase más cargada 54,2 A; desbalance 11,3 %) |
| Protección general | Interruptor automático en caja moldeada (MCCB) 4P, In 63 A, Icu 36 kA (protección contra sobrecarga del W0 y del tablero); aguas arriba LBS-F 4P con fusibles NH00 gG 63 A en el plug-in (protección contra cortocircuito del W0) |
| Conductores de acometida | W0: `3×50+N25 + PE(1×25)` – Al XLPE 0,6/1,1 kV (tetrapolar), PE Cu |
| Longitud de acometida | 41,1 m |
| Método de instalación de acometida | Método E: bandeja escalera, un solo circuito en su carril (sin agrupamiento), temperatura ambiente 40 °C |
| Corriente máxima de cortocircuito en barras | 6 kA (adoptado, sin dato del suministro; a confirmar) |
| Corriente mínima de cortocircuito en barras | 1,37 kA (fase-neutro, calculado con 6 kA adoptados en el plug-in; a confirmar) |
| Caída de tensión acumulada en barras | 0,80 % (desde el plug-in de la blindobarra) |
| Sistema de barras | Barras de potencia (BdP) In 63 A, 3F+N+PE, IEC 61439-2; Icw a declarar por el fabricante (≥ cortocircuito en barras) |
| Cantidad de circuitos salientes | 5 |

# Resultados de los Circuitos Salientes

La siguiente tabla presenta las características eléctricas de los circuitos salientes del tablero **TS-CDM-11**, identificando su destino, potencia demandada, dispositivos de protección, conductores y condiciones de instalación.

La caída de tensión indicada corresponde al valor acumulado desde el origen de la instalación hasta el punto de alimentación de cada carga.

| **Circuito** | **Destino / Descripción** | **Potencia (kVA)** | **Protección** | **Datos Eléctricos** | **Conductores** | **Instalación** | **Caída de Tensión Acum. (%)** |
| :---: | :--- | :---: | :--- | :--- | :--- | :--- | :---: |
| 11-W01 | UE-23a – módulo exterior RXYQ8TY1 del sistema RXYQ24THY1, plataforma J/12 (cortina); LBS a pie de máquina 25 A 4P | 10,60 | Interruptor termomagnético 4P; In 25 A; curva C; 6 kA; diferencial 11-ID01 tipo B, 4P 25 A, 300 mA (individual) | 380 V; trifásico 3F+N; Ib 16,1 A; FP 1,00 | `4×16 + PE(1×16)`; Al (PE Cu); aislación PVC; 0,6/1,1 kV | Método E: bandeja escalera, expuesto al sol en cubierta; 22,3 m | **1,18** |
| 11-W02 | UE-23b – módulo exterior RXYQ8TY1 del sistema RXYQ24THY1, plataforma J/12 (cortina); LBS a pie de máquina 25 A 4P | 10,60 | Interruptor termomagnético 4P; In 25 A; curva C; 6 kA; diferencial 11-ID02 tipo B, 4P 25 A, 300 mA (individual) | 380 V; trifásico 3F+N; Ib 16,1 A; FP 1,00 | `4×16 + PE(1×16)`; Al (PE Cu); aislación PVC; 0,6/1,1 kV | Método E: bandeja escalera, expuesto al sol en cubierta; 20,9 m | **1,16** |
| 11-W03 | UE-23c – módulo exterior RXYQ8TY1 del sistema RXYQ24THY1, plataforma J/12 (cortina); LBS a pie de máquina 25 A 4P | 10,60 | Interruptor termomagnético 4P; In 25 A; curva C; 6 kA; diferencial 11-ID03 tipo B, 4P 25 A, 300 mA (individual) | 380 V; trifásico 3F+N; Ib 16,1 A; FP 1,00 | `4×16 + PE(1×16)`; Al (PE Cu); aislación PVC; 0,6/1,1 kV | Método E: bandeja escalera, expuesto al sol en cubierta; 19,6 m | **1,13** |
| 11-W04 | UI-45 – unidad interior FXMQ250PVM, plataforma J/12 (cortina); LBS a pie de máquina 25 A 2P | 1,30 | Interruptor termomagnético 2P; In 10 A; curva C; 6 kA; diferencial 11-ID04 tipo A, 4P 25 A, 30 mA (compartido con 11-W05) | 220 V; monofásico F+N (fase R); Ib 5,9 A; FP 1,00 | `2×4 + PE(1×4)`; Cu (PE Cu); aislación PVC; 0,6/1,1 kV | Método B2: bandeja escalera y caño a la vista en la bajada; 8,0 m | **1,04** |
| 11-W05 | UI-46 – unidad interior FXMQ250PVM, plataforma J/12 (cortina); LBS a pie de máquina 25 A 2P | 1,30 | Interruptor termomagnético 2P; In 10 A; curva C; 6 kA; diferencial 11-ID04 tipo A, 4P 25 A, 30 mA (compartido con 11-W04) | 220 V; monofásico F+N (fase S); Ib 5,9 A; FP 1,00 | `2×4 + PE(1×4)`; Cu (PE Cu); aislación PVC; 0,6/1,1 kV | Método B2: bandeja escalera y caño a la vista en la bajada; 5,8 m | **0,98** |

# Observaciones Técnicas

- El tablero alimenta la plataforma J/12 (cortina): sistemas exteriores 1 × RXYQ24THY1 (3 módulos) y unidades interiores 2 × FXMQ250PVM (2 unidades). Un circuito por módulo exterior y uno por unidad interior.
- Corrientes de proyecto: MCA de los diagramas de cableado Daikin por modelo, con simultaneidad 1,0. Deben validarse contra la placa de los equipos entregados.
- Protección de circuitos: calibre siguiente a 1,25 × MCA, curva C, 6 kA. Cada unidad tiene un seccionador bajo carga (LBS) a pie de máquina con In LBS ≥ In del interruptor.
- Protección diferencial: tipo B 300 mA, uno por módulo exterior (fugas de alta frecuencia de los compresores inverter); tipo A 30 mA, uno cada dos unidades interiores. Total: 4 diferenciales (3 tipo B y 1 tipo A).
- Balance de fases (Ib): R 54,2 A, S 54,2 A, T 48,3 A; desbalance 11,3 %.
- Caída de tensión: 0,80 % en la acometida W0 y 1,18 % máxima acumulada (circuito 11-W01), por debajo del límite de 3 % del circuito terminal. No incluye la caída en la blindobarra existente ni aguas arriba.
- Cortocircuito: no se dispone del nivel de cortocircuito del suministro ni en la blindobarra. Se adoptó 6 kA en barras, igual al poder de corte de los interruptores de circuito; la protección general se especifica con Icu 36 kA. La Contratista debe obtener o medir el valor real antes de la provisión; si supera 6 kA en barras, se requiere filiación certificada por el fabricante o interruptores de mayor poder de corte.
- La blindobarra L1 A C8 400 E/J14 tiene otras cargas del cliente que no se conocen. Antes de conectar debe relevarse su carga existente y confirmar que admite los 294,6 A de HVAC asignados.
- Protección del cable W0: el plug-in lleva fusibles NH00 gG 63 A (cortocircuito desde el origen del cable) y el MCCB 63 A del tablero, en el extremo del cable y sin derivaciones intermedias, lo protege contra sobrecarga (Ib 52,2 A ≤ In 63 A ≤ Iz 133 A). Cortocircuito mínimo fase-neutro al final del W0: 1,37 kA = 21,8 × In del fusible; el cable lo soporta 11,7 s (k = 94) y el fusible gG funde en menos de 5 s.
- Los circuitos trifásicos llevan neutro: los equipos Daikin con sufijo Y1 se alimentan en 3N~ 380-415 V. Cuando el neutro es igual a la fase el cable es tetrapolar (4xS); cuando es reducido, 3xS/N.
- Las dos unidades interiores monofásicas FXMQ250PVM están conectadas en fases distintas (R y S); la corriente de proyecto de la acometida es el promedio trifásico y la fase más cargada se indica entre paréntesis.
- La selectividad entre la protección general, los circuitos y la blindobarra no está demostrada: queda pendiente hasta conocer el cortocircuito y el fabricante de la aparamenta.

# Referencias de Ingeniería

| **Documento** | **Referencia** |
| :--- | :--- |
| Memoria de Cálculo Eléctrico del Tablero | 107-XXXX-SOXXXXXX-E-MC-011-TS-CDM-11_Memoria_Calculo |
| Diagrama Unifilar | 107-XXXX-SOXXXXXX-E-DU-002-TS-CDM-01_a_TS-CDM-11 (archivo 02_planos/UNIFILAR-TS-CDM-11.dwg) |
| Documentación de Protecciones | Pendiente: estudio de cortocircuito, selectividad y regulación de protecciones (requiere dato del suministro y fabricante de la aparamenta) |
| Documentación Técnica Complementaria | 107-XXXX-SOXXXXXX-E-LC-001-HVAC_Listado_de_Cables; 107-XXXX-SOXXXXXX-PET-001_HVAC_CDM |
