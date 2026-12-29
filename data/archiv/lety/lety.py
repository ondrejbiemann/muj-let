#!/usr/bin/env python3
"""Skutecne lety z ADS-B (adsb.lol, ODbL): jeden den -> lety s letisti, casy, profilem vysky a rychlosti, typem letadla.
pouziti: curl ... | lety.py 2026.12.27 out.pkl  (na stdin je tar)"""
import sys,tarfile,gzip,math,pickle,csv,os
from multiprocessing import Pool
import numpy as np,orjson
from scipy.spatial import cKDTree
D=math.pi/180
def xyz(la,lo):
    la=np.radians(la);lo=np.radians(lo);return np.stack([np.cos(la)*np.cos(lo),np.cos(la)*np.sin(lo),np.sin(la)],-1)*6371
AP=[]
for r in csv.DictReader(open('/tmp/q/airports.csv')):
    if r['iata_code'] and (r['scheduled_service']=='yes' or r['type']=='large_airport') and r['type'] in('large_airport','medium_airport','small_airport'):
        AP.append((r['iata_code'],float(r['latitude_deg']),float(r['longitude_deg']),float(r['elevation_ft'] or 0),r['type'][0]))
KD=cKDTree(xyz(np.array([a[1] for a in AP]),np.array([a[2] for a in AP])))
def let(b):
    """vsechny useky dopravniho letadla za den"""
    try:d=orjson.loads(gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b)
    except Exception:return []
    T=d.get('trace');typ=d.get('t')
    if not T or not typ or len(T)<20 or d.get('dbFlags',0)&1:return []
    n=len(T);t=np.array([x[0] for x in T])+d['timestamp'];la=np.array([x[1] for x in T],float);lo=np.array([x[2] for x in T],float)
    zem=np.array([x[3]=='ground' for x in T]);al=np.array([np.nan if x[3] is None else 0. if x[3]=='ground' else x[3] for x in T],float);gs=np.array([np.nan if x[4] is None else x[4] for x in T],float);tr=np.array([np.nan if x[5] is None else x[5] for x in T],float)
    nov=np.array([bool((x[6] or 0)&2) for x in T]);cs=[None]*n;c=None;oat=[]
    for i,x in enumerate(T):
        a=x[8]
        if a:
            f=(a.get('flight') or '').strip()
            if f:c=f
            if a.get('oat') is not None and al[i]>0:oat.append((i,al[i],a['oat'],a.get('ws'),a.get('wd')))
        cs[i]=c
    # delice useku: novy usek podle readsb, zmena volaciho znaku na zemi, delsi stani
    rez=[0]
    for i in range(1,n):
        if nov[i] or (cs[i]!=cs[i-1] and cs[i-1] and cs[i] and (zem[i] or al[i]<1500 or t[i]-t[i-1]>1500)) or t[i]-t[i-1]>5*3600:rez.append(i)
    rez.append(n);O=[]
    for a,b in zip(rez,rez[1:]):
        if b-a<15:continue
        C=[x for x in cs[a:b] if x]
        if not C:continue
        C=max(set(C),key=C.count)
        if len(C)<4 or not C[:3].isalpha() or not C[3].isdigit():continue
        s=slice(a,b);A=al[s].copy();Z=zem[s];LA=la[s];LO=lo[s];TT=t[s];G=gs[s];vz=np.flatnonzero(~Z&(np.nan_to_num(A,nan=0)>0))
        if len(vz)<12 or np.nanmax(A)<4000:continue
        P=xyz(LA,LO)
        def letiste(i,krok):
            dd,j=KD.query(P[i],k=4);best=None
            for q,k in zip(dd,j):
                if q>(9 if AP[k][4]=='l' else 6):continue
                h=(A[i] if not Z[i] else AP[k][3])-AP[k][3]
                if h>3500:continue
                w=q+(0 if AP[k][4]=='l' else 1.5)
                if best is None or w<best[0]:best=(w,AP[k][0])
            return best and best[1]
        i0,i1=vz[0],vz[-1];od=letiste(i0,1);kam=letiste(i1,-1)
        if od is None and kam is None:continue
        g0=np.flatnonzero(Z[:i0]&(np.nan_to_num(G[:i0],nan=0)>1));g1=np.flatnonzero(Z[i1:]&(np.nan_to_num(G[i1:],nan=0)>1))
        out=TT[g0[0]] if len(g0) and TT[i0]-TT[g0[0]]<3600 else None;inn=TT[i1+g1[-1]] if len(g1) and TT[i1+g1[-1]]-TT[i1]<3000 else None
        # draha od odletu do priletu (podil) a profil
        dl=np.linalg.norm(np.diff(P[i0:i1+1],axis=0),axis=1);x=np.concatenate([[0],np.cumsum(dl)]);km=float(x[-1])
        if km<60:continue
        ok=~np.isnan(A[i0:i1+1]);y=A[i0:i1+1][ok];xx=x[ok]
        if len(y)<10:continue
        y=np.where(y<-1000,0,y);F=np.linspace(0,1,33);pr=np.interp(F*km,xx,y);gg=G[i0:i1+1];k2=~np.isnan(gg);gp=np.interp(F*km,x[k2],gg[k2]) if k2.sum()>5 else np.zeros(33)
        mez=float(np.max(np.diff(x))) if len(x)>1 else 0
        cr=np.nanpercentile(y,97);V=[q for q in oat if a+i0<=q[0]<=a+i1 and q[1]>cr-3000]
        O.append((C,d['icao'],d.get('r'),typ,od,kam,float(TT[i0]),float(TT[i1]),out and float(out),inn and float(inn),km,float(cr),np.round(pr/100).astype(np.int16),np.round(gp).astype(np.int16),mez,float(np.median([q[2] for q in V])) if V else None,(float(LA[i0]),float(LO[i0]),float(LA[i1]),float(LO[i1]),float(tr[a+i0]),float(tr[a+i1])),d.get('ownOp'),d.get('desc'),np.stack([np.interp(np.linspace(0,1,17)*km,x,LA[i0:i1+1]),np.interp(np.linspace(0,1,17)*km,x,LO[i0:i1+1])],-1).astype(np.float32)))
    return O
if __name__=='__main__':
    tf=tarfile.open(fileobj=sys.stdin.buffer,mode='r|',bufsize=1<<20)
    def g():
        for m in tf:
            if m.isfile() and 'trace_full' in m.name:
                f=tf.extractfile(m)
                if f:yield f.read()
    R=[];n=0
    with Pool(2) as p:
        for o in p.imap_unordered(let,g(),chunksize=24):
            n+=1;R+=o
    pickle.dump(R,open(sys.argv[2],'wb'));print(sys.argv[1],'letadel',n,'useku',len(R),'oba konce',sum(r[4] is not None and r[5] is not None for r in R),flush=True)
