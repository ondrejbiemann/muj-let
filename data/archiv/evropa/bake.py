import numpy as np,cv2,json
rng=np.random.default_rng(3)
U=180.;PX=360 # km/jednotka, px/jednotka
D=np.pi/180
def v(lo,la): return np.stack([np.cos(la*D)*np.cos(lo*D),np.cos(la*D)*np.sin(lo*D),np.sin(la*D)],-1)
A=v(np.float64(14.26),np.float64(50.10));B=v(np.float64(-9.13),np.float64(38.77))
N=np.cross(A,B);N/=np.linalg.norm(N);E=np.cross(N,A)  # N vlevo od smeru letu
L=np.arccos(A@B)*6371/U
S0,S1,C0,C1=-1.9,L+5.2,-3.1,1.5
W=int(np.ceil((S1-S0)*PX/2)*2);H=int((C1-C0)*PX)
def sc(lo,la):
    q=v(np.asarray(lo,float),np.asarray(la,float));s=np.arctan2(q@E,q@A)*6371/U;c=-np.arcsin(np.clip(q@N,-1,1))*6371/U
    return s,c
def px(lo,la): s,c=sc(lo,la);return (s-S0)*PX,(c-C0)*PX
print('L',L,W,H)
F=json.load(open('c.json'))
land=np.zeros((H,W),np.uint8);who=np.zeros((H,W),np.uint8);names={}
for i,f in enumerate(F):
    if not f['g']:continue
    for poly in f['g']:
        for k,r in enumerate(poly):
            r=np.array(r);
            if r[:,0].max()<-25 or r[:,0].min()>40 or r[:,1].max()<28 or r[:,1].min()>65:continue
            x,y=px(r[:,0],r[:,1]);P=np.round(np.stack([x,y],-1)*16).astype(np.int32)
            if k==0:
                cv2.fillPoly(land,[P],255,cv2.LINE_AA,4);cv2.fillPoly(who,[P],i%250+1,cv2.LINE_8,4);names[i%250+1]=f['n']
land=np.maximum(land,cv2.morphologyEx(land,cv2.MORPH_CLOSE,np.ones((3,3))))
# zeme pod trasou
row=who[int((0-C0)*PX)];pr=[];last=None
for k in range(0,1001):
    n=names.get(row[int((k/1000*L-S0)*PX)],'more')
    if n!=last:pr.append((k/1000,n));last=n
print(pr)
def noise(cell,o=6,g=.55,ridge=False):
    out=np.zeros((H,W),np.float32);a=1;t=0
    for _ in range(o):
        if cell<1.5:break
        h,w=int(H/cell)+4,int(W/cell)+4
        b=cv2.warpAffine(rng.random((h,w)).astype(np.float32),np.float32([[cell,0,-cell*1.3],[0,cell,-cell*1.3]]),(W,H),flags=cv2.INTER_CUBIC)
        if ridge:b=1-np.abs(2*b-1);b=b*b
        out+=a*b;t+=a;a*=g;cell/=2.03
    return out/t
def line(pts,w):
    m=np.full((H,W),255,np.uint8);x,y=px(*np.array(pts).T);cv2.polylines(m,[np.round(np.stack([x,y],-1)).astype(np.int32)],False,0,1)
    d=cv2.distanceTransform(m,cv2.DIST_L2,5)/PX*U
    return np.exp(-(d/w)**2)
