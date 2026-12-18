---
title: "Memoria de Cálculo Eléctrico – Tablero TS-CDM-09"
subtitle: "HVAC CDM Logística – Ford Argentina, Planta Pacheco (107-XXXX-SOXXXXXX)"
documento: "107-XXXX-SOXXXXXX-E-MC-009-TS-CDM-09"
revision: "A – para revisión"
fecha: "2026-12-18"
---

# Objeto

La presente memoria de cálculo eléctrico corresponde al tablero **TS-CDM-09**, perteneciente al proyecto **HVAC CDM Logística – Ford Argentina, Planta Pacheco (107-XXXX-SOXXXXXX)**.

El documento establece los fundamentos teóricos, las metodologías de cálculo y los criterios técnicos utilizados para determinar la demanda eléctrica, dimensionar los conductores y seleccionar los dispositivos de protección de la acometida y de los circuitos salientes del tablero.

Los cálculos consideran las características de las cargas, las condiciones de instalación, la capacidad de conducción de los conductores, la caída de tensión, las corrientes de cortocircuito y la coordinación de las protecciones eléctricas.

Los resultados de los cálculos se presentan de forma consolidada en el apartado **Resultados de los Cálculos**, identificando las características eléctricas y constructivas de los componentes seleccionados.

# Marco Regulatorio Aplicable

El dimensionamiento y las verificaciones eléctricas se desarrollan conforme a las reglamentaciones, normas técnicas y especificaciones aplicables al proyecto:

- AEA 90364-7-771 – Reglamentación para la ejecución de instalaciones eléctricas en inmuebles (Asociación Electrotécnica Argentina), en particular 771.13 (secciones mínimas), 771.16 (corrientes admisibles y agrupamiento), 771.18 (protecciones) y 771.19 (caída de tensión).
- IEC 60364-5-52 – Selección e instalación de equipos eléctricos: canalizaciones (métodos de instalación, corrientes admisibles y factores de corrección).
- IEC 60909-0 – Corrientes de cortocircuito en sistemas trifásicos de corriente alterna.
- IEC 61439-1 e IEC 61439-2 – Conjuntos de aparamenta de baja tensión (tableros).
- IEC 60947-2, IEC 60898-1, IEC 61008-1 e IEC 62423 – Interruptores automáticos, interruptores diferenciales tipo A y tipo B.
- IRAM 2178 – Cables de potencia aislados con PVC o XLPE para tensiones nominales hasta 1,1 kV; y Pliego de Especificaciones Técnicas 107-XXXX-SOXXXXXX-PET-001_HVAC_CDM.

La selección de conductores, dispositivos de protección y componentes del tablero considera, además, las características técnicas declaradas por sus fabricantes.

Los valores admisibles y las condiciones de verificación se establecen conforme a la reglamentación aplicable, teniendo en cuenta las características de la instalación y los requisitos particulares de los equipos alimentados.

# Fundamentos Teóricos y Metodología de Cálculo

## Características Generales de la Instalación Eléctrica

El dimensionamiento de una instalación eléctrica requiere conocer las características de su alimentación, la naturaleza de las cargas conectadas y las condiciones ambientales y constructivas en las que funcionarán los componentes.

Para cada tablero se consideran, como mínimo:

- Tensión nominal de alimentación.
- Frecuencia del sistema.
- Número de fases y conductores activos.
- Esquema de conexión a tierra.
- Potencia instalada y demanda prevista.
- Características de funcionamiento de las cargas.
- Condiciones de instalación de los conductores.
- Características eléctricas de la alimentación aguas arriba.
- Corrientes de cortocircuito disponibles.
- Límites reglamentarios de caída de tensión.

La metodología parte de estas condiciones para determinar las corrientes de proyecto y seleccionar los conductores y las protecciones correspondientes.

La selección debe garantizar que los componentes soporten las condiciones normales de funcionamiento y que los dispositivos de protección actúen adecuadamente ante las condiciones de defecto previstas.

Las potencias aparentes se expresan en **kVA**, las potencias activas en kW y las reactivas en kvar. Las corrientes se expresan en amperios y las tensiones en voltios.

Cuando una expresión requiera unidades diferentes, se indicará la conversión correspondiente para asegurar la coherencia dimensional.

## Determinación de la Demanda Máxima Simultánea

La potencia instalada representa la suma de las potencias nominales de las cargas conectadas a un tablero.

Sin embargo, la potencia instalada no necesariamente coincide con la máxima potencia demandada, debido a que las cargas pueden funcionar parcialmente o no operar simultáneamente.

Para representar estas condiciones se consideran los factores de utilización y simultaneidad.

El factor de utilización $(k_u)$ representa la relación entre la potencia demandada durante el funcionamiento considerado y la potencia nominal de la carga.

El factor de simultaneidad $(k_s)$ representa la coincidencia de funcionamiento de las cargas dentro del conjunto evaluado.

Cuando las características operativas permitan aplicar factores individuales sin introducir una doble reducción de la demanda, la demanda activa simultánea se determina mediante:

$$
P_{DMS}=\sum_{i=1}^{m}(P_i\cdot k_{u,i}\cdot k_{s,i})
$$

Donde:

- $P_{DMS}$: Demanda máxima simultánea activa, en kW.
- $P_i$: Potencia activa instalada de la carga $i$, en kW.
- $k_{u,i}$: Factor de utilización correspondiente a la carga.
- $k_{s,i}$: Factor de simultaneidad correspondiente a la carga.
- $m$: Número total de cargas consideradas.

Para cargas representables mediante sus componentes activa y reactiva fundamentales, la demanda reactiva se determina mediante:

$$
Q_{DMS}=\sum_{i=1}^{m}(P_i\cdot k_{u,i}\cdot k_{s,i}\cdot\tan\varphi_i)
$$

Donde:

- $Q_{DMS}$: Demanda reactiva simultánea, en kvar.
- $\varphi_i$: Ángulo de desfase entre tensión y corriente de la carga.

La potencia aparente demandada por el conjunto se calcula mediante:

$$
S_{DMS}=\sqrt{P_{DMS}^{2}+Q_{DMS}^{2}}
$$

Donde:

- $S_{DMS}$: Demanda máxima simultánea aparente, en kVA.
- $P_{DMS}$: Demanda activa simultánea, en kW.
- $Q_{DMS}$: Demanda reactiva simultánea, en kvar.

El factor de potencia equivalente se obtiene mediante:

$$
\cos\varphi_{eq}=\frac{P_{DMS}}{S_{DMS}}
$$

