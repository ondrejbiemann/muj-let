import cv2,numpy as np,struct,os,json,collections
from concurrent.futures import ThreadPoolExecutor
cv2.setNumThreads(1);B='bal/';O='/home/claude/let/app/svet/';dec=lambda b:cv2.imdecode(np.frombuffer(b,np.uint8),cv2.IMREAD_UNCHANGED)
def f(n):
    i,J=map(int,n[:-4].split('_'));q=open(B+n,'rb').read();l=struct.unpack('<4I',q[:16]);o=16;b=[]
    for k in range(4):
        u=q[o:o+l[k]];o+=l[k]
        if k&1 and l[k]:
            a=dec(u);e=a[...,1].astype(np.int32)+(a[...,2].astype(np.int32)<<8);r=cv2.dilate(e.astype(np.uint16),np.ones((7,7)))-cv2.erode(e.astype(np.uint16),np.ones((7,7)));st=np.where(r>70,6,np.where(r>26,4,2));z=np.where(e>1,np.maximum(np.round(e/st)*st,1),e).astype(np.int32);a[...,1]=z&255;a[...,2]=z>>8;u=cv2.imencode('.webp',a,[cv2.IMWRITE_WEBP_QUALITY,101])[1].tobytes()
        elif l[k]:u=cv2.imencode('.webp',dec(u),[cv2.IMWRITE_WEBP_QUALITY,48])[1].tobytes()
        b.append(u)
    return (i,J),struct.pack('<4I',*map(len,b))+b''.join(b),sum(map(len,b[1::2]))
G=collections.defaultdict(dict);r=0
for k,q,s in ThreadPoolExecutor(2).map(f,sorted(os.listdir(B))):G[k[0]//3,k[1]//2][k]=q;r+=s
sz={};n=0;t=0
for k in sorted(G):
    P=sorted(G[k]);D=[G[k][p]+b'\0'*(-len(G[k][p])%4) for p in P];o=4+16*len(P);h=b''
    for (i,J),d in zip(P,D):h+=struct.pack('<4I',i,J,o,len(d));o+=len(d);sz[f'{i}_{J}']=n
    open(O+f'{n}.bin','wb').write(struct.pack('<I',len(P))+h+b''.join(D));t+=o;n+=1
json.dump(sz,open(O+'seznam.json','w'),separators=(',',':'));print('baliku',n,'MB',t/1e6,'relief',r/1e6)