M=[([(6.9,44.1),(6.9,45.2),(7.2,45.9),(8.2,46.4),(9.6,46.6),(11,46.95),(12.6,47.1),(14.2,46.9)],62,1.),
([(5.9,44.6),(6.3,45.6)],45,.6),([(9.5,47.3),(11.5,47.5),(13.3,47.5)],28,.6),
([(-1.5,43.1),(-.6,42.85),(.6,42.7),(1.6,42.6),(2.4,42.5)],30,.86),
([(-6.6,43.0),(-5,43.1),(-4,43.1)],28,.55),([(-3,42.1),(-2,41.5),(-1.3,40.5)],38,.36),([(-6.9,40.4),(-5.3,40.3),(-4,40.8),(-3.4,41.1)],20,.5),([(-7.7,40.3),(-7.2,40.6)],22,.4),
([(-4,37.2),(-2.8,37.1)],30,.8),([(2.6,45.1),(3,45.6),(3.8,44.8)],55,.36),([(5.8,46.2),(6.6,46.9),(7.2,47.3)],22,.34),([(7,48),(7.1,48.5)],18,.3),([(8,47.8),(8.2,48.5)],20,.3),
([(12.7,49.3),(13.8,48.75)],22,.3),([(12.6,50.35),(13.8,50.75)],18,.27),([(9.2,48.4),(11,48.9)],20,.13),([(-6,38.2),(-3.5,38.4)],30,.2)]
mt=np.zeros((H,W),np.float32)
warp=(noise(60,4)-.5)
for p,w,a in M: mt=np.maximum(mt,a*line(p,w).astype(np.float32))
rd=noise(150,8,.55,True);fine=noise(22,5);mid=noise(300,7)
z=mt*(.35+1.35*rd)*np.clip(1+1.2*warp,.4,1.7)+.05*mid+.035*fine
lf=land/255.
dl=cv2.distanceTransform((land>127).astype(np.uint8),cv2.DIST_L2,5);ds=cv2.distanceTransform((land<=127).astype(np.uint8),cv2.DIST_L2,5)
z*=np.clip(dl/40,0,1)**.5
def shade(sun,k):
    # sun v osach (s,c,nahoru)
    gx=cv2.Sobel(z,cv2.CV_32F,1,0,ksize=3)/8*k;gy=cv2.Sobel(z,cv2.CV_32F,0,1,ksize=3)/8*k
    s=np.array(sun)/np.linalg.norm(sun);return np.maximum((-gx*s[0]-gy*s[1]+s[2])/np.sqrt(gx*gx+gy*gy+1),0)
Y=.20
def cam(r,u,f): return (r*np.sin(Y)+f*np.cos(Y), r*np.cos(Y)-f*np.sin(Y), u)
day=shade(cam(-.55,.62,-.35),32);dusk=shade(cam(-.86,.30,.42),32)
# barvy
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);s=xx/PX+S0
dry=np.clip((s-L*.66)/(L*.10),0,1)*np.clip(1-(s-L*.93)/(L*.07)*.6,.3,1)
seeds=np.full((H,W),255,np.uint8);n=W*H//13;seeds[rng.integers(0,H,n),rng.integers(0,W,n)]=0
_,lab=cv2.distanceTransformWithLabels(seeds,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_CCOMP);r1=rng.random(lab.max()+1)[lab][...,None];r2=rng.random(lab.max()+1)[lab]
c=lambda *a:np.array(a,np.float32)
def mx(a,b,t):
    t=np.asarray(t)[...,None] if np.ndim(t)==2 and not (np.ndim(b)==2) else t
    return a*(1-t)+b*t
