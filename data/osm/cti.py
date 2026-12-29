import sys,json,collections
import xml.etree.ElementTree as ET
def nacti(p):
    N={};W={};R={};b=None
    for e,x in ET.iterparse(p):
        if x.tag=='bounds': b=x.attrib
        if x.tag not in('node','way','relation'): continue
        t={k.get('k'):k.get('v') for k in x.findall('tag')}
        if x.tag=='node': N[x.get('id')]=(float(x.get('lat')),float(x.get('lon')),t)
        elif x.tag=='way': W[x.get('id')]=([n.get('ref') for n in x.findall('nd')],t)
        else: R[x.get('id')]=([(m.get('type'),m.get('ref'),m.get('role')) for m in x.findall('member')],t)
        x.clear()
    return N,W,R,b
if __name__=='__main__':
    for p in sys.argv[1:]:
        N,W,R,b=nacti(p);print('=====',p[-14:],b and {k:b[k] for k in('minlat','minlon','maxlat','maxlon')},len(N),len(W),len(R))
        for nm,S in(('node',[(k,v[2]) for k,v in N.items() if v[2]]),('way',[(k,v[1]) for k,v in W.items()]),('rel',[(k,v[1]) for k,v in R.items()])):
            c=collections.Counter()
            for k,t in S:
                for key in('aeroway','indoor','shop','amenity','entrance','highway','railway','building','building:part','barrier','door','airport','room','tourism'):
                    if key in t: c[key+'='+t[key]]+=1
                if 'level' in t: c['*level='+t['level']]+=1
            print(nm,len(S),dict(c.most_common(70)))
