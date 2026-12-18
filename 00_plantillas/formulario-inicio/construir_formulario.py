"""Arma cuestionario-inicio.html: el formulario de inicio de proyecto eléctrico, sin conexión.

Mismo esquema que el cuestionario del harness (291-lv-module, core/questionnaire.py): las preguntas viven en
preguntas-inicio.json y la página guarda el avance en el navegador y descarga answers.json.

Uso:
  py construir_formulario.py [--proyecto NOMBRE] [--salida CARPETA] [--answers answers.json]
Sin --salida, escribe en la carpeta de este script. Con --answers, la página abre con esas respuestas cargadas.
"""
import argparse
import json
from pathlib import Path

AQUI = Path(__file__).resolve().parent


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--proyecto", default="", help="nombre que se muestra en el título")
    ap.add_argument("--salida", default=str(AQUI), help="carpeta donde se escribe cuestionario-inicio.html")
    ap.add_argument("--answers", help="answers.json previo para precargar")
    a = ap.parse_args()

    data = json.loads((AQUI / "preguntas-inicio.json").read_text(encoding="utf-8"))
    ids = [q["id"] for q in data["preguntas"]]
    if len(ids) != len(set(ids)):
        raise SystemExit("preguntas-inicio.json: hay ids repetidos")
    bloques = {b["id"] for b in data["bloques"]}
    for q in data["preguntas"]:
        if q["bloque"] not in bloques or q["nivel"] not in data["niveles"]:
            raise SystemExit(f"{q['id']}: bloque o nivel desconocido")
        if q["type"] in ("choice", "multi") and not q.get("options"):
            raise SystemExit(f"{q['id']}: faltan las opciones")
        if q["type"] == "table" and not q.get("columns"):
            raise SystemExit(f"{q['id']}: faltan las columnas")
    data["proyecto"] = a.proyecto
    data["answers"] = json.loads(Path(a.answers).read_text(encoding="utf-8")) if a.answers else {}

    plantilla = (AQUI / "plantilla-formulario.html").read_text(encoding="utf-8")
    pagina = plantilla.replace("@@DATA@@", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
    salida = Path(a.salida) / "cuestionario-inicio.html"
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text(pagina, encoding="utf-8")
    print(f"{salida}  ({len(ids)} preguntas)")


if __name__ == "__main__":
    main()
