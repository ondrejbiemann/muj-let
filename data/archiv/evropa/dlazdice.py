# relief USGS GMTED2010 (15") a snimky NASA Blue Marble (500 m) -> dlazdice 4x4 stupne s okrajem 1 px
import sys,os,numpy as np,cv2
sys.path.insert(0,'/home/claude/let');from terr import nacti,vyt
cv2.setNumThreads(2);X0,Y1,N,O=-26,67,240,'/home/claude/let/app/';W,H=72*N,43*N
E=np.zeros((H,W),np.uint16);have=np.zeros((43,72),bool)
for f in('eu','af','me'):
    b,n,u,o=nacti(f'/tmp/dem/{f}.bin')
    for (la,lo),t in o.items():
        x,y=lo-X0,Y1-1-la
        if 0<=x<72 and 0<=y<43 and not have[y,x]:
            have[y,x]=1
            if t[3]:E[y*N:y*N+N,x*N:x*N+N]=np.cumsum(vyt(b,t).reshape(N,N),1).clip(0)
print('pokryto',have.mean(),'max m',E.max()*6.096)
for nm,la,lo,h in(('MtBlanc',45.833,6.865,4808),('Praha letiste',50.10,14.26,380),('Snezka',50.736,15.74,1603),('Pico Ruivo',32.759,-16.943,1862),('Teide',28.272,-16.642,3718),('Olymp',40.085,22.35,2917),('Lisabon',38.774,-9.134,114),('Olomouc',49.594,17.25,219)):
    y,x=int((Y1-la)*N),int((lo-X0)*N);print(nm,h,'->',int(E[y,x]*6.096),'okoli max',int(E[y-2:y+3,x-2:x+3].max()*6.096))
np.save('/tmp/dem/E.npy',E)
B=cv2.imread('/tmp/dem/B1.jpg');C=cv2.imread('/tmp/dem/C1.jpg');print(B.shape)
r0=(90-Y1)*N;I=np.concatenate([B[r0:r0+H,(90+X0)*N:],C[r0:r0+H,:46*N]],1);print(I.shape);cv2.imwrite('/tmp/dem/I.png',I)
