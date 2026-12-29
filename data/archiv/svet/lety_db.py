"""z dennich zaznamu ADS-B slozi databazi letu: pro kazde letiste odletu lety s cislem, casem (mistni), dny, typem, vyskami a rychlosti"""
import pickle,glob,json,csv,collections,datetime as dt,os,re,math,numpy as np,shutil,sys
from zoneinfo import ZoneInfo
A=json.load(open('out_letiste.json'));TZ=A['pasma'];LE={a[0]:a for a in A['letiste']};ZI=[ZoneInfo(z) for z in TZ]
# kod ICAO dopravce -> IATA a nazev
DO={}
for f in glob.glob('/tmp/q/sd/airlines/**/*.csv',recursive=True):
    for r in csv.DictReader(open(f,encoding='utf-8-sig')):DO[r.get('ICAO') or r.get('Code')]=(r.get('IATA') or '',r.get('Name') or '')
print('dopravcu',len(DO),DO.get('AUA'),DO.get('EZY'),DO.get('WZZ'),DO.get('TVS'))
R=json.load(open('/tmp/q/routes.json'));TR={k:{x['iata']:x for x in v['routes']} for k,v in R.items()}
NA={};[NA.setdefault(c['iata'],c['name']) for v in R.values() for x in v['routes'] for c in x['carriers']]
# trasy podle volacich znaku (Virtual Radar Server standing data) pro lety, ktere mizi z dosahu prijimacu
IC={a[7]:k for k,a in LE.items()};VR={}
for f in glob.glob('/tmp/q/sd/routes/**/*.csv',recursive=True):
    for r in csv.DictReader(open(f,encoding='utf-8-sig')):VR.setdefault(r['Callsign'],[IC.get(x) for x in r['AirportCodes'].split('-')])
def gc(a,b):return 6371*math.acos(max(-1,min(1,math.sin(math.radians(a[0]))*math.sin(math.radians(b[0]))+math.cos(math.radians(a[0]))*math.cos(math.radians(b[0]))*math.cos(math.radians(a[1]-b[1])))))
print('tras podle znaku',len(VR));DOP=collections.Counter()
# vsechny lety se skutecnymi konci
G=collections.defaultdict(list);dny=[];CH=collections.Counter()
for f in sorted(glob.glob('/home/claude/adsb/d*.pkl')):
    d=int(re.search(r'd(\d+)',f).group(1));dny.append(d)
    for r in pickle.load(open(f,'rb')):
        cs,ic,reg,typ,od,kam,t0,t1,out,inn,km,cr,pr,gp,mez,oat,pol,own,desc=r[:19]
        if(od is None)!=(kam is None) and cs in VR and (od or kam) in LE:
            q=VR[cs];zn=od or kam
            if zn in q and len(q)>1:
                i=q.index(zn);x=(q[i+1] if i+1<len(q) else None) if od else (q[i-1] if i else None)
                if x in LE and x!=zn:
                    P=lambda k:(LE[k][2],LE[k][3]);w=gc(P(zn),P(x));kon=(pol[2],pol[3]) if od else (pol[0],pol[1]);d=gc(kon,P(x))
                    if d<w*.97 and gc(P(zn),kon)+d<w*1.2+80 and gc(P(zn),kon)>min(150,w*.2):
                        z_=28*60+(w-0)/(max(600,min(930,(max(gp) or 440)*1.852)))*3600
                        if od:kam=x;t1=t0+z_;inn=None
                        else:od=x;t0=t1-z_;out=None
                        km=w*1.03;mez=9999;DOP[od,kam]+=1
        if od is None or kam is None or od==kam or od not in LE or kam not in LE:CH['konce']+=1;continue
        a,b=LE[od],LE[kam];w=6371*math.acos(min(1,math.sin(math.radians(a[2]))*math.sin(math.radians(b[2]))+math.cos(math.radians(a[2]))*math.cos(math.radians(b[2]))*math.cos(math.radians(a[3]-b[3]))))
        if w<80 or km<w*.85 or km>w*1.6+150:CH['draha']+=1;continue
        mi=(t1-t0)/60;v=w/(mi/60) if mi>0 else 0
        if not 180<v<1150:CH['rychlost']+=1;continue
        G[cs,od,kam].append((d,t0,t1,out,inn,typ,cr,pr,gp,mez,w,oat,reg,pol))
print('doplneno podle znaku',sum(DOP.values()));print('dny',sorted(dny),'letu',sum(map(len,G.values())),'ruznych',len(G),dict(CH))
def skoky(P,w):
    """vyskovy profil: hladiny v setinach stop za stoupanim"""
    P=np.asarray(P);m=P.max();o=[];n=len(P)
    for i in range(3,n-4):
        q=int(round(P[i]/10)*10)
        if P[i]>=m*.72 and abs(P[i]-P[i-1])<8 and(not o or abs(o[-1][1]-q)>=10):o.append((round(i/(n-1),2),q))
    return o[:5]
