import re,json,math,ezdxf
from ezdxf.fonts import fonts
font=fonts.make_font("arial.ttf",1.0); H=0.4
src=ezdxf.readfile('mpl2/mpl.dxf').modelspace()
MOD=[];SYS=[]
for e in src.query('TEXT'):
    t=e.dxf.text.strip(); p=e.dxf.insert
    if p.x>7000 and re.fullmatch(r'RXYQ\d+TY1',t): MOD.append((p.x,p.y))
    if p.x>7000 and re.fullmatch(r'RXYQ\d+THY1',t): SYS.append((t,p.x,p.y))
def sysrect(x,y):
    ms=sorted([m for m in MOD if abs(m[1]-(y-0.1))<0.3 and abs(m[0]-x)<2.2],key=lambda m:abs(m[0]-x))[:3]
    xs=[m[0] for m in ms]; yy=ms[0][1]
    return (min(xs)-0.35,yy-1.0,max(xs)+0.95,yy+0.15)
def near(x,y): return min(SYS,key=lambda s:math.hypot(s[1]-x,s[2]-y))
G=[ # file, color, tm text, dwg note, terrace system label points, plant boxes
 ("CDM_HVAC_A5-B7",1,"TM: 3 x RXYQ50THY1 + 6 FXVQ500NY16","DWG: faltan 1 UE (3 modulos) y 2 UI",[(7116.7,-1858.8),(7116.7,-1856.6)],[(6611.93,-1872.14,6614.43,-1865.2)]),
 ("CDM_HVAC_H7-J9",3,"TM: 3 x RXYQ50THY1 + 6 FXVQ500NY16","DWG: coincide",[(7213.7,-1828.3),(7217.6,-1828.3),(7217.6,-1825.5)],[(6719.54,-1842.9,6724.02,-1832.94)]),
 ("CDM_HVAC_G15-J15,5",5,"TM: 2 x RXYQ46THY1 + 4 FXVQ500NY16","DWG: coincide (solo grupo derecho J/14,4)",[(7218.5,-1760.6),(7218.5,-1758.4)],[(6721.18,-1754.89,6724.02,-1746.77)]),
 ("POR DETERMINAR (E14,2)",8,"Sin archivo TM: 2 sistemas y 4 UI en DWG","",[(7187.7,-1760.6),(7187.7,-1758.4)],[(6667.92,-1755.85,6675.92,-1753.35)]),
 ("CDM_HVAC_A11",30,"TM: RXYQ50THY1 + RXYQ26THY1 + 3 FXVQ500NY16","DWG: faltan 1 UI y el RXYQ26THY1 (3 modulos)",[(7121.6,-1769.3)],[(6611.83,-1785.54,6614.33,-1777.46)]),
 ("CDM_HVAC_A12-B12,5",6,"TM: 3 x RXYQ46THY1 + 6 FXVQ500NY16","4 UI en A/11,6 y 2 UI en A/10,8; 1 de las 4 UE es de A9,5-B10,5",[(7123.6,-1799.0),(7123.7,-1796.5),(7127.6,-1799.0),(7127.7,-1796.5)],[(6611.83,-1797.66,6614.33,-1789.58),(6611.83,-1806.8,6614.53,-1801.99)]),
 ("CDM_HVAC_A9,5-B10,5 (archivo xCDM_...)",22,"TM: 3 x RXYQ46THY1 + 6 FXVQ500NY16","4 UI en A/10,0 y 2 UI en A/10,8",[(7129.7,-1818.0),(7133.7,-1818.0)],[(6611.83,-1820.58,6614.53,-1812.76),(6611.83,-1810.07,6614.53,-1806.8)]),
 ("CDM-HVAC_Cortina_de_Aire",4,"TM (dxf _C, 04-12): RXYQ24THY1 + 2 FXMQ250PVM","DWG: coincide",[(7218.7,-1787.2)],[(6721.3,-1780.6,6723.3,-1777.2)]),
 ("POR DETERMINAR (F12,2)",8,"Sin archivo TM: 3 sistemas y 6 UI en DWG","",[(7182.6,-1787.4),(7186.6,-1787.4),(7188.0,-1789.7)],[(6681.92,-1786.9,6689.92,-1783.35)]),
 ("POR DETERMINAR (H11)",8,"Sin archivo TM: 3 sistemas y 6 UI en DWG","",[(7194.2,-1798.4),(7198.2,-1798.4),(7197.8,-1795.9)],[(6701.92,-1804.2,6709.92,-1800.84)]),
]
def newdoc():
    d=ezdxf.new("R2018",units=6); d.styles.add("ARIAL",font="arial.ttf"); return d
