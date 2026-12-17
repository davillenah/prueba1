import sys,glob,json,xml.etree.ElementTree as ET
ns={'ss':'urn:schemas-microsoft-com:office:spreadsheet'}
S='{urn:schemas-microsoft-com:office:spreadsheet}'
out={}
for f in sorted(glob.glob('*.xml')):
    t=ET.parse(f).getroot(); sy={}
    for ws in t.findall('ss:Worksheet',ns):
        name=ws.get(S+'Name')
        rows=[[(d.text or '').strip() for d in r.findall('.//ss:Data',ns)] for r in ws.findall('.//ss:Row',ns)]
        if name=='Indoor Unit Details':
            cur=None; mode=None
            for c in rows:
                if c and c[0].startswith('Out'): cur=c[0].split(' - ')[0]; sy.setdefault(cur,{'mods':[],'ui':{}})
                if len(c)>3 and c[2]=='PS': mode='e'; continue
                if len(c)>3 and c[2]=='FCU': mode='c'; continue
                if cur and len(c)>4 and c[1]=='' and c[2] and c[2] not in('°C','dBA'):
                    if mode=='c': sy[cur]['ui'][c[2]]={'model':c[3]}
                    elif mode=='e' and c[2] in sy[cur]['ui']: sy[cur]['ui'][c[2]].update(ps=c[4],mca=c[5])
        if name=='Outdoor Unit Details':
            cur=None; sec=0
            for c in rows:
                if c and c[0]=='Name': sec+=1; continue
                if sec==3:
                    if c and c[0].startswith('Out'): cur=c[0]; sy.setdefault(cur,{'mods':[],'ui':{}}); sy[cur]['model']=c[1]
                    elif cur and len(c)>3 and c[1].startswith('×'): sy[cur]['mods'].append((c[1][2:],float(c[3])))
    out[f]=sy
    for k,v in sy.items():
        mt=sum(m[1] for m in v['mods']); ui=sum(float(u.get('mca',0)) for u in v['ui'].values())
        print(f[:-4].ljust(26),k,v.get('model'),[m[1] for m in v['mods']],'=%.1f'%mt,'| UI',[(n,u['model'],u.get('ps'),u.get('mca')) for n,u in v['ui'].items()])
json.dump(out,open(sys.argv[1],'w'),indent=1,ensure_ascii=False)
