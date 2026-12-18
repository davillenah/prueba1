<!-- SÍNTESIS DE PROYECTO ELÉCTRICO INDIVIDUAL POR TABLERO (SP) -->

# Objeto y Alcance

## Objeto

La presente síntesis de proyecto eléctrico corresponde al tablero **@@PANEL_TAG@@**, perteneciente al proyecto **@@PROJECT_IDENTIFICATION@@**.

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
| Proyecto | @@PROJECT_IDENTIFICATION@@ |
| Tablero | **@@PANEL_TAG@@** |
| Tablero de origen | @@UPSTREAM_PANEL_ID@@ |
| Tensión nominal | @@PANEL_NOMINAL_VOLTAGE@@ |
| Frecuencia nominal | @@PANEL_FREQUENCY@@ |
| Sistema de alimentación | @@PANEL_SYSTEM_TYPE@@ |
| Esquema de conexión a tierra | @@EARTHING_SYSTEM@@ |
| Potencia instalada | @@PANEL_TOTAL_INSTALLED_POWER@@ kVA |
| Demanda máxima simultánea | @@PANEL_APPARENT_DEMAND@@ kVA |
| Factor de potencia equivalente | @@PANEL_POWER_FACTOR@@ |
| Corriente de proyecto de acometida | @@FEEDER_DESIGN_CURRENT_IB@@ A |
| Protección general | @@MAIN_PROTECTION_FINAL_SELECTION@@ |
| Conductores de acometida | @@FEEDER_CONDUCTOR_SPEC@@ |
| Longitud de acometida | @@FEEDER_LENGTH@@ m |
| Método de instalación de acometida | @@FEEDER_INSTALLATION_METHOD@@ |
| Corriente máxima de cortocircuito en barras | @@PANEL_MAX_3PH_SC_RESULT@@ kA |
| Corriente mínima de cortocircuito en barras | @@PANEL_MIN_SC_RESULT@@ kA |
| Caída de tensión acumulada en barras | @@PANEL_BUSBAR_ACCUMULATED_VD_PERCENT@@ % |
| Sistema de barras | @@BUSBAR_SYSTEM_SPECIFICATION@@ |
| Cantidad de circuitos salientes | @@CIRCUIT_COUNT@@ |

# Resultados de los Circuitos Salientes

La siguiente tabla presenta las características eléctricas de los circuitos salientes del tablero **@@PANEL_TAG@@**, identificando su destino, potencia demandada, dispositivos de protección, conductores y condiciones de instalación.

La caída de tensión indicada corresponde al valor acumulado desde el origen de la instalación hasta el punto de alimentación de cada carga.

| **Circuito** | **Destino / Descripción** | **Potencia (kVA)** | **Protección** | **Datos Eléctricos** | **Conductores** | **Instalación** | **Caída de Tensión Acum. (%)** |
| :---: | :--- | :---: | :--- | :--- | :--- | :--- | :---: |
| @@CIRCUIT_ROW_LOOP_START@@ @@CIRCUIT_ID@@ | @@CIRCUIT_LOAD_DESC@@ | @@CIRCUIT_APPARENT_POWER_KVA@@ | @@CIRCUIT_PROTECTION_DEVICE@@; @@CIRCUIT_PROTECTION_RATING@@; @@CIRCUIT_PROTECTION_CURVE@@; @@CIRCUIT_BREAKING_CAPACITY@@; @@CIRCUIT_DIFFERENTIAL_PROTECTION@@ | @@CIRCUIT_NOMINAL_VOLTAGE@@; @@CIRCUIT_SUPPLY_TYPE@@; @@CIRCUIT_IB@@; FP @@CIRCUIT_POWER_FACTOR@@ | @@CIRCUIT_SECTION_AND_PE@@; @@CIRCUIT_CONDUCTOR_MATERIAL@@; @@CIRCUIT_INSULATION_TYPE@@; @@CIRCUIT_CABLE_RATED_VOLTAGE@@ | @@CIRCUIT_INSTALLATION_METHOD@@; @@CIRCUIT_LENGTH@@ | **@@CIRCUIT_ACCUMULATED_VD_PERCENT@@** @@CIRCUIT_ROW_LOOP_END@@ |

# Observaciones Técnicas

@@PANEL_TECHNICAL_OBSERVATIONS@@

# Referencias de Ingeniería

| **Documento** | **Referencia** |
| :--- | :--- |
| Memoria de Cálculo Eléctrico del Tablero | @@PANEL_CALCULATION_REFERENCE@@ |
| Diagrama Unifilar | @@PANEL_SINGLE_LINE_DIAGRAM_REFERENCE@@ |
| Documentación de Protecciones | @@PROTECTION_CALCULATION_REFERENCE@@ |
| Documentación Técnica Complementaria | @@ADDITIONAL_ENGINEERING_REFERENCE@@ |
