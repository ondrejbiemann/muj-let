# Skutečné obrysy terminálů, hangárů a odbavovacích ploch z OpenStreetMap do 3D letiště (app/real/*.json).
# Původní budovy byly jen odhad podle polohy stání. Dráhy, pojížděčky a stání zůstávají.
# Použití z kořene projektu: python data/letiste3d/osm.py PRG VIE ...   (zpět: python data/letiste3d/osm.py --zpet PRG)
import sys,os,json,math,time,urllib.request,urllib.parse
from shapely.geometry import Polygon,LineString,Point,MultiPolygon
from shapely.ops import unary_union,polygonize
NS=40;h=lambda k:sum((i*7+1)*ord(c) for i,c in enumerate(k));SOUB=lambda k:f'app/real/{h(k)%NS}.json'
SLO='data/letiste3d/'
def stahni(k,la,lo,r):
    p=f'{SLO}osm/{k}.json'
    if os.path.exists(p): return json.load(open(p,encoding='utf-8'))
    q=f'[out:json][timeout:90];(way["aeroway"~"^(terminal|apron|hangar)$"](around:{r},{la},{lo});relation["aeroway"~"^(terminal|apron)$"](around:{r},{la},{lo});way["building"~"^(terminal|hangar)$"](around:{r},{la},{lo});relation["building"="terminal"](around:{r},{la},{lo}););out body geom;'
    for u in('https://overpass-api.de/api/interpreter','https://overpass.kumi.systems/api/interpreter'):
        for pokus in range(3):
            try:
                rq=urllib.request.Request(u,data=urllib.parse.urlencode({'data':q}).encode(),headers={'User-Agent':'airport-map-tool/1.0'})
                d=json.loads(urllib.request.urlopen(rq,timeout=120).read());open(p,'w',encoding='utf-8').write(json.dumps(d,ensure_ascii=False));return d
            except Exception as e: print('  ',k,'stahování se nepovedlo, zkouším znovu:',str(e)[:80]);time.sleep(8+pokus*10)
    return None
def polys(g,mi):
    return [p for p in(getattr(g,'geoms',None) or [g]) if p.geom_type=='Polygon' and p.area>=mi]
def kruh(c,des=0): 
    c=list(c)[:-1];return [round(v,des) if des else round(v) for x,y in c for v in(x,y)]
