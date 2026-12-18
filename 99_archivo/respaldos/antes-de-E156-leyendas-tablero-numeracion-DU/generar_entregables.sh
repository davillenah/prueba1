#!/bin/sh
# E-152: entregables DWG desde los DXF editables de 02_planos (se trabaja en DXF; al cliente va DWG sin XREF).
#   - 1 plano eléctrico (planta + terraza, láminas A0) con las XREF unidas: E-PL-001
#   - 1 DWG por diagrama unifilar: E-DU-002 (TS-CDM-01) .. E-DU-012 (TS-CDM-11)
# Uso: sh mejoras-harness/generar_entregables.sh   (desde la carpeta del proyecto)
set -e
PY="/c/Users/Daniel A Villena H/AppData/Local/Python/bin/python.exe"
OCS="/c/Program Files/Open CAD Studio/OpenCADStudio.exe"
PR="$(pwd)"; OUT="$PR/02_planos/entregable"; TMP="${TMPDIR:-/tmp}/entregables-$$"
mkdir -p "$OUT" "$TMP"
"$PY" mejoras-harness/unificar_planos.py "$PR" "$TMP/E-PL-001.dxf" 2>&1 | grep -v ACDB_BLOCKREPRESENTATION_DATA
"$OCS" --export "$TMP/E-PL-001.dxf" "$OUT/107-XXXX-SOXXXXXX-E-PL-001-HVAC_Instalacion_Electrica.dwg" | grep -v "^\[gpu\]"
for k in 01 02 03 04 05 06 07 08 09 10 11; do
  n=$(printf "%03d" $((10#$k + 1)))
  "$OCS" --export "$PR/02_planos/UNIFILAR-TS-CDM-$k.dxf" "$OUT/107-XXXX-SOXXXXXX-E-DU-$n-TS-CDM-${k}_Diagrama_Unifilar.dwg" | grep -v "^\[gpu\]"
done
rm -rf "$TMP"
ls -la "$OUT"