green=mx(c(.255,.315,.145),c(.325,.345,.175),r1);_big=noise(16,4)[...,None];green=mx(green,c(.36,.36,.19)[None,None],np.clip((_big-.52)*5,0,.55));green=mx(green,c(.185,.265,.125)[None,None],(r2>.6)*.5)
ochre=mx(c(.47,.40,.25),c(.58,.47,.30),r1);ochre=mx(ochre,c(.33,.33,.18)[None,None],(r2>.72)*.45);ochre=mx(ochre,c(.36,.31,.19)[None,None],np.clip((_big-.5)*5,0,.6))
g=mx(green,ochre,dry*np.clip(.55+1.2*(mid-.4),.2,1))
fo=np.clip((noise(48,6,.62)+.25*mt+.12*(fine-.5)-.50)/.13,0,1)*(1-.45*dry)*.88
g=mx(g,mx(c(.095,.170,.080)[None,None],c(.20,.22,.12)[None,None],dry),fo)
g=mx(g,c(.40,.35,.28)*(.75+.5*fine[...,None]),np.clip((z-.36)/.22,0,1))
sn=np.clip((z+.30*(fine-.5)+.42*(rd-.42)-.66)/.13,0,1);g=mx(g,c(.93,.95,.98)[None,None],sn)
g=mx(c(.62,.57,.42)[None,None],g,np.clip(dl/3.5,0,1))
sea=mx(c(.035,.135,.255)[None,None],c(.12,.37,.43)[None,None],np.exp(-ds/16)*.8);sea=sea*(1+.10*(mid[...,None]-.5))
# reky, jezera
wat=np.zeros((H,W),np.uint8)
def river(p,w=2):
    x,y=px(*np.array(p).T);q=np.stack([x,y],-1);o=[q[0]]
    for a,b in zip(q[:-1],q[1:]):
        k=max(int(np.hypot(*(b-a))/9),1);t=np.linspace(0,1,k+1)[1:,None];nn=np.array([-(b-a)[1],(b-a)[0]]);nn/=np.hypot(*nn)+1e-6
        w0=np.cumsum(rng.normal(0,2.6,k));w0-=np.linspace(0,1,k)*w0[-1];o+=list(a+(b-a)*t+nn*w0[:,None])
    cv2.polylines(wat,[np.round(np.array(o)*16).astype(np.int32)],False,255,w,cv2.LINE_AA,4)
river([(9.4,47.5),(8.6,47.7),(7.6,47.55),(7.6,48.3),(8.2,49),(8.4,49.6),(8.25,50),(7.6,50.35),(7,50.9)],2)
river([(6.15,46.2),(5.6,45.8),(4.83,45.75),(4.8,45),(4.7,44.2),(4.8,43.9),(4.6,43.4)],2);river([(4.85,45.75),(4.85,46.8),(5.4,47.2)],1)
river([(4.0,45.7),(4,46.4),(3.1,47),(2.8,47.6),(1.9,47.9),(.7,47.4),(-.6,47.35),(-1.6,47.2),(-2.1,47.25)],2)
river([(.7,42.9),(1.44,43.6),(.6,44.2),(-.55,44.85),(-.8,45.2)],2);river([(8.8,48),(10,48.4),(11.5,48.75),(12.1,49),(13.45,48.57),(14.3,48.3)],2)
river([(-3.8,42.8),(-2.4,42.45),(-.88,41.65),(.3,41.2),(.8,40.75)],2);river([(-2.8,41.8),(-4,41.6),(-5.7,41.5),(-6.8,41.1),(-8.6,41.14)],2)
river([(-2.6,40.6),(-4,39.86),(-5.5,39.75),(-7.5,39.6),(-8.6,39.2),(-9,38.8)],2);river([(14.4,48.9),(14.4,50.1),(14.5,50.4),(14.1,50.6)],1);river([(1.4,48.6),(2.35,48.85),(4,48.4)],1)
for lo,la,a,b,an in[(6.5,46.42,36,7,20),(9.4,47.62,30,6,-35),(6.85,46.9,19,3.5,40),(8.6,45.95,30,3.5,60),(9.25,46.0,24,2.5,70),(10.7,45.6,25,7,65),(12.45,47.88,8,6,0),(11.3,47.9,10,2.5,80)]:
    t=np.linspace(0,2*np.pi,40);x=a*np.cos(t);y=b*np.sin(t);R=np.radians(an);e=(x*np.cos(R)-y*np.sin(R))/111/np.cos(la*D);n_=(x*np.sin(R)+y*np.cos(R))/111
    X,Yy=px(lo+e,la+n_);cv2.fillPoly(wat,[np.round(np.stack([X,Yy],-1)*16).astype(np.int32)],255,cv2.LINE_AA,4)
