#!/usr/bin/env python3
"""Skutecny pohyb po zemi (vystupy zem.py za vic dnu) -> app/zem/N.json (6 souboru, ziva verze v Claude ma strop 512 souboru; jen lety, ktere jsou v radu app/lety)
U kazdeho letiste: o = odlety, p = prilety podle volaciho znaku: [x, y, kolikrat tam stal, z kolika dnu, draha, kolikrat, z kolika dnu]
(x, y = stred stani v metrech od stredu letiste, null = stani nezname), a = stani, kde nejcasteji stoji letadla spolecnosti: [x, y, kolikrat, z kolika],
t = kudy letadla opravdu pojizdeji: base64, po 5 bajtech ctverec 25 m (x a y jako int16) a maska osmi smeru jizdy (bit 0 = sever, dal po 45 stupnich po smeru hodin).
pouziti: python data/zem/shrn.py slozka_s_pkl"""
import pickle,sys,json,glob,math,collections,os,base64,struct
import numpy as np
from scipy.spatial import cKDTree
AP={}
for f in glob.glob('app/real/*.json'):AP.update(json.load(open(f,encoding='utf-8')))
NS=6;h=lambda k:sum((i*7+1)*ord(c) for i,c in enumerate(k))
RAD=set()
for f in glob.glob('app/lety/*.json'):
    for od,v in json.load(open(f,encoding='utf-8')).items():
        for r in v[0]:RAD.add((0,od,r[1]));RAD.add((1,r[0],r[1]))
KD={k:cKDTree(np.array([s[:2] for s in a['st']],float)) for k,a in AP.items() if a.get('st') and not a.get('sa')}
def stani(k,p):
    t=KD.get(k)
    if t is None:return None
    d,i=t.query([p[0],p[1]])
    return int(i) if d<=35 else None
def draha(k,P,tr,odlet):
    """ktera draha a kterym smerem: bod pri rozjezdu nebo dojezdu lezi na draze, smer da kurz pri vzletu nebo dosednuti"""
    roz=lambda a,b:abs(((a-b)%360+540)%360-180);R=[]
    for r in AP[k]['dr']:
        ux,uy=r[2]-r[0],r[3]-r[1];l=math.hypot(ux,uy)
        if l>=300:R.append((r,ux/l,uy/l,l,(math.degrees(math.atan2(ux,uy))+360)%360))
    sm=None
    if len(P)>=2:
        dx,dy=float(P[-1][0]-P[0][0]),float(P[-1][1]-P[0][1])
        if math.hypot(dx,dy)>=200:sm=(math.degrees(math.atan2(dx,dy))+360)%360
    if sm is None and tr==tr:sm=tr
    if sm is None:return None
    b=None
    for p in (P[::-1] if odlet else P):
        for r,ux,uy,l,h in R:
            a=(p[0]-r[0])*ux+(p[1]-r[1])*uy;q=abs((p[0]-r[0])*uy-(p[1]-r[1])*ux)
            if q<45 and -150<a<l+150:
                n=r[5] if roz(h,sm)<25 else r[6] if roz(h+180,sm)<25 else None
                if n and (b is None or q<b[0]):b=(q,n)
        if b:return b[1]
    # bez bodu na draze: jen kdyz smeru odpovida jedina draha
    M=[r[5] for r,ux,uy,l,h in R if roz(h,sm)<15]+[r[6] for r,ux,uy,l,h in R if roz(h+180,sm)<15]
    return M[0] if len(M)==1 and M[0] else None
S=collections.defaultdict(lambda:[collections.Counter(),collections.Counter()]);dny=0;vse=0;TK=collections.defaultdict(collections.Counter);BU=25
def toky(DEN):
    """useky pojizdeni jednoho dne -> pocty pruchodu ctvercem v danem smeru"""
    for k,L in DEN.items():
        A=np.concatenate([p[:-1] for p in L]).astype(float);B=np.concatenate([p[1:] for p in L]).astype(float)
        dx=B[:,0]-A[:,0];dy=B[:,1]-A[:,1];d=np.hypot(dx,dy);ok=(d>=12)&(d<=150)&(B[:,2]-A[:,2]<=60)&(B[:,2]>=A[:,2])&(A[:,3]>=2)&(A[:,3]<=45)&(B[:,3]>=2)&(B[:,3]<=45)
        if not ok.any():continue
        A=A[ok];dx=dx[ok];dy=dy[ok];sek=(np.round(np.degrees(np.arctan2(dx,dy))/45).astype(np.int64))%8;Q=[]
        for t in(1/6,.5,5/6):
            ix=np.floor((A[:,0]+dx*t)/BU).astype(np.int64);iy=np.floor((A[:,1]+dy*t)/BU).astype(np.int64);Q.append(((ix+20000)*40000+(iy+20000))*8+sek)
        u,c=np.unique(np.concatenate(Q),return_counts=True);T=TK[k]
        for a,b in zip(u.tolist(),c.tolist()):T[a]+=b
