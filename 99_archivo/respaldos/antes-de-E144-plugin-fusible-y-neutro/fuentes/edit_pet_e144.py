"""E-144: correcciones del pliego. Uso: python edit_pet_e144.py in.docx out.docx fig-unifilar-02.png"""
import zipfile, sys
src, dst, fig = sys.argv[1], sys.argv[2], sys.argv[3]
R = [
 ("mediante un plug-in seccionable bajo carga conectado a",
  "mediante un plug-in seccionable bajo carga con fusibles NH gG conectado a"),
 ("3x70/35 + PE 35", "3x95/50 + PE 50"),
 ("Plug-in a blindobarra con seccionador bajo carga tetrapolar (LBS 4P), de corriente nominal no inferior a la del interruptor general.",
  "Plug-in a blindobarra con seccionador bajo carga tetrapolar con fusibles NH gG (LBS-F 4P), de calibre igual al del interruptor general: protege contra cortocircuito el cable de alimentación W0 desde su origen; la protección contra sobrecarga del W0 la brinda el interruptor general del tablero, ubicado en su extremo y sin derivaciones intermedias."),
 ("TS-CDM-11): 3x16 mm² Al PVC + PE 16 mm² Cu.", "TS-CDM-11): 4x16 mm² Al PVC + PE 16 mm² Cu."),
 ("Unidades interiores FXVQ500NY16: 3x4 mm² Cu PVC + PE 4 mm² Cu.", "Unidades interiores FXVQ500NY16: 4x4 mm² Cu PVC + PE 4 mm² Cu."),
]
zin = zipfile.ZipFile(src)
zout = zipfile.ZipFile(dst, "w")
for it in zin.infolist():
    data = zin.read(it.filename)
    if it.filename == "word/document.xml":
        x = data.decode("utf8")
        # 4.1: una memoria de cálculo (MC) y una síntesis (SP) por tablero, en lugar de la única E-MC-001 propuesta en E-143
        P = ('<w:p><w:pPr><w:pStyle w:val="FolderStructure"/><w:spacing w:line="276" w:lineRule="auto"/><w:ind w:left="720"/></w:pPr>'
             '<w:r><w:rPr><w:highlight w:val="yellow"/></w:rPr><w:t xml:space="preserve">│ │ {}</w:t></w:r></w:p>')
        old = P.format("107-XXXX-SOXXXXXX-E-MC-001-HVAC_Memoria_Calculo_BT.pdf")
        new = "".join(P.format(f"107-XXXX-SOXXXXXX-E-{k}-0{n:02d}-TS-CDM-{n:02d}_{t}.pdf")
                      for k, t in (("MC", "Memoria_Calculo"), ("SP", "Sintesis_Proyecto")) for n in range(1, 12))
        assert x.count(old) == 1
        x = x.replace(old, new)
        for a, b in R:
            assert x.count(a) == 1, a
            x = x.replace(a, b)
        data = x.encode("utf8")
    if it.filename == "word/media/pet_e_unifilar_ts_cdm_02.png":
        data = open(fig, "rb").read()
    zout.writestr(it, data, compress_type=it.compress_type)
zout.close()
print("ok")
