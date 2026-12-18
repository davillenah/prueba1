# Introducción

La presente memoria verifica la caída de tensión de cada circuito con la sección adoptada en el dimensionamiento de conductores y, donde no cumple, indica la sección necesaria.

# Datos de diseño

Las corrientes de proyecto, las longitudes y las secciones provienen de las memorias de cargas y de dimensionamiento. Los límites de caída de tensión provienen de las bases de diseño: líneas seccionales, iluminación y tomacorrientes, y motores. Los datos normativos provienen de: Unit voltage drop, drop limits and starting data (pending review).

# Metodología general de cálculo

La caída de tensión es ΔU = k · Ib · L · (R · cos φ + X · sen φ), con k = √3 en circuitos trifásicos (referida a la tensión de línea) y k = 2 en monofásicos (referida a la tensión de fase). La resistencia se toma a la temperatura de servicio de la aislación. Toda la corriente se considera al final del circuito, lo que es conservador para la iluminación distribuida. Un circuito terminal se verifica con la caída acumulada desde el origen: la de su circuito más la acumulada en las barras de su tablero por las acometidas que lo alimentan; una línea seccional se verifica sola contra su límite.

# Desarrollo del cálculo

| Circuito | Ib [A] | Longitud [m] | Sección [mm²] | Caída | Acumulada desde el origen | Límite | Verificación |
|---|---|---|---|---|---|---|---|
| 01-W01 | 31 | 22,54 | 25 | 0,46 % | 0,46 % | 3 % | cumple |
| 01-W02 | 31 | 23,84 | 25 | 0,49 % | 0,49 % | 3 % | cumple |
| 01-W03 | 31 | 25,14 | 25 | 0,51 % | 0,51 % | 3 % | cumple |
| 01-W04 | 31 | 20,34 | 25 | 0,41 % | 0,41 % | 3 % | cumple |
| 01-W05 | 31 | 21,74 | 25 | 0,44 % | 0,44 % | 3 % | cumple |
| 01-W06 | 31 | 23,04 | 25 | 0,47 % | 0,47 % | 3 % | cumple |
| 01-W07 | 13,6 | 6,52 | 16 | 0,09 % | 0,09 % | 3 % | cumple |
| 01-W08 | 13,6 | 7,34 | 16 | 0,1 % | 0,1 % | 3 % | cumple |
| 01-W09 | 13,6 | 9,31 | 16 | 0,13 % | 0,13 % | 3 % | cumple |
| 01-W10 | 13,6 | 10,87 | 16 | 0,15 % | 0,15 % | 3 % | cumple |
| 02-W01 | 31 | 27,28 | 25 | 0,56 % | 0,56 % | 3 % | cumple |
| 02-W02 | 31 | 25,98 | 25 | 0,53 % | 0,53 % | 3 % | cumple |
| 02-W03 | 31 | 25,98 | 25 | 0,53 % | 0,53 % | 3 % | cumple |
| 02-W04 | 31 | 28,38 | 25 | 0,58 % | 0,58 % | 3 % | cumple |
| 02-W05 | 31 | 27,08 | 25 | 0,55 % | 0,55 % | 3 % | cumple |
| 02-W06 | 31 | 25,78 | 25 | 0,53 % | 0,53 % | 3 % | cumple |
| 02-W07 | 31 | 24,48 | 25 | 0,5 % | 0,5 % | 3 % | cumple |
| 02-W08 | 31 | 23,18 | 25 | 0,47 % | 0,47 % | 3 % | cumple |
| 02-W09 | 31 | 21,88 | 25 | 0,45 % | 0,45 % | 3 % | cumple |
| 02-W10 | 13,6 | 8,84 | 16 | 0,13 % | 0,13 % | 3 % | cumple |
| 02-W11 | 13,6 | 10,71 | 16 | 0,15 % | 0,15 % | 3 % | cumple |
| 02-W12 | 13,6 | 13,71 | 16 | 0,2 % | 0,2 % | 3 % | cumple |
| 02-W13 | 13,6 | 15,68 | 16 | 0,22 % | 0,22 % | 3 % | cumple |
| 02-W14 | 13,6 | 15,15 | 16 | 0,22 % | 0,22 % | 3 % | cumple |
| 02-W15 | 13,6 | 13,19 | 16 | 0,19 % | 0,19 % | 3 % | cumple |
| 03-W01 | 31 | 28,68 | 25 | 0,58 % | 0,58 % | 3 % | cumple |
| 03-W02 | 31 | 29,98 | 25 | 0,61 % | 0,61 % | 3 % | cumple |
| 03-W03 | 31 | 31,38 | 25 | 0,64 % | 0,64 % | 3 % | cumple |
| 03-W04 | 31 | 30,98 | 25 | 0,63 % | 0,63 % | 3 % | cumple |
| 03-W05 | 31 | 32,28 | 25 | 0,66 % | 0,66 % | 3 % | cumple |
| 03-W06 | 31 | 33,58 | 25 | 0,68 % | 0,68 % | 3 % | cumple |
| 03-W07 | 13,6 | 6,97 | 16 | 0,1 % | 0,1 % | 3 % | cumple |
| 03-W08 | 13,6 | 8,54 | 16 | 0,12 % | 0,12 % | 3 % | cumple |
| 03-W09 | 13,6 | 10,52 | 16 | 0,15 % | 0,15 % | 3 % | cumple |
| 03-W10 | 13,6 | 12,08 | 16 | 0,17 % | 0,17 % | 3 % | cumple |
| 04-W01 | 31 | 30,19 | 25 | 0,62 % | 0,62 % | 3 % | cumple |
| 04-W02 | 31 | 31,49 | 25 | 0,64 % | 0,64 % | 3 % | cumple |
| 04-W03 | 31 | 32,79 | 25 | 0,67 % | 0,67 % | 3 % | cumple |
| 04-W04 | 31 | 34,19 | 25 | 0,7 % | 0,7 % | 3 % | cumple |
| 04-W05 | 31 | 35,49 | 25 | 0,72 % | 0,72 % | 3 % | cumple |
| 04-W06 | 31 | 36,79 | 25 | 0,75 % | 0,75 % | 3 % | cumple |
| 04-W07 | 13,6 | 12,21 | 16 | 0,17 % | 0,17 % | 3 % | cumple |
| 04-W08 | 13,6 | 10,64 | 16 | 0,15 % | 0,15 % | 3 % | cumple |
| 04-W09 | 13,6 | 8,68 | 16 | 0,12 % | 0,12 % | 3 % | cumple |
| 04-W10 | 13,6 | 7,11 | 16 | 0,1 % | 0,1 % | 3 % | cumple |
| 05-W01 | 31 | 26,71 | 25 | 0,54 % | 0,54 % | 3 % | cumple |
| 05-W02 | 31 | 28,01 | 25 | 0,57 % | 0,57 % | 3 % | cumple |
| 05-W03 | 31 | 29,31 | 25 | 0,6 % | 0,6 % | 3 % | cumple |
| 05-W04 | 31 | 30,71 | 25 | 0,63 % | 0,63 % | 3 % | cumple |
| 05-W05 | 31 | 32,01 | 25 | 0,65 % | 0,65 % | 3 % | cumple |
| 05-W06 | 31 | 33,31 | 25 | 0,68 % | 0,68 % | 3 % | cumple |
| 05-W07 | 13,6 | 12,37 | 16 | 0,18 % | 0,18 % | 3 % | cumple |
| 05-W08 | 13,6 | 10,8 | 16 | 0,15 % | 0,15 % | 3 % | cumple |
| 05-W09 | 13,6 | 8,83 | 16 | 0,13 % | 0,13 % | 3 % | cumple |
| 05-W10 | 13,6 | 7,27 | 16 | 0,1 % | 0,1 % | 3 % | cumple |
| 06-W01 | 31 | 21,58 | 25 | 0,44 % | 0,44 % | 3 % | cumple |
| 06-W02 | 31 | 22,88 | 25 | 0,47 % | 0,47 % | 3 % | cumple |
| 06-W03 | 31 | 24,18 | 25 | 0,49 % | 0,49 % | 3 % | cumple |
| 06-W04 | 13,6 | 12,41 | 16 | 0,18 % | 0,18 % | 3 % | cumple |
| 06-W05 | 13,6 | 7,47 | 16 | 0,11 % | 0,11 % | 3 % | cumple |
| 07-W01 | 31 | 15,49 | 25 | 0,32 % | 0,32 % | 3 % | cumple |
| 07-W02 | 31 | 14,09 | 25 | 0,29 % | 0,29 % | 3 % | cumple |
| 07-W03 | 31 | 12,79 | 25 | 0,26 % | 0,26 % | 3 % | cumple |
| 07-W04 | 31 | 17,69 | 25 | 0,36 % | 0,36 % | 3 % | cumple |
| 07-W05 | 31 | 16,39 | 25 | 0,33 % | 0,33 % | 3 % | cumple |
| 07-W06 | 31 | 15,09 | 25 | 0,31 % | 0,31 % | 3 % | cumple |
| 07-W07 | 13,6 | 6,88 | 16 | 0,1 % | 0,1 % | 3 % | cumple |
| 07-W08 | 13,6 | 8,44 | 16 | 0,12 % | 0,12 % | 3 % | cumple |
| 07-W09 | 13,6 | 9,91 | 16 | 0,14 % | 0,14 % | 3 % | cumple |
| 07-W10 | 13,6 | 12,27 | 16 | 0,17 % | 0,17 % | 3 % | cumple |
| 08-W01 | 31 | 24,3 | 25 | 0,5 % | 0,5 % | 3 % | cumple |
| 08-W02 | 31 | 25,7 | 25 | 0,52 % | 0,52 % | 3 % | cumple |
| 08-W03 | 31 | 27 | 25 | 0,55 % | 0,55 % | 3 % | cumple |
| 08-W04 | 31 | 28,3 | 25 | 0,58 % | 0,58 % | 3 % | cumple |
| 08-W05 | 31 | 29,7 | 25 | 0,61 % | 0,61 % | 3 % | cumple |
| 08-W06 | 31 | 31 | 25 | 0,63 % | 0,63 % | 3 % | cumple |
| 08-W07 | 13,6 | 6,59 | 16 | 0,09 % | 0,09 % | 3 % | cumple |
| 08-W08 | 13,6 | 8,15 | 16 | 0,12 % | 0,12 % | 3 % | cumple |
| 08-W09 | 13,6 | 10,12 | 16 | 0,14 % | 0,14 % | 3 % | cumple |
| 08-W10 | 13,6 | 11,69 | 16 | 0,17 % | 0,17 % | 3 % | cumple |
| 09-W01 | 31 | 26,18 | 25 | 0,53 % | 0,53 % | 3 % | cumple |
| 09-W02 | 31 | 24,88 | 25 | 0,51 % | 0,51 % | 3 % | cumple |
| 09-W03 | 31 | 23,58 | 25 | 0,48 % | 0,48 % | 3 % | cumple |
| 09-W04 | 31 | 22,18 | 25 | 0,45 % | 0,45 % | 3 % | cumple |
| 09-W05 | 31 | 20,88 | 25 | 0,43 % | 0,43 % | 3 % | cumple |
| 09-W06 | 31 | 19,58 | 25 | 0,4 % | 0,4 % | 3 % | cumple |
| 09-W07 | 31 | 23,28 | 25 | 0,47 % | 0,47 % | 3 % | cumple |
| 09-W08 | 31 | 21,98 | 25 | 0,45 % | 0,45 % | 3 % | cumple |
| 09-W09 | 31 | 20,68 | 25 | 0,42 % | 0,42 % | 3 % | cumple |
| 09-W10 | 13,6 | 7,77 | 16 | 0,11 % | 0,11 % | 3 % | cumple |
| 09-W11 | 13,6 | 7,02 | 16 | 0,1 % | 0,1 % | 3 % | cumple |
| 09-W12 | 13,6 | 6,98 | 16 | 0,1 % | 0,1 % | 3 % | cumple |
| 09-W13 | 13,6 | 10,15 | 16 | 0,14 % | 0,14 % | 3 % | cumple |
| 09-W14 | 13,6 | 10,12 | 16 | 0,14 % | 0,14 % | 3 % | cumple |
| 09-W15 | 13,6 | 11,72 | 16 | 0,17 % | 0,17 % | 3 % | cumple |
| 10-W01 | 31 | 16,55 | 25 | 0,34 % | 0,34 % | 3 % | cumple |
| 10-W02 | 31 | 15,25 | 25 | 0,31 % | 0,31 % | 3 % | cumple |
| 10-W03 | 31 | 13,95 | 25 | 0,28 % | 0,28 % | 3 % | cumple |
| 10-W04 | 31 | 18,05 | 25 | 0,37 % | 0,37 % | 3 % | cumple |
| 10-W05 | 31 | 16,75 | 25 | 0,34 % | 0,34 % | 3 % | cumple |
| 10-W06 | 31 | 15,35 | 25 | 0,31 % | 0,31 % | 3 % | cumple |
| 10-W07 | 31 | 14,05 | 25 | 0,29 % | 0,29 % | 3 % | cumple |
| 10-W08 | 31 | 12,75 | 25 | 0,26 % | 0,26 % | 3 % | cumple |
| 10-W09 | 31 | 11,35 | 25 | 0,23 % | 0,23 % | 3 % | cumple |
| 10-W10 | 13,6 | 7,35 | 16 | 0,1 % | 0,1 % | 3 % | cumple |
| 10-W11 | 13,6 | 8,92 | 16 | 0,13 % | 0,13 % | 3 % | cumple |
| 10-W12 | 13,6 | 8,89 | 16 | 0,13 % | 0,13 % | 3 % | cumple |
| 10-W13 | 13,6 | 10,89 | 16 | 0,15 % | 0,15 % | 3 % | cumple |
| 10-W14 | 13,6 | 12,46 | 16 | 0,18 % | 0,18 % | 3 % | cumple |
| 10-W15 | 13,6 | 10,46 | 16 | 0,15 % | 0,15 % | 3 % | cumple |
| 11-W01 | 16,1 | 21,55 | 16 | 0,36 % | 0,36 % | 3 % | cumple |
| 11-W02 | 16,1 | 20,15 | 16 | 0,34 % | 0,34 % | 3 % | cumple |
| 11-W03 | 16,1 | 18,85 | 16 | 0,32 % | 0,32 % | 3 % | cumple |
| 11-W04 | 5,9 | 8,81 | 16 | 0,11 % | 0,11 % | 3 % | cumple |
| 11-W05 | 5,9 | 6,67 | 16 | 0,08 % | 0,08 % | 3 % | cumple |

# Resultados

La mayor caída de tensión de la instalación es de 0,75 %. Circuitos que no cumplen: ninguno.

# Conclusiones

Los circuitos que no cumplen impiden emitir los documentos hasta que se adopte una sección mayor o se acorte el recorrido. Los valores normativos permanecen pendientes de revisión.

# Referencias

- Bases de diseño, memoria de cargas y dimensionamiento de conductores del proyecto.
- Datos normativos de `knowledge/standards`: Unit voltage drop, drop limits and starting data (pending review).

# Anexos

## Anexo A - Datos de entrada

Esta memoria no tiene datos de entrada propios.
