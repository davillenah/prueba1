# E-151: quita la sección 6 original (instalación eléctrica copiada de otra obra), renumera las secciones siguientes
# en forma correlativa (CDM-01..11 -> 6..16; Generales, Omisos y Sin sumar -> 17..19) y muestra el contenido de cada
# tablero como listado dentro de su celda. Uso: .\renumerar_cotizacion.ps1 <planilla.xlsx>
param([string]$File)
$ErrorActionPreference = "Stop"
$xl = New-Object -ComObject Excel.Application
$xl.Visible = $false; $xl.DisplayAlerts = $false; $xl.ScreenUpdating = $false
try {
  $wb = $xl.Workbooks.Open($File)
  $ws = $wb.Worksheets.Item(1)
  if ($ws.Range("D78").Value2 -ne 6 -or $ws.Range("D100").Value2 -ne "CDM-01" -or $ws.Range("D418").Value2 -ne 7) {
    throw "La planilla no tiene la estructura esperada (6 en D78, CDM-01 en D100, 7 en D418)"
  }
  # 1) borrar la sección 6 original: encabezado, 20 ítems y la fila en blanco que la cierra
  $ws.Rows("78:99").Delete(-4162) | Out-Null   # xlShiftUp

  # 2) renumerar encabezados desde la fila 15 hasta "ITEM SIN SUMAR"
  $last = 0
  for ($r = 15; $r -le 440; $r++) { if ([string]$ws.Cells($r, 5).Value2 -eq "ITEM SIN SUMAR") { $last = $r; break } }
  if ($last -eq 0) { throw "no se encontró ITEM SIN SUMAR" }
  $n = 0; $hdr = 0; $headers = @()
  for ($r = 15; $r -le $last + 5; $r++) {
    $d = $ws.Cells($r, 4); $c = $ws.Cells($r, 3)
    $isHeader = ([string]$c.Formula -eq "") -and ([string]$d.Formula -ne "") -and -not ([string]$d.Formula).StartsWith("=") -and ($ws.Cells($r, 5).Value2 -ne $null)
    if ($isHeader -and $r -le $last) {
      $n++; $hdr = $r
      if ($n -ge 6) {
        $ws.Range("D15").Copy() | Out-Null; $d.PasteSpecial(-4122) | Out-Null   # formato de encabezado original
        $d.Value2 = $n
      }
      $headers += "$r=$n " + ([string]$ws.Cells($r, 5).Value2).Substring(0, [Math]::Min(40, ([string]$ws.Cells($r, 5).Value2).Length))
    } elseif ($hdr -gt 0 -and ([string]$d.Formula) -like "=RIGHT(*") {
      $ws.Range("D16").Copy() | Out-Null; $d.PasteSpecial(-4122) | Out-Null       # formato de ítem original
      $d.Formula = "=`$D`$$hdr&`".`"&`$C$r"
    }
  }
  $xl.CutCopyMode = $false

  # 3) tableros: contenido como listado en la misma celda
  $nb = 0
  for ($r = 15; $r -le $last; $r++) {
    $e = [string]$ws.Cells($r, 5).Value2
    if ($e -like "Tablero seccional TS-CDM-*") {
      $i = $e.IndexOf(": ")
      $head = $e.Substring(0, $i + 1)
      $parts = ($e.Substring($i + 2) -split ", |; ") | ForEach-Object {
        $_ -replace '^(\d+) diferencial ', '$1 diferenciales ' -replace '^1 diferenciales ', '1 diferencial '
      }
      [string]$txt = $head + "`n" + (($parts | ForEach-Object { "- " + $_ }) -join "`n")
      $ws.Cells.Item($r, 5).Value2 = $txt
      $ws.Range("E$($r):M$($r)").WrapText = $true
      $ws.Cells($r, 5).VerticalAlignment = -4160   # arriba
      $ws.Rows($r).RowHeight = [Math]::Min(409, 6 + 12 * ([Math]::Ceiling($head.Length * 5.6 / $ws.Range("E1:M1").Width) + $parts.Count))
      $nb++
    }
  }
  $xl.CalculateFull()

  # 4) controles: sin #REF!, sin errores de fórmula
  $errs = @()
  foreach ($c in $ws.Range("A1:Z450").Cells) {
    $f = [string]$c.Formula
    if ($f.Contains("#REF")) { $errs += $c.Address(0, 0) + " " + $f }
    elseif ($c.HasFormula -and ($c.Value2 -is [int])) { $t = $c.Text; if ($t.StartsWith("#")) { $errs += $c.Address(0, 0) + " " + $t } }
  }
  $wb.Save()
  "encabezados:"; $headers
  "tableros como listado: $nb"
  "ultima seccion en fila $last"
  "totales: " + (($ws.Range("A1:Z450").Cells | Where-Object { ([string]$_.Formula) -like "=*SUM(Q16:*" -or ([string]$_.Formula) -like "=*SUM(S16:*" } | ForEach-Object { $_.Address(0,0) + " " + $_.Formula }) -join " | ")
  "print area: " + $ws.PageSetup.PrintArea
  "errores: " + $errs.Count; $errs | Select-Object -First 20
  $wb.Close($false)
} finally {
  $xl.Quit(); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($xl)
}


