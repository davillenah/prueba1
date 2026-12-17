import glob,re,collections,ezdxf,hashlib
for f in sorted(glob.glob('*.dxf')):
    d=ezdxf.readfile(f); c=collections.Counter(); other=set()
    def walk(ents):
        for e in ents:
            if e.dxftype() in('TEXT','MTEXT'):
                t=' '.join((e.dxf.text if e.dxftype()=='TEXT' else e.plain_text()).split())
                m=re.findall(r'(RXYQ\d+T?H?Y1|FX[A-Z]Q\d+\w*)',t)
                for x in m: c[x]+=1
                if re.search(r'CDM|Project|Proyect|Ref|Out \d|UI',t): other.add(t[:50])
            elif e.dxftype()=='INSERT':
                for a in e.attribs:
                    t=a.dxf.text
                    for x in re.findall(r'(RXYQ\d+T?H?Y1|FX[A-Z]Q\d+\w*)',t): c[x]+=1
                    if re.search(r'CDM|Out \d|UI',t): other.add(t[:50])
    walk(d.modelspace())
    print('==',f, hashlib.md5(open(f,'rb').read()).hexdigest()[:8], dict(c)); print('    ',sorted(other)[:25])
