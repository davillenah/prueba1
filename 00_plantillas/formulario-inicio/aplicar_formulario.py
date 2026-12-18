"""Valida answers.json del formulario de inicio y escribe project-brief.json y supuestos-abiertos.md.

Igual que "questionnaire apply" del harness: revisa todas las respuestas (tipo, rango, opción) y solo si todas están bien
escribe la salida; una respuesta mal no cambia nada.

  - project-brief.json: los datos del proyecto, ordenados por el "path" de cada pregunta. Es la única fuente de datos de
    proyecto para los design-basis de los harness y para los scripts del proyecto.
  - supuestos-abiertos.md: lo marcado "Pendiente" (el harness adopta un supuesto del lado seguro) y lo dejado al
    "criterio del harness", más las recomendadas sin responder. Es la lista que se muestra al entregar.

Uso:
  py aplicar_formulario.py answers.json [--salida CARPETA]
Sin --salida, escribe junto a answers.json. Sale con código 1 si falta alguna obligatoria (se puede forzar con --parcial).
"""
import argparse
import json
import sys
from datetime import date
from pathlib import Path

AQUI = Path(__file__).resolve().parent
PEND, HARN = "__pendiente__", "__harness__"


def vacio(v):
    return v is None or v == "" or v == [] or (isinstance(v, dict) and not v.get("filas") and not v.get("alt"))


def revisar(q, v):
    """Devuelve el valor limpio o lanza ValueError con el motivo."""
    t = q["type"]
    if t in ("text", "note"):
        if not isinstance(v, str):
            raise ValueError("se espera un texto")
        return v.strip()
    if t == "number":
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            raise ValueError("se espera un número")
        if "min" in q and v < q["min"] or "max" in q and v > q["max"]:
            raise ValueError(f"fuera de rango ({q.get('min')} a {q.get('max')})")
        return v
    if t == "choice":
        if v not in [o["value"] for o in q["options"]]:
            raise ValueError("opción desconocida")
        return v
    if t == "multi":
        validos = {o["value"] for o in q["options"]}
        if not isinstance(v, list) or not set(v) <= validos:
            raise ValueError("opciones desconocidas")
        return v
    if t == "table":
        if not isinstance(v, dict):
            raise ValueError("se espera una tabla")
        cols = {c["key"]: c for c in q["columns"]}
        filas = []
        for i, r in enumerate(v.get("filas", []), 1):
            fila = {}
            for k, x in r.items():
                if k not in cols:
                    raise ValueError(f"fila {i}: columna desconocida {k}")
                c = cols[k]
                if x in ("", None):
                    continue
                if c["type"] == "number" and (isinstance(x, bool) or not isinstance(x, (int, float))):
                    raise ValueError(f"fila {i}, {c['label']}: se espera un número")
                if c["type"] == "choice" and x not in c["options"]:
                    raise ValueError(f"fila {i}, {c['label']}: opción desconocida")
                fila[k] = x
            if fila:
                filas.append(fila)
        out = {"filas": filas}
        if v.get("alt"):
            out["leer_de_documentacion"] = True
        return out
    raise ValueError(f"tipo desconocido {t}")


def poner(raiz, path, valor):
    claves = path.split(".")
    nodo = raiz
    for k in claves[:-1]:
        nodo = nodo.setdefault(k, {})
    nodo[claves[-1]] = valor


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("answers")
    ap.add_argument("--salida")
    ap.add_argument("--parcial", action="store_true", help="escribir aunque falten obligatorias")
    a = ap.parse_args()

    defs = json.loads((AQUI / "preguntas-inicio.json").read_text(encoding="utf-8"))
    preguntas = {q["id"]: q for q in defs["preguntas"]}
    resp = json.loads(Path(a.answers).read_text(encoding="utf-8"))
    notas = resp.pop("_notas", {}) or {}
    meta = {k: resp.pop(k) for k in list(resp) if k.startswith("_")}

    errores = [f"{k}: respuesta sin pregunta" for k in resp if k not in preguntas]
    brief, pendientes, harness, faltan_o, faltan_r = {}, [], [], [], []
    for qid, q in preguntas.items():
        v = resp.get(qid)
        if v == PEND:
            pendientes.append(q)
            poner(brief, q["path"], {"estado": "pendiente"})
        elif v == HARN:
            harness.append(q)
            poner(brief, q["path"], {"estado": "criterio_del_harness"})
        elif vacio(v):
            (faltan_o if q["nivel"] == "O" else faltan_r if q["nivel"] == "R" else harness).append(q)
        else:
            try:
                poner(brief, q["path"], revisar(q, v))
            except ValueError as e:
                errores.append(f"{qid} ({q['label']}): {e}")
    if errores:
        print("No se escribió nada. Respuestas con error:", *errores, sep="\n  ")
        sys.exit(2)
    if faltan_o and not a.parcial:
        print("No se escribió nada. Obligatorias sin responder (o márquelas Pendiente):",
              *[f"{q['id']} {q['label']}" for q in faltan_o], sep="\n  ")
        sys.exit(1)

    brief["_formulario"] = {"version": defs["version"], "aplicado": date.today().isoformat(), **meta}
    if notas:
        brief["_notas"] = {k: notas[k] for k in notas if k in preguntas}
    carpeta = Path(a.salida) if a.salida else Path(a.answers).resolve().parent
    carpeta.mkdir(parents=True, exist_ok=True)
    (carpeta / "project-brief.json").write_text(json.dumps(brief, ensure_ascii=False, indent=1), encoding="utf-8")

    def lista(titulo, qs, texto):
        if not qs:
            return []
        out = [f"## {titulo}", "", texto, ""]
        out += [f"- {q['id']} · {q['label']}" + (f" — nota: {notas[q['id']]}" if q["id"] in notas else "") for q in qs]
        return out + [""]

    md = [f"# Supuestos abiertos del formulario de inicio", "", f"Aplicado el {date.today().isoformat()}.", ""]
    md += lista("Obligatorias sin dato (bloquean la entrega)", faltan_o, "Hay que completarlas antes de emitir.")
    md += lista("Pendientes", pendientes,
                "El harness adopta un supuesto del lado seguro, lo marca en los resultados y lo informa al entregar.")
    md += lista("Recomendadas sin responder", faltan_r, "Igual que las pendientes: supuesto del lado seguro, informado.")
    md += lista("Al criterio del harness", harness, "Se usa el valor por defecto del harness; cambiarlo es editar "
                "project-brief.json y volver a correr la cadena.")
    (carpeta / "supuestos-abiertos.md").write_text("\n".join(md), encoding="utf-8")

    print(f"project-brief.json y supuestos-abiertos.md en {carpeta}")
    print(f"  respondidas {len(preguntas) - len(pendientes) - len(harness) - len(faltan_o) - len(faltan_r)}, "
          f"pendientes {len(pendientes)}, criterio del harness {len(harness)}, "
          f"recomendadas vacías {len(faltan_r)}, obligatorias vacías {len(faltan_o)}")


if __name__ == "__main__":
    main()