La expresión anterior corresponde al caso en que la potencia aparente se determina a partir de las componentes fundamentales activa y reactiva, sin considerar distorsiones armónicas significativas.

Cuando existen cargas con funcionamiento interdependiente, ciclos operativos definidos o restricciones de simultaneidad, la demanda se determina mediante los escenarios reales de funcionamiento.

En estos casos, se calcula la potencia aparente correspondiente a cada escenario y se adopta como demanda máxima simultánea el mayor valor obtenido:

$$
S_{DMS}=\max(S_1,S_2,\ldots,S_n)
$$

Donde $S_j$ representa la potencia aparente demandada en el escenario de funcionamiento $j$.

Los factores de simultaneidad no deben aplicarse nuevamente cuando sus efectos ya estén incluidos en los escenarios considerados.

Cuando existan componentes armónicas significativas, se utilizará un modelo que contemple las potencias y corrientes eficaces correspondientes.

La demanda máxima simultánea aparente, expresada en kVA, constituye la magnitud de referencia para determinar la corriente de proyecto de la acometida del tablero.

## Cálculo de Corrientes de Proyecto

La corriente de proyecto $(I_B)$ representa la corriente prevista de funcionamiento de un circuito bajo las condiciones de demanda consideradas.

Su determinación depende de la potencia aparente demandada, la tensión nominal y el tipo de alimentación.

Para un circuito trifásico equilibrado:

$$
I_B=\frac{1000\cdot S}{\sqrt{3}\cdot U_{LL}}
$$

Para un circuito monofásico:

$$
I_B=\frac{1000\cdot S}{U_{LN}}
$$

Donde:

- $I_B$: Corriente de proyecto, en A.
- $S$: Potencia aparente demandada, en kVA.
- $U_{LL}$: Tensión nominal entre fases, en V.
- $U_{LN}$: Tensión nominal entre fase y neutro, en V.

El factor 1000 permite convertir la potencia aparente de kVA a VA.

Cuando la potencia disponible corresponde a una potencia activa, la potencia aparente se determina mediante:

$$
S=\frac{P}{FP}
$$

Donde:

- $P$: Potencia activa demandada, en kW.
- $FP$: Factor de potencia total de la carga.

Para cargas sinusoidales sin distorsión significativa, el factor de potencia coincide con $\cos\varphi$.

Para la acometida trifásica equilibrada del tablero:

$$
I_{B,\text{acom}}=\frac{1000\cdot S_{DMS}}{\sqrt{3}\cdot U_{LL}}
$$

Cuando la acometida sea monofásica:

$$
I_{B,\text{acom}}=\frac{1000\cdot S_{DMS}}{U_{LN}}
$$

En circuitos trifásicos desequilibrados se determinarán las corrientes correspondientes a cada fase y al conductor neutro, considerando la distribución real de las cargas.

La corriente de proyecto utilizada para dimensionar los conductores debe representar la condición más desfavorable de funcionamiento prevista para cada conductor.

Las cargas con componentes armónicas significativas requieren considerar sus valores eficaces reales y las condiciones particulares de circulación de corriente por los conductores, especialmente por el neutro.

Para motores, transformadores y equipos electrónicos se tendrán en cuenta las características nominales, los rendimientos y los regímenes de funcionamiento aplicables.

La corriente de proyecto calculada constituye la referencia inicial para dimensionar los conductores y seleccionar los dispositivos de protección.

## Dimensionamiento de Conductores

El dimensionamiento de los conductores tiene por finalidad seleccionar una sección capaz de transportar la corriente de proyecto sin superar las condiciones térmicas admisibles de funcionamiento.

La sección adoptada también debe satisfacer los requisitos de caída de tensión, capacidad térmica frente a cortocircuitos y resistencia mecánica establecidos para la instalación.

La selección considera:

- Material conductor.
- Sección nominal.
- Tipo y material de aislamiento.
- Tensión asignada del cable.
- Temperatura máxima admisible.
- Método de instalación.
- Condiciones ambientales.
- Número de conductores cargados.
- Configuración de los conductores de fase y neutro.
- Disposición de conductores en paralelo, cuando corresponda.

La sección de los conductores se selecciona inicialmente a partir de la corriente de proyecto y posteriormente se comprueba mediante los restantes criterios de cálculo.

El conductor neutro se dimensiona considerando las corrientes previstas en las condiciones normales y particulares de funcionamiento, incluidos los desequilibrios y las componentes armónicas que puedan circular por él.

Su sección podrá ser inferior a la de los conductores de fase únicamente cuando se cumplan las condiciones reglamentarias correspondientes.

Cuando existen conductores en paralelo, deben considerarse sus características eléctricas y constructivas, verificando que las condiciones de instalación permitan una distribución adecuada de corriente.

La sección final será aquella que satisfaga conjuntamente todos los criterios de dimensionamiento aplicables.

## Capacidad de Conducción y Factores de Corrección

La corriente admisible $(I_z)$ representa la máxima corriente que puede transportar un conductor, en las condiciones de instalación consideradas, sin superar los límites térmicos establecidos para su aislamiento.

Los valores de corriente admisible se obtienen de tablas normativas o documentación técnica del fabricante, considerando el material, la sección nominal, el aislamiento, el número de conductores cargados y el método de instalación.

Dado que las corrientes tabuladas corresponden a condiciones de referencia, deben aplicarse los factores de corrección necesarios para representar las condiciones reales de funcionamiento.

La corriente admisible corregida se determina mediante:

$$
I_z=I_{z,\text{base}}\cdot\prod_{j=1}^{r}k_j
$$

Donde:

- $I_z$: Corriente admisible corregida, en A.
- $I_{z,\text{base}}$: Corriente admisible tabulada, en A.
- $k_j$: Factores de corrección aplicables.
- $r$: Número de factores considerados.

Los factores de corrección pueden contemplar:

- **Temperatura ambiente:** considera la influencia de la temperatura del aire o del suelo sobre la capacidad de disipación térmica del conductor.
- **Agrupamiento:** considera la interacción térmica entre los cables y circuitos instalados próximos entre sí.
- **Resistividad térmica del terreno:** representa la capacidad del suelo para disipar el calor generado por los cables enterrados.
- **Profundidad de instalación:** contempla las condiciones térmicas asociadas a la ubicación de los conductores enterrados.
- **Condiciones particulares de instalación:** comprende las correcciones adicionales correspondientes a determinados métodos de tendido y configuraciones de conductores.

