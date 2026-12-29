# cely svet: relief USGS GMTED2010 a snimky NASA Blue Marble v polovicnim rozliseni (30") -> balicky 4 x 8 stupnu
import sys,os,json,struct,numpy as np,cv2,glob
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'/home/claude/let');from terr import nacti,vyt
N=120;W,H=360*N,180*N
def obraz():
    I=np.memmap('I2.dat',np.uint8,'w+',shape=(2*H,2*W,3))
    for k,(r,c) in {'A1':(0,0),'B1':(0,1),'C1':(0,2),'D1':(0,3),'A2':(1,0),'B2':(1,1),'C2':(1,2),'D2':(1,3)}.items():
        a=cv2.imread(f'bm8/{k}.jpg');I[r*21600:(r+1)*21600,c*21600:(c+1)*21600]=a;print(k,flush=True)
    I.flush()
def vyska():
    E=np.memmap('E.dat',np.uint16,'w+',shape=(H,W));n=0
    for f in sorted(glob.glob('terrain_*.bin')):
        b,_,u,o=nacti(f)
        def g(k):
            la,lo=k;t=o[k];la=la-256 if la>127 else la
            if not t[3] and t[0]<=0:return 0
            q=vyt(b,t);q=q.reshape(240,240) if q.size==57600 else np.zeros((240,240))
            if t[3]:q=np.cumsum(q,1)
            q=np.clip(q,0,None).astype(np.float32).reshape(120,2,120,2).mean((1,3));y=(89-la)*N;x=(lo+180)*N;E[y:y+N,x:x+N]=np.maximum(E[y:y+N,x:x+N],np.round(q).astype(np.uint16));return 1
        n+=sum(ThreadPoolExecutor(2).map(g,list(o)));print(f,len(o),n,flush=True)
    E.flush()
def zeme_():
    V=[];z=np.memmap('Z.dat',np.uint8,'w+',shape=(H,W));z[:]=0
    for f in('ne_10m_land','ne_10m_minor_islands'):
        for x in json.load(open(f'ne/{f}.json'))['features']:
            g=x['geometry']
            for po in ([g['coordinates']] if g['type']=='Polygon' else g['coordinates']):
                p=[np.round((np.array(r,float)[:,:2]-[-180,90])*[N,-N]).astype(np.int64) for r in po];x0,y0=np.clip(p[0].min(0)-2,0,[W-1,H-1]);x1,y1=np.clip(p[0].max(0)+3,1,[W,H])
                if (x1-x0)*(y1-y0)>9e8:
                    t=np.zeros((y1-y0,x1-x0),np.uint8);cv2.fillPoly(t,[(q-[x0,y0]).astype(np.int32) for q in p],1);z[y0:y1,x0:x1]|=t;del t
                else:t=np.zeros((y1-y0,x1-x0),np.uint8);cv2.fillPoly(t,[(q-[x0,y0]).astype(np.int32) for q in p],1);z[y0:y1,x0:x1]|=t
    z.flush();print('pevnina',float(z[::20,::20].mean()))
def dlazdice(q_=54):
    I=np.memmap('I2.dat',np.uint8,'r',shape=(2*H,2*W,3));E=np.memmap('E.dat',np.uint16,'r',shape=(H,W));Z=np.memmap('Z.dat',np.uint8,'r',shape=(H,W));S=4*N;os.makedirs('bal',exist_ok=True);cv2.setNumThreads(1)
    for f in glob.glob('bal/*'):os.remove(f)
    def vyr(A,y,x,S=S):
        H,W=A.shape[:2]
        ys=np.clip(np.arange(y-1,y+S+1),0,H-1);xs=np.arange(x-1,x+S+1)%W
        if xs[0]<xs[-1]:return np.array(A[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1]) if ys[0]!=ys[1] and ys[-1]!=ys[-2] and ys[-1]-ys[0]==S+1 else np.array(A[:,xs[0]:xs[-1]+1][ys])
        return np.array(A[ys[0]:ys[-1]+1])[ys-ys[0]][:,xs]
    def f(k):
        i,J=k;b=[]
        for j in(2*J,2*J+1):
            y=(90-83+4*j)*N;x=((4*i-2)*N)%W
            if y>=H:b+=[b'',b''];continue
            z=vyr(Z,y,x);e=vyr(E,y,x)
            if not z.any() and not e.max()>0:b+=[b'',b''];continue
            more=((z==0)&(e==0)).astype(np.uint8);a=np.zeros((*e.shape,3),np.uint8);a[...,1]=e&255;a[...,2]=e>>8;a[...,0]=more*255
            b+=[cv2.imencode('.webp',vyr(I,2*y,2*x,2*S),[cv2.IMWRITE_WEBP_QUALITY,q_])[1].tobytes(),cv2.imencode('.webp',a,[cv2.IMWRITE_WEBP_QUALITY,101])[1].tobytes()]
        if not any(b):return 0,0,0
        q=struct.pack('<4I',*map(len,b))+b''.join(b);open(f'bal/{i}_{J}.bin','wb').write(q);return len(q),sum(map(len,b[::2])),1
    R=list(ThreadPoolExecutor(2).map(f,[(i,J) for i in range(90) for J in range(18)]));print('balicku',sum(r[2] for r in R),'MB',sum(r[0] for r in R)/1e6,'z toho snimky',sum(r[1] for r in R)/1e6,'nej',max(r[0] for r in R)/1e6)
if __name__=='__main__':
    if sys.argv[1]=='o':obraz()
    if sys.argv[1]=='v':vyska()
    if sys.argv[1]=='z':zeme_()
    if sys.argv[1]=='d':dlazdice()
