import re
src=open('bake.py').read()
exec(src[:src.index("M=[([(6.9,44.1)")])   # souradnice, pobrezi, noise
from PIL import Image;Image.MAX_IMAGE_PIXELS=None
SD='/home/claude/sat/'
gc=lambda *a:np.array(a,np.float32)
def mx(a,b,t):
    t=np.asarray(t,np.float32)
    if t.ndim==2 and (np.ndim(a)==3 or np.ndim(b)==3): t=t[...,None]
    return a*(1-t)+b*t
# inverzni projekce
yy,xx=np.mgrid[0:H,0:W].astype(np.float64)
s_=(xx/PX+S0)*U/6371;c_=-(yy/PX+C0)*U/6371
q=(np.cos(c_)*np.cos(s_))[...,None]*A+(np.cos(c_)*np.sin(s_))[...,None]*E+np.sin(c_)[...,None]*N
lon=np.arctan2(q[...,1],q[...,0])/D;lat=np.arcsin(q[...,2])/D;del q
def samp(f,sea=None,blur=0,it=cv2.INTER_CUBIC):
    i=Image.open(SD+f);w,h=i.size;l0,l1,b0,b1=-24,24,30,58
    c=np.asarray(i.crop((int((l0+180)/360*w),int((90-b1)/180*h),int((l1+180)/360*w),int((90-b0)/180*h)))).astype(np.float32)/255
    if sea is not None:
        m=(~sea(c)).astype(np.float32);a=c*m[...,None];o=c.copy();
        for r in(1,2,4,8,16):
            k=cv2.GaussianBlur(m,(0,0),r);v_=cv2.GaussianBlur(a,(0,0),r)/np.maximum(k,1e-4)[...,None];hole=(m<.5)&(k>.02)&(o is not None)
            f_=hole&(np.abs(o-c).sum(-1)==0);o[f_]=v_[f_]
        c=o
    if blur:c=cv2.GaussianBlur(c,(0,0),blur)
    X=((lon+180)/360*w-int((l0+180)/360*w)-.5).astype(np.float32);Y=((90-lat)/180*h-int((90-b1)/180*h)-.5).astype(np.float32)
    return cv2.remap(c,X,Y,it,borderMode=cv2.BORDER_REPLICATE)
bm=np.clip(samp('bmng.jpg',lambda c:(c[...,2]>c[...,0]*1.25+.02)&(c[...,2]>c[...,1])),0,1)
bs=np.clip(samp('bmng.jpg',blur=3),0,1)
lc=np.clip(samp('NE1_HR_LC.tif',lambda c:c.min(-1)>.985),0,1)
sr=samp('SR_HR.tif');nl=np.clip(samp('lights.jpg').mean(-1)*1.15-.06,0,1)
fine=noise(14,4);mid=noise(300,7);micro=noise(5,3)
lf=land/255.;ld=(land>127).astype(np.uint8)
dl=cv2.distanceTransform(ld,cv2.DIST_L2,5);ds=cv2.distanceTransform(1-ld,cv2.DIST_L2,5)
rel=np.clip((sr-.81)/.19,-3,1)      # skutecny relief, svetlo SZ
rel=np.where(rel<0,rel*1.0,rel*1.0);inv=-np.clip((sr-.81)*3.2,-.85,.85)  # svetlo z opacne strany
# barvy: NASA + jemny krajinny pokryv
snow=np.clip((bm.min(-1)-.42)/.25,0,1)
g=np.clip(bm,0,1)**.60;L0_=g.mean(-1,keepdims=True);g=L0_+(g-L0_)*1.02
gl=lc.mean(-1);lo=cv2.GaussianBlur(gl,(0,0),14);det=np.clip((gl-lo)*2.6,-.42,.30)*(1-snow)
g=g*(1+det[...,None]*gc(1.0,.80,.75))*(1+.16*(fine-.5)+.10*(micro-.5))[...,None]*gc(.98,1.0,.90)
g=mx(g,gc(.95,.97,1.0)*np.ones_like(g),snow*.9)
def px2(P): x,y=px(P[:,0],P[:,1]);return np.round(np.stack([x,y],-1)*16).astype(np.int32)
def feats(f): return json.load(open(SD+f))['features']
def inb(P): return P[:,0].max()>-16 and P[:,0].min()<22 and P[:,1].max()>33 and P[:,1].min()<56
def polys(gm): return [gm['coordinates']] if gm['type']=='Polygon' else gm['coordinates']
def lines(gm): return [gm['coordinates']] if gm['type']=='LineString' else gm['coordinates']
urb=np.zeros((H,W),np.uint8);wat=np.zeros((H,W),np.uint8);rd=np.zeros((H,W),np.uint8);hw=np.zeros((H,W),np.uint8)
for f in feats('urban_areas.json'):
    for p in polys(f['geometry']):
        P=np.array(p[0],float)[:,:2]
        if inb(P):cv2.fillPoly(urb,[px2(P)],255,cv2.LINE_AA,4)