Los factores utilizados deben ser compatibles con las condiciones de referencia de las tablas empleadas, evitando aplicar nuevamente correcciones que ya estén incorporadas en los valores de corriente admisible.

### Determinación del Factor de Agrupamiento

El factor de agrupamiento $(k_A)$ representa la reducción de capacidad de conducción producida por la interacción térmica entre cables o circuitos instalados próximos entre sí.

Su determinación se realiza considerando la disposición física de los cables a lo largo de sus recorridos y las condiciones de funcionamiento de los circuitos que comparten una misma instalación.

Para las instalaciones sobre bandejas portacables se consideran:

- Tipo de bandeja: perforada, no perforada o tipo escalera.
- Disposición horizontal o vertical.
- Número de bandejas y separación entre ellas.
- Cantidad de circuitos cargados que comparten el recorrido.
- Número de cables o conjuntos en paralelo por circuito.
- Configuración de los cables unipolares o de varios conductores.
- Disposición en una o varias capas.
- Separación entre cables o conjuntos.
- Condiciones de ventilación y disipación térmica.

El factor se obtiene de las tablas normativas correspondientes a la configuración considerada.

Cuando la disposición real no se encuentre contemplada por las tablas aplicables, se utilizará un procedimiento de cálculo térmico adecuado o información técnica justificada.

No se adoptará un factor correspondiente a cables dispuestos en una sola capa cuando existan superposiciones que modifiquen las condiciones de disipación térmica.

### Identificación de los Tramos Compartidos

Para determinar el agrupamiento se identifican los tramos de bandejas y canalizaciones atravesados por cada circuito.

Cada tramo se caracteriza mediante un identificador único y sus condiciones de instalación, permitiendo establecer qué circuitos comparten físicamente el recorrido.

El análisis considera todos los cables presentes en el tramo que deban intervenir en la evaluación térmica, independientemente del tablero al que pertenezcan.

Por tanto, el número de circuitos agrupados no se determina a partir de la cantidad de circuitos salientes de un tablero, sino de la configuración real de cables instalados en cada tramo compartido.

Cuando un circuito atraviesa bandejas con diferentes condiciones de agrupamiento, se determina el factor correspondiente a cada tramo.

### Determinación del Número de Circuitos Agrupados

El número de circuitos que intervienen en el cálculo se establece de acuerdo con las condiciones de carga y con los criterios de aplicación de la tabla normativa seleccionada.

Los cables pertenecientes a un mismo circuito no se contabilizan indiscriminadamente como circuitos independientes.

En particular, para circuitos trifásicos constituidos por cables unipolares, se considera la formación correspondiente a las fases y su disposición física.

Cuando existen varios conductores en paralelo por fase, cada terna o conjunto puede requerir su consideración individual a efectos del agrupamiento, conforme al método de instalación y a la tabla utilizada.

También se consideran las condiciones particulares de carga del conductor neutro, especialmente cuando existan desequilibrios o componentes armónicas significativas.

Los conductores de protección que no transportan corriente en funcionamiento normal no se consideran conductores cargados por el solo hecho de compartir la instalación.

### Cálculo de la Corriente Admisible por Tramo

Una vez determinado el factor de agrupamiento, la corriente admisible corregida para cada tramo se calcula mediante:

$$
I_{z,j}=I_{z,\text{base},j}\cdot k_{T,j}\cdot k_{A,j}\cdot\prod k_{otros,j}
$$

Donde:

- $I_{z,j}$: Corriente admisible corregida correspondiente al tramo $j$, en A.
- $I_{z,\text{base},j}$: Corriente admisible tabulada para el método de instalación del tramo.
- $k_{T,j}$: Factor de corrección por temperatura.
- $k_{A,j}$: Factor de corrección por agrupamiento.
- $k_{otros,j}$: Demás factores aplicables al tramo.

La expresión permite evaluar independientemente las condiciones térmicas de cada tramo del recorrido.

Cuando un circuito atraviesa diferentes bandejas, canalizaciones o ambientes, se calcula la corriente admisible correspondiente a cada condición de instalación.

La capacidad admisible del circuito se determina mediante:

$$
I_{z,\text{circuito}}=\min(I_{z,1},I_{z,2},\ldots,I_{z,p})
$$

Donde:

- $I_{z,\text{circuito}}$: Corriente admisible adoptada para el circuito, en A.
- $I_{z,j}$: Corriente admisible corregida correspondiente al tramo $j$.
- $p$: Número de tramos evaluados.

Este criterio se aplica cuando las condiciones de cada tramo deben considerarse como régimen permanente independiente. Para tramos de longitud reducida o cambios puntuales de instalación, se evaluarán las excepciones y condiciones particulares previstas por la reglamentación.

### Conductores en Paralelo

Cuando una fase se encuentra constituida por varios conductores conectados en paralelo, la capacidad total depende de la corriente admisible de cada conductor y de las condiciones de reparto de corriente.

Si los conductores poseen características equivalentes y las condiciones de instalación permiten una distribución uniforme, la capacidad total puede determinarse mediante:

$$
I_{z,total}=n\cdot I_{z,individual}
$$

Donde:

- $I_{z,total}$: Corriente admisible total del conjunto, en A.
- $n$: Número de conductores conectados en paralelo por fase.
- $I_{z,individual}$: Corriente admisible corregida de cada conductor, en A.

Para aplicar esta simplificación deben verificarse las condiciones de equivalencia eléctrica y disposición física de los conductores.

Se consideran especialmente:

- Igualdad de material y sección nominal.
- Longitudes equivalentes.
- Características de aislamiento.
- Impedancias eléctricas.
- Disposición física de las ternas.
- Condiciones de conexión.
- Efectos térmicos del agrupamiento.

El cálculo de corriente admisible individual debe incorporar el factor de agrupamiento correspondiente al conjunto real de cables instalados.

Cuando la distribución de corriente no resulte uniforme, se verificará que ninguno de los conductores supere su capacidad admisible individual.

La cantidad de conductores en paralelo y su disposición deberán ser compatibles tanto con las condiciones de capacidad de conducción como con las verificaciones de cortocircuito y caída de tensión.

### Verificación de la Capacidad de Conducción

La sección adoptada debe garantizar que la corriente de proyecto no supere la corriente admisible corregida.

La condición general de dimensionamiento es:

$$
I_B\leq I_z
$$

Para circuitos constituidos por conductores en paralelo, $I_z$ representa la capacidad admisible total determinada conforme a las condiciones reales de instalación y reparto de corriente.