for f in sorted(glob.glob(os.path.join(sys.argv[1],'d*.pkl'))):
    dny+=1;DEN=collections.defaultdict(list)
    for r in pickle.load(open(f,'rb')):
        vse+=1;C=r[0]
        for j in(0,1):
            g=r[5+j]
            if not g or g[0] not in AP:continue
            k,P=g[0],g[1];q=S[(j,k,C)]
            if len(P)>2 and AP[k].get('hr'):DEN[k].append(P)
            if j==0:
                p=P[0];s=stani(k,p) if p[3]<3 and p[2]<-180 else None;F=P[(P[:,3]>=50)&(P[:,2]>-100)]
            else:
                p=P[-1];s=stani(k,p) if p[3]<3 and p[2]>120 else None;F=P[(P[:,3]>=50)&(P[:,2]<100)]
            if s is not None:q[0][s]+=1
            d=draha(k,F,g[2],j==0)
            if d:q[1][d]+=1
    toky(DEN)
O=collections.defaultdict(lambda:{'o':{},'p':{},'a':{},'t':''});A=collections.defaultdict(collections.Counter);ns=nd=0
for (j,k,C),(cs,cd) in S.items():
    v=[None,None,0,0,'',0,0]
    if cs:
        i,c=cs.most_common(1)[0];s=AP[k]['st'][i];v[:4]=[s[0],s[1],c,sum(cs.values())];ns+=1
        for i,c in cs.items():A[(k,C[:3])][i]+=c
    if cd:
        d,c=cd.most_common(1)[0];v[4:]=[d,c,sum(cd.values())];nd+=1
    if (cs or cd) and (j,k,C) in RAD:O[k]['op'[j]][C]=v
for (k,a),c in A.items():
    n=sum(c.values())
    if n>=6:i,m=c.most_common(1)[0];s=AP[k]['st'][i];O[k]['a'][a]=[s[0],s[1],m,n]
nt=0
for k,T in TK.items():
    C=collections.defaultdict(lambda:[0]*8)
    for a,n in T.items():C[a//8][a%8]+=n
    b=bytearray()
    for c,v in sorted(C.items()):
        n=sum(v)
        if n<8:continue
        m=sum(1<<i for i in range(8) if v[i]>=max(2,n*.2))
        if m:b+=struct.pack('<hhB',c//40000-20000,c%40000-20000,m)
    if len(b)>=5*40:O[k]['t']=base64.b64encode(bytes(b)).decode();nt+=1
B=collections.defaultdict(dict)
for k,v in O.items():B[h(k)%NS][k]=v
os.makedirs('app/zem',exist_ok=True);t=0;nej=0
for i in range(NS):
    s=json.dumps(B[i],ensure_ascii=False,separators=(',',':'));t+=len(s);nej=max(nej,len(s));open(f'app/zem/{i}.json','w',encoding='utf-8').write(s)
print('dnu',dny,'letu',vse,'letist',len(O),'s toky',nt,'znaku se stanim',ns,'s drahou',nd,'MB',round(t/1e6,2),'nejvetsi KB',nej//1024)
for k in sys.argv[2:]:
    v=O.get(k,{'o':{},'p':{},'a':{},'t':''});print(k,'odlety',len(v['o']),'se stanim',sum(x[0] is not None for x in v['o'].values()),'prilety',len(v['p']),'se stanim',sum(x[0] is not None for x in v['p'].values()),'spolecnosti',len(v['a']),'ctvercu s provozem',len(v['t'])*3//20)
