import cv2,numpy as np,os,json
from concurrent.futures import ThreadPoolExecutor
O='/home/claude/let/dl/';I=cv2.imread('/tmp/dem/I.png');E=np.load('/tmp/dem/E.npy');os.makedirs(O+'snimek',exist_ok=True);os.makedirs(O+'relief',exist_ok=True)
S=960;ny,nx=43*240//S+1,72*240//S;I=cv2.copyMakeBorder(I,1,S,1,1,cv2.BORDER_REPLICATE);E=cv2.copyMakeBorder(E,1,S,1,1,cv2.BORDER_REPLICATE);H=43*240
def f(k):
    j,i=k;h=min(S,H-j*S);a=I[j*S:j*S+h+2,i*S:i*S+S+2];e=E[j*S:j*S+h+2,i*S:i*S+S+2]
    more=e.max()==0;p=O+f'snimek/{i}_{j}.webp';cv2.imwrite(p,a,[cv2.IMWRITE_WEBP_QUALITY,35 if more else 62]);s=os.path.getsize(p);r=0
    if not more:
        z=np.zeros((*e.shape,3),np.uint8);z[...,1]=e&255;z[...,2]=e>>8;p=O+f'relief/{i}_{j}.webp';cv2.imwrite(p,z,[cv2.IMWRITE_WEBP_QUALITY,101]);r=os.path.getsize(p)
        assert (cv2.imread(p)==z).all()
    return s,r,(i,j)
R=list(ThreadPoolExecutor(2).map(f,[(j,i) for j in range(-(-H//S)) for i in range(nx)]))
print(len(R),'snimky MB',sum(r[0] for r in R)/1e6,'relief MB',sum(r[1] for r in R)/1e6,'pocet reliefu',sum(r[1]>0 for r in R),'max',max(r[0] for r in R),max(r[1] for r in R))
json.dump(sorted(f'{r[2][0]}_{r[2][1]}' for r in R if r[1]),open(O+'relief.json','w'))
