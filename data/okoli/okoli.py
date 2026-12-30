# Okolí terminálu z OpenStreetMap: chodníky, východy z terminálu, zastávky, stanice a stanoviště taxi.
# Výsledek jsou čtyři soubory app/okoli/0.json až 3.json (letiště podle součtu kódu, decimetry od počátku, osa y na sever),
# podle kterých appka po příletu vede k dopravě. Jednotlivá letiště zůstávají v data/okoli/hotove, stažená data v data/okoli/stazeno.
#   python data/okoli/okoli.py LHR CDG       stáhne (jen jednou, pak bere uložené z data/okoli/stazeno) a vyrobí
#   python data/okoli/okoli.py --cile 30     totéž pro nejčastější cíle z Prahy a Vídně podle app/lety, které ještě chybí
#   python data/okoli/okoli.py --vse         znovu vyrobí všechna už stažená letiště, nic nestahuje
#   --znovu stáhne i to, co už je stažené; --obr SLOŽKA nakreslí ke každému letišti náhled s trasami (kontrola očima)
# Stahuje se z Overpass API jeden dotaz po druhém s pauzou. Nic se nedomýšlí: co v OSM není, v souboru není.
import sys,os,json,gzip,math,re,time,heapq,glob,collections,datetime,urllib.request,urllib.parse,urllib.error
from shapely.geometry import Polygon,LineString,Point,MultiPolygon,box
from shapely.ops import unary_union,polygonize
KOREN=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));ST=os.path.join(KOREN,'data','okoli','stazeno');HOT=os.path.join(KOREN,'data','okoli','hotove');VEN=os.path.join(KOREN,'app','okoli')
SRV=['https://overpass.private.coffee/api/interpreter','https://maps.mail.ru/osm/tools/overpass/api/interpreter','https://overpass.openstreetmap.fr/api/interpreter','https://overpass-api.de/api/interpreter'];UA={'User-Agent':'airport-map-tool/1.0'};PAUZA=6
# Ruční opravy: r = okraj kolem terminálů v metrech, bez = id budov, které terminál nejsou, plus = id budov, které terminál jsou a v OSM to nemají,
# jm = {id: název} tam, kde název v OSM chybí, start = {kód terminálu: (šířka, délka)} východ z příletové haly tam, kde v OSM není vchod
UPR={}
NE=re.compile(r'cargo|freight|fracht|náklad|general aviation|\bGAT?\b|\bVIP\b|business|private|privat|heli|milit|executive|\bFBO\b|aviation générale|aviación general|aviazione generale|aeroclub|hangar|geschäftsflieg|regierung|government|\bstate\b|estado|presiden|royal|\bhajj?\b',re.I)
PES={'footway','pedestrian','path','steps','corridor','platform'};SIL={'service','residential','unclassified','living_street','tertiary','tertiary_link'};KRES={'secondary','primary','trunk','motorway','secondary_link','primary_link','trunk_link','motorway_link'}
VAHA={0:1,1:1.7,2:1,3:2.2,4:1.6,5:1} # druh hrany: 0 chodník, 1 schody, 2 přechod, 3 silnice bez chodníku, 4 spojka vzduchem, 5 nástupiště; +8 pod střechou nebo v podchodu
def dotaz(q): # jeden dotaz, pak pauza; při odmítnutí (429, 504, 405) počká a zkusí to znovu, případně jinde
    for n in range(10):
        s=SRV[n%2] if n<6 else SRV[n-4]
        try:
            d=urllib.request.urlopen(urllib.request.Request(s,data=urllib.parse.urlencode({'data':q}).encode(),headers=UA),timeout=150).read();j=json.loads(d)
            if 'remark' in j and 'runtime error' in j['remark']: raise RuntimeError(j['remark'][:120])
            time.sleep(PAUZA);return j['elements']
        except urllib.error.HTTPError as e: print('   server',s[8:32],e.code,'čekám',8*(n+1),'s',flush=True);time.sleep(8*(n+1))
        except Exception as e: print('   chyba',s[8:32],str(e)[:90],'čekám',8*(n+1),'s',flush=True);time.sleep(8*(n+1))
    raise SystemExit('Overpass neodpovídá, zkus to později.')
def letiste():
    l=json.load(open(os.path.join(KOREN,'app','letiste.json'),encoding='utf8'));return {r[0]:r for r in l['letiste']}
def obrys(e): # mnohoúhelník z cesty nebo relace s geometrií
    g=lambda q:[(p['lon'],p['lat']) for p in q if p]
    if e['type']=='way': q=g(e.get('geometry',[]));return Polygon(q).buffer(0) if len(q)>3 and q[0]==q[-1] else None
    o=[LineString(g(m['geometry'])) for m in e.get('members',[]) if m['type']=='way' and m.get('role') in('outer','','outline') and len(m.get('geometry',[]))>1];i=[LineString(g(m['geometry'])) for m in e.get('members',[]) if m['type']=='way' and m.get('role')=='inner' and len(m.get('geometry',[]))>1]
    if not o: return None
    p=unary_union(list(polygonize(unary_union(o))));return p.difference(unary_union(list(polygonize(unary_union(i))))) if i else p
def jmeno(t): # jméno latinkou: kde je místní jméno jiným písmem, vezmu anglické
    n=(t.get('name') or t.get('loc_name') or '').strip()
    return n if re.search(r'[A-Za-zÀ-ž]',n) else (t.get('name:en') or t.get('int_name') or t.get('name:cs') or ('' if n else '') ).strip()
def terminaly(E,u,lat):
    k=math.cos(math.radians(lat));T=[]
    for e in E:
        t=e.get('tags',{});i=f"{e['type'][0]}{e['id']}"
        if t.get('aeroway')!='terminal' and i not in u.get('plus',()): continue
        p=obrys(e)
        if p is None or p.is_empty or i in u.get('bez',()): continue
        n=u.get('jm',{}).get(i) or jmeno(t);pl=p.area*111320*111320*k
        if NE.search(n+' '+t.get('description','')+' '+t.get('operator:type','')) or t.get('access') in('private','no') or t.get('military'): continue
        T.append(dict(i=i,n=n,p=p,pl=pl,ref=t.get('ref','')))
    if not T: return []
    m=max(x['pl'] for x in T);hl=max(T,key=lambda x:x['pl'])['p'] # malé budovy daleko od hlavního terminálu (staré haly, soukromé lety) vynechám
    return [x for x in T if x['pl']>=max(400,m*.03) and (x['pl']>=m*.2 or x['p'].distance(hl)*111320<1200)]