P=newdoc(); T=newdoc(); pm=P.modelspace(); tmm=T.modelspace()
def lay(d,n,c):
    if not d.layers.has_entry(n): d.layers.add(n,color=c,lineweight=50)
def rect(msp,r,L,pad=0,hatch=True):
    x0,y0,x1,y1=r[0]-pad,r[1]-pad,r[2]+pad,r[3]+pad
    msp.add_lwpolyline([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],close=True,dxfattribs={"layer":L,"const_width":0.15})
    if hatch:
        h=msp.add_hatch(dxfattribs={"layer":L}); h.paths.add_polyline_path([(x0,y0),(x1,y0),(x1,y1),(x0,y1)]); h.transparency=0.5
def label(msp,x,y,lines,L,anchor):
    w=max(font.text_width(s)*(H*1.25 if i==0 else H) for i,s in enumerate(lines))+0.4
    h=H*1.25+ (len(lines)-1)*(H+0.2)+0.5
    bx,by=x,y
    msp.add_lwpolyline([(bx,by),(bx+w,by),(bx+w,by+h),(bx,by+h)],close=True,dxfattribs={"layer":L,"const_width":0.06})
    yy=by+h-0.2-H*1.25
    for i,s in enumerate(lines):
        msp.add_text(s,dxfattribs={"layer":L,"style":"ARIAL","height":H*1.25 if i==0 else H}).set_placement((bx+0.2,yy))
        yy-= (H+0.2)
    if anchor: msp.add_line(anchor,(bx, by+h/2) if anchor[0]<bx else (bx+w,by+h/2),dxfattribs={"layer":L})
    return w,h
rows=[]
PL={'CDM_HVAC_H7-J9':(6690,-1848),'CDM_HVAC_A9,5-B10,5 (archivo xCDM_...)':(6620,-1825),'CDM_HVAC_A12-B12,5':(6620,-1800),'POR DETERMINAR (F12,2)':(6672.5,-1779)}
for f,c,tm,note,sl,pb in G:
    L="TM-"+re.sub(r'[^A-Za-z0-9,_-]+','_',f)[:40]; lay(P,L,c); lay(T,L,c)
    rs=[]
    for (x,y) in sl:
        s=near(x,y); r=sysrect(s[1],s[2]); rs.append(r); rect(tmm,r,L)
    lines=[f,tm]+([note] if note else [])
    # terrace label: above-left of the group
    gx0=min(r[0] for r in rs); gy1=max(r[3] for r in rs); gx1=max(r[2] for r in rs)
    tx=gx0-12 if gx1>7200 else gx1+2
    label(tmm,tx,gy1+1.0,lines,L,(gx0 if tx<gx0 else gx1,gy1))
    for b in pb: rect(pm,b,L,pad=0.4)
    ui=sum(1 for _ in pb)
    bx0=min(b[0] for b in pb); by1=max(b[3] for b in pb); bx1=max(b[2] for b in pb)
    lx,ly=PL.get(f,(bx1+3 if bx0<6650 else bx0-16,by1-1.5))
    w,h=label(pm,lx,ly,[f,tm]+([note] if note else []),L,None)
    for b in pb:
        cx=(b[0]+b[2])/2; cy=(b[1]+b[3])/2
        ex=lx if cx<lx else lx+w
        px=b[2]+0.4 if cx<ex else b[0]-0.4
        pm.add_line((ex,ly+h/2),(px,cy),dxfattribs={"layer":L})
    rows.append({"archivo_tm":f,"color_aci":c,"capa":L,"tm":tm,"nota":note,"sistemas_dwg":len(sl),"plataformas":pb})
OUT='C:/Users/Daniel A Villena H/Documents/291-harnesses/00-projects/es-ford-cdm-logistica-hvac/'
P.saveas('mpl2/PTA-SISTEMAS-TM.dxf'); T.saveas('mpl2/PTA-SISTEMAS-TM-TERRAZA.dxf')
json.dump({"nota":"Colores por archivo TM para revisar la organización. Fuente: DWG TM del 16-12 y archivos .xml de TM.","grupos":rows},open('mpl2/sistemas-tm.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('ok',len(rows))
