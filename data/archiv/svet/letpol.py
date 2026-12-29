"""skutecna letiste: drahy (OurAirports), plochy a pojezdovky (apt.dat 810, FlightGear), stani a pojezdove trasy (FlightGear groundnet)
vystup v metrech: x na vychod, y na sever od stredu hlavni drahy; budovy se dopocitaji ze stani (kam letadla miri cumakem)"""
import csv,json,re,os,sys,math,glob,gzip,pickle,numpy as np,collections
import xml.etree.ElementTree as ET
from multiprocessing import Pool
from shapely.geometry import Polygon,LineString,Point,MultiPolygon,box
from shapely.ops import unary_union
from shapely.affinity import rotate,translate
from shapely.strtree import STRtree
D=math.pi/180;H,W=180*120,360*120
A=json.load(open('/home/claude/svet/out_letiste.json'))['letiste'];LE={a[7]:a for a in A}
RW=collections.defaultdict(list)
for r in csv.DictReader(open('/tmp/q/runways.csv')):
    if r['closed']=='1':continue
    try:v=[float(r[x]) for x in('le_latitude_deg','le_longitude_deg','he_latitude_deg','he_longitude_deg')]
    except ValueError:continue
    RW[r['airport_ident']].append((v,float(r['width_ft'] or 0)*.3048,r['le_ident'],r['he_ident'],r['surface'].upper(),float(r['length_ft'] or 0)*.3048))
RN=collections.defaultdict(list)
for r in csv.DictReader(open('/tmp/q/runways.csv')):
    if r['closed']!='1':RN[r['airport_ident']].append(r)
AI={r['ident']:r for r in csv.DictReader(open('/tmp/q/airports.csv'))}
GN={os.path.basename(f)[:4]:f for f in glob.glob('/home/claude/apt/terrasync_main/Airports/**/*.groundnet.xml',recursive=True)};TW={os.path.basename(f)[:4]:f for f in glob.glob('/home/claude/apt/terrasync_main/Airports/**/*.twr.xml',recursive=True)}
def apt():
    o={};k=None
    for l in gzip.open('/home/claude/apt/apt.dat.gz','rt',encoding='latin1'):
        p=l.split()
        if not p:continue
        if p[0]=='1' and len(p)>4:k=p[4];o[k]=[]
        elif p[0]=='10' and k:o[k].append((float(p[1]),float(p[2]),p[3],float(p[4]),float(p[5])*.3048,float(p[8])*.3048))
        elif p[0] in('16','17'):k=None
    return o
AP=apt() if os.environ.get('NAC','1')=='1' else {}
def ll(s):
    m=re.match(r'([NSEW])\s*(\d+)\s+([\d.]+)',s)
    if m:v=float(m[2])+float(m[3])/60;return -v if m[1] in'SW' else v
    return float(s)
_E=None
def vyska(la,lo):
    global _E
    if _E is None:_E=np.memmap('/home/claude/svet/E.dat',np.uint16,'r',shape=(H,W))
    y,x=int((90-la)*120),int((lo+180)*120)%W;return float(np.median(_E[max(0,y-1):y+2,max(0,x-1):x+2]))*6.096
def polys(g,mi):
    g=[g] if g.geom_type=='Polygon' else [p for p in getattr(g,'geoms',[]) if p.geom_type=='Polygon'];return [p for p in g if p.area>mi]
def ven(g,mi,di=1200,tol=1.2):
    o=[]
    for p in polys(g,mi):
        p=p.simplify(tol)
        if p.is_empty or p.geom_type!='Polygon':continue
        r=[[int(round(c)) for q in list(p.exterior.coords)[:-1] for c in q]]
        for i in p.interiors:
            if Polygon(i).area>di:r.append([int(round(c)) for q in list(i.coords)[:-1] for c in q])
        o.append(r)
    return o
def obd(x,y,h,l,w):  # obdelnik se stredem, h = smer delky ve stupnich od severu
    return translate(rotate(box(-w/2,-l/2,w/2,l/2),-h,origin=(0,0)),x,y)
def letiste(icao):
    for zk in(0,1,2):
        try:return _letiste(icao,zk)
        except Exception as e:ch=e
    return LE[icao][0],None