wm=(wat/255.)*lf;alb=mx(sea,g,lf);alb=mx(alb,c(.10,.27,.36)[None,None],wm*.9);wl=lf*(1-wm)
# mraky
cb=noise(210,8,.56);cg=noise(900,3);cloud=np.clip((cb+.55*(cg-.5)-.625)/.17,0,1)**1.2
cloud=cv2.GaussianBlur(cloud.astype(np.float32),(0,0),1);csh=cv2.warpAffine(cloud,np.float32([[1,0,10],[0,1,14]]),(W,H))
lit=mx(np.float32(.80),day*1.18+.28,wl)*(1-.42*csh)
dayrgb=np.clip(alb*lit[...,None]*c(1.28,1.24,1.18),0,1)
# mesta
CT=[(14.42,50.08,13),(13.38,49.75,2),(14.47,48.97,1),(16.6,49.2,4),(13.74,51.05,6),(12.37,51.34,6),(11.08,49.45,9),(12.1,49.02,2),(11.58,48.14,16),(10.9,48.37,3),(9.99,48.4,2),(9.18,48.78,13),(8.4,49.01,5),(8.68,50.11,17),(8.47,49.49,9),(9.93,49.79,2),(7,50.94,22),(6.96,49.24,4),(7.85,48,3),(7.75,48.58,6),(7.59,47.56,6),(8.54,47.37,12),(7.45,46.95,4),(6.14,46.2,7),(6.63,46.52,4),(9.19,45.46,28),(7.69,45.07,14),(8.93,44.41,7),(11.4,47.27,2),(13.05,47.8,2),(9.67,45.7,5),(11.34,44.5,6),(6.18,48.69,4),(6.17,49.12,3),(6.13,49.61,2),(5.04,47.32,3),(6.02,47.24,2),(4.83,45.76,17),(5.72,45.19,5),(4.39,45.44,4),(3.09,45.78,3),(2.35,48.86,60),(1.9,47.9,3),(.69,47.39,3),(-.55,47.47,2),(-1.55,47.22,7),(.34,46.58,1.500),(1.26,45.83,2),(-.58,44.84,10),(-1.15,46.16,1.500),(.16,45.65,1),(1.44,43.6,12),(3.88,43.61,5),(4.36,43.84,2),(5.37,43.3,17),(5.93,43.12,5),(7.27,43.7,9),(2.9,42.7,2.500),(-.37,43.3,1.500),(-1.48,43.49,2),(-1.98,43.32,4),(-2.93,43.26,9),(-1.64,42.81,3),(-2.67,42.85,2),(-3.8,43.46,2.500),(-2.45,42.47,1.500),(-3.7,42.34,1.500),(-.89,41.65,7),(2.17,41.39,40),(1.25,41.12,3),(.62,41.61,1.500),(-4.73,41.65,4),(-5.66,40.97,1.500),(-3.7,40.42,55),(-4.02,39.86,1),(-.38,39.47,14),(-5.85,43.36,4),(-5.66,43.54,3),(-5.57,42.6,1.500),(-8.72,42.24,4),(-8.41,43.36,4),(-8.61,41.15,14),(-8.43,41.55,2),(-8.43,40.21,2),(-9.14,38.72,26),(-8.9,38.52,2),(-7.91,38.57,.7),(-6.97,38.88,1.500),(-6.37,39.47,.8),(-5.98,37.39,11),(-4.78,37.88,3),(-4.42,36.72,6),(-3.6,37.18,3),(-7.93,37.02,1.500),(-1.13,37.99,5),(-.48,38.35,4),(-1.86,39,1.500),(-6.34,39,.5),(-5.75,41.5,.6),(-4.11,40.95,.6),(-4.7,40.66,.6),(-8.8,39.74,.8)]
Lt=np.zeros((H,W),np.float32);X,Yc=px(*np.array([(a,b)for a,b,_ in CT]).T);pop=np.array([q for *_,q in CT])
rl=np.zeros((H,W),np.uint8)
for i in range(len(CT)):
    d=np.hypot(X-X[i],Yc-Yc[i]);
    for j in np.argsort(d)[1:4]:
        if d[j]<3.2*PX/1.8:
            a=np.array([X[i],Yc[i]]);b=np.array([X[j],Yc[j]]);k=max(int(d[j]/14),2);t=np.linspace(0,1,k)[:,None];w=np.cumsum(rng.normal(0,3,k));w-=np.linspace(0,1,k)*w[-1];w[0]=0
            nn=np.array([-(b-a)[1],(b-a)[0]])/d[j];cv2.polylines(rl,[np.round((a+(b-a)*t+nn*w[:,None])*16).astype(np.int32)],False,255,1,cv2.LINE_AA,4)