Cuando el circuito atraviesa diferentes tramos, se utiliza la capacidad admisible más desfavorable obtenida mediante el procedimiento anterior, salvo cuando resulte aplicable un criterio reglamentario específico.

La selección final debe satisfacer adicionalmente las condiciones de coordinación entre conductor y protección desarrolladas en el apartado **Dimensionamiento y Selección de Protecciones**.

Los resultados del análisis de agrupamiento se conservan como parte de los cálculos de respaldo, identificando los tramos evaluados, las configuraciones de instalación, los factores aplicados y las referencias normativas utilizadas.

De esta forma, la memoria individual de cada tablero incorpora las condiciones reales de agrupamiento de sus circuitos sin duplicar los análisis correspondientes a bandejas compartidas por diferentes tableros.

## Cálculo de Caída de Tensión

La circulación de corriente a través de los conductores produce una diferencia de potencial entre los extremos de la línea debido a su impedancia eléctrica.

Esta diferencia se denomina caída de tensión y depende principalmente de:

- Corriente transportada.
- Longitud del recorrido.
- Resistencia eléctrica del conductor.
- Reactancia eléctrica del conductor.
- Factor de potencia de la carga.
- Temperatura de funcionamiento.

La caída de tensión debe limitarse para mantener condiciones adecuadas de alimentación en los equipos conectados.

Para circuitos trifásicos equilibrados se emplea:

$$
\Delta U_{tramo}=\sqrt{3}\cdot I_B\cdot L\cdot(R\cos\varphi+X\sin\varphi)
$$

Para circuitos monofásicos de dos conductores con impedancias equivalentes:

$$
\Delta U_{tramo}=2\cdot I_B\cdot L\cdot(R\cos\varphi+X\sin\varphi)
$$

Donde:

- $\Delta U_{tramo}$: Caída de tensión del tramo, en V.
- $I_B$: Corriente de proyecto, en A.
- $L$: Longitud del recorrido en un sentido, en m.
- $R$: Resistencia por unidad de longitud, en $\Omega/\text{m}$.
- $X$: Reactancia por unidad de longitud, en $\Omega/\text{m}$.
- $\cos\varphi$: Factor de potencia de desplazamiento de la carga.

Los valores de resistencia y reactancia deben corresponder al conductor y a las condiciones de funcionamiento consideradas.

La resistencia eléctrica depende de la temperatura del conductor y puede corregirse mediante:

$$
R_{\theta}=R_{20}\left[1+\alpha_{20}(\theta-20)\right]
$$

Donde:

- $R_{\theta}$: Resistencia a la temperatura considerada.
- $R_{20}$: Resistencia a $20\,^\circ\text{C}$.
- $\alpha_{20}$: Coeficiente de variación de resistencia con la temperatura.
- $\theta$: Temperatura del conductor, en °C.

La temperatura utilizada para determinar la resistencia debe corresponder a las condiciones de cálculo adoptadas.

Cuando no se disponga de una estimación térmica suficientemente fundamentada, podrá utilizarse una temperatura conservadora compatible con el conductor y su aislamiento.

### Caída de Tensión Porcentual

La caída porcentual de cada tramo se determina mediante:

$$
\%\Delta U_{tramo}=\frac{\Delta U_{tramo}}{U_{ref}}\cdot100
$$

Donde $U_{ref}$ representa la tensión nominal utilizada como referencia para la caída calculada.

Para evitar inconsistencias, la referencia debe corresponder a la magnitud de tensión evaluada:

- Tensión entre fases para caídas de tensión trifásicas entre líneas.
- Tensión entre fase y neutro para circuitos monofásicos fase-neutro.

### Caída de Tensión Acumulada

La caída acumulada se determina considerando el recorrido eléctrico completo desde el origen de la instalación hasta el punto de alimentación de cada carga.

Para tramos trifásicos equilibrados con una misma referencia de tensión:

$$
\Delta U_{acum}=\sum_{j=1}^{p}\Delta U_j
$$

Donde:

- $\Delta U_{acum}$: Caída de tensión acumulada, en V.
- $\Delta U_j$: Caída de tensión del tramo $j$, en V.
- $p$: Número de tramos comprendidos en el recorrido.

La expresión anterior representa la suma de caídas longitudinales aproximadas calculadas bajo hipótesis compatibles.

Cuando el recorrido incluye tramos con diferentes configuraciones eléctricas, las caídas deben expresarse mediante magnitudes equivalentes antes de acumularse.

En particular, para circuitos monofásicos alimentados desde una distribución trifásica, se considerarán las tensiones fase-neutro y las impedancias correspondientes a la fase utilizada y al conductor neutro.

Cuando existan desequilibrios significativos, el cálculo deberá considerar las tensiones y corrientes de cada conductor mediante el modelo eléctrico correspondiente.

Una vez determinada la caída acumulada sobre una base consistente, el porcentaje final se calcula mediante:

$$
\%\Delta U_{acum}=\frac{\Delta U_{acum}}{U_{ref}}\cdot100
$$

La condición de dimensionamiento es:

$$
\%\Delta U_{acum}\leq\%\Delta U_{adm,total}
$$

Donde $\%\Delta U_{adm,total}$ representa el límite reglamentario o de proyecto aplicable.

No se sumarán directamente caídas porcentuales calculadas respecto de tensiones nominales diferentes.

El valor presentado en el apartado **Resultados de los Circuitos Salientes** corresponde a la caída de tensión acumulada hasta el destino del circuito, expresada respecto de su tensión de referencia.

## Cálculo de Corrientes de Cortocircuito

Un cortocircuito se produce cuando aparece una conexión de impedancia reducida entre puntos que normalmente se encuentran a diferente potencial eléctrico.

Como consecuencia, pueden circular corrientes considerablemente superiores a las correspondientes al funcionamiento normal de la instalación.

La magnitud de estas corrientes depende de las características de las fuentes de alimentación y de las impedancias existentes hasta el punto de defecto.

El cálculo de cortocircuito permite determinar las solicitaciones eléctricas que deben soportar los conductores, interruptores y componentes del tablero.

Para una representación simplificada de un cortocircuito trifásico:

$$
I_{k3}=\frac{c\cdot U_{LL}}{\sqrt{3}\cdot|Z_k|}
$$

Donde:

- $I_{k3}$: Corriente de cortocircuito trifásico, en A.
- $c$: Factor de tensión correspondiente al método utilizado.
- $U_{LL}$: Tensión nominal entre fases, en V.
- $Z_k$: Impedancia equivalente de cortocircuito, en $\Omega$.

