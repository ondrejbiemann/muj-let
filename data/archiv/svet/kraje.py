# ktere hotove okoli se nejvic podoba danemu letisti: barva snimku, relief, more, sirka
import json,numpy as np
N=120;H,W=180*N,360*N;I=np.memmap('I2.dat',np.uint8,'r',shape=(2*H,2*W,3));E=np.memmap('E.dat',np.uint16,'r',shape=(H,W));Z=np.memmap('Z.dat',np.uint8,'r',shape=(H,W))
L=json.load(open('out_letiste.json'))['letiste'];K=json.load(open('/home/claude/let/app/kraje.json'));S=json.load(open('/home/claude/let/app/smery.json'));own=K['mame'];st=K['zastup']
def rys(a):
    la,lo=a[2],a[3];y,x=int((90-la)*N),int((lo+180)*N);r=18;xs=np.arange(x-r,x+r)%W;y0=max(r,min(H-r,y));e=E[y0-r:y0+r][:,xs].astype(float)*6.1;z=Z[y0-r:y0+r][:,xs]>0;xi=np.arange(2*x-2*r,2*x+2*r)%(2*W);i=I[2*(y0-r):2*(y0+r)][:,xi].astype(float);m=np.repeat(np.repeat(z,2,0),2,1)
    c=i[m].mean(0) if m.sum()>20 else np.array([40,60,60.]);return np.array([*(c/255*3.2),min(3,e[z].std()/110) if z.sum()>9 else 0,(1-z.mean())*1.6,min(1,abs(la)/60)*1.1])
A={a[0]:a for a in L};F={k:rys(A[k]) for k in own if k in A};U=json.load(open('/home/claude/let/letiste.json'));eu={a[0] for a in U};o={}
for a in L:
    k=a[0]
    if k in own:continue
    if k in st and k in eu:o[k]=st[k];continue
    f=rys(a);o[k]=min(F,key=lambda q:np.linalg.norm(F[q]-f)+(.5 if q=='KEF' else 0))
json.dump(dict(mame=own,zastup=o,smer={k:S[k][2] for k in own}),open('/home/claude/let/app/kraje.json','w'),separators=(',',':'))
print({k:o.get(k) for k in 'JFK LAX DXB DOH SIN BKK HND PEK SYD GRU JNB NBO DEL KEF ANC HNL MIA DEN MEX LIM AKL MLE CPT'.split()},len(o))