def stahni(a,znovu=False):
    f=os.path.join(ST,a+'.json.gz')
    if os.path.exists(f) and not znovu: return json.load(gzip.open(f,'rt',encoding='utf8'))
    L=letiste().get(a)
    if not L: raise SystemExit(f'{a}: letiště neznám')
    lat,lon=L[2],L[3];u=UPR.get(a,{});print(f'{a}: stahuju terminály');extra=''.join(f'{"way" if i[0]=="w" else "rel"}({i[1:]});' for i in u.get('plus',()))
    T=dotaz(f'[out:json][timeout:90];(way[aeroway=terminal](around:7000,{lat},{lon});rel[aeroway=terminal](around:7000,{lat},{lon});{extra});out geom;');S=terminaly(T,u,lat)
    if not S: json.dump(dict(kdy=str(datetime.date.today()),t=T,a=[]),gzip.open(f,'wt',encoding='utf8'));return dict(t=T,a=[])
    r=u.get('r',600);dy=r/111320;dx=dy/math.cos(math.radians(lat));B=[]
    for x in sorted(S,key=lambda x:-x['pl']): # výřezy kolem terminálů; co se překrývá, spojí se do jednoho
        w,s,e,n=x['p'].bounds;b=box(w-dx,s-dy,e+dx,n+dy);B=[q for q in B if not q.intersects(b)]+[unary_union([b]+[q for q in B if q.intersects(b)]).envelope]
    A={}
    for b in B:
        w,s,e,n=b.bounds;print(f'{a}: stahuju okolí {round((e-w)/dx*r)} × {round((n-s)/dy*r)} m')
        q=f'''[out:json][timeout:180][bbox:{s:.5f},{w:.5f},{n:.5f},{e:.5f}];
(way[highway~"^(footway|pedestrian|path|steps|corridor|platform|elevator|service|residential|unclassified|living_street|tertiary|secondary|primary|trunk|motorway|tertiary_link|secondary_link|primary_link|trunk_link|motorway_link)$"];
 way[railway~"^(platform|rail|subway|light_rail|tram|monorail)$"];way[public_transport=platform];way[building];rel[building];node[highway=bus_stop];nwr[public_transport~"^(platform|station|stop_position)$"];
 node[railway~"^(station|halt|tram_stop|subway_entrance|train_station_entrance|stop)$"];nwr[amenity~"^(taxi|ferry_terminal|bus_station)$"];node[entrance];node[highway~"^(elevator|crossing)$"];)->.a;
.a out geom;(rel(bn.a)[type=route];rel(bw.a)[type=route];rel(bn.a)[public_transport=stop_area];rel(bw.a)[public_transport=stop_area];);out body;'''
        for e_ in dotaz(q): A[(e_['type'],e_['id'])]=e_
    D=dict(kdy=str(datetime.date.today()),t=T,a=list(A.values()));os.makedirs(ST,exist_ok=True);json.dump(D,gzip.open(f,'wt',encoding='utf8'));return D
