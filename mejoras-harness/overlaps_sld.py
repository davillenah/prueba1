import ezdxf, sys
from ezdxf import bbox
P=sys.argv[1]; tot=0
for b in ["01","02","03","04","05"]:
    d=ezdxf.readfile(f"{P}/UNIFILAR-TS-CDM-{b}.dxf"); ms=d.modelspace(); c=bbox.Cache(); B=[]
    for e in ms.query("TEXT"):
        x=bbox.extents([e],cache=c)
        if x.has_data: B.append((e.dxf.text,[x.extmin.x,x.extmin.y,x.extmax.x,x.extmax.y],None))
    for i in ms.query("INSERT"):
        if not i.dxf.name.startswith("291_E"): continue
        for a in i.attribs:
            if a.dxf.text:
                x=bbox.extents([a],cache=c)
                if x.has_data: B.append((a.dxf.tag+"="+a.dxf.text,[x.extmin.x,x.extmin.y,x.extmax.x,x.extmax.y],i.dxf.handle))
    pairs=[]
    for i in range(len(B)):
        for j in range(i+1,len(B)):
            p,q=B[i][1],B[j][1]
            if min(p[2],q[2])-max(p[0],q[0])>0.05 and min(p[3],q[3])-max(p[1],q[1])>0.05: pairs.append((B[i][0][:30],B[j][0][:30],[round(v) for v in p[:2]]))
    tot+=len(pairs); print(b,"textos",len(B),"encimados",len(pairs))
    for p in pairs[:12]: print("   ",p)