for n_ in('lakes.json','lakes_europe.json'):
    for f in feats(n_):
        if not f['geometry']:continue
        for p in polys(f['geometry']):
            P=np.array(p[0],float)[:,:2]
            if inb(P):cv2.fillPoly(wat,[px2(P)],255,cv2.LINE_AA,4)
for n_,w0 in(('rivers_europe.json',1),('rivers_lake_centerlines.json',2)):
    for f in feats(n_):
        if not f['geometry']:continue
        k=w0 if w0==1 else(2 if (f['properties'].get('scalerank') or 9)<=5 else 1)
        for p in lines(f['geometry']):
            P=np.array(p,float)[:,:2]
            if inb(P):cv2.polylines(wat,[px2(P)],False,255 if k==2 else 170,k,cv2.LINE_AA,4)
for f in feats('roads.json'):
    if not f['geometry']:continue
    big=(f['properties'].get('scalerank') or 9)<=6
    for p in lines(f['geometry']):
        P=np.array(p,float)[:,:2]
        if inb(P):cv2.polylines(hw if big else rd,[px2(P)],False,255,1,cv2.LINE_AA,4)
urb=urb/255.*lf;wm=wat/255.*lf;rd=np.maximum(hw/255.,.45*rd/255.)*lf
g=mx(g,gc(.60,.57,.53)*(.80+.5*micro[...,None]),urb*.50)
g=mx(g,gc(.66,.62,.52)*np.ones_like(g),rd*.16)
g=mx(gc(.72,.67,.52)*np.ones_like(g),g,np.clip(dl/2.2,.35,1))
deep=np.clip(bs**.8*gc(.55,.80,.92),0,1);sea=mx(gc(.030,.125,.25)*np.ones_like(g),deep,.45);sea=mx(sea,gc(.13,.38,.44)*np.ones_like(g),np.exp(-ds/9)*.65)
alb=mx(sea,g,lf);alb=mx(alb,gc(.10,.25,.34)*np.ones_like(g),wm*.85);wl=lf*(1-wm)
cb=noise(210,8,.56);cg=noise(900,3);cloud=np.clip((cb+.55*(cg-.5)-.635)/.17,0,1)**1.2
# nad letisti jasno
sx=xx/PX+S0;sy=yy/PX+C0
for a in(0,L): cloud*=np.clip((np.hypot(sx-a,sy)-.5)/.7,0,1)
cloud=cv2.GaussianBlur(cloud.astype(np.float32),(0,0),1);csh=cv2.warpAffine(cloud,np.float32([[1,0,10],[0,1,14]]),(W,H))
lit=mx(np.float32(1.),1+.95*inv,wl)*(1-.40*csh)
day=np.clip(alb*lit[...,None]*gc(1.06,1.03,1.0),0,1)
dusk=np.clip(.52+.80*inv,0.02,1)
# noc: NASA svetla x skutecna zastavba a silnice
r1=rng.random((H,W)).astype(np.float32)
Lt=urb*(.05+.62*np.clip(nl*1.2,0,1)**1.6)*(.25+1.5*r1**3)+rd*(.05+.42*np.clip(nl*1.5,0,1))*(.5+.8*noise(6,2))
n=420000;x=rng.integers(1,W-1,n);y=rng.integers(1,H-1,n);k=rng.random(n)<nl[y,x]*.85*lf[y,x]
np.maximum.at(Lt,(y[k],x[k]),(.30+.8*rng.random(k.sum())**3).astype(np.float32))
Lt=(.75*Lt+.45*cv2.GaussianBlur(Lt.astype(np.float32),(0,0),1.2)+.38*cv2.GaussianBlur(Lt.astype(np.float32),(0,0),6)+.05*nl*lf)*np.clip(lf+.05,0,1)
aux=np.stack([np.clip(cloud,0,1),np.clip(mx(np.float32(.16),dusk,wl)*(1-.3*csh),0,1),np.clip(Lt,0,1)],-1)
day8=(day[...,::-1]*255).astype(np.uint8);aux8=(aux*255).astype(np.uint8);HW=W//2;OV=32
for nme,im in(('d',day8),('a',aux8)):
    for i,(a,b)in enumerate(((0,HW+OV),(HW-OV,W))): cv2.imwrite(f'{nme}{i}.webp',im[:,a:b],[cv2.IMWRITE_WEBP_QUALITY,80 if nme=='d'else 74])
cv2.imwrite('pv.png',cv2.resize(np.vstack([day8,np.repeat(aux8[...,2:],3,2)]),None,fx=.36,fy=.36,interpolation=cv2.INTER_AREA))
for nm,lo_,la_ in(('PRG',14.26,50.10),('LIS',-9.13,38.77)): print(nm,sc(lo_,la_))
np.savez('proj.npz',A=A,E=E,N=N)

for k,p in dict(P24=(14.2734,50.1159),P06=(14.2262,50.1017),P30=(14.2816,50.0903),P12=(14.2455,50.1083),L20=(-9.1273,38.7969),L02=(-9.1436,38.7661)).items():
    a=sc(*p);o=0 if k[0]=='P' else L;print(k,round((a[0]-o)*180000,1),round(a[1]*180000,1))
