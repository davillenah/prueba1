"""Text boxes of our plan files and the pairs that overlap (same sheet)."""
import ezdxf, sys, json
from ezdxf import bbox
from ezdxf.fonts import fonts
P=sys.argv[1]
GROUPS={"planta":["PTA-BANDEJAS","PTA-CANALIZACIONES","PTA-TABLEROS"],"terraza":["PTA-TERRAZA"]}
def boxes(f):
    d=ezdxf.readfile(f"{P}/{f}.dxf"); out=[]
    cache=bbox.Cache()
    for e in d.modelspace().query("TEXT MTEXT"):
        b=bbox.extents([e],cache=cache)
        if not b.has_data: continue
        t=e.dxf.text if e.dxftype()=="TEXT" else e.plain_text()
        out.append(dict(file=f,handle=e.dxf.handle,text=t,x0=b.extmin.x,y0=b.extmin.y,x1=b.extmax.x,y1=b.extmax.y))
    return out
res={}
for g,files in GROUPS.items():
    B=[b for f in files for b in boxes(f)]
    pairs=[]
    for i in range(len(B)):
        for j in range(i+1,len(B)):
            a,b=B[i],B[j]
            ox=min(a["x1"],b["x1"])-max(a["x0"],b["x0"]); oy=min(a["y1"],b["y1"])-max(a["y0"],b["y0"])
            if ox>0.02 and oy>0.02: pairs.append((a,b,round(ox,2),round(oy,2)))
    res[g]=dict(texts=len(B),pairs=[(a["file"][4:],a["handle"],a["text"][:40],b["file"][4:],b["handle"],b["text"][:40],ox,oy) for a,b,ox,oy in pairs])
    print(g,"textos",len(B),"pares encimados",len(pairs))
    for p in res[g]["pairs"]: print("  ",p)
json.dump(res,open(sys.argv[2],"w",encoding="utf-8"),ensure_ascii=False,indent=1)
