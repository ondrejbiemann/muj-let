import json,pickle,numpy as np,csv
from gen import P,runways,lokal,D
V=pickle.load(open('vv.pkl','rb'));R=runways();A={a[0]:a for a in json.load(open('app/letiste.json'))};E=np.load('/tmp/dem/E.npy');o={}
def vy(la,lo):
    y,x=int((67-la)*240),int((lo+26)*240);return round(float(np.median(E[max(0,y-1):y+2,max(0,x-1):x+2])*6.096)) if 0<=y<E.shape[0] and 0<=x<E.shape[1] else 0
for k,a in A.items():
    if k in P:
        u,*_,ident=lokal(R[k],V);r=R[k];la,lo=(r[0]+r[2])/2,(r[1]+r[3])/2;o[k]=[round(la,4),round(lo,4),round(float(np.degrees(np.arctan2(u[0],u[1])))%360,1),vy(la,lo),1]
        print(k,ident,o[k][2:4],end='; ')
    elif k in R:
        r=R[k];la,lo=(r[0]+r[2])/2,(r[1]+r[3])/2;o[k]=[round(la,4),round(lo,4),round(float(np.degrees(np.arctan2((r[3]-r[1])*np.cos(la*D),r[2]-r[0])))%360,1),vy(la,lo),0]
    else:o[k]=[a[2],a[3],-1,vy(a[2],a[3]),0]
json.dump(o,open('app/smery.json','w'),separators=(',',':'));print(len(o))