def udelej(k,zpet=False):
    f=SOUB(k);D=json.load(open(f,encoding='utf-8'));a=D.get(k)
    if not a: print(k,'neznám');return
    z=f'{SLO}puvodni/{k}.json'
    if not os.path.exists(z): json.dump({x:a.get(x) for x in('bu','pa','pb')},open(z,'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
    puv=json.load(open(z,encoding='utf-8'));a.update({x:v for x,v in puv.items() if v is not None})
    if zpet:
        a.pop('osm',None);json.dump(D,open(f,'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'));print(k,'vráceno');return
    if a.get('sa'): print(k,'má jen zjednodušené stání, obrysy z OSM by k němu neseděly, přeskakuji');return
    la0,lo0=a['z'];kx=111320*math.cos(math.radians(la0));ky=110950;P=lambda la,lo:((lo-lo0)*kx,(la-la0)*ky)
    body=[(r[0],r[1]) for r in a['dr']]+[(r[2],r[3]) for r in a['dr']]+[(s[0],s[1]) for s in a['st']];R=round(min(6500,max(math.hypot(*b) for b in body)+500))
    d=stahni(k,la0,lo0,R)
    if d is None: print(k,'OSM se nepodařilo stáhnout');return
    def tvar(e):
        if e['type']=='way':
            g=[P(q['lat'],q['lon']) for q in e.get('geometry',[])]
            return Polygon(g).buffer(0) if len(g)>3 and g[0]==g[-1] else None
        L=lambda ro:[LineString([P(q['lat'],q['lon']) for q in m['geometry']]) for m in e.get('members',[]) if m['type']=='way' and m.get('geometry') and len(m['geometry'])>1 and (m.get('role') or 'outer') in ro]
        o=L(('outer','outline'));i=L(('inner',))
        if not o: return None
        p=unary_union(list(polygonize(unary_union(o))));return p.difference(unary_union(list(polygonize(unary_union(i))))) if i else p
    RU=unary_union([LineString([r[:2],r[2:4]]).buffer(r[4]/2+14,cap_style=2) for r in a['dr']])
    T=[];H=[];A=[]
    for e in d['elements']:
        t=e.get('tags',{});g=tvar(e)
        if g is None or g.is_empty: continue
        def vyska(vych):
            try: return float(str(t.get('height','')).replace(',','.').split()[0])
            except Exception: pass
            try: return float(t['building:levels'])*4.5+3
            except Exception: return vych
        if t.get('aeroway')=='apron': A.append(g)
        elif t.get('aeroway')=='terminal' or t.get('building')=='terminal': T.append((g,min(38,max(8,vyska(14))),t.get('name','')))
        elif t.get('aeroway')=='hangar' or t.get('building')=='hangar': H.append((g,min(30,max(7,vyska(12)))))
    if not T: print(k,'v OSM není žádný terminál, nechávám původní odhad');return
    # budovy: větší dřív, překryvy se odečtou, střecha neumí díry (dvory se zakryjí)
    bu=[];vse=Polygon()
    for g,vy,_ in sorted(T,key=lambda x:-x[0].area)+[(g,vy,'') for g,vy in sorted(H,key=lambda x:-x[0].area)]:
        je_t=_!='' or any(g is x[0] for x in T)
        g=g.difference(vse.buffer(.3)).difference(RU)
        for p in polys(g,120 if je_t else 250):
            p=Polygon(p.exterior).simplify(1.2)
            if p.geom_type!='Polygon' or p.area<100 or len(p.exterior.coords)<4: continue
            if not p.exterior.is_ccw: p=Polygon(list(p.exterior.coords)[::-1])
            bu.append([round(vy),(1 if vy>=17 else 0) if je_t else 3]+kruh(p.exterior.coords,1));vse=vse.union(p)
    # plochy: světlý beton = skutečné odbavovací plochy, zbytek původní dlažby zůstane tmavý
    def plochy(S): return unary_union([Polygon([(r[i],r[i+1]) for i in range(0,len(r),2)],[[(q[i],q[i+1]) for i in range(0,len(q),2)] for q in p[1:]]).buffer(0) for p in S for r in [p[0]]]) if S else Polygon()
    def ven(g,mi):
        o=[]
        for p in polys(g,mi):
            p=p.simplify(1.5)
            if p.geom_type!='Polygon' or p.area<mi: continue
            o.append([kruh(p.exterior.coords)]+[kruh(q.coords) for q in p.interiors if Polygon(q).area>150])
        return o
    stare=plochy(a.get('pa')).union(plochy(a.get('pb')))
    if A:
        np_=unary_union(A+[plochy(a.get('pb'))]).buffer(0).difference(RU.buffer(20)).difference(vse.buffer(-1)).buffer(-1).buffer(1)
        a['pb']=ven(np_,200);a['pa']=ven(stare.difference(np_.buffer(-.5)),60)
    vb=sum(1 for s in a['st'] if vse.contains(Point(s[0],s[1])))
    if vb>max(3,len(a['st'])*.06):
        a.update({x:v for x,v in puv.items() if v is not None});a.pop('osm',None);json.dump(D,open(f,'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'));print(k,'stání nesedí ke skutečným budovám (',vb,'z',len(a['st']),'uvnitř budovy), nechávám původní odhad');return
    a['bu']=bu;a['osm']=1
    json.dump(D,open(f,'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
    vb=sum(1 for s in a['st'] if vse.contains(Point(s[0],s[1])))
    print(k,'terminálů',len(T),'hangárů',len(H),'ploch',len(A),'-> budov',len(bu),'bodů',sum(len(b)//2-1 for b in bu),'| stání uvnitř budovy:',vb,'z',len(a['st']))
if __name__=='__main__':
    zp='--zpet' in sys.argv
    for k in [x for x in sys.argv[1:] if not x.startswith('--')]: udelej(k.upper(),zp)
