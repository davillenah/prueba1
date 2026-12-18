# Formulario de inicio de proyecto eléctrico

Se completa una sola vez, al empezar un proyecto. Pide solo datos del proyecto (la carga, nunca la sección del cable).
Lo que calcula el harness no se pregunta. Diseño y motivos: `../../mejoras-harness-y-formulario-inicial.log`, secciones 1 a 3.

| Archivo | Qué es |
|---|---|
| `preguntas-inicio.json` | Las 84 preguntas en 8 bloques (A a H). Se editan acá. Mismo esquema que el cuestionario del harness (`id`, `type`, `path`, `why`...), más `bloque`, `nivel` (O/R/P) y los tipos `multi` y `table`. |
| `plantilla-formulario.html` | Página y script del formulario. |
| `construir_formulario.py` | Arma `cuestionario-inicio.html`. |
| `cuestionario-inicio.html` | El formulario listo para usar: se abre con doble clic y funciona sin conexión. |
| `aplicar_formulario.py` | Valida `answers.json` y escribe `project-brief.json` y `supuestos-abiertos.md`. |

## Uso

1. `py construir_formulario.py --proyecto "<nombre>" --salida <carpeta del proyecto nuevo>`
   (o copiar `cuestionario-inicio.html` tal cual).
2. Completar el formulario en el navegador. El avance se guarda solo. Las tablas aceptan filas pegadas desde Excel.
   Si un dato no se conoce, marcar **Pendiente**. En el bloque F se puede elegir **Usar el criterio del harness**.
3. **Guardar answers.json** y dejarlo en la carpeta del proyecto. Con **Cargar answers.json** se retoma después.
4. `py aplicar_formulario.py <carpeta>/answers.json`
   - Si hay un error de tipo, rango u opción, no escribe nada y dice cuál es.
   - Si falta una obligatoria, no escribe nada. `--parcial` fuerza la salida.
   - Escribe `project-brief.json` (datos del proyecto por `path`) y `supuestos-abiertos.md` (pendientes, recomendadas
     vacías y lo dejado al criterio del harness).

`project-brief.json` es la fuente única de datos de proyecto. De ahí salen los design-basis de los harness y la
configuración de los scripts del proyecto. Todavía no hay un conversor automático: es la mejora OP-03 del log.
