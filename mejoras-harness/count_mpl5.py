import sys, re, collections, ezdxf
d = ezdxf.readfile(sys.argv[1]); msp = d.modelspace()
T=[]
for e in msp.query("TEXT MTEXT"):
    t = e.dxf.text if e.dxftype()=="TEXT" else e.plain_text()
    T.append((e.dxf.insert.x,e.dxf.insert.y," ".join(t.split())))
def dedup(pts,tol):
    out=[]
    for p in pts:
        if all(abs(p[0]-q[0])>tol or abs(p[1]-q[1])>tol for q in out): out.append(p)
    return out
for pat in [r"^UI_\d+$", r"^Ind \d+$", r"^Out ?\d+$", r"^FXVQ500NY16$", r"^FXMQ250PVM$", r"^RXYQ(46|50|24)THY1$", r"^RXYQ(8|14|16|18)TY1$"]:
    pts=[x for x in T if re.match(pat,x[2])]
    print(pat, "raw",len(pts),"dedup0.3",len(dedup(pts,0.3)), collections.Counter(p[2] for p in pts).most_common(8))
# Ind texts positions
for x in T:
    if re.match(r"^(Ind|Out) ?\d+$",x[2]): print(round(x[0],1),round(x[1],1),x[2])