class Graf: # uzly s polohou v metrech, hrany (a, b, druh); umí připojit bod k nejbližší hraně a přemostit mezery v síti chodníků
    def __init__(s): s.xy=[];s.id={};s.E=[];s.lv={};s.mr=None;s.r=[]
    def uzel(s,k,p):
        if k not in s.id: s.id[k]=len(s.xy);s.xy.append(p);s.r.append(len(s.r))
        return s.id[k]
    def hrana(s,a,b,d,lv=''):
        if a==b: return
        s.E.append([a,b,d]);n=len(s.E)-1;s.lv[n]=lv;s.r[s.slozka(a)]=s.slozka(b)
        if s.mr is not None: s._dej(n)
    def _dej(s,n):
        (x1,y1),(x2,y2)=s.xy[s.E[n][0]],s.xy[s.E[n][1]]
        for cx in range(int(min(x1,x2)//30),int(max(x1,x2)//30)+1):
            for cy in range(int(min(y1,y2)//30),int(max(y1,y2)//30)+1): s.mr[(cx,cy)].append(n)
    def okoli(s,p,r): # hrany v dosahu: (vzdálenost, hrana, poloha na ní, bod)
        if s.mr is None:
            s.mr=collections.defaultdict(list)
            for n in range(len(s.E)): s._dej(n)
        K=set();c=int(r//30)+1
        for cx in range(int(p[0]//30)-c,int(p[0]//30)+c+1):
            for cy in range(int(p[1]//30)-c,int(p[1]//30)+c+1): K.update(s.mr.get((cx,cy),()))
        O=[]
        for n in K:
            i,j,d=s.E[n];(x1,y1),(x2,y2)=s.xy[i],s.xy[j];dx,dy=x2-x1,y2-y1;L=dx*dx+dy*dy;t=0 if not L else max(0,min(1,((p[0]-x1)*dx+(p[1]-y1)*dy)/L));q=(x1+dx*t,y1+dy*t);v=math.dist(p,q)
            if v<=r: O.append((v,n,t,q))
        return sorted(O)
    def naHrane(s,n,t,q): # uzel na hraně n v místě q; hrana zůstává, přibudou dvě poloviny
        i,j,d=s.E[n];L=math.dist(s.xy[i],s.xy[j])
        if t*L<1.5: return i
        if (1-t)*L<1.5: return j
        u=s.uzel(('d',len(s.xy)),q);lv=s.lv.get(n,'');s.E[n]=[i,u,d];s.hrana(u,j,d,lv);return u
    def pripoj(s,p,dosah=40,druhy=(0,2,5),lv=None,slozky=None): # vrátí uzel v místě p spojený spojkou s nejbližší hranou; slozky = do každé souvislé části sítě zvlášť
        O=[o for o in s.okoli(p,dosah) if s.E[o[1]][2]&7!=4];b=[]
        for kolo in (1,2,3):
            for o in O:
                d=s.E[o[1]][2]
                if (kolo==1 and (d&7 not in druhy or d&8)) or (kolo==2 and d&7 not in druhy) or (lv is not None and kolo<3 and s.lv.get(o[1],'') not in lv) or (kolo==3 and o[0]>dosah*.6): continue
                if slozky is None: b=[o];break
                k=slozky(s.E[o[1]][0])
                if all(slozky(s.E[x[1]][0])!=k for x in b): b.append(o)
            if b: break
        if not b: return None
        if b[0][0]<.7 and len(b)==1: return s.naHrane(*b[0][1:])
        w=s.uzel(('p',len(s.xy)),p)
        for v,n,t,q in b: s.hrana(w,s.naHrane(n,t,q),4)
        return w
    def slozka(s,x): # souvislá část sítě, do které uzel patří
        r=s.r
        while r[x]!=x: r[x]=r[r[x]];x=r[x]
        return x
    def premosti(s,dosah=14): # slepý konec chodníku, který končí pár metrů od jiné části sítě, s ní spojím spojkou
        f=s.slozka;st=collections.Counter(x for a,b,d in s.E for x in(a,b));n0=len(s.xy);poc=0
        for u in range(n0):
            if st[u]!=1: continue
            for v,n,t,q in s.okoli(s.xy[u],dosah):
                i,j,d=s.E[n]
                if d&7==4 or f(i)==f(u) or d&7==3 and v>8: continue
                s.hrana(u,s.naHrane(n,t,q),4);poc+=1;break
        return poc
    def soused(s):
        N=collections.defaultdict(list)
        for n,(a,b,d) in enumerate(s.E): L=math.dist(s.xy[a],s.xy[b]);N[a].append((b,L,d));N[b].append((a,L,d))
        return N
def dijkstra(N,Z): # Z: {uzel: počáteční cena}; vrátí ceny a předchůdce
    g=dict(Z);z={};H=[(c,u) for u,c in Z.items()];heapq.heapify(H);hot=set()
    while H:
        c,u=heapq.heappop(H)
        if u in hot: continue
        hot.add(u)
        for v,L,d in N[u]:
            n=c+L*VAHA[d&7]+(4 if d&7==4 else 0)
            if n<g.get(v,1e18): g[v]=n;z[v]=(u,L,d);heapq.heappush(H,(n,v))
    return g,z
def cesta(z,u):
    P=[u];L=0;sil=0
    while u in z: u,l,d=z[u];P.append(u);L+=l;sil+=l if d&7==3 else 0
    return P[::-1],L,sil
def linka(t): # čísla linky tak, jak jsou na ceduli; u dálkových vlaků jen druh (RJ, ICE); co jako číslo linky nevypadá, vynechám
    O=[]
    for r in re.split(r'[/;]',t.get('ref') or ''):
        r=r.strip();m=re.fullmatch(r'([A-Za-z]{2,4})[\s-]*(\d{2,5})[a-z]?',r)
        m=m or re.fullmatch(r'(ICE|IC|EC|EN|NJ|RJX|RJ|TGV|THA|EST|FR|FA|FB|ICN|AVE|ES|D)[\s-]*(\d{1,5})',r)
        if m and t.get('route')=='train': r=m[1].upper()
        elif re.fullmatch(r'[A-Za-z]{1,4}\s+\d{1,3}[A-Za-z]?',r): r=re.sub(r'\s+','',r)
        if t.get('route')=='train' and re.fullmatch(r'\d{3,}[A-Z]?',r): continue # číslo vlaku, ne linka
        if r and len(r)<=5 and re.search(r'[A-Za-z0-9]',r) and (re.search(r'\d',r) or r.isupper()) and not re.fullmatch(r'\d{5,}',r) and r not in O: O.append(r)
    return O
def razeni(x): m=re.match(r'([^\d]*)(\d*)(.*)',x);return (m[1],int(m[2] or 0),m[3])
DRUH_R={'bus':'bus','trolleybus':'bus','coach':'bus','share_taxi':'bus','tram':'tram','train':'vlak','subway':'metro','light_rail':'metro','monorail':'metro','ferry':'lod'}
def vyrob(a,D,obr=None):
    Lt=letiste()[a];u=UPR.get(a,{});S=terminaly(D['t'],u,Lt[2])
    if not S: print(f'{a}: v OSM není žádný terminál, přeskakuju');return None
    pf=os.path.join(KOREN,'app','pudorys',a+'.json');pud=json.load(open(pf,encoding='utf8')) if os.path.exists(pf) else None
    if pud: z=pud['z'] # stejný počátek jako mapa terminálu, ať na sebe obojí sedí
    else: w,s,e,n=unary_union([x['p'] for x in S]).bounds;z=[round((s+n)/2,4),round((w+e)/2,4)]
    mx=111320*math.cos(math.radians(z[0]));P=lambda la,lo:((lo-z[1])*mx,(la-z[0])*111320);pm=lambda p:Polygon([P(y,x) for x,y in p.exterior.coords]).buffer(0)
    for x in S: x['m']=unary_union([pm(g) for g in (x['p'].geoms if hasattr(x['p'],'geoms') else [x['p']])])
    TU=unary_union([x['m'] for x in S]);TH=TU.boundary
    N={};W={};R={}
    for e in D['a']:
        t=e.get('tags',{})
        if e['type']=='node': N[e['id']]=(P(e['lat'],e['lon']),t)
        elif e['type']=='way' and e.get('geometry'):
            W[e['id']]=(e['nodes'],t)
            for i,g in zip(e['nodes'],e['geometry']):
                if g and i not in N: N[i]=(P(g['lat'],g['lon']),{})
        elif e['type']=='relation': R[e['id']]=(e.get('members',[]),t)
    zakaz=lambda t:t.get('access') in('private','no','customers','permit','delivery','agricultural','forestry','military') and t.get('foot') not in('yes','designated','permissive') or t.get('foot') in('no','private')
    uvn=lambda t:8 if t.get('indoor') in('yes','corridor','room','area') or t.get('tunnel') in('yes','building_passage','passage') or t.get('covered')=='yes' or t.get('highway')=='corridor' or (t.get('level','0').split(';')[0].lstrip('-').replace('.','',1).isdigit() and float(t.get('level','0').split(';')[0])<0) else 0
    patro=lambda t:(t.get('level') or t.get('layer') or '').split(';')[0]
    G=Graf();prech={i for i,(p,t) in N.items() if t.get('highway')=='crossing'};plochy=[]
    for i,(r,t) in W.items():
        h=t.get('highway');nast=t.get('railway')=='platform' or t.get('public_transport')=='platform' or h=='platform'
        if not((h in PES or nast or h in SIL) and not zakaz(t)) or t.get('area:highway') or len(r)<2: continue
        if h in SIL and (t.get('tunnel')=='yes' or t.get('motorroad')=='yes' or t.get('sidewalk') in('separate',) or t.get('service') in('emergency_access','drive-through')): continue
        d=(5 if nast else 1 if h=='steps' else 3 if h in SIL else 2 if t.get('footway')=='crossing' else 0)|uvn(t);q=[n for n in r if n in N]
        for x,y in zip(q,q[1:]): G.hrana(G.uzel(x,N[x][0]),G.uzel(y,N[y][0]),d,patro(t))
        if r[0]==r[-1] and len(q)>3 and (t.get('area')=='yes' or nast) and h not in SIL: plochy.append((q[:-1],d,patro(t)))
    stup=collections.Counter(x for a_,b_,d in G.E for x in(a_,b_))
    for q,d,lv in plochy: # po ploše se dá jít napříč: spojím uzly, kde na ni navazuje jiná cesta
        pl=Polygon([N[n][0] for n in q]).buffer(.3);br=[n for n in dict.fromkeys(q) if stup[G.id[n]]>2][:30]
        for x in range(len(br)):
            for y in range(x+1,len(br)):
                if pl.covers(LineString([N[br[x]][0],N[br[y]][0]])): G.hrana(G.id[br[x]],G.id[br[y]],d,lv)
    # východy z terminálu: označené vchody na obvodu a místa, kde chodník vchází do budovy
    obv=set()
    for e in D['t']:
        if f"{e['type'][0]}{e['id']}" in {x['i'] for x in S}:
            for m in ([e] if e['type']=='way' else [m for m in e.get('members',[]) if m['type']=='way']):
                for i in m.get('nodes',[]) or []: obv.add(i)
    V=[];kter=lambda p:min(range(len(S)),key=lambda n:S[n]['m'].distance(Point(p)))
    for i,(p,t) in N.items():
        en=t.get('entrance')
        if en and en not in('service','emergency','staff','garage','private','no','maintenance') and not zakaz(t) and t.get('amenity')!='parking_entrance' and (TH.distance(Point(p))<4 or (TU.contains(Point(p)) and TH.distance(Point(p))<45)): V.append([i,p,patro(t),1 if en in('main','yes','exit','entrance') else 0])
    smapou=os.path.exists(os.path.join(KOREN,'app','pudorys',a+'.json')) # tam vede cesta halou až ke dveřím, hodí se každé
    oz={v[0] for v in V};maji=collections.Counter(kter(v[1]) for v in V)
    for i in obv: # kde vchody v OSM označené nejsou, beru místa, kde chodník vchází do budovy
        if i in G.id and i not in oz and i in N and (maji[kter(N[i][0])]<2 or (smapou and not any(math.dist(N[i][0],v[1])<6 for v in V))) and stup[G.id[i]]>0: V.append([i,N[i][0],'',0])
    most=G.premosti();f=G.slozka;vch=[]
    for i,p,lv,hl in V: # východ spojím s každou částí sítě v dosahu, sám chodník u dveří v OSM často chybí
        n=G.pripoj(p,40,(0,2,5,3),lv=('','0') if lv in('','0') else None,slozky=f)
        if n is None: n=G.pripoj(p,70,(0,2,5,3))
        if n is not None:
            if i in G.id and G.id[i]!=n: G.hrana(G.id[i],n,0)
            vch.append([n,kter(p),lv,hl,p])
    for k,(la,lo) in u.get('start',{}).items(): # ručně zadaný východ z příletové haly
        p=P(la,lo);n=G.pripoj(p,60,(0,2,5,3))
        if n is not None: vch.append([n,kter(p),'',2,p])
    # zastávky, stanice, taxi
    okno=TU.buffer(u.get('r',600)-30)
    Z=[];clen=collections.defaultdict(list) # prvek -> [(linka, druh, směr, jen výstup)]
    for i,(M,t) in R.items():
        if t.get('type')!='route' or t.get('route') not in DRUH_R: continue
        refs=linka(t);zs=[m for m in M if m['type'] in('node','way') and (m.get('role','').startswith(('stop','platform')) or (m['type']=='node' and m.get('role','') in('','forward','backward')))]
        znam=lambda m:(m['ref'] in N and okno.contains(Point(N[m['ref']][0]))) if m['type']=='node' else m['ref'] in W
        for k in ('stop','platform'): # linka, která tady na letišti končí, sem lidi jen vozí: na jejích zastávkách se nenastupuje
            q=[m for m in zs if m.get('role','').startswith(k)] or ([m for m in zs if not m.get('role','').startswith(('stop','platform'))] if k=='stop' else [])
            konci=len(q)>1 and znam(q[-1]) and not znam(q[0])
            for n,m in enumerate(q):
              for ref in refs: clen[(m['type'],m['ref'])].append((ref,DRUH_R[t['route']],t.get('to') or '',not m.get('role','').endswith('entry_only') and (m.get('role','').endswith('exit_only') or konci or (n==len(q)-1 and len(q)>1))))
    oblast={} # prvek -> stop_area
    for i,(M,t) in R.items():
        if t.get('public_transport')=='stop_area':
            for m in M: oblast[(m['type'],m['ref'])]=i
    stred=lambda r:(lambda q:(sum(x for x,y in q)/len(q),sum(y for x,y in q)/len(q)))([N[n][0] for n in r if n in N])
    def lin(K): # linky z relací: {linka: [směry]}, a jestli tu všechny končí
        o={};ven=[]
        for k in K:
            for ref,dr,to,ex in clen.get(k,[]):
                if not ref: continue
                ven.append(ex)
                if not ex: o.setdefault(ref,[]);(to and to not in o[ref]) and o[ref].append(to)
        return o,bool(ven) and all(ven)
    kand=[]
    for i,(p,t) in N.items():
        hw=t.get('highway');pt=t.get('public_transport');rw=t.get('railway');am=t.get('amenity')
        if zakaz(t) or t.get('disused')=='yes' or t.get('abandoned')=='yes': continue
        if hw=='bus_stop' or (pt=='platform' and (t.get('bus')=='yes' or t.get('trolleybus')=='yes' or t.get('coach')=='yes') and not rw): kand.append(('bus',('node',i),p,t))
        elif rw=='tram_stop' or (pt in('platform','stop_position') and t.get('tram')=='yes' and rw not in('station','halt')): kand.append(('tram',('node',i),p,t))
        elif rw in('station','halt') or (pt=='station' and (t.get('train')=='yes' or t.get('subway')=='yes' or t.get('light_rail')=='yes')): kand.append(('metro' if t.get('station') in('subway','light_rail','monorail') or t.get('subway')=='yes' or t.get('light_rail')=='yes' or t.get('monorail')=='yes' else 'vlak',('node',i),p,t))
        elif am=='taxi': kand.append(('taxi',('node',i),p,t))
        elif am=='ferry_terminal': kand.append(('lod',('node',i),p,t))
    for i,(r,t) in W.items():
        am=t.get('amenity');pt=t.get('public_transport')
        if zakaz(t) or not [n for n in r if n in N]: continue
        if am=='taxi': kand.append(('taxi',('way',i),stred(r),t))
        elif am=='ferry_terminal': kand.append(('lod',('way',i),stred(r),t))
        elif pt=='platform' and (t.get('bus')=='yes' or t.get('trolleybus')=='yes' or t.get('highway')=='platform') and t.get('railway')!='platform' and t.get('tram')!='yes' and t.get('train')!='yes' and t.get('subway')!='yes': kand.append(('bus',('way',i),stred(r),t))
        elif pt=='station' and t.get('building') and (t.get('train')=='yes' or t.get('railway')=='station'): kand.append(('vlak',('way',i),stred(r),t))
        elif t.get('railway') in('station','halt') or (pt=='station' and (t.get('train')=='yes' or t.get('subway')=='yes' or t.get('light_rail')=='yes')): # stanice zakreslená jako plocha (Lisabon: metro Aeroporto)
            dr='metro' if t.get('station') in('subway','light_rail','monorail') or t.get('subway')=='yes' or t.get('light_rail')=='yes' or t.get('monorail')=='yes' else 'vlak'
            if not any(k[0]==dr and math.dist(k[2],stred(r))<300 for k in kand): kand.append((dr,('way',i),stred(r),t))
    vstupy=[(i,p,t) for i,(p,t) in N.items() if t.get('railway') in('subway_entrance','train_station_entrance') and not zakaz(t)]
    nastup=[(i,r,t) for i,(r,t) in W.items() if (t.get('railway')=='platform' or (t.get('public_transport')=='platform' and (t.get('train')=='yes' or t.get('subway')=='yes' or t.get('light_rail')=='yes'))) and not zakaz(t)]
    stanice=[k for k in kand if k[0] in('vlak','metro')]
    for dr,k,p,t in kand:
        if not okno.contains(Point(p)): continue
        jm=jmeno(t);ns=(t.get('local_ref') or (t.get('ref') if len(t.get('ref',''))<=3 else '') or '').strip();K=[k];cile=[];pr=0;pz=0
        if dr in('vlak','metro'):
            sa=oblast.get(k);bl=lambda q:min(stanice,key=lambda s:math.dist(s[2],q))[1]==k
            K+=[x for x,o in oblast.items() if sa is not None and o==sa]+[('node',i) for i,(q,tt) in N.items() if tt.get('railway')=='stop' and math.dist(q,p)<350 and bl(q)]+[('way',i) for i,r,tt in nastup if math.dist(stred(r),p)<350 and bl(stred(r))]
            for i,q,tt in vstupy: # vchody do stanice: nejbližší stanice toho druhu
                if math.dist(q,p)<400 and (tt['railway']=='subway_entrance')==(dr=='metro' or not any(s[0]=='metro' for s in stanice)) and bl(q) and okno.contains(Point(q)):
                    n=G.id.get(i)
                    if n is None: n=G.pripoj(q,40,(0,2,5,3))
                    if n is not None: cile.append(n)
            if not cile: # bez vchodů: místa, kde na nástupiště navazuje cesta
                for i,r,tt in nastup:
                    if ('way',i) in K:
                        cile+=[G.id[n] for n in dict.fromkeys(r) if n in G.id and stup[G.id[n]]>(2 if r[0]!=r[-1] or n not in(r[0],) else 2) and any(G.E[e][2]&7!=5 for e in range(len(G.E)) if G.id[n] in G.E[e][:2])][:8]
            if not cile: # ani vchod, ani cesta na nástupiště
                if uvn(t) or (patro(t).lstrip('-').isdigit() and int(patro(t))<0) or any(patro(tt).lstrip('-').isdigit() and int(patro(tt))<0 for i,r,tt in nastup if ('way',i) in K): pz=1 # stanice pod zemí: cesta po povrchu by lhala, appka ukáže jen směr
                n=G.pripoj(p,60,(0,2,5,3))
                if n is not None: cile=[n]
        else:
            n=G.id.get(k[1]) if k[0]=='node' else None
            if n is None and k[0]=='way': n=next((G.id[x] for x in W[k[1]][0] if x in G.id),None)
            if n is None: n=G.pripoj(p,40 if dr!='taxi' else 60,(0,2,5,3),lv=('','0','1') if patro(t) in('','0') else None)
            if n is not None: cile=[n]
        L,ven=lin(K)
        if dr=='bus' and not L: # zastávka mimo relaci: linky podle sloupku se stejným jménem těsně vedle
            for x,(q,tt) in N.items():
                if tt.get('public_transport')=='stop_position' and tt.get('name')==jm and jm and math.dist(q,p)<25: L,ven=lin([('node',x)]);break
        if not L and t.get('route_ref'): L={x.strip():[] for x in re.split(r'[;,]',t['route_ref']) if x.strip() and len(x.strip())<8}
        if dr=='metro' and (any(re.fullmatch(r'S\d+',x) for x in L) or any(d=='vlak' for kk in K for _,d,_,_ in clen.get(kk,[]))) and t.get('station')!='subway': dr='vlak'
        if dr in('vlak','metro') and L and {d for kk in K for r_,d,_,_ in clen.get(kk,[]) if r_}=={'tram'}: dr='tram'
        if dr=='metro' and ((not L and t.get('station')!='subway' and t.get('subway')!='yes') or t.get('station') in('monorail','people_mover') or t.get('monorail')=='yes'): continue # vláček mezi terminály není doprava do města
        if dr in('bus','tram') and L and all(d not in(dr,) for kk in K for _,d,_,_ in clen.get(kk,[]) ) and any(d=='tram' for kk in K for _,d,_,_ in clen.get(kk,[])): dr='tram'
        Z.append(dict(d=dr,n=jm,l=sorted(L,key=razeni)[:14],sm={x:v[:2] for x,v in L.items() if v},c=list(dict.fromkeys(cile)),p=p,ns=ns,ven=1 if ven else 0,lv=patro(t),pz=pz))
    # stejná zastávka vedená dvakrát (sloupek a nástupiště) jen jednou
    Z=[s for s in Z if s['d'] not in('vlak','metro') or not re.search(r'\b(dock|gates?|pier|concourse|portes?|satellite|airside|flugsteig|puertas)\b',s['n'],re.I)] # vláček mezi terminály není doprava do města
    Z.sort(key=lambda s:(-len(s['l']),-len(s['c'])));U=[]
    for s in Z:
        o=next((o for o in U if s['d'] in('vlak','metro') and o['d']==s['d'] and o['n']==s['n'] and math.dist(o['p'],s['p'])<250),None)
        if o: o['l']=sorted(set(o['l'])|set(s['l']),key=razeni)[:14];o['sm'].update(s['sm']);o['c']=list(dict.fromkeys(o['c']+s['c']));o['pz']=o['pz'] and s['pz'];continue
        if any(o['d']==s['d'] and math.dist(o['p'],s['p'])<(18 if s['d'] in('bus','tram') else 60 if s['d']=='taxi' else 120) and (o['n']==s['n'] or not s['n'] or not o['n']) and (not s['l'] or set(s['l'])<=set(o['l'])) and (s['ns']==o['ns'] or not s['ns']) for o in U): continue
        U.append(s)
    Z=U
    # zkouška: trasa od východů každého terminálu ke každé zastávce
    Ns=G.soused();zpr=[];trasy=[];drz=set()
    kody=[(lambda m:m[1].upper() if m else '')(re.search(r'(?:Terminal[e]?|Terminál|Terminali|Terminaali|T)\s*-?\s*([0-9][A-Za-z]?|[A-Z])\b',x['n'])) for x in S]
    for s in Z: s['m']={}
    for kd in sorted({kody[v[1]] for v in vch if kody[v[1]]}) or ['']:
        zd={v[0]:(120 if v[2] not in('','0') else 0)+(0 if v[3] else 25) for v in vch if kody[v[1]]==kd or not kd}
        if not zd: continue
        g,zp=dijkstra(Ns,zd)
        for s in Z:
            if not s['c']: continue
            c=min(s['c'],key=lambda n:g.get(n,1e18))
            if g.get(c,1e18)<1e17:
                Pth,L,sil=cesta(zp,c);s['m'][kd]=(round(L),round(sil));trasy.append([G.xy[n] for n in Pth]);drz.update(Pth)
    if pud: # letiště s mapou terminálu: appka vychází z bodů cesty halou, zastávky poblíž nich proto nechám taky
        zd={}
        for b in pud['body'].values():
            q=sorted((math.dist(xy,(b[0]/10,b[1]/10)),n) for n,xy in enumerate(G.xy) if abs(xy[0]-b[0]/10)<45 and abs(xy[1]-b[1]/10)<45)[:3]
            for d,n in q:
                if d<45: zd[n]=min(zd.get(n,1e9),d*1.5)
        if zd:
            g,zp=dijkstra(Ns,zd)
            for s in Z:
                c=min(s['c'],key=lambda n:g.get(n,1e18)) if s['c'] else None
                if c is not None and g.get(c,1e18)<1e17: Pth,L,sil=cesta(zp,c);s['m']['hala']=(round(L),round(sil));trasy.append([G.xy[n] for n in Pth]);drz.update(Pth)
    zadne=not vch
    # nechám zastávky do 500 m chůze (nádraží do 900 m), od každého druhu aspoň tu nejbližší; kde se jen vystupuje, tam nevedu
    dl=lambda s:min(v[0] for v in s['m'].values()) if s['m'] else 1e9;Z=[s for s in Z if not s['ven']];nej={d:min((dl(s) for s in Z if s['d']==d),default=1e9) for d in set(DRUH_R.values())|{'taxi'}}
    Z=[s for s in Z if (s['m'] and (dl(s)<=u.get('max',500)*(1.8 if s['d'] in('vlak','metro') else 1) or (dl(s)==nej[s['d']] and dl(s)<=1100))) or (not s['m'] and TU.distance(Point(s['p']))<(400 if s['d'] in('vlak','metro') else 250))]
    if any(s['m'] for s in Z if s['d'] in('vlak','metro')): Z=[s for s in Z if s['l'] or s['m'] or s['d'] not in('vlak','metro')] # stanice bez linek a bez cesty vedle opravdové stanice: služební nebo vnitřní
    Z=[s for s in Z if s['l'] or s['m'] or s['d'] not in('bus','tram')] # zastávka bez linek, ke které nevede cesta, nikomu nepomůže
    trasy=[t for t in trasy if any(math.dist(t[-1],G.xy[c])<.01 for s in Z for c in s['c'])]
    # graf zmenším: nechám jen to, co je do 150 m od terminálu nebo od některé z tras
    blizko=unary_union([TU.buffer(150)]+[LineString(t).buffer(60) for t in trasy if len(t)>1]) if trasy else TU.buffer(200)
    E2=[(a_,b_,d) for a_,b_,d in G.E if blizko.intersects(LineString([G.xy[a_],G.xy[b_]]))]
    # řetězce: uzly se dvěma sousedy stejného druhu se vypustí, když leží skoro v přímce
    dul={v[0] for v in vch}|{c for s in Z for c in s['c']};sou=collections.defaultdict(list)
    for a_,b_,d in E2: sou[a_].append((b_,d));sou[b_].append((a_,d))
    kriz={n for n,q in sou.items() if len(q)!=2 or q[0][1]!=q[1][1] or n in dul};hot=set();CE=[];vre=set()
    def rdp(q,e):
        if len(q)<3: return q
        (x1,y1),(x2,y2)=G.xy[q[0]],G.xy[q[-1]];L=math.hypot(x2-x1,y2-y1);m=0;k=0
        for i in range(1,len(q)-1):
            x,y=G.xy[q[i]];v=math.dist((x,y),(x1,y1)) if L<.01 else abs((x2-x1)*(y1-y)-(x1-x)*(y2-y1))/L
            if v>m: m=v;k=i
        return [q[0],q[-1]] if m<=e else rdp(q[:k+1],e)[:-1]+rdp(q[k:],e)
    for a_ in sorted(kriz):
        for b_,d in sou[a_]:
            if (a_,b_) in hot: continue
            q=[a_,b_];hot.add((a_,b_))
            while q[-1] not in kriz:
                nx=[x for x,_ in sou[q[-1]] if x!=q[-2]]
                if not nx: break
                q.append(nx[0])
            hot.add((q[-1],q[-2]))
            vre.update(q)
            if q[0]==q[-1] and len(q)<3: continue
            CE.append((d,rdp(q,.6)))
    for a_,b_,d in E2: # uzavřené smyčky bez křižovatky
        if a_ not in kriz and b_ not in kriz and a_ not in vre and (a_,b_) not in hot:
            q=[a_,b_];hot.add((a_,b_))
            while len(q)<5000:
                nx=[x for x,_ in sou[q[-1]] if x!=q[-2]]
                if not nx or nx[0]==q[0] or nx[0] in kriz: q.append(q[0]);break
                q.append(nx[0])
            vre.update(q)
            for x,y in zip(q,q[1:]): hot.add((x,y));hot.add((y,x))
            CE.append((d,q))
    uz={};xy=[]
    def cis(n):
        if n not in uz: uz[n]=len(uz);xy.extend((round(G.xy[n][0]*10),round(G.xy[n][1]*10)))
        return uz[n]
    ce=[[d]+[cis(n) for n in q] for d,q in CE];dm=lambda q:[v for x,y in q for v in(round(x*10),round(y*10))]
    vyrez=unary_union([q.envelope.buffer(60) for q in(blizko.geoms if hasattr(blizko,'geoms') else [blizko])]);g=lambda p,s:[dm(list(q.simplify(s).exterior.coords)[:-1]) for q in(p.geoms if hasattr(p,'geoms') else [p]) if q.geom_type=='Polygon' and q.area>40]
    BU=[]
    for e in D['a']:
        t=e.get('tags',{})
        if 'building' in t and e['type'] in('way','relation'):
            p=obrys(e)
            if p is None or p.is_empty: continue
            p=unary_union([pm(q) for q in (p.geoms if hasattr(p,'geoms') else [p])])
            if p.area<90 or not vyrez.intersects(p) or (t.get('building')=='roof' and p.area<300): continue
            p=p.difference(TU.buffer(.5))
            if p.area>60: BU+=g(p,1.2)
    SI=[]
    for i,(r,t) in W.items():
        h=t.get('highway')
        if (h in SIL or h in KRES) and t.get('service') not in('parking_aisle','driveway') and t.get('tunnel')!='yes' and t.get('indoor')!='yes':
            q=LineString([N[n][0] for n in r if n in N]).intersection(vyrez) if len([n for n in r if n in N])>1 else None
            for l in ((q.geoms if hasattr(q,'geoms') else [q]) if q is not None else []):
                if l.geom_type=='LineString' and l.length>15: SI.append([5 if h=='service' else 8,dm(l.simplify(1.5).coords)])
    KO=[]
    for i,(r,t) in W.items():
        if t.get('railway') in('rail','subway','light_rail','tram','monorail') and t.get('tunnel')!='yes' and t.get('service') not in('siding','yard','spur'):
            q=LineString([N[n][0] for n in r if n in N]).intersection(vyrez) if len([n for n in r if n in N])>1 else None
            for l in ((q.geoms if hasattr(q,'geoms') else [q]) if q is not None else []):
                if l.geom_type=='LineString' and l.length>25: KO.append(dm(l.simplify(1.5).coords))
    jmT=lambda x,k:('Terminál '+k) if k else (x['n'] if x['n'] and len(x['n'])<28 else '')
    out=dict(overeno=D.get('kdy') or str(datetime.date.today()),z=z,
        te=[[jmT(x,k),k,g(x['m'],.6)[0] if g(x['m'],.6) else []] for x,k in zip(S,kody)],bu=BU,si=SI,ko=KO,u=xy,ce=ce,
        vc=[[uz[v[0]],v[1],v[2],v[3]] for v in vch if v[0] in uz],
        za=[[s['d'],s['n'],s['l'],[uz[c] for c in s['c'] if c in uz],round(s['p'][0]*10),round(s['p'][1]*10),s['ns'],s['sm'],s['ven'],s['pz']] for s in Z])
    if zadne: out['bezv']=1
    os.makedirs(HOT,exist_ok=True);t=json.dumps(out,ensure_ascii=False,separators=(',',':'));open(os.path.join(HOT,a+'.json'),'w',encoding='utf8').write(t)
    poc=collections.Counter(s['d'] for s in Z);bez=[s for s in Z if not s['m']];silL=[s for s in Z if s['m'] and max(v[1] for v in s['m'].values())>30]
    print(f"{a}: {len(t)//1024} kB, terminály {[jmT(x,k) or '?' for x,k in zip(S,kody)]}, východů {len(out['vc'])}, uzlů {len(uz)}, zastávek {dict(poc)}, bez trasy {len(bez)}, po silnici {len(silL)}")
    for s in Z: print('   ',s['d'],(s['n'] or '-')[:30],s['ns'],','.join(s['l'][:8]),'| výstup' if s['ven'] else '','| POD ZEMÍ bez vchodu' if s['pz'] else '','|',' '.join(f"{'od haly' if k=='hala' else 'T'+(k or '?')}:{m} m{'/sil '+str(q) if q>30 else ''}" for k,(m,q) in s['m'].items()) or 'BEZ TRASY')
    if obr: kresli(a,out,S,trasy,obr)
    return out
def kresli(a,o,S,trasy,slozka): # náhled pro kontrolu očima
    from PIL import Image,ImageDraw
    X=o['u'][0::2]+[v for t in o['te'] for v in t[2][0::2]];Y=o['u'][1::2]+[v for t in o['te'] for v in t[2][1::2]];x0,x1,y0,y1=min(X)-300,max(X)+300,min(Y)-300,max(Y)+300;k=min(2200/(x1-x0),2200/(y1-y0),.35);W_,H_=int((x1-x0)*k),int((y1-y0)*k)
    im=Image.new('RGB',(W_,H_),'#dfe5f0');d=ImageDraw.Draw(im);pt=lambda q:[((q[i]-x0)*k,(y1-q[i+1])*k) for i in range(0,len(q),2)]
    for w,q in o['si']: d.line(pt(q),fill='#f3f6fb',width=max(2,int(w*10*k)))
    for q in o['ko']: d.line(pt(q),fill='#b9a0a0',width=2)
    for q in o['bu']: len(q)>5 and d.polygon(pt(q),fill='#cbd4e5')
    for n,kd,q in o['te']: len(q)>5 and d.polygon(pt(q),fill='#ffffff',outline='#7f8fb3')
    B={0:'#7c8db5',1:'#b0409a',2:'#3a9a5a',3:'#c9b037',4:'#e05050',5:'#2b7a9a'}
    for c in o['ce']: d.line(pt([v for n in c[1:] for v in o['u'][2*n:2*n+2]]),fill=B[c[0]&7],width=3 if c[0]&8 else 2)
    for t in trasy: d.line([((x*10-x0)*k,(y1-y*10)*k) for x,y in t],fill='#f08a24',width=3)
    for n,ti,lv,hl in o['vc']: x,y=pt(o['u'][2*n:2*n+2])[0];d.rectangle([x-4,y-4,x+4,y+4],fill='#14203f' if hl else '#8090b0')
    BZ={'bus':'#5a3fa0','tram':'#c2491d','vlak':'#1c62d6','metro':'#d02060','taxi':'#b08000','lod':'#008080'}
    for s in o['za']: x,y=pt(s[4:6])[0];d.ellipse([x-6,y-6,x+6,y+6],fill=BZ[s[0]],outline='#fff');d.text((x+8,y-6),f"{s[1][:18]} {s[6]} {','.join(s[2][:5])}"+('' if s[3] else ' !BEZ'),fill='#14203f')
    im.save(os.path.join(slozka,a+'.png'))
def zabal(): # appka smí mít jen čtyři soubory: letiště se dělí podle stejného součtu kódu jako lety
    B=[{} for _ in range(4)]
    for f in sorted(glob.glob(os.path.join(HOT,'???.json'))):
        a=os.path.basename(f)[:3];d=json.load(open(f,encoding='utf8'))
        if d['za']: B[sum((i*7+1)*ord(c) for i,c in enumerate(a))%4][a]=d # letiště bez jediné zastávky v appce k ničemu není
    os.makedirs(VEN,exist_ok=True)
    for n,b in enumerate(B): t=json.dumps(b,ensure_ascii=False,separators=(',',':'));open(os.path.join(VEN,f'{n}.json'),'w',encoding='utf8').write(t);print(f'app/okoli/{n}.json: {len(t.encode())//1024} kB, {len(b)} letišť')
if __name__=='__main__':
    A=sys.argv[1:];znovu='--znovu' in A;obr=A[A.index('--obr')+1] if '--obr' in A else None;K=[x for x in A if re.fullmatch(r'[A-Z]{3}',x)]
    if obr: os.makedirs(obr,exist_ok=True)
    if '--vse' in A: K=sorted(os.path.basename(f)[:3] for f in glob.glob(os.path.join(ST,'???.json.gz')))
    if '--cile' in A:
        c=collections.Counter()
        for f in glob.glob(os.path.join(KOREN,'app','lety','*.json')):
            d=json.load(open(f,encoding='utf8'))
            for k in('PRG','VIE'):
                for r in (d.get(k) or [[]])[0]: c[r[0]]+=bin(r[5]).count('1')
        K+=[k for k,_ in c.most_common() if not os.path.exists(os.path.join(ST,k+'.json.gz')) and k not in K][:int(A[A.index('--cile')+1])]
    for a in K:
        try: vyrob(a,stahni(a,znovu),obr)
        except SystemExit: raise
        except Exception as e: print(f'{a}: CHYBA {type(e).__name__}: {e}')
    zabal()
