# E-152: en los segmentos eléctricos por sistema (secciones "SISTEMA CDM-xx") deja la cantidad solo en los ítems que
# dependen de las unidades HVAC (seccionadores LBS a pie de máquina) y borra las demás (bandejas, cables, PE, caños,
# soportes, globales, plug-in, tablero). Las observaciones con metros pasan a "Cómputo a cargo del oferente según planos".
# Uso: .\quitar_cantidades_cotizacion.ps1 <planilla.xlsx>
param([string]$File)
$ErrorActionPreference = "Stop"
$OBS = "Cómputo a cargo del oferente según planos"
$xl = New-Object -ComObject Excel.Application
$xl.Visible = $false; $xl.DisplayAlerts = $false; $xl.ScreenUpdating = $false
try {
  $wb = $xl.Workbooks.Open($File)
  $ws = $wb.Worksheets.Item(1)
  $inSys = $false; $kept = 0; $cleared = 0; $obsN = 0
  for ($r = 15; $r -le 440; $r++) {
    $c = [string]$ws.Cells.Item($r, 3).Formula
    $e = [string]$ws.Cells.Item($r, 5).Value2
    if ($c -eq "" -and $e -ne "") { $inSys = $e.StartsWith("SISTEMA CDM-"); continue }   # encabezado de sección
    if (-not $inSys -or $c -notmatch '^\d+$') { continue }
    if ($e.StartsWith("Seccionador bajo carga a pie de máquina")) { $kept++ }
    else { $ws.Cells.Item($r, 15).ClearContents() | Out-Null; $cleared++ }
    $o = [string]$ws.Cells.Item($r, 21).Value2
    $suf = ""; $m = [regex]::Match($o, '; incluye tramo compartido con TS-CDM-\d+'); if ($m.Success) { $suf = $m.Value }
    if ($o -match 'Largo calculado|m netos|^Bandejas \d|bajadas|Cómputo de los planos de bandejas') {
      $ws.Cells.Item($r, 21).Value2 = $OBS + $suf; $obsN++
    }
  }
  $xl.CalculateFull()
  $wb.Save()
  "cantidades conservadas (LBS): $kept ; borradas: $cleared ; observaciones cambiadas: $obsN"
  $wb.Close($false)
} finally {
  $xl.Quit(); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($xl)
}