def _letiste(icao,zk=0):
    a=LE[icao];R=RW.get(icao,[])
    if not R: # dráha bez souřadnic konců: střed letiště, směr podle čísla dráhy
        q=max(RN.get(icao,[]) or [{}],key=lambda r:float(r.get('length_ft') or 0));l=min(4200,max(900,float(q.get('length_ft') or 6500)*.3048));n=re.match(r'\d+',q.get('le_ident') or '');hd=float(q.get('le_heading_degT') or 0) or (int(n[0])*10 if n else 90);dx,dy=math.sin(hd*D)*l/2/(111320*math.cos(a[2]*D)),math.cos(hd*D)*l/2/110950;i1='%02d'%(round(hd/10)%36 or 36);i2='%02d'%((round(hd/10)+18)%36 or 36)
        R=[([a[2]-dy,a[3]-dx,a[2]+dy,a[3]+dx],float(q.get('width_ft') or 0)*.3048,i1,i2,'ASP',l)]
    hl=[r for r in R if r[4][:3] not in('GRS','TUR','GRA','DIR','WAT','SAN')] or R
    mr=max(hl,key=lambda r:r[5] or 1);la0=(mr[0][0]+mr[0][2])/2;lo0=(mr[0][1]+mr[0][3])/2;kx=111320*math.cos(la0*D);ky=110950
    P=lambda la,lo:((lo-lo0)*kx,(la-la0)*ky)
    dr=[]
    for v,w,i1,i2,s,l in sorted(hl,key=lambda r:-(r[5] or 0))[:8]:
        p,q=P(v[0],v[1]),P(v[2],v[3]);L=math.dist(p,q)
        if L<(420 if len(hl)==1 else 600) or L>6500 or math.hypot(*p)>9000:continue
        dr.append([*map(lambda c:round(c,1),(*p,*q)),round(min(75,max(23,w or 45))),i1,i2])
    if not dr:
        v,w,i1,i2,s_,l=mr;p,q=P(v[0],v[1]),P(v[2],v[3]);dr=[[*map(lambda c:round(c,1),(*p,*q)),round(min(75,max(23,w or 30))),i1,i2]]
        if math.dist(p,q)<250:return a[0],None
    RL=[LineString([(d[0],d[1]),(d[2],d[3])]) for d in dr];RU=unary_union([l.buffer(d[4]/2,cap_style=2) for l,d in zip(RL,dr)])
    # plochy ze starsi databaze, posunute podle hlavni drahy
    pa=[];ap=AP.get(icao,[]) if zk==0 else []
    if ap:
        sh=(0,0);g=[q for q in ap if q[2]!='xxx' and abs(q[4]-(mr[5] or 0))<500]
        if g:
            hd=lambda q:abs(((q[3]-math.degrees(math.atan2(dr[0][2]-dr[0][0],dr[0][3]-dr[0][1])))+90)%180-90);g=[q for q in g if hd(q)<4]
            if g:
                c=[P(q[0],q[1]) for q in g];b=min(c,key=lambda c:math.hypot(c[0]-(dr[0][0]+dr[0][2])/2,c[1]-(dr[0][1]+dr[0][3])/2));e=((dr[0][0]+dr[0][2])/2-b[0],(dr[0][1]+dr[0][3])/2-b[1])
                if math.hypot(*e)<260:sh=e
        for la,lo,n,h,l,w in ap:
            if n!='xxx' or l<8 or w<6 or w>700 or l>6500:continue
            x,y=P(la,lo)
            if math.hypot(x,y)<9000:pa.append(obd(x+sh[0],y+sh[1],h,l,w))
    st=[];uz=[];hr=[]
    if icao in GN and zk<2:
        try:t=ET.fromstring(re.sub(r'<\?xml[^>]*\?>','',open(GN[icao],encoding='utf-8',errors='ignore').read()))
        except ET.ParseError:t=None
        if t is not None:
            ix={}
            for p in t.iter('Parking'):
                try:x,y=P(ll(p.get('lat')),ll(p.get('lon')));h=float(p.get('heading') or 0);r=float(p.get('radius') or 18)
                except(TypeError,ValueError):continue
                if math.hypot(x,y)>7000:continue
                ty={'gate':0,'cargo':1,'ga':2}.get(p.get('type'),3);nm=((p.get('number') or '') or re.sub(r'.*[_ ]','',p.get('name') or ''))[:5];nn=p.get('name') or ''
                if (p.get('number') or '').isdigit():
                    m=re.search(r'(?:gate|stand|ramp|pier|^)[_ -]*([A-Z]{1,2})$',nn,re.I);nm=(m[1].upper() if m else '')+p.get('number')
                ix[p.get('index')]=len(st);st.append([round(x),round(y),round(h)%360,round(min(45,max(8,r))),ty,nm])
            ns=len(st);nu=0
            for p in t.iter('node'):
                try:x,y=P(ll(p.get('lat')),ll(p.get('lon')))
                except(TypeError,ValueError):continue
                ix[p.get('index')]=ns+nu;nu+=1;uz.append([round(x),round(y)])
            S=set()
            for p in t.iter('arc'):
                i,j=ix.get(p.get('begin')),ix.get(p.get('end'))
                if i is None or j is None or i==j or(j,i) in S or(i,j) in S:continue
                S.add((i,j));hr.append((i,j))
    B=lambda i:st[i][:2] if i<len(st) else uz[i-len(st)]
    puv=1 if hr and any(s[4]==0 for s in st) else 0
    if not hr or not st:  # bez pojezdovych tras: jednoducha pojezdovka podel drahy a odbavovaci plocha na strane, kde stoji letiste
        d=dr[0];L=math.dist(d[:2],d[2:4]);u=((d[2]-d[0])/L,(d[3]-d[1])/L);n=(u[1],-u[0]);q=AI.get(icao);m=P(float(q['latitude_deg']),float(q['longitude_deg'])) if q else (0,0);sd=m[0]*n[0]+m[1]*n[1];C=lambda s,c:(round(d[0]+u[0]*s+n[0]*c),round(d[1]+u[1]*s+n[1]*c))
        vol=lambda z:-sum(1 for l in RL[1:] if l.distance(Point(*C(L/2,z*330)))<240)
        z=(1 if sd>0 else -1) if abs(sd)>60 else max((1,-1),key=vol);nst=2 if L<1700 else 4 if a[8]<8 else 6 if a[8]<30 else 9;cs=min(L*.72,max(L*.28,L/2+(m[0]*u[0]+m[1]*u[1])));st=[];uz=[];hr=[];of=170 if L>1500 else 120;sx=[60,L*.33,L*.66,L-60];hd=math.degrees(math.atan2(n[0]*z,n[1]*z))%360
        for i in range(nst):st.append([*C(cs+(i-(nst-1)/2)*46,z*(of+118)),round(hd),20,0,str(i+1)])
        N=lambda s,c:(uz.append(list(C(s,c))),len(st)+len(uz)-1)[1]
        par=sorted([(s,N(s,z*of)) for s in(*sx,cs-(nst/2+.6)*46,cs+(nst/2+.6)*46)]);[hr.append((p[1],q[1])) for p,q in zip(par,par[1:])]
        for s in sx:i=N(s,0);hr.append((i,next(p[1] for p in par if p[0]==s)))
        lan=sorted([(cs+(i-(nst-1)/2)*46,N(cs+(i-(nst-1)/2)*46,z*(of+58)),i) for i in range(nst)]);[hr.append((p[1],q[1])) for p,q in zip(lan,lan[1:])];[hr.append((p[2],p[1])) for p in lan]
        e=[p for p in par if p[0] not in sx];hr.append((e[0][1],lan[0][1]));hr.append((e[-1][1],lan[-1][1]));puv=0
    AR=[LineString([B(i),B(j)]) for i,j in hr if 0<math.dist(B(i),B(j))<4000];sir=11.5 if dr[0][4]>=40 else 8
    taxi=unary_union([l.buffer(sir,resolution=2,join_style=1) for l in AR]+pa);sta=[Point(s[0],s[1]).buffer(s[3]*(1.05 if s[4]!=2 else 1.0),resolution=2) for s in st];SB=unary_union([Point(s[0],s[1]).buffer(s[3]+34,resolution=2) for s in st if s[4]!=2] or [Point(0,0).buffer(.1)])
    pl=unary_union([taxi]+sta).buffer(5,resolution=1,join_style=2).buffer(-5,resolution=1,join_style=2);pb=pl.intersection(SB).difference(RU.buffer(38)).buffer(-1).buffer(1);pv=pl.difference(pb.buffer(-.5))
    # budovy: kam miri letadla u stani
    bu=[];vz=unary_union([l.buffer(15) for l in AR if l.length>45]+[RU.buffer(60)]+[Point(s[0],s[1]).buffer(s[3]*.72) for s in st])
    def pred(s):return s[3]*.72+11 if s[3]>=26 else s[3]*.95+6
    T=[s for s in st if s[4]==0 and s[3]>=12];Q=[]
    KT=[(s[0]+math.sin(s[2]*D)*(pred(s)+12),s[1]+math.cos(s[2]*D)*(pred(s)+12)) for s in T]
    for i,s in enumerate(T):
        sou=sum(1 for j,k in enumerate(KT) if j!=i and math.dist(k,KT[i])<62)
        if len(T)>3 and not sou:continue  # osamele stani na plose bez budovy
        f=pred(s);pro=any(math.dist(k,KT[i])<46 and abs((T[j][2]-s[2]+180)%360-180)>120 for j,k in enumerate(KT) if j!=i);de=20 if pro else 34;c=f+de/2
        Q.append(obd(s[0]+math.sin(s[2]*D)*c,s[1]+math.cos(s[2]*D)*c,s[2],de,2*min(s[3],27)+12))
    if Q:
        g=unary_union(Q).buffer(13,join_style=2).buffer(-13,join_style=2).difference(vz).buffer(-3,join_style=2).buffer(3,join_style=2);prek=pl.union(RU.buffer(80))
        for p in polys(g,260):
            c=p.centroid;ng=sum(1 for k in KT if p.distance(Point(*k))<10);hala=None
            if ng>=2:
                best=None;r=math.sqrt(p.area/3.14)
                for w in range(0,360,15):
                    for dd in(26,48):
                        q0=translate(p,math.sin(w*D)*dd,math.cos(w*D)*dd).intersection(p.buffer(dd));hx=obd(c.x+math.sin(w*D)*(dd+16),c.y+math.cos(w*D)*(dd+16),w,46,min(150,40+ng*11));pr=hx.intersection(prek).area/hx.area;sc=pr+(0 if hx.intersects(p) else .5)
                        if best is None or sc<best[0]:best=(sc,hx)
                if best[0]<.35:hala=best[1].difference(prek.buffer(6)).difference(p)
            bu.append((13 if ng>1 else 9,0,p))
            if hala is not None:bu+=[(19,1,h) for h in polys(hala,500)]
    X=[]
    for s in st:
        if s[4]==1 and s[3]>=18:f=pred(s)+22;X.append(obd(s[0]+math.sin(s[2]*D)*f,s[1]+math.cos(s[2]*D)*f,s[2],36,2*min(s[3],30)+8))
    vb=unary_union([b[2] for b in bu]) if bu else Polygon()
    if X:bu+=[(13,2,p) for p in polys(unary_union(X).buffer(6,join_style=2).buffer(-6,join_style=2).difference(vz.union(vb.buffer(12))),500)]
    hang=0
    for k,s in enumerate(st):
        if s[4]>=2 and s[3]<=16 and k%3==0 and hang<14:
            q=obd(s[0]+math.sin(s[2]*D)*(s[3]+24),s[1]+math.cos(s[2]*D)*(s[3]+24),s[2],24,30)
            if not q.intersects(vz) and not q.intersects(pl.buffer(3)) and not q.intersects(vb):bu.append((9,3,q));vb=vb.union(q.buffer(4));hang+=1
    bo=[]
    for h,t,p in bu:
        for r in ven(p,150,300,2.0):bo.append([h,t]+r[0])
    ve=None
    if icao in TW:
        try:
            q=ET.parse(TW[icao]).getroot();x,y=P(float(q.find('.//lat').text),float(q.find('.//lon').text));h=float(q.find('.//elev-m').text)
            if math.hypot(x,y)<6000:ve=[round(x),round(y),round(min(110,max(18,h if h<130 else 40)))]
        except Exception:pass
    if ve is None and bo:
        c=max(bo,key=len);ve=[c[2]+20,c[3]+20,38]
    return a[0],dict(z=[round(la0,5),round(lo0,5)],e=round(vyska(la0,lo0)),dr=dr,pa=ven(pv,60),pb=ven(pb,120),st=st,uz=[c for q in uz for c in q],hr=[c for q in hr for c in q],bu=bo,ve=ve,sk=puv)
if __name__=='__main__':
    if len(sys.argv)>1:
        for k in sys.argv[1:]:
            k,o=letiste(next(a[7] for a in A if a[0]==k));print(k,o and {q:(len(o[q]) if isinstance(o[q],list) and q not in('z','ve') else o[q]) for q in o},len(json.dumps(o)));json.dump(o,open(f'/tmp/let_{k}.json','w'))
    else:
        o={};n=0
        if os.path.exists('/home/claude/svet/letpol.pkl') and os.environ.get('ZBYTEK'):o=pickle.load(open('/home/claude/svet/letpol.pkl','rb'))
        with Pool(2) as p:
            for k,v in p.imap_unordered(letiste,[i for i in LE if LE[i][0] not in o],chunksize=20):
                n+=1
                if v:o[k]=v
                if n%500==0:print(n,len(o),flush=True)
        pickle.dump(o,open('/home/claude/svet/letpol.pkl','wb'));print('hotovo',len(o),'se skutecnym stanim',sum(v['sk'] for v in o.values()))