La impedancia equivalente se determina considerando las características eléctricas de la red de alimentación, los transformadores, las líneas y las demás fuentes que puedan contribuir al defecto.

Para cada punto de cálculo se consideran las condiciones máximas y mínimas de cortocircuito.

### Corriente Máxima de Cortocircuito

La corriente máxima permite comprobar:

- Poder de corte de los dispositivos.
- Capacidad térmica de los conductores.
- Resistencia electrodinámica de los componentes.
- Capacidad de soportar cortocircuitos del sistema de barras.

### Corriente Mínima de Cortocircuito

La corriente mínima permite comprobar que los dispositivos de protección actúen dentro de los tiempos requeridos.

Su determinación considera las condiciones de alimentación e impedancias correspondientes al escenario más desfavorable para la actuación de las protecciones.

### Tipos de Defecto

El análisis comprende los tipos de cortocircuito relevantes para la instalación:

- Cortocircuito trifásico.
- Cortocircuito bifásico.
- Cortocircuito entre fase y neutro.
- Defecto a tierra.

La expresión simplificada de cortocircuito trifásico no se utiliza directamente para todos los tipos de defecto.

Las corrientes correspondientes a otras configuraciones se determinan mediante los modelos de impedancia y los procedimientos específicos aplicables.

Los cálculos se desarrollan en barras del tablero y en los puntos necesarios de los circuitos salientes, considerando las impedancias correspondientes a cada recorrido.

Los resultados constituyen los parámetros de entrada para verificar las protecciones, los conductores y las barras.

## Dimensionamiento y Selección de Protecciones

Los dispositivos de protección tienen por finalidad limitar las consecuencias de las condiciones eléctricas anormales y permitir la desconexión de los circuitos afectados.

Su selección se realiza considerando las características de las cargas, las corrientes de proyecto, la capacidad de conducción de los conductores y las corrientes de cortocircuito previstas.

La protección seleccionada debe permitir el funcionamiento normal de la instalación sin actuaciones intempestivas y proporcionar la desconexión requerida ante condiciones de defecto.

### Protección contra Sobrecargas

Una sobrecarga se produce cuando la corriente de un circuito supera el valor previsto de funcionamiento sin que necesariamente exista un cortocircuito.

La circulación prolongada de corrientes superiores a las admisibles puede provocar un incremento excesivo de temperatura en los conductores.

La protección contra sobrecargas debe coordinarse con la sección y las características térmicas del conductor.

Las condiciones convencionales de coordinación son:

$$
I_B\leq I_n\leq I_z
$$

$$
I_2\leq1,45\cdot I_z
$$

Donde:

- $I_B$: Corriente de proyecto.
- $I_n$: Corriente nominal o ajuste correspondiente de la protección.
- $I_z$: Corriente admisible corregida del conductor.
- $I_2$: Corriente convencional de actuación del dispositivo.

La aplicación de estas relaciones debe considerar las características del dispositivo y las condiciones reglamentarias correspondientes.

Para dispositivos regulables, la coordinación se establece utilizando los ajustes efectivos de protección aplicables.

En instalaciones con conductores en paralelo, la coordinación debe considerar la capacidad total del conjunto y las condiciones particulares de protección de sus conductores.

Las características de actuación se verifican mediante la documentación técnica del fabricante y la norma de producto correspondiente.

### Protección contra Cortocircuitos

La protección contra cortocircuitos debe permitir eliminar los defectos previstos antes de que sus efectos térmicos o electrodinámicos superen las capacidades admisibles de los componentes protegidos.

Para ello se consideran:

- Corriente máxima de cortocircuito.
- Corriente mínima de cortocircuito.
- Tiempo de actuación de la protección.
- Energía transmitida durante el defecto.
- Características de limitación de corriente del dispositivo.

La protección debe disponer de capacidad de interrupción suficiente y actuar dentro del tiempo necesario para preservar la integridad de los componentes protegidos.

La comprobación de actuación frente a cortocircuitos mínimos es especialmente importante en circuitos de elevada impedancia o longitud considerable.

### Poder de Corte

El poder de corte representa la capacidad de un dispositivo para interrumpir una corriente de cortocircuito bajo condiciones normalizadas.

La corriente máxima de cortocircuito prevista en el punto de instalación debe ser compatible con la capacidad de interrupción del dispositivo.

Para interruptores definidos mediante poder de corte último:

$$
I_{cu}\geq I_{k,max}
$$

Donde:

- $I_{cu}$: Poder de corte último declarado.
- $I_{k,max}$: Corriente máxima de cortocircuito prevista.

Cuando corresponda, también deberá considerarse la capacidad de corte en servicio $(I_{cs})$ y los requisitos de continuidad de servicio establecidos.

Para otros tipos de dispositivos se emplearán las magnitudes de poder de corte correspondientes a sus normas de producto.

Cuando se utilice protección de respaldo, la combinación deberá encontrarse respaldada por documentación técnica del fabricante.

### Curvas de Disparo y Regulaciones

Las características de disparo determinan la relación entre la corriente que atraviesa un dispositivo y el tiempo necesario para producir su actuación.

La selección depende de las características de la carga y de las condiciones de protección requeridas.

Para interruptores termomagnéticos se consideran las características de actuación térmica y magnética.

Para interruptores electrónicos regulables pueden establecerse ajustes de:

- Protección de larga duración.
- Temporización de larga duración.
- Protección de corta duración.
- Temporización de corta duración.
- Protección instantánea.
- Protección de defecto a tierra, cuando corresponda.

Las regulaciones deben permitir el funcionamiento normal de las cargas y garantizar la protección de los conductores.

En circuitos con motores, transformadores u otras cargas con corrientes transitorias significativas, deben considerarse los regímenes de arranque o conexión para evitar disparos intempestivos.

Los ajustes adoptados deben verificarse con las corrientes de cortocircuito máximas y mínimas y con las características de funcionamiento del dispositivo seleccionado.

### Protección Diferencial

La protección diferencial se utiliza para detectar determinadas corrientes residuales y producir la desconexión del circuito cuando se alcanzan las condiciones previstas de actuación.

Su utilización depende del esquema de conexión a tierra, del tipo de circuito y de los requisitos reglamentarios aplicables.

La selección considera:

- Corriente diferencial nominal de actuación.
- Tipo de dispositivo diferencial.
- Características de las corrientes residuales previstas.
- Tiempo de actuación.
- Coordinación con las protecciones aguas arriba.

La protección diferencial no sustituye la protección contra sobrecargas o cortocircuitos, salvo que el dispositivo incorpore también dichas funciones.