import re as _r
TT=set(_r.findall(r"(?:^|[ ,{])([A-Z][A-Z0-9]{2,3}): (?:J\(|')",open('/home/claude/p/letadla.js').read()))|set('DHC6 B190 C208 E120 L410 JS32 JS41 SW4 D328 BN2P AN24 AN26 YK42 IL96 T204 AT43 AT44 B461 B462 B463 RJ1H RJ85 RJ70 E50P MD11 C919 AJ27 A306 A30B F50 F27 B722 DC93 PC12 C402 BE20'.split())-{'BE20','E50P'}
CA=_r.compile(r'cargo|fedex|federal express|united parcel|dhl|aerologic|asl airlines|star air|atlas air|kalitta|polar air|western global|swiftair|west atlantic|european air transport|bluebird nordic|amerijet|air transport international|abx air|sf airlines|ameriflight|netjets|martinaire|empire airlines|mountain air|silk way west|kf aero|suparna|tianjin air cargo|postal|coast guard|air force|navy|royal air|army|ambulance|police',_r.I)
print('typu',len(TT));O=collections.defaultdict(list);pocet=0;DR=collections.defaultdict(collections.Counter);PR=collections.defaultdict(collections.Counter)
for (cs,od,kam),L in G.items():
    a,b=LE[od],LE[kam];za,zb=ZI[a[4]],ZI[b[4]];D=[];ap=cs[:3];L=[q for q in L if q[5] in TT]
    if not L or CA.search(DO.get(ap,('',''))[1]):continue
    for q in L:
        lo=dt.datetime.fromtimestamp(q[1],za);D.append((lo.hour*60+lo.minute,lo.weekday(),q))
        if q[13][4]==q[13][4]:DR[od][int(round(q[13][4]/10)*10)%360]+=1
        if q[13][5]==q[13][5]:PR[kam][int(round(q[13][5]/10)*10)%360]+=1
    # ruzne casy tehoz znaku v ruzne dny: vezmi nejcastejsi shluk
    D.sort(key=lambda x:x[0]);best=max(D,key=lambda x:sum(abs(y[0]-x[0])<50 for y in D));S=[y for y in D if abs(y[0]-best[0])<75]
    dep=float(np.median([y[0] for y in S]));blok=float(np.median([(y[2][2]-y[2][1])/60 for y in S]));to=[(y[2][1]-y[2][3])/60 for y in S if y[2][3]];ti=[(y[2][4]-y[2][2])/60 for y in S if y[2][4]]
    typ=collections.Counter(y[2][5] for y in S).most_common(3);dn=0
    for y in S:dn|=1<<y[1]
    q=min((y[2] for y in S),key=lambda q:q[9]);h=skoky(q[7],q[10]) if q[9]<500 else [(.2,int(round(np.median([y[2][6] for y in S])/1000)*10))]
    if not h:h=[(.5,int(round(q[6]/1000)*10))]
    gs=int(np.median([np.median(np.sort(y[2][8])[-12:]) for y in S]));oa=[y[2][11] for y in S if y[2][11] is not None]
    ia,nm=DO.get(ap,('',''));num=cs[3:].lstrip('0');cis=ia+num if ia and num.isdigit() else ''
    ok=ia in[c['iata'] for c in TR.get(od,{}).get(kam,{}).get('carriers',[])] or len(L)>1
    O[od].append([kam,cs,cis,int(dep),int(round(blok)),dn,[t for t,_ in typ],[x for z in h for x in z],gs,int(round(np.median(oa))) if oa else None,int(round(min(35,np.median(to)))) if to else None,int(round(min(25,np.median(ti)))) if ti else None,len(L)])
    pocet+=1
if __name__=='__main__':
    pickle.dump((dict(O),{k:dict(v) for k,v in DR.items()},{k:dict(v) for k,v in PR.items()},DO,NA),open('db.pkl','wb'))
    print('letist odletu',len(O),'zaznamu',pocet)
    for od,kam in(('VIE','CAI'),('PRG','ATH'),('HEL','PRG'),('VIE','DXB'),('JFK','LHR'),('SIN','SYD')):
        print(od,kam);[print('  ',x[1:]) for x in sorted(O[od],key=lambda x:x[3]) if x[0]==kam][:5]
    print('PRG odlety smery',DR['PRG'].most_common(4),'HEL prilety',PR['HEL'].most_common(4))
