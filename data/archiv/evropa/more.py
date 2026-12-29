import cv2,numpy as np,os,json,pickle
from concurrent.futures import ThreadPoolExecutor
O='/home/claude/let/dl/';E=np.load('/tmp/dem/E.npy');H,W=E.shape;V=pickle.load(open('/home/claude/let/vv.pkl','rb'));z=np.zeros((H,W),np.uint8)
for q in V['z']:
    if q[:,0].max()<-26 or q[:,0].min()>46 or q[:,1].max()<24 or q[:,1].min()>67:continue
    p=np.round((q-[-26,67])*[240,-240]);x0,y0=np.clip(p.min(0)-2,0,[W-1,H-1]).astype(int);x1,y1=np.clip(p.max(0)+3,1,[W,H]).astype(int);t=np.zeros((y1-y0,x1-x0),np.uint8);cv2.fillPoly(t,[np.clip(p-[x0,y0],-30000,30000).astype(np.int32)],1);z[y0:y1,x0:x1]^=t
jadro=cv2.erode(z,np.ones((7,7),np.uint8));more=((E==0)&(jadro==0)).astype(np.uint8)
n,l,st,_=cv2.connectedComponentsWithStats(more,connectivity=4);more[(st[:,4]<40)[l]]=0
print('more',more.mean(),'zeme podle vektoru',z.mean(),'pevnina pod 0',((E==0)&(jadro>0)).mean())
S=960;nx=18;Ep=cv2.copyMakeBorder(E,1,S,1,1,cv2.BORDER_REPLICATE);Mp=cv2.copyMakeBorder(more*255,1,S,1,1,cv2.BORDER_REPLICATE)
def f(k):
    j,i=k;h=min(S,H-j*S);e=Ep[j*S:j*S+h+2,i*S:i*S+S+2];m=Mp[j*S:j*S+h+2,i*S:i*S+S+2];p=O+f'relief/{i}_{j}.webp'
    if m.min()==255:
        if os.path.exists(p):os.remove(p)
        return 0,(i,j)
    a=np.zeros((*e.shape,3),np.uint8);a[...,1]=e&255;a[...,2]=e>>8;a[...,0]=m;cv2.imwrite(p,a,[cv2.IMWRITE_WEBP_QUALITY,101]);assert (cv2.imread(p)==a).all();return os.path.getsize(p),(i,j)
R=list(ThreadPoolExecutor(2).map(f,[(j,i) for j in range(-(-H//S)) for i in range(nx)]));print('MB',sum(r[0] for r in R)/1e6,sum(r[0]>0 for r in R));json.dump(sorted(f'{r[1][0]}_{r[1][1]}' for r in R if r[0]),open(O+'relief.json','w'))
for nm,la,lo in(('Madeira',32.75,-17),('Selvagem melcina',32.95,-16.6),('Amsterdam',52.3,4.77),('Flevoland',52.5,5.5),('IJsselmeer',52.8,5.3),('Benatky',45.5,12.35)):print(nm,more[int((67-la)*240),int((lo+26)*240)],end=' ')