Su selección debe ser compatible con las características de las cargas y con las condiciones de protección contra contactos indirectos.

Cuando resulte aplicable, la protección diferencial seleccionada se identifica junto con los restantes dispositivos de protección del circuito.

## Verificación Térmica de Conductores frente a Cortocircuitos

Durante un cortocircuito, la circulación de corrientes elevadas produce un incremento rápido de temperatura en los conductores.

La energía térmica desarrollada depende de la magnitud de la corriente y del tiempo durante el cual circula.

La capacidad térmica del conductor debe ser suficiente para soportar dicha energía sin superar las temperaturas admisibles correspondientes.

Cuando resultan aplicables las hipótesis del método adiabático, la condición de verificación es:

$$
I^2t\leq k^2S^2
$$

Donde:

- $I^2t$: Energía térmica específica asociada al defecto y su interrupción.
- $k$: Coeficiente dependiente del material conductor y de las temperaturas inicial y final admisibles.
- $S$: Sección del conductor, en $\text{mm}^2$.

El valor de $k$ se selecciona considerando el material del conductor, las características de aislamiento y el intervalo de temperaturas establecido.

Cuando se utilicen dispositivos limitadores de corriente, la energía pasante se determinará a partir de los datos correspondientes del fabricante.

En circuitos con conductores en paralelo se verificará la energía térmica soportada por los conductores individuales, considerando las condiciones de distribución de corriente.

La verificación debe considerar las condiciones de validez del método empleado.

## Dimensionamiento del Conductor de Protección

El conductor de protección $(PE)$ permite establecer la conexión eléctrica necesaria entre las masas de los equipos y el sistema de protección correspondiente.

Su sección debe ser suficiente para soportar las solicitaciones previstas durante los defectos eléctricos y satisfacer los requisitos mecánicos y constructivos aplicables.

El dimensionamiento puede realizarse mediante un procedimiento simplificado basado en la sección del conductor de fase o mediante cálculo térmico.

Para conductores de protección del mismo material que los conductores de fase, y cuando sean aplicables las condiciones del método simplificado:

Si $S\leq16\text{ mm}^2$:

$$
S_{PE}=S
$$

Si $16\text{ mm}^2<S\leq35\text{ mm}^2$:

$$
S_{PE}=16\text{ mm}^2
$$

Si $S>35\text{ mm}^2$:

$$
S_{PE}\geq\frac{S}{2}
$$

Cuando corresponda utilizar el método adiabático:

$$
S_{PE}\geq\frac{\sqrt{I^2t}}{k}
$$

Donde:

- $S_{PE}$: Sección mínima calculada del conductor de protección, en $\text{mm}^2$.
- $I^2t$: Energía térmica específica asociada al defecto y su interrupción.
- $k$: Coeficiente térmico correspondiente al material y a las condiciones de instalación del PE.

Cuando los conductores de fase y protección sean de materiales diferentes, deberán utilizarse los criterios de equivalencia o el procedimiento de cálculo correspondiente.

Para instalaciones con conductores en paralelo, el dimensionamiento del PE debe considerar la configuración real del circuito y las condiciones previstas de circulación de corriente de defecto.

La sección del PE no se reducirá automáticamente en función de la sección de las fases sin comprobar las condiciones reglamentarias aplicables.

La sección adoptada también deberá cumplir los requisitos mínimos de resistencia mecánica y continuidad eléctrica.

## Protección contra Contactos Indirectos

La protección contra contactos indirectos tiene por finalidad reducir los riesgos asociados a la aparición de tensiones peligrosas sobre las masas accesibles de los equipos eléctricos.

El procedimiento de verificación depende del esquema de conexión a tierra de la instalación.

### Sistemas TN

En sistemas TN, una condición general para verificar la desconexión automática es:

$$
Z_s\cdot I_a\leq U_0
$$

Donde:

- $Z_s$: Impedancia del bucle de defecto.
- $I_a$: Corriente que asegura la actuación del dispositivo dentro del tiempo requerido.
- $U_0$: Tensión nominal entre fase y tierra.

La impedancia del bucle debe considerar el recorrido real de la corriente de defecto.

### Sistemas TT

En sistemas TT, cuando se utiliza protección diferencial y resultan aplicables las condiciones correspondientes:

$$
R_A\cdot I_{\Delta n}\leq U_L
$$

Donde:

- $R_A$: Resistencia correspondiente a la puesta a tierra de las masas y conductores de protección considerados.
- $I_{\Delta n}$: Corriente diferencial nominal de actuación.
- $U_L$: Tensión límite convencional de contacto aplicable.

Esta condición debe complementarse con la comprobación de los tiempos de desconexión y los restantes requisitos reglamentarios.

### Sistemas IT

En sistemas IT se consideran las condiciones particulares correspondientes al primer y segundo defecto.

El procedimiento de protección se selecciona conforme a la configuración del sistema, las condiciones de puesta a tierra y los dispositivos utilizados.

### Verificación General

En todos los casos se verifican:

- Esquema de conexión a tierra.
- Características del circuito de defecto.
- Corriente de defecto prevista.
- Dispositivo responsable de la desconexión.
- Tiempo de desconexión requerido.
- Condiciones de actuación del dispositivo.

La sección y continuidad de los conductores de protección constituyen condiciones necesarias para el funcionamiento adecuado del sistema de protección.

## Selectividad y Coordinación de Protecciones

La selectividad consiste en coordinar los dispositivos de protección para que, ante determinadas condiciones de defecto, actúe preferentemente el dispositivo situado más próximo al circuito afectado.

El objetivo es limitar la interrupción del suministro a la parte de la instalación donde se produce la anomalía.

La coordinación se evalúa considerando:

- Protección del circuito saliente.
- Protección general del tablero.
- Protección del tablero aguas arriba.

Se analizan las condiciones de:

- Selectividad frente a sobrecargas.
- Selectividad frente a cortocircuitos.
- Selectividad diferencial.
- Coordinación de regulaciones temporizadas.
- Protección de respaldo, cuando corresponda.

Las verificaciones se realizan mediante curvas tiempo-corriente, tablas de selectividad y documentación técnica del fabricante.

La selectividad puede ser total o parcial en función del intervalo de corrientes considerado.

Cuando no se dispone de información suficiente, no se considera demostrada la selectividad.

Las condiciones de coordinación que no puedan justificarse mediante cálculos o documentación del fabricante deberán mantenerse identificadas como pendientes de verificación.

