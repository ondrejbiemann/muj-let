# Skutečné obrysy terminálů, hangárů a odbavovacích ploch z OpenStreetMap do 3D letiště (app/real/*.json).
# Původní budovy byly jen odhad podle polohy stání. Dráhy, pojížděčky a stání zůstávají.
# Použití z kořene projektu: python data/letiste3d/osm.py PRG VIE ...   (zpět: python data/letiste3d/osm.py --zpet PRG)
import sys,os,re,json,math,time,urllib.request,urllib.parse
from shapely.geometry import Polygon,LineString,Point,MultiPolygon
from shapely.ops import unary_union,polygonize,substring
NS=40;h=lambda k:sum((i*7+1)*ord(c) for i,c in enumerate(k));SOUB=lambda k:f'app/real/{h(k)%NS}.json'
SLO='data/letiste3d/'
def stahni(k,la,lo,r,vse=False):
    p=f'{SLO}osm/{k}{"-vse" if vse else ""}.json'
    if os.path.exists(p): return json.load(open(p,encoding='utf-8'))
    q=f'[out:json][timeout:90];(way["aeroway"~"^(terminal|apron|hangar)$"](around:{r},{la},{lo});relation["aeroway"~"^(terminal|apron)$"](around:{r},{la},{lo});way["building"~"^(terminal|hangar)$"](around:{r},{la},{lo});relation["building"="terminal"](around:{r},{la},{lo});'+(f'way["aeroway"~"^(taxiway|taxilane|parking_position)$"](around:{r},{la},{lo});node["aeroway"="parking_position"](around:{r},{la},{lo});' if vse else '')+');out body geom;'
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
    if not os.path.exists(z): json.dump({x:a.get(x) for x in('bu','pa','pb','st','uz','hr','sa')},open(z,'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
    puv=json.load(open(z,encoding='utf-8'));a.update({x:v for x,v in puv.items() if v is not None});[a.pop(x,None) for x,v in puv.items() if v is None]
    if zpet:
        a.pop('osm',None);json.dump(D,open(f,'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'));print(k,'vráceno');return
    # --cele: i letiště se skutečnými stáními se zkusí postavit celé z OSM (síť čar tam bývá úplnější); když to nevyjde, zůstane u budov a ploch
    if a.get('sa') or '--cele' in sys.argv:
        if cele(k,a,D,f,puv) or a.get('sa'): return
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
def uloz(D,f): json.dump(D,open(f,'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
def cele(k,a,D,f,puv):
    """Letiště, které mělo jen vymyšlenou řadu stání: stání, pojížděčky, plochy i budovy z OSM. Dráhy zůstávají."""
    la0,lo0=a['z'];kx=111320*math.cos(math.radians(la0));ky=110950;P=lambda la,lo:((lo-lo0)*kx,(la-la0)*ky)
    R=round(min(6000,max(math.hypot(*b) for r in a['dr'] for b in(r[:2],r[2:4]))+2200))
    d=stahni(k,la0,lo0,R,True)
    if d is None: print(k,'OSM se nepodařilo stáhnout');return
    def zpet(proc): a.update({x:v for x,v in puv.items() if v is not None});[a.pop(x,None) for x,v in puv.items() if v is None];a.pop('osm',None);uloz(D,f);print(k,proc+', nechávám původní odhad')
    G=lambda e:[P(q['lat'],q['lon']) for q in e.get('geometry',[])]
    def tvar(e):
        if e['type']=='way':
            g=G(e);return Polygon(g).buffer(0) if len(g)>3 and g[0]==g[-1] else None
        L=lambda ro:[LineString([P(q['lat'],q['lon']) for q in m['geometry']]) for m in e.get('members',[]) if m['type']=='way' and m.get('geometry') and len(m['geometry'])>1 and (m.get('role') or 'outer') in ro]
        o=L(('outer','outline'));i=L(('inner',))
        if not o: return None
        p=unary_union(list(polygonize(unary_union(o))));return p.difference(unary_union(list(polygonize(unary_union(i))))) if i else p
    RL=[LineString([r[:2],r[2:4]]) for r in a['dr']];RU=unary_union([l.buffer(r[4]/2+14,cap_style=2) for l,r in zip(RL,a['dr'])])
    T=[];H=[];A=[];TX=[];PW=[];PN=[]
    for e in d['elements']:
        t=e.get('tags',{});w=t.get('aeroway')
        def vyska(vych):
            try: return float(str(t.get('height','')).replace(',','.').split()[0])
            except Exception: pass
            try: return float(t['building:levels'])*4.5+3
            except Exception: return vych
        if e['type']=='node':
            if w=='parking_position' and not re.search(r'pad|de-?ic',t.get('ref','')+' '+t.get('name',''),re.I): PN.append((P(e['lat'],e['lon']),t.get('ref','')))
            continue
        if w in('taxiway','taxilane') and e['type']=='way':
            g=G(e)
            if len(g)>1 and not(len(g)>3 and g[0]==g[-1] and t.get('area')=='yes'): TX.append(g)
            continue
        if w=='parking_position' and e['type']=='way':
            g=G(e)
            if len(g)>1 and not re.search(r'pad|de-?ic',t.get('ref','')+' '+t.get('name','')+' '+t.get('description',''),re.I): PW.append((g,t.get('ref','')))  # odmrazovací plochy nejsou stání
            continue
        g=tvar(e)
        if g is None or g.is_empty: continue
        if w=='apron': A.append(g)
        elif w=='terminal' or t.get('building')=='terminal': T.append((g,min(38,max(8,vyska(14)))))
        elif w=='hangar' or t.get('building')=='hangar': H.append((g,min(30,max(7,vyska(12)))))
    if not TX or len(PW)+len(PN)<3: return zpet(f'v OSM je málo podkladů (pojížděček {len(TX)}, stání {len(PW)+len(PN)})')
    # graf pojížděček: uzly = body cest, společné body se spojí
    K=lambda p:(round(p[0],1),round(p[1],1));poc={}
    for g in TX:
        for i,p in enumerate(g): poc[K(p)]=poc.get(K(p),0)+(2 if i in(0,len(g)-1) else 1)
    uz=[];ix={};hr=set()
    def uzel(p):
        q=K(p)
        if q not in ix: ix[q]=len(uz);uz.append([round(p[0]),round(p[1])])
        return ix[q]
    for g in TX:
        kus=[g[0]]
        for i,p in enumerate(g[1:],1):
            kus.append(p)
            if poc[K(p)]>1 or i==len(g)-1:
                if len(kus)>1:
                    c=list(LineString(kus).simplify(2.2).coords)
                    for p1,p2 in zip(c,c[1:]):
                        i1,i2=uzel(p1),uzel(p2)
                        if i1!=i2: hr.add((min(i1,i2),max(i1,i2)))
                kus=[p]
    if not uz: return zpet('pojížděčky nejdou složit')
    TER=unary_union([t[0] for t in T]) if T else Polygon()
    # stání: konec čáry, který nenavazuje na pojížděčku, je místo pro příď
    S=[]
    def nej(p,vyl=None):
        b=None
        for i,q in enumerate(uz):
            dd=math.hypot(q[0]-p[0],q[1]-p[1])
            if(b is None or dd<b[0]) and i!=vyl: b=(dd,i)
        return b
    for g,ref in PW:
        a0_,b0_=K(g[0]) in ix,K(g[-1]) in ix
        if a0_ and not b0_: pass
        elif b0_ and not a0_: g=g[::-1]
        elif not TER.is_empty and Point(g[0]).distance(TER)<Point(g[-1]).distance(TER): g=g[::-1]
        # průjezdné stání (čára napojená na obou koncích): letadlo stojí kousek za začátkem, ne až na druhém konci
        if a0_ and b0_ and LineString(g).length>95: g=list(substring(LineString(g),0,75).coords)
        nos=g[-1];pred=g[-2];S.append([nos,math.atan2(nos[0]-pred[0],nos[1]-pred[1]),ref,g[0]])
    for p,ref in PN:
        if any(math.dist(p,s[0])<18 for s in S): continue
        n=nej(p)
        if not n or n[0]>140: continue
        q=uz[n[1]];h=math.atan2(p[0]-q[0],p[1]-q[1])
        if not TER.is_empty and Point(p).distance(TER)<70:
            c=TER.exterior.interpolate(TER.exterior.project(Point(p))) if TER.geom_type=='Polygon' else min((g.exterior.interpolate(g.exterior.project(Point(p))) for g in TER.geoms),key=lambda c:c.distance(Point(p)))
            if c.distance(Point(p))>3: h=math.atan2(c.x-p[0],c.y-p[1])
        S.append([p,h,ref,None])
    if len(S)<3: return zpet('v OSM je málo stání')
    st=[];hrS=[]
    for i,(nos,h,ref,zac) in enumerate(S):
        ds=sorted(math.dist(nos,s[0]) for j,s in enumerate(S) if j!=i);r=round(min(30,max(14,ds[0]/2))) if ds and ds[0]<120 else 22
        celo=r*.72+11 if r>=26 else r*.95+6;c=(nos[0]-math.sin(h)*(celo-6),nos[1]-math.cos(h)*(celo-6))
        st.append([round(c[0]),round(c[1]),round(math.degrees(h))%360,r,0,str(ref)[:5]])
        n=nej(zac if zac else c)
        if n and n[0]<(60 if zac else 160): hrS.append((i,n[1]))
    ns=len(st);HR=[(i,ns+j) for i,j in hrS]+[(ns+i,ns+j) for i,j in sorted(hr)]
    # zůstane jen část spojená s hlavní dráhou
    N=[s[:2] for s in st]+uz;so={}
    for i,j in HR: so.setdefault(i,[]).append(j);so.setdefault(j,[]).append(i)
    start=[i for i in range(ns,len(N)) if RL[0].distance(Point(N[i]))<26]
    if not start: return zpet('pojížděčky v OSM nenavazují na dráhu')
    vid=set(start);fr=list(start)
    while fr:
        i=fr.pop()
        for j in so.get(i,[]):
            if j not in vid: vid.add(j);fr.append(j)
    zs=[i for i in range(ns) if i in vid]
    if len(zs)<3: return zpet('stání v OSM nenavazují na pojížděčky')
    pre={};st2=[];uz2=[]
    for i in zs: pre[i]=len(st2);st2.append(st[i])
    for i in range(ns,len(N)):
        if i in vid: pre[i]=len(st2)+len(uz2);uz2.append(N[i])
    for i in range(ns,len(N)):
        if i in vid: pre[i]=len(st2)+[j for j in range(ns,len(N)) if j in vid].index(i) if False else pre[i]
    HR2=[(pre[i],pre[j]) for i,j in HR if i in pre and j in pre]
    # budovy
    bu=[];vse=Polygon()
    for g,vy,je_t in [(g,vy,True) for g,vy in sorted(T,key=lambda x:-x[0].area)]+[(g,vy,False) for g,vy in sorted(H,key=lambda x:-x[0].area)]:
        g=g.difference(vse.buffer(.3)).difference(RU)
        for p in polys(g,120 if je_t else 250):
            p=Polygon(p.exterior).simplify(1.2)
            if p.geom_type!='Polygon' or p.area<100 or len(p.exterior.coords)<4: continue
            if not p.exterior.is_ccw: p=Polygon(list(p.exterior.coords)[::-1])
            bu.append([round(vy),(1 if vy>=17 else 0) if je_t else 3]+kruh(p.exterior.coords,1));vse=vse.union(p)
    vb=sum(1 for s in st2 if vse.contains(Point(s[0],s[1])))
    if vb>max(3,len(st2)*.08): return zpet(f'stání nesedí k budovám ({vb} z {len(st2)} uvnitř)')
    # plochy
    def ven(g,mi):
        o=[]
        for p in polys(g,mi):
            p=p.simplify(1.5)
            if p.geom_type!='Polygon' or p.area<mi: continue
            o.append([kruh(p.exterior.coords)]+[kruh(q.coords) for q in p.interiors if Polygon(q).area>150])
        return o
    # dlažba: pruhy kolem pojezdových čar a plocha kolem stání, s rezervou na couvání a zaoblené zatáčky
    N2=[s[:2] for s in st2]+uz2;sir=13 if a['dr'][0][4]>=40 else 9
    taxi=unary_union([LineString([N2[i],N2[j]]).buffer(sir,resolution=2,join_style=1) for i,j in HR2 if N2[i]!=N2[j]])
    # letiště, které už mělo skutečná stání, si nechá i svou původní dlažbu (bývá širší než pruhy kolem čar)
    def plochy(S): return unary_union([Polygon([(r[i],r[i+1]) for i in range(0,len(r),2)],[[(q[i],q[i+1]) for i in range(0,len(q),2)] for q in p[1:]]).buffer(0) for p in S for r in [p[0]]]) if S else Polygon()
    stA,stB=(Polygon(),Polygon()) if puv.get('sa') else (plochy(puv.get('pa')),plochy(puv.get('pb')))
    sta=unary_union([Point(s[0],s[1]).buffer(s[3]+30,resolution=2) for s in st2]);AP=unary_union(A+[sta,stB]).buffer(0)
    pl=unary_union([taxi,AP,stA]).buffer(9,resolution=1,join_style=2).buffer(-9,resolution=1,join_style=2).difference(vse.buffer(-1))
    pb=pl.intersection(AP.buffer(4)).difference(RU.buffer(6)).buffer(-1).buffer(1);pa=pl.difference(pb.buffer(-.5))
    a.update(st=st2,uz=[c for q in uz2 for c in q],hr=[c for q in HR2 for c in q],bu=bu,pa=ven(pa,60),pb=ven(pb,200),osm=2);a.pop('sa',None)
    uloz(D,f);print(k,'CELÉ z OSM: stání',len(st2),'uzlů',len(uz2),'hran',len(HR2),'budov',len(bu),'ploch',len(A),'| uvnitř budovy',vb)
    return True
if __name__=='__main__':
    zp='--zpet' in sys.argv
    for k in [x for x in sys.argv[1:] if not x.startswith('--')]: udelej(k.upper(),zp)
