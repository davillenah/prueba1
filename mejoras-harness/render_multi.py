"""render_multi.py out x0 y0 x1 y1 file1[@dx@dy] file2 ... : draw several dxf in one frame, texts included."""
import sys, ezdxf, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from ezdxf.addons.drawing import RenderContext, Frontend
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
from ezdxf import bbox
from ezdxf.math import Matrix44
from ezdxf.addons.drawing.config import Configuration, BackgroundPolicy
CFG=Configuration(background_policy=BackgroundPolicy.WHITE)
out=sys.argv[1]; x0,y0,x1,y1=map(float,sys.argv[2:6])
fig=plt.figure(figsize=(16,16*(y1-y0)/(x1-x0))); ax=fig.add_axes([0,0,1,1]); ax.set_facecolor("white")
for spec in sys.argv[6:]:
    f,*o=spec.split("@"); dx,dy=(float(o[0]),float(o[1])) if o else (0,0)
    d=ezdxf.readfile(f); keep=[]
    for l in d.layers:
        if abs(l.color)==7: l.color=250 if l.color>0 else -250
    for e in d.modelspace():
        if e.dxf.get('color')==7: e.dxf.color=250
    for e in d.modelspace():
        if not d.layers.has_entry(e.dxf.layer) or not d.layers.get(e.dxf.layer).is_on(): continue
        if e.dxftype() in ("TEXT","MTEXT"):
            p=e.dxf.insert
            if x0-10<p.x+dx<x1 and y0-3<p.y+dy<y1+3: keep.append(e)
            continue
        try: b=bbox.extents([e])
        except Exception: continue
        if b.has_data and b.extmax.x+dx>x0 and b.extmin.x+dx<x1 and b.extmax.y+dy>y0 and b.extmin.y+dy<y1 and b.size.x<200: keep.append(e)
    if dx or dy:
        for e in keep:
            try: e.transform(Matrix44.translate(dx,dy,0))
            except Exception: pass
    Frontend(RenderContext(d),MatplotlibBackend(ax),config=CFG).draw_entities(keep)
ax.set_xlim(x0,x1); ax.set_ylim(y0,y1); fig.savefig(out,dpi=120)
