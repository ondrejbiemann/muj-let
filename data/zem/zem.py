#!/usr/bin/env python3
"""Pohyb letadel po zemi z ADS-B (adsb.lol, ODbL): jeden den -> u kazdeho letu body na zemi pred vzletem a po pristani.
pouziti (z korene projektu): curl ... | python data/zem/zem.py out.pkl   (na stdin je tar), viz vse.sh"""
import sys,tarfile,gzip,math,pickle,json,os,glob
import numpy as np,orjson
from scipy.spatial import cKDTree
D=math.pi/180
def xyz(la,lo):
    la=np.radians(la);lo=np.radians(lo);return np.stack([np.cos(la)*np.cos(lo),np.cos(la)*np.sin(lo),np.sin(la)],-1)*6371
AP=[]
for f in sorted(glob.glob('app/real/*.json')):
    for k,a in json.load(open(f,encoding='utf-8')).items():AP.append([k,a['z'][0],a['z'][1],a.get('e',0)])
KD=cKDTree(xyz(np.array([a[1] for a in AP]),np.array([a[2] for a in AP])))
def body(k,LA,LO,TT,G,I,t0):
    """body na zemi v metrech od stredu letiste k: [x, y, s od vzletu nebo dosednuti, rychlost v uzlech]"""
    a=AP[k];kx=111320*math.cos(a[1]*D);ky=110950;O=[];px=py=None
    for n,i in enumerate(I):
        x=(LO[i]-a[2])*kx;y=(LA[i]-a[1])*ky
        if px is None or math.hypot(x-px,y-py)>=12 or n==len(I)-1:
            O.append((round(x),round(y),round(TT[i]-t0),round(0 if G[i]!=G[i] else G[i])));px,py=x,y
    return np.array(O,np.int32)
def let(b):
    try:d=orjson.loads(gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b)
    except Exception:return []
    T=d.get('trace');typ=d.get('t')
    if not T or not typ or len(T)<20 or d.get('dbFlags',0)&1:return []
    n=len(T);t=np.array([x[0] for x in T])+d['timestamp'];la=np.array([x[1] for x in T],float);lo=np.array([x[2] for x in T],float)
    zem=np.array([x[3]=='ground' for x in T]);al=np.array([np.nan if x[3] is None else 0. if x[3]=='ground' else x[3] for x in T],float);gs=np.array([np.nan if x[4] is None else x[4] for x in T],float);tr=np.array([np.nan if x[5] is None else x[5] for x in T],float)
    if not zem.any():return []
    nov=np.array([bool((x[6] or 0)&2) for x in T]);cs=[None]*n;c=None
    for i,x in enumerate(T):
        a=x[8]
        if a:
            f=(a.get('flight') or '').strip()
            if f:c=f
        cs[i]=c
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
        s=slice(a,b);A=al[s];Z=zem[s];LA=la[s];LO=lo[s];TT=t[s];G=gs[s];TR=tr[s];vz=np.flatnonzero(~Z&(np.nan_to_num(A,nan=0)>0))
        if len(vz)<12 or np.nanmax(A)<4000:continue
        i0,i1=vz[0],vz[-1];r=[C,d['icao'],typ,float(TT[i0]),float(TT[i1]),None,None]
        g0=np.flatnonzero(Z[:i0]&(TT[:i0]>TT[i0]-3600))
        if len(g0)>=3:
            q,k=KD.query(xyz(LA[g0[-1]],LO[g0[-1]]))
            if q<9 and (A[i0]-AP[k][3]*3.28)<3500:r[5]=(AP[k][0],body(k,LA,LO,TT,G,g0,TT[i0]),float(TR[i0]))
        g1=i1+1+np.flatnonzero(Z[i1+1:]&(TT[i1+1:]<TT[i1]+3000))
        if len(g1)>=3:
            q,k=KD.query(xyz(LA[g1[0]],LO[g1[0]]))
            if q<9 and (A[i1]-AP[k][3]*3.28)<3500:r[6]=(AP[k][0],body(k,LA,LO,TT,G,g1,TT[i1]),float(TR[i1]))
        if r[5] or r[6]:O.append(tuple(r))
    return O
if __name__=='__main__':
    from multiprocessing import Pool
    import time
    tf=tarfile.open(fileobj=sys.stdin.buffer,mode='r|',bufsize=1<<20);t0=time.time()
    def g():
        for m in tf:
            if m.isfile() and 'trace_full' in m.name:
                f=tf.extractfile(m)
                if f:yield f.read()
    R=[];n=0
    with Pool(8) as p:
        for o in p.imap_unordered(let,g(),chunksize=32):
            n+=1;R+=o
            if n%10000==0:print(n,len(R),round(time.time()-t0),flush=True)
    pickle.dump(R,open(sys.argv[1],'wb'));print('letadel',n,'letu',len(R),'odlet na zemi',sum(r[5] is not None for r in R),'prilet na zemi',sum(r[6] is not None for r in R),'s',round(time.time()-t0),flush=True)
