"""Add the units missing from the data (E-092): 3 FXVQ500NY16 indoor units and UE-16 as RXYQ50THY1.

Positions read on 107-...-M-PL-001 (plan view, verified on rendered images).
"""
import json

PR = "C:/Users/Daniel A Villena H/Documents/291-harnesses/00-projects/es-ford-cdm-logistica-hvac/03_datos/"
SRC = "M-PL-001 planta (E-092): unidad presente en el plano y omitida en la identificación"

NEW = [  # id, board, original label, unit centre, drop start on the tray
    ("UI-44-FX", "TS-CDM-01", "UI_4", [6613.369, -1866.12], [6614.18, -1866.12]),
    ("UI-45-FX", "TS-CDM-02", "UI_3", [6721.04, -1841.5], [6723.77, -1841.5]),
    ("UI-46-FX", "TS-CDM-03", "UI_4", [6702.75, -1726.3], [6702.75, -1727.9]),
]


def load(n):
    return json.load(open(PR + n, encoding="utf-8"))


def save(n, o):
    json.dump(o, open(PR + n, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


idn = load("identificacion-ui.json")
tz = load("trazado-v2.json")
tb = load("tableros-TS-CDM.json")
al = load("alimentacion-ui.json")
ca = load("canalizaciones.json")
have = {u["id"] for u in idn}
for uid, board, lab, tgt, frm in NEW:
    if uid in have:
        continue
    idn.append({"id": uid, "board": board, "label_original": lab, "target": tgt, "fuente": SRC})
    t = tz["tableros"][board]
    ln = round(abs(frm[0] - tgt[0]) + abs(frm[1] - tgt[1]), 2)
    t["bajadas"].append({"unidad": uid, "desde": frm, "hasta": tgt, "largo_m": ln})
    t["largo_bajadas_m"] = round(sum(d["largo_m"] for d in t["bajadas"]), 2)
    next(b for b in tb["tableros"] if b["id"] == board)["interiores"].append(uid)
    al.append({"board": board, "unit": lab, "target": tgt, "fuente": SRC})
    print("agregada", uid, board, lab, "bajada", ln, "m")
for u in ca["exteriores"]:
    if u["unit"] == "EXT-16" and u["model"] != "RXYQ50THY1":
        u["model"] = "RXYQ50THY1"
        u["fuente"] = "M-PL-001 (E-092): texto de sistema RXYQ50THY1 Out 1; antes se había leído el texto de un módulo (RXYQ16TY1)"
        print("EXT-16 -> RXYQ50THY1")
for n, o in [("identificacion-ui.json", idn), ("trazado-v2.json", tz), ("tableros-TS-CDM.json", tb),
             ("alimentacion-ui.json", al), ("canalizaciones.json", ca)]:
    save(n, o)
print("interiores", len(idn), "| alimentacion-ui", len(al))
