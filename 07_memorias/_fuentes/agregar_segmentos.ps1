# E-145: inserta los segmentos 6A..6D (items_cotizacion.json) en la planilla de cotización, entre la sección 6 y la 7,
# copiando el formato de las filas existentes. No modifica celdas existentes: Excel solo desplaza filas y amplía los
# rangos que las contienen (totales generales). Uso: .\agregar_segmentos.ps1 <in.xlsx> <out.xlsx> <items.json>
param([string]$In, [string]$Out, [string]$Items)
$ErrorActionPreference = "Stop"
$segs = Get-Content $Items -Raw -Encoding utf8 | ConvertFrom-Json
Copy-Item $In $Out -Force
$xl = New-Object -ComObject Excel.Application
$xl.Visible = $false; $xl.DisplayAlerts = $false; $xl.ScreenUpdating = $false
try {
  $wb = $xl.Workbooks.Open($Out)
  $ws = $wb.Worksheets.Item(1)
  if ($ws.Range("D100").Value2 -ne 7 -or $ws.Range("D78").Value2 -ne 6) { throw "La planilla no tiene la estructura esperada (secciones 6 y 7)" }
  $n = 0; foreach ($s in $segs) { $n += $s.items.Count + 2 }
  $at = 100
  $ws.Rows("$($at):$($at + $n - 1)").Insert(-4121, 0) | Out-Null    # xlShiftDown, formato de arriba
  $hdrSrc = 78; $itemSrc = 100 + $n + 1; $blankSrc = 99              # encabezado sec. 6, ítem 7.1 (desplazado), fila en blanco
  $wE = $ws.Range("E1:M1").Width
  $r = $at
  foreach ($s in $segs) {
    $ws.Rows($hdrSrc).Copy($ws.Rows($r)) | Out-Null
    $h = $r
    $ws.Cells($h, 4).Value2 = [string]$s.num
    $ws.Cells($h, 5).Value2 = [string]$s.titulo
    $ws.Cells($h, 4).WrapText = $false; $ws.Cells($h, 4).ShrinkToFit = $true   # E-148: códigos CDM-01 más largos que la columna D
    $r++
    $k = 1
    foreach ($it in $s.items) {
      $ws.Rows($itemSrc).Copy($ws.Rows($r)) | Out-Null
      $ws.Cells($r, 3).Value2 = $k
      if ([string]$s.num -match '^CDM-') { $ws.Cells($r, 4).Formula = "=RIGHT(`$D`$$h,2)&`".`"&`$C$r" }   # E-148: 04.13 entra en la columna D
      else { $ws.Cells($r, 4).Formula = "=`$D`$$h&`".`"&`$C$r" }
      $ws.Cells($r, 4).WrapText = $false; $ws.Cells($r, 4).ShrinkToFit = $true
      $ws.Cells($r, 5).Value2 = [string]$it.desc
      $ws.Cells($r, 14).Value2 = [string]$it.un
      $ws.Cells($r, 15).Value2 = [double]$it.cant
      $ws.Cells($r, 16).ClearContents() | Out-Null
      $ws.Cells($r, 18).ClearContents() | Out-Null
      $ws.Cells($r, 21).Value2 = [string]$it.obs
      $ws.Range("E$($r):M$($r)").WrapText = $true
      $ws.Range("U$($r):W$($r)").WrapText = $true
      $lines = [math]::Max([math]::Ceiling($it.desc.Length * 5.6 / $wE), [math]::Ceiling($it.obs.Length * 5.6 / $ws.Range("U1:W1").Width))
      $ws.Rows($r).RowHeight = [math]::Max(15, 15 * $lines)
      $r++; $k++
    }
    $ws.Cells($h, 20).Formula = "=SUM(T$($h + 1):T$($r - 1))"
    $ws.Rows($blankSrc).Copy($ws.Rows($r)) | Out-Null
    $r++
  }
  $xl.CutCopyMode = $false
  $xl.CalculateFull()
  $wb.Save()
  "insertadas $n filas en $at..$($at + $n - 1); U123 -> " + $ws.Range("U$(123 + $n)").Formula + " ; U124 -> " + $ws.Range("U$(124 + $n)").Formula
  $wb.Close($false)
} finally {
  $xl.Quit(); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($xl)
}