Los resultados de estos estudios formarán parte de la documentación técnica de respaldo de los dispositivos seleccionados.

## Verificación Eléctrica de Barras

Las barras de distribución constituyen los elementos conductores encargados de distribuir la energía eléctrica entre la alimentación principal y los circuitos salientes del tablero.

Deben disponer de características eléctricas y térmicas compatibles con las condiciones previstas de funcionamiento.

La verificación considera:

- Corriente asignada del sistema de barras.
- Corriente máxima prevista de funcionamiento.
- Capacidad de soportar corrientes de corta duración.
- Capacidad de soportar corrientes de cresta.
- Coordinación con la protección general.
- Condiciones térmicas del conjunto.

Las características adoptadas deben corresponder a la configuración constructiva del sistema de barras y a las condiciones declaradas por su fabricante.

La verificación se realiza considerando los requisitos aplicables al conjunto de aparamenta y las condiciones particulares del proyecto.

La identificación del sistema de barras seleccionado no sustituye las verificaciones de diseño correspondientes al conjunto del tablero.

# Resultados de los Cálculos

Los resultados obtenidos mediante los procedimientos descritos se presentan de forma consolidada para el tablero **TS-CDM-09**.

Se identifican las características generales de alimentación, la demanda calculada y los componentes seleccionados para la acometida y los circuitos salientes.

Las secciones y protecciones consignadas corresponden a las soluciones resultantes de las verificaciones eléctricas desarrolladas.

Los cálculos individuales, las hipótesis adoptadas y la documentación técnica de los fabricantes constituyen el respaldo de los resultados presentados.

## Características Generales del Tablero

| **Parámetro** | **Resultado** |
| :--- | :--- |
| Tablero | **TS-CDM-09** |
| Tablero de origen | Blindobarra existente L1 A C6 400 E/J12 (In 400 A), derivación por plug-in con seccionador bajo carga con fusibles LBS-F 4P, NH2 gG 400 A |
| Tensión nominal | 3 × 380/220 V |
| Sistema de alimentación | Trifásico con neutro y conductor de protección (3F+N+PE) |
| Esquema de conexión a tierra | TN-S |
| Potencia instalada | 237,3 kVA |
| Demanda máxima simultánea | 237,3 kVA (simultaneidad 1,0) |
| Factor de potencia equivalente | 1,00 (adoptado; equipos inverter Daikin VRV) |
| Corriente de proyecto de acometida | 360,6 A |
| Cortocircuito máximo en barras | 6 kA (adoptado, sin dato del suministro; a confirmar) |
| Cortocircuito mínimo en barras | 5,03 kA (fase-neutro, calculado con 6 kA adoptados en el plug-in; a confirmar) |
| Caída de tensión acumulada en barras | 0,25 % (desde el plug-in de la blindobarra) |
| Protección general | Interruptor automático en caja moldeada (MCCB) 4P, In 400 A, Icu 36 kA (protección contra sobrecarga del W0 y del tablero); aguas arriba LBS-F 4P con fusibles NH2 gG 400 A en el plug-in (protección contra cortocircuito del W0) |
| Conductor de acometida | W0: `3×300+N150 + PE(1×150)` – Al XLPE 0,6/1,1 kV (tetrapolar), PE Cu |
| Longitud de acometida | 11,9 m |
| Sistema de barras | Barras de potencia (BdP) In 400 A, 3F+N+PE, IEC 61439-2; Icw a declarar por el fabricante (≥ cortocircuito en barras) |
| Referencia de cálculos y verificaciones | cálculos de respaldo 04_calculo-bt (circuitos exteriores, Al PVC), 04_calculo-bt-interiores (circuitos interiores, Cu PVC) y 04_calculo-bt-acometidas (W0, Al XLPE), resultados en 03_datos/resultados-circuitos-v6.json; verificación independiente con tablas AEA 90364-7-771 en 07_memorias/_fuentes/verificacion.txt |

## Resultados de los Circuitos Salientes

La siguiente tabla presenta los resultados del dimensionamiento eléctrico de los circuitos salientes del tablero **TS-CDM-09**, incluyendo las características de las cargas, las protecciones y los conductores seleccionados.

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

### Nomenclatura de Conductores

La identificación del cableado se establece según el número de conductores, su sección nominal y la disposición de los conductores de fase, neutro $(N)$ y protección $(PE)$.

La siguiente nomenclatura establece los criterios de interpretación de las configuraciones de cableado utilizadas en el proyecto.

