import sys,ezdxf,collections
from ezdxf import bbox
from ezdxf.addons import Importer
B='C:/Users/Daniel A Villena H/Documents/291-harnesses/00-projects/es-ford-cdm-logistica-hvac/02_planos/'
SRC='mpl2/mpl.dxf'
OFF_EXACT={"10-EJES","GRILLA GRAL","GRILLA-EDIFICIOS","FUELLE","flujoventilacion"}
def is_off(n): return n in OFF_EXACT or n.startswith("AA_Mangas") or n.upper().startswith("EJE")
def is_el(n): return n.startswith(("ES-E-","TPR(","E-"))
TXT={"TEXT","MTEXT","DIMENSION","MULTILEADER","MLEADER","ATTDEF"}
for name,keepT in (('BASE-PLANTA',False),('BASE-TECHO',True)):
    old=ezdxf.readfile(B+name+'.dxf')
    d=ezdxf.readfile(SRC); m=d.modelspace()
    for e in list(m):
        try: b=bbox.extents([e]); cx=b.center.x if b.has_data else None
        except Exception: cx=None
        if cx is None or (cx>=7000)!=keepT: m.delete_entity(e)
    for L,c,on in (('X-BASE-CAPA-0',8,True),('X-TEXTO-BASE-OCULTO',8,False)):
        if not d.layers.has_entry(L): d.layers.add(L,color=c)
        if not on: d.layers.get(L).off()
    nt=n0=0
    for e in m:
        if e.dxftype() in TXT: e.dxf.layer='X-TEXTO-BASE-OCULTO'; nt+=1
        elif e.dxf.layer=='0': e.dxf.layer='X-BASE-CAPA-0'; n0+=1
        if e.dxftype()=='INSERT':
            for a in e.attribs: a.dxf.layer='X-TEXTO-BASE-OCULTO'; nt+=1
        if not is_el(e.dxf.layer):
            if e.dxf.hasattr('true_color'): e.dxf.discard('true_color')
            if e.dxf.get('color',256) not in (0,256): e.dxf.color=256
    for b_ in d.blocks:
        if b_.name.lower().startswith(('*model','*paper')): continue
        for e in b_:
            if e.dxf.layer=='0' or is_el(e.dxf.layer): continue
            if e.dxf.hasattr('true_color'): e.dxf.discard('true_color')
            if e.dxf.get('color',256) not in (0,256): e.dxf.color=256
    oldL={l.dxf.name:l for l in old.layers}
    for ly in d.layers:
        n=ly.dxf.name
        if n in oldL:
            o=oldL[n]; ly.color=abs(o.dxf.color); 
            if o.is_on(): ly.on() 
            else: ly.off()
            ly.dxf.discard('true_color')
        else:
            if is_off(n): ly.off()
            if not is_el(n): ly.color=8; ly.dxf.discard('true_color')
    pass
    out='mpl2/'+name+'.dxf'; d.saveas(out)
    print(name,'entidades',len(m),'textos ocultos',nt,'capa0->X',n0,'layouts',[l.name for l in d.layouts])
