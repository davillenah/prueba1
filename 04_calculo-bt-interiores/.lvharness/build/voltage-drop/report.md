# Introducción

La presente memoria verifica la caída de tensión de cada circuito con la sección adoptada en el dimensionamiento de conductores y, donde no cumple, indica la sección necesaria.

# Datos de diseño

Las corrientes de proyecto, las longitudes y las secciones provienen de las memorias de cargas y de dimensionamiento. Los límites de caída de tensión provienen de las bases de diseño: líneas seccionales, iluminación y tomacorrientes, y motores. Los datos normativos provienen de: Unit voltage drop, drop limits and starting data (pending review).

# Metodología general de cálculo

La caída de tensión es ΔU = k · Ib · L · (R · cos φ + X · sen φ), con k = √3 en circuitos trifásicos (referida a la tensión de línea) y k = 2 en monofásicos (referida a la tensión de fase). La resistencia se toma a la temperatura de servicio de la aislación. Toda la corriente se considera al final del circuito, lo que es conservador para la iluminación distribuida. Un circuito terminal se verifica con la caída acumulada desde el origen: la de su circuito más la acumulada en las barras de su tablero por las acometidas que lo alimentan; una línea seccional se verifica sola contra su límite.

# Desarrollo del cálculo

| Circuito | Ib [A] | Longitud [m] | Sección [mm²] | Caída | Acumulada desde el origen | Límite | Verificación |
|---|---|---|---|---|---|---|---|
| 01-W07 | 13,6 | 6,52 | 4 | 0,22 % | 0,22 % | 3 % | cumple |
| 01-W08 | 13,6 | 7,34 | 4 | 0,25 % | 0,25 % | 3 % | cumple |
| 01-W09 | 13,6 | 9,31 | 4 | 0,32 % | 0,32 % | 3 % | cumple |
| 01-W10 | 13,6 | 10,87 | 4 | 0,37 % | 0,37 % | 3 % | cumple |
| 02-W10 | 13,6 | 8,84 | 4 | 0,3 % | 0,3 % | 3 % | cumple |
| 02-W11 | 13,6 | 10,71 | 4 | 0,37 % | 0,37 % | 3 % | cumple |
| 02-W12 | 13,6 | 13,71 | 4 | 0,47 % | 0,47 % | 3 % | cumple |
| 02-W13 | 13,6 | 15,68 | 4 | 0,54 % | 0,54 % | 3 % | cumple |
| 02-W14 | 13,6 | 15,15 | 4 | 0,52 % | 0,52 % | 3 % | cumple |
| 02-W15 | 13,6 | 13,19 | 4 | 0,45 % | 0,45 % | 3 % | cumple |
| 03-W07 | 13,6 | 6,97 | 4 | 0,24 % | 0,24 % | 3 % | cumple |
| 03-W08 | 13,6 | 8,54 | 4 | 0,29 % | 0,29 % | 3 % | cumple |
| 03-W09 | 13,6 | 10,52 | 4 | 0,36 % | 0,36 % | 3 % | cumple |
| 03-W10 | 13,6 | 12,08 | 4 | 0,41 % | 0,41 % | 3 % | cumple |
| 04-W07 | 13,6 | 12,21 | 4 | 0,42 % | 0,42 % | 3 % | cumple |
| 04-W08 | 13,6 | 10,64 | 4 | 0,36 % | 0,36 % | 3 % | cumple |
| 04-W09 | 13,6 | 8,68 | 4 | 0,3 % | 0,3 % | 3 % | cumple |
| 04-W10 | 13,6 | 7,11 | 4 | 0,24 % | 0,24 % | 3 % | cumple |
| 05-W07 | 13,6 | 12,37 | 4 | 0,42 % | 0,42 % | 3 % | cumple |
| 05-W08 | 13,6 | 10,8 | 4 | 0,37 % | 0,37 % | 3 % | cumple |
| 05-W09 | 13,6 | 8,83 | 4 | 0,3 % | 0,3 % | 3 % | cumple |
| 05-W10 | 13,6 | 7,27 | 4 | 0,25 % | 0,25 % | 3 % | cumple |
| 06-W04 | 13,6 | 12,41 | 4 | 0,42 % | 0,42 % | 3 % | cumple |
| 06-W05 | 13,6 | 7,47 | 4 | 0,26 % | 0,26 % | 3 % | cumple |
| 07-W07 | 13,6 | 6,88 | 4 | 0,24 % | 0,24 % | 3 % | cumple |
| 07-W08 | 13,6 | 8,44 | 4 | 0,29 % | 0,29 % | 3 % | cumple |
| 07-W09 | 13,6 | 9,91 | 4 | 0,34 % | 0,34 % | 3 % | cumple |
| 07-W10 | 13,6 | 12,27 | 4 | 0,42 % | 0,42 % | 3 % | cumple |
| 08-W07 | 13,6 | 6,59 | 4 | 0,23 % | 0,23 % | 3 % | cumple |
| 08-W08 | 13,6 | 8,15 | 4 | 0,28 % | 0,28 % | 3 % | cumple |
| 08-W09 | 13,6 | 10,12 | 4 | 0,35 % | 0,35 % | 3 % | cumple |
| 08-W10 | 13,6 | 11,69 | 4 | 0,4 % | 0,4 % | 3 % | cumple |
| 09-W10 | 13,6 | 7,77 | 4 | 0,27 % | 0,27 % | 3 % | cumple |
| 09-W11 | 13,6 | 7,02 | 4 | 0,24 % | 0,24 % | 3 % | cumple |
| 09-W12 | 13,6 | 6,98 | 4 | 0,24 % | 0,24 % | 3 % | cumple |
| 09-W13 | 13,6 | 10,15 | 4 | 0,35 % | 0,35 % | 3 % | cumple |
| 09-W14 | 13,6 | 10,12 | 4 | 0,35 % | 0,35 % | 3 % | cumple |
| 09-W15 | 13,6 | 11,72 | 4 | 0,4 % | 0,4 % | 3 % | cumple |
| 10-W10 | 13,6 | 7,35 | 4 | 0,25 % | 0,25 % | 3 % | cumple |
| 10-W11 | 13,6 | 8,92 | 4 | 0,3 % | 0,3 % | 3 % | cumple |
| 10-W12 | 13,6 | 8,89 | 4 | 0,3 % | 0,3 % | 3 % | cumple |
| 10-W13 | 13,6 | 10,89 | 4 | 0,37 % | 0,37 % | 3 % | cumple |
| 10-W14 | 13,6 | 12,46 | 4 | 0,43 % | 0,43 % | 3 % | cumple |
| 10-W15 | 13,6 | 10,46 | 4 | 0,36 % | 0,36 % | 3 % | cumple |
| 11-W04 | 5,9 | 8,81 | 2,5 | 0,42 % | 0,42 % | 3 % | cumple |
| 11-W05 | 5,9 | 6,67 | 2,5 | 0,32 % | 0,32 % | 3 % | cumple |

# Resultados

La mayor caída de tensión de la instalación es de 0,54 %. Circuitos que no cumplen: ninguno.

# Conclusiones

Los circuitos que no cumplen impiden emitir los documentos hasta que se adopte una sección mayor o se acorte el recorrido. Los valores normativos permanecen pendientes de revisión.

# Referencias

- Bases de diseño, memoria de cargas y dimensionamiento de conductores del proyecto.
- Datos normativos de `knowledge/standards`: Unit voltage drop, drop limits and starting data (pending review).

# Anexos

## Anexo A - Datos de entrada

Esta memoria no tiene datos de entrada propios.