| **Tipo de cable** | **Nomenclatura** | **Interpretación** |
| :--- | :--- | :--- |
| **Unipolar** | `1×6` | Un cable unipolar de 6 mm². |
| Unipolar, tres fases | `3×(1×6)` | Tres cables unipolares de 6 mm², uno por fase. |
| Unipolar, tres fases y PE | `3×(1×6) + PE(1×6)` | Tres fases y PE independiente de 6 mm². |
| Unipolar, tres fases y neutro | `3×(1×6) + N(1×6)` | Tres fases y neutro de 6 mm². |
| Unipolar, tres fases, neutro y PE | `3×(1×6) + N(1×6) + PE(1×6)` | Tres fases, neutro y PE de 6 mm². |
| Unipolar, neutro reducido | `3×(1×50) + N(1×25)` | Tres fases de 50 mm² y neutro de 25 mm². |
| Unipolar, PE reducido | `3×(1×50) + PE(1×25)` | Tres fases de 50 mm² y PE de 25 mm². |
| Unipolar, neutro y PE reducidos | `3×(1×50) + N(1×25) + PE(1×25)` | Tres fases de 50 mm², neutro y PE de 25 mm². |
| **Bipolar** | `2×6` | Un cable bipolar de 6 mm² por conductor, con fase y neutro, sin PE. |
| Bipolar con PE externo | `2×6 + PE(1×6)` | Un cable bipolar de 6 mm² y PE unipolar independiente de 6 mm². |
| **Tripolar** | `3×6` | Un cable tripolar con tres fases de 6 mm², sin neutro ni PE. |
| Tripolar con PE integrado | `2×6/PE6` | Un cable tripolar con fase, neutro y PE integrado de 6 mm². |
| Tripolar con PE externo | `3×6 + PE(1×6)` | Un cable tripolar con tres fases de 6 mm² y PE independiente de 6 mm². |
| **Tetrapolar** | `4×6` | Un cable tetrapolar con tres fases y neutro de 6 mm², sin PE. |
| Tetrapolar con PE integrado | `3×6/PE6` | Un cable tetrapolar con tres fases de 6 mm² y PE integrado de 6 mm², sin neutro. |
| Tetrapolar con PE externo | `4×6 + PE(1×6)` | Un cable tetrapolar con tres fases y neutro de 6 mm², y PE independiente de 6 mm². |
| Tetrapolar con neutro reducido | `3×50+N25` | Un cable tetrapolar con tres fases de 50 mm² y neutro de 25 mm², sin PE. |
| Tetrapolar con PE reducido | `3×50/PE25` | Un cable tetrapolar con tres fases de 50 mm² y PE integrado de 25 mm², sin neutro. |
| Tetrapolar con neutro reducido y PE externo | `3×50+N25 + PE(1×25)` | Un cable tetrapolar con tres fases de 50 mm², neutro de 25 mm² y PE independiente de 25 mm². |
| **Pentapolar** | `4×6/PE6` | Un cable pentapolar con tres fases, neutro y PE integrado, todos de 6 mm². |
| Pentapolar con PE reducido | `4×50/PE25` | Un cable pentapolar con tres fases y neutro de 50 mm², y PE integrado de 25 mm². |
| Pentapolar con neutro reducido | `3×50+N25/PE50` | Un cable pentapolar con tres fases de 50 mm², neutro de 25 mm² y PE integrado de 50 mm². |
| Pentapolar con neutro y PE reducidos | `3×50+N25/PE25` | Un cable pentapolar con tres fases de 50 mm², neutro y PE integrados de 25 mm². |
| **Unipolar, dos ternas** | `2×[3×(1×95)]` | Dos ternas en paralelo, cada una con tres cables unipolares de 95 mm². |
| Unipolar, tres ternas | `3×[3×(1×95)]` | Tres ternas en paralelo, cada una con tres cables unipolares de 95 mm². |
| Unipolar, dos ternas con PE | `2×[3×(1×95) + PE(1×50)]` | Dos ternas en paralelo, cada una con tres fases de 95 mm² y PE independiente de 50 mm². |
| Unipolar, tres ternas con PE | `3×[3×(1×95) + PE(1×50)]` | Tres ternas en paralelo, cada una con tres fases de 95 mm² y PE independiente de 50 mm². |
| Unipolar, dos conjuntos con neutro y PE | `2×[3×(1×150) + N(1×150) + PE(1×95)]` | Dos conjuntos en paralelo, cada uno con tres fases y neutro de 150 mm² y PE de 95 mm². |
| Unipolar, dos conjuntos con neutro y PE reducidos | `2×[3×(1×150) + N(1×95) + PE(1×95)]` | Dos conjuntos en paralelo, cada uno con tres fases de 150 mm², neutro y PE de 95 mm². |
| **Tripolar, dos cables en paralelo** | `2×[3×95]` | Dos cables tripolares de 95 mm² conectados en paralelo. |
| Tripolar, tres cables en paralelo | `3×[3×95]` | Tres cables tripolares de 95 mm² conectados en paralelo. |
| **Tetrapolar, dos cables en paralelo** | `2×[4×95]` | Dos cables tetrapolares de 95 mm² conectados en paralelo. |
| Tetrapolar, tres cables en paralelo | `3×[4×95]` | Tres cables tetrapolares de 95 mm² conectados en paralelo. |
| Tetrapolar, dos cables con PE integrado | `2×[3×95/PE50]` | Dos cables tetrapolares en paralelo, cada uno con tres fases de 95 mm² y PE integrado de 50 mm², sin neutro. |
| **Pentapolar, dos cables en paralelo** | `2×[4×95/PE50]` | Dos cables pentapolares en paralelo, cada uno con tres fases y neutro de 95 mm² y PE integrado de 50 mm². |
| Pentapolar, tres cables en paralelo | `3×[4×95/PE50]` | Tres cables pentapolares en paralelo, cada uno con tres fases y neutro de 95 mm² y PE integrado de 50 mm². |
| Pentapolar, dos cables con neutro y PE reducidos | `2×[3×150+N95/PE95]` | Dos cables pentapolares en paralelo, cada uno con tres fases de 150 mm², neutro y PE integrados de 95 mm². |

### Convenciones Utilizadas

- **Unipolar:** cable constituido por un conductor aislado.
- **Bipolar:** cable que contiene dos conductores aislados.
- **Tripolar:** cable que contiene tres conductores aislados.
- **Tetrapolar:** cable que contiene cuatro conductores aislados.
- **Pentapolar:** cable que contiene cinco conductores aislados.
- `×`: indica cantidad de conductores y sección nominal.
- `(1×S)`: identifica un cable unipolar de sección $S$.
- `N`: identifica el conductor neutro.
- `/PES`: identifica un conductor PE integrado de sección $S$.
- `+ PE(1×S)`: identifica un conductor PE unipolar independiente del cable principal.
- `n×[...]`: indica la cantidad de conjuntos completos conectados en paralelo.
- `[ ]`: agrupa los conductores correspondientes a cada conjunto.
- `mm²`: unidad de sección nominal de los conductores.

### Criterios de Interpretación

La clasificación unipolar, bipolar, tripolar, tetrapolar y pentapolar corresponde al número total de conductores aislados contenidos en un mismo cable, incluido el conductor de protección cuando está integrado.

En las expresiones que utilizan `/PE`, el conductor de protección forma parte del cable y se suma al número de conductores indicado antes de la barra.

Por ejemplo, `4×6/PE6` representa cinco conductores: tres fases, neutro y PE, todos de 6 mm².

Cuando el PE se identifica mediante `+ PE`, se considera independiente del cable principal y no modifica la clasificación de este último.

Cuando el neutro o el PE presenten una sección diferente de la correspondiente a las fases, dicha sección se indicará expresamente.

En las instalaciones con conductores en paralelo, la cantidad situada fuera de los corchetes representa el número de conjuntos completos. Los conductores incluidos dentro de los corchetes se repiten en cada conjunto.

La nomenclatura identifica la composición eléctrica, pero no determina por sí sola la disposición física de los conductores.

La reducción de sección del neutro o del PE deberá justificarse mediante los criterios de dimensionamiento y las verificaciones reglamentarias correspondientes.

La utilización de conductores en paralelo requiere verificar el reparto de corriente, las características eléctricas y constructivas de los cables, su disposición física y los factores de corrección aplicables.

La nomenclatura adoptada establece la identificación de las configuraciones de cableado utilizadas en el proyecto. La selección definitiva de cada cable deberá corresponder a las características técnicas y a la documentación de su fabricante.