Lt+=.17*(rl/255.)*(.35+.9*noise(9,3))
def dots(x,y,a):
    x=x.astype(int);y=y.astype(int);k=(x>0)&(x<W-1)&(y>0)&(y<H-1);np.maximum.at(Lt,(y[k],x[k]),a[k].astype(np.float32))
for x,y,q in zip(X,Yc,pop):
    if not(-60<x<W+60 and -60<y<H+60):continue
    r=2.6*q**.5+2;n=int(70*q**.95)+20;th=rng.random(n)*2*np.pi;arms=1+.35*np.cos(th*5+rng.random()*6);R_=np.abs(rng.normal(0,1,n))*r*arms
    dots(x+R_*np.cos(th),y+R_*np.sin(th),(.45+.6*rng.random(n)))
    yv,xv=np.ogrid[:H,:W];x0,x1,y0,y1=[int(max(v_,0))for v_ in(x-4*r,x+4*r,y-4*r,y+4*r)]
    sub=Lt[y0:y1,x0:x1]
    if sub.size:sub+=.45*np.exp(-((np.arange(x0,x0+sub.shape[1])-x)[None]**2+(np.arange(y0,y0+sub.shape[0])-y)[:,None]**2)/(2*(r*.75)**2))*(.5+.7*rng.random(sub.shape))
n=260000;x=rng.integers(1,W-1,n);y=rng.integers(1,H-1,n);dn=np.clip((mid[y,x]-.42)*4,0.03,1)**1.3*(1-.55*dry[y,x])*(1-np.clip(mt[y,x]*1.6,0,1))+.5*np.exp(-dl[y,x]/9)
k=rng.random(n)<dn*.95;dots(x[k],y[k],.35+.9*rng.random(k.sum())**3)
Lt=Lt*np.clip(lf,0,1);Lt=.72*Lt+.5*cv2.GaussianBlur(Lt,(0,0),1.1)+.55*cv2.GaussianBlur(Lt,(0,0),5)
aux=np.stack([np.clip(cloud,0,1),np.clip(mx(np.float32(.16),dusk,wl)*(1-.3*csh),0,1),np.clip(Lt,0,1)],-1) # B,G,R
day8=(np.clip(dayrgb,0,1)[...,::-1]*255).astype(np.uint8);aux8=(aux*255).astype(np.uint8)
HW=W//2;OV=32
for nme,im in(('d',day8),('a',aux8)):
    for i,(a,b)in enumerate(((0,HW+OV),(HW-OV,W))): cv2.imwrite(f'{nme}{i}.webp',im[:,a:b],[cv2.IMWRITE_WEBP_QUALITY,82 if nme=='d'else 78])
cv2.imwrite('pv.png',cv2.resize(np.vstack([day8,aux8]),None,fx=.36,fy=.36,interpolation=cv2.INTER_AREA))
json.dump(dict(L=L,S0=S0,C0=C0,W=W,H=H,PX=PX,OV=OV),open('m.json','w'))
