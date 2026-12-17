import sys, re, math, json, ezdxf
d = ezdxf.readfile(sys.argv[1]); msp = d.modelspace()
ids=json.load(open(sys.argv[2],encoding="utf-8"))
print("ids",len(ids), "keys", list(ids[0]))
tg=[(u["id"],u["target"]) for u in ids]
tags=[(e.dxf.insert.x,e.dxf.insert.y,e.dxf.text.strip(),round(e.dxf.rotation)) for e in msp.query("TEXT") if re.match(r"^(UI_\d+|Ind \d+)$",e.dxf.text.strip())]
used=set()
for i,(x,y,t,r) in enumerate(tags):
    best=min(tg,key=lambda u:math.dist(u[1],(x,y)))
    dd=math.dist(best[1],(x,y))
    print(f"{t:6} rot{r:4} ({x:8.1f},{y:8.1f}) -> {best[0]} {dd:5.2f}{'  <-- SIN ASIGNAR' if dd>1.0 else ''}")
