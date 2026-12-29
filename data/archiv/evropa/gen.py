import numpy as np,cv2,ctypes,json,base64,csv,sys,pickle,os
from scipy.spatial import cKDTree
from scipy.interpolate import CubicSpline
D=np.pi/180;K=2.;SD='/home/claude/sat/'
# kod: such=sucho 0..1, kop=kopce, svah=strmost ostrova od more, les, bila=bile zdi, st=strecha, rozp=rozptylene domy, ves, jeh=jehlicnany, poust, lava, snih
R1=(.52,.29,.20);R2=(.62,.36,.24);RG=(.36,.33,.34);RD=(.42,.24,.19);RP=(.62,.56,.46);RB=(.30,.30,.34)
Z=dict(such=0,kop=70,svah=0,les=.5,bila=.2,st=R1,rozp=0,ves=7,jeh=.35,poust=0,lava=0,vez=.02)
P=dict(PRG={},BRQ=dict(kop=60),VIE=dict(kop=35,les=.3),MUC=dict(kop=40),FRA=dict(kop=50,vez=.06,les=.7),ZRH=dict(kop=190,les=.7,jeh=.8,bila=.5),BER=dict(kop=25,les=.7,jeh=.7),
LHR=dict(kop=25,les=.3,st=RD,vez=.05,ves=9),MAN=dict(kop=60,les=.25,st=RD),EDI=dict(kop=130,les=.3,st=RG,such=.1),DUB=dict(kop=40,les=.2,st=RG),CDG=dict(kop=25,les=.3,st=RG,bila=.6),NCE=dict(kop=260,svah=260,les=.6,bila=.8,st=R2,such=.35,rozp=.5),
AMS=dict(kop=4,les=.15,st=RD,vez=.03),CPH=dict(kop=10,les=.25,st=R1),ARN=dict(kop=50,les=.9,jeh=.95,st=RD),HEL=dict(kop=30,les=.9,jeh=.9,st=RG),KEF=dict(kop=60,les=0,st=RB,bila=.8,lava=1,ves=2),
BCN=dict(kop=120,les=.35,bila=.6,st=R2,such=.45,vez=.04,jeh=.2),MAD=dict(kop=90,les=.2,bila=.7,st=R2,such=.8,vez=.05),AGP=dict(kop=220,les=.25,bila=1,st=R2,such=.7,rozp=.35),PMI=dict(kop=110,les=.4,bila=.9,st=R2,such=.55,rozp=.2),LIS=dict(kop=90,les=.25,bila=1,st=R2,such=.4,vez=.03),
FNC=dict(kop=150,svah=560,les=.55,bila=1,st=(.72,.36,.20),such=.05,rozp=1,ves=3,jeh=.25,vez=.01),TFS=dict(kop=120,svah=430,les=.08,bila=1,st=RP,such=.85,rozp=.35,lava=.45,jeh=.3),LPA=dict(kop=130,svah=330,les=.08,bila=1,st=RP,such=.9,rozp=.3,lava=.25),
FCO=dict(kop=30,les=.35,bila=.6,st=R2,such=.4,jeh=.15),NAP=dict(kop=170,les=.4,bila=.7,st=R2,such=.35,rozp=.4),VCE=dict(kop=4,les=.2,bila=.5,st=R2,such=.1),MXP=dict(kop=60,les=.6,bila=.5,st=R2),CTA=dict(kop=200,les=.3,bila=.8,st=R2,such=.5,lava=.4,rozp=.3),
SPU=dict(kop=300,svah=220,les=.35,bila=.8,st=(.66,.36,.22),such=.45,rozp=.3),DBV=dict(kop=320,svah=330,les=.4,bila=.9,st=(.68,.36,.22),such=.4,rozp=.3),CFU=dict(kop=220,les=.7,bila=.9,st=R2,such=.35,rozp=.3),
ATH=dict(kop=230,les=.2,bila=1,st=RP,such=.75,rozp=.25),HER=dict(kop=260,svah=200,les=.2,bila=1,st=RP,such=.7,rozp=.4),RHO=dict(kop=200,svah=150,les=.35,bila=1,st=RP,such=.6,rozp=.3),
IST=dict(kop=70,les=.7,bila=.5,st=R1,such=.2,vez=.06),AYT=dict(kop=60,les=.35,bila=1,st=R2,such=.5,vez=.05),LCA=dict(kop=40,les=.12,bila=1,st=RP,such=.9),TLV=dict(kop=30,les=.2,bila=1,st=RP,such=.65,vez=.08),CAI=dict(kop=30,les=0,bila=.6,st=RP,such=1,poust=1,vez=.05),HRG=dict(kop=70,les=0,bila=1,st=RP,such=1,poust=1,rozp=.03),
BUD=dict(kop=30,les=.35),WAW=dict(kop=10,les=.55,jeh=.7,vez=.05),SOF=dict(kop=200,les=.5),OTP=dict(kop=8,les=.3))
def runways():
    ap={r['iata_code']:r['ident'] for r in csv.DictReader(open('airports.csv')) if r['iata_code']};iv={v:k for k,v in ap.items()};o={}
    for r in csv.DictReader(open('runways.csv')):
        k=iv.get(r['airport_ident'])
        if not k or r['closed']=='1':continue
        try:v=[float(r[x]) for x in('le_latitude_deg','le_longitude_deg','he_latitude_deg','he_longitude_deg','length_ft')]
        except ValueError:continue
        if k not in o or v[4]>o[k][4]:o[k]=v+[r['le_ident'],r['he_ident']]
    return o
def vektory():
    if os.path.exists('vv.pkl'):return pickle.load(open('vv.pkl','rb'))
    V={'z':[],'m':[],'r':[],'v':[]}
    for f in json.load(open('/home/claude/g/c.json')):
        for po in f['g'] or []:
            for r in po:V['z'].append(np.array(r,float)[:,:2])
    def pol(g):return [g['coordinates']] if g['type'] in('Polygon','LineString') else g['coordinates']
    for f,k in(('urban_areas.json','m'),('lakes.json','v'),('lakes_europe.json','v'),('rivers_europe.json','r'),('rivers_lake_centerlines.json','r')):
        for x in json.load(open(SD+f))['features']:
            if x['geometry']:
                for p in pol(x['geometry']):V[k].append(np.array(p if k=='r' else p[0],float)[:,:2])
    pickle.dump(V,open('vv.pkl','wb'));return V
G=8;S0,C0=16000,-3200;W,H=1520,800;SM=23350
def sm(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def mx(a,b,t):return a*(1-t[...,None])+b*t[...,None]
wk=lambda *a:np.array(a,np.float32)[None,None]
fp=lambda a:a.ctypes.data_as(ctypes.POINTER(ctypes.c_float))
def lokal(rw,V,strana=None):
    la=(rw[0]+rw[2])/2;lo=(rw[1]+rw[3])/2;mx_=111320*np.cos(la*D);my=110950
    e=(rw[3]-rw[1])*mx_;n=(rw[2]-rw[0])*my;l=np.hypot(e,n);u=np.array([e,n])/l
    def pr(P,u):x=(P[:,0]-lo)*mx_;y=(P[:,1]-la)*my;return np.stack([(x*u[0]+y*u[1])/K+SM,(x*u[1]-y*u[0])/K],-1)
    def ras(key,u,line=0,ex=0):
        im=np.zeros((H,W),np.uint8);Q=[]
        for P in V[key]:
            if P[:,0].max()<lo-.5 or P[:,0].min()>lo+.5 or P[:,1].max()<la-.4 or P[:,1].min()>la+.4:continue
            q=np.round((pr(P,u)-[S0,C0])/G*16);Q.append(np.clip(q,-4e6,4e6).astype(np.int32))
        if line:cv2.polylines(im,Q,False,255,line,cv2.LINE_8,4)
        elif key=='z':
            for q in Q:t=np.zeros_like(im);cv2.fillPoly(t,[q],255,cv2.LINE_8,4);im^=t
        else:
            for q in Q:cv2.fillPoly(im,[q],255,cv2.LINE_8,4)
        return im
    z=ras('z',u);y0=int(-C0/G);sea=lambda a:(a==0)[:, 700:1130]
    p=sea(z)[y0+8:y0+90].mean();m=sea(z)[y0-90:y0-8].mean()
    if p>m or(p==m and strana):u=-u;z=ras('z',u);ident=rw[6]
    else:ident=rw[5]
    return u,z,ras('m',u),ras('r',u,1),ras('v',u),ident
def bake(kod,rw,V,out='L/'):
    p={**Z,**P[kod]};rng=np.random.default_rng(sum(map(ord,kod))*7);lib=ctypes.CDLL('./er.so')
    X,Y=np.meshgrid(np.arange(W)*G+S0+4.,np.arange(H)*G+C0+4.);X=X.astype(np.float32);Y=Y.astype(np.float32);h2=(H*2,W*2)
    def noise(cell,o=6,g=.5,ridge=False,shape=(H,W),k=1.):
        h,w=shape;ou=np.zeros(shape,np.float32);a=1;t=0;cell=cell/G*k
        for _ in range(o):
            if cell<1.3:break
            b=cv2.warpAffine(rng.random((int(h/cell)+5,int(w/cell)+5)).astype(np.float32),np.float32([[cell,0,-cell*(1+rng.random())],[0,cell,-cell*(1+rng.random())]]),(w,h),flags=cv2.INTER_CUBIC)
            if ridge:b=1-np.abs(2*b-1);b=b*b
            ou+=a*b;t+=a;a*=g;cell/=2.07
        return ou/t
    u,z,mst,rk,vo,ident=lokal(rw,V)
    wq=[((noise(700,3)-.5)*70).astype(np.float32) for _ in(0,1)];gj,gi_=np.mgrid[0:H,0:W].astype(np.float32);rk=cv2.remap(rk,gi_+wq[0],gj+wq[1],cv2.INTER_NEAREST);rk=cv2.morphologyEx(rk,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)) if rk.any() else rk;mez=noise(620,4)
    n1=noise(1500,7);n2=noise(500,6);rg=noise(1200,8,.5,True);wob=noise(900,5)-.5;wj=noise(260,5)-.5
    dt=lambda m:cv2.distanceTransform(m.astype(np.uint8),cv2.DIST_L2,5)*G
    more=(z==0)|(vo>0);wd=np.where(more,dt(more),-dt(~more)).astype(np.float32) if more.any() else np.full((H,W),-9000.,np.float32)
    wd=np.where(wd>-3000,wd+150*wob+170*wj,wd)
    rv=28-dt(rk==0) if rk.any() else np.full((H,W),-9000.);rv=rv+26*wj;ri=(rv>0)&(wd<0);wd=np.maximum(wd,rv)
    a,b=22600,24100;rect=np.maximum(np.maximum(a-230-X,X-b-230),np.maximum(-Y-105,Y-470))+46*wj+30*wob;wd=np.minimum(wd,rect-34).astype(np.float32);ri&=rect>40
    inl=np.clip(-wd,0,9999);seaD=dt(z>0) if (z==0).any() else np.full((H,W),9999.)
    h=22+p['kop']*(1.5*(n1-.36)+.9*np.clip(rg-.3,0,1)*sm(300,1500,np.abs(Y)))*1.15+22*(n2-.5)*min(1,p['kop']/40)
    if p['svah']:h=h*.6+p['svah']*(sm(60,2300,seaD+500*wob)+.55*sm(24500,26500,X)*sm(60,900,seaD))*(.62+.75*np.clip(rg-.12,0,1))+60*sm(20,200,seaD)
    h=np.maximum(h,3);bank=sm(-260 if p['svah']==0 else -90,10,wd+40*(n2-.5));h=h*(1-bank*.94)+2.5*bank
    d=np.maximum(np.maximum(a-260-X,X-b-260),np.maximum(-Y-130,Y-500));f=1-sm(0,300,d);h=h*(1-f)+26*f
    cor=1-sm(90,460,np.abs(Y));li=26+np.where(X<a,(a-X)*.045,np.clip(X-b-260,0,9999)*(.05 if p['kop']<100 else .42));h=np.where(h>li,h*(1-cor)+np.minimum(h,li+.2*(h-li))*cor,h)
    m=np.clip(.08+min(1,(p['kop']+p['svah'])/420),0,1)*(1-bank)
    lib.erode(fp(h:=np.ascontiguousarray(h.astype(np.float32))),fp(m:=np.ascontiguousarray(m.astype(np.float32))),W,H,600000);h=h*.7+cv2.GaussianBlur(h,(0,0),.8)*.3
    d=np.maximum(np.maximum(a-200-X,X-b-200),np.maximum(-Y-85,Y-470));f=1-sm(0,70,d);h=h*(1-f)+26*f
    water=wd>0;h=np.where(water,0,np.maximum(h,1.2+np.clip(-wd,0,40)*.12)).astype(np.float32)
    gx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3)/8/G;gy=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3)/8/G;slope=np.hypot(gx,gy)
    P2=G/2;B=[];TREE=[];urb=np.zeros(h2,np.uint8);street=np.zeros(h2,np.uint8);road=np.zeros(h2,np.uint8)
    gi=lambda x,y:(np.clip((np.asarray(y)-C0)/G,0,H-1).astype(int),np.clip((np.asarray(x)-S0)/G,0,W-1).astype(int))
    occ=lambda x,y:a-330<x<b+330 and -115<y<470
    occ2=lambda x,y:abs(y)<70 and a-900<x<b+900
    px=lambda x,y:((x-S0)/P2,(y-C0)/P2)
    mst=cv2.GaussianBlur(mst,(0,0),6);city=mst/255.*np.clip(1.1-.9*np.clip(slope-.12,0,1)*3,0,1)
    CIT=[]
    # hustota jadra: vzdalenost od kraje zastavby
    jad=np.clip(cv2.distanceTransform((mst>127).astype(np.uint8),cv2.DIST_L2,5)*G/900,0,1)
    if (mst>127).mean()>.004:
        th=rng.random()*1.5;bw,bd,stw=66,50,9
        nx=int(W*G/(bw+stw))+30
        for i in range(-nx//2,nx//2):
            for j in range(-nx//2,nx//2):
                ux=i*(bw+stw);vy=j*(bd+stw);x=ux*np.cos(th)-vy*np.sin(th)+S0+W*G/2+60*np.sin(vy/700);y=ux*np.sin(th)+vy*np.cos(th)+60*np.sin(ux/800)
                if not(S0+60<x<S0+W*G-60 and -3150<y<3150) or occ(x,y):continue
                I=gi(x,y)
                if mez[I]<.485+.05*(abs(y)>1500)-.07*jad[I] or abs(y)>2700:continue
                if city[I]<.32+.4*rng.random()*(n2[I]) or wd[I]>-34 or slope[I]>.42:continue
                CIT.append((x,y,th+.04*np.sin(vy/500),bw,bd,stw,jad[I]))
    sidla=[]
    for _ in range(300):
        if len(sidla)>=p['ves']:break
        x=rng.uniform(S0+400,S0+W*G-400);y=rng.uniform(-2300,2300);I=gi(x,y)
        if occ(x,y) or abs(y)<260 or wd[I]>-120 or slope[I]>.3 or mst[I]>60 or any(np.hypot(x-q[0],y-q[1])<900 for q in sidla):continue
        sidla.append((x,y));R=rng.uniform(260,430);th=rng.random()*1.5;bw,bd,stw=50,40,8;N=int(R/bd)+1
        for i in range(-N,N+1):
            for j in range(-N,N+1):
                ux=i*(bw+stw);vy=j*(bd+stw);xx=x+ux*np.cos(th)-vy*np.sin(th);yy=y+ux*np.sin(th)+vy*np.cos(th);r=np.hypot(xx-x,yy-y)/R*(1+.35*np.sin(np.arctan2(yy-y,xx-x)*3+x));I=gi(xx,yy)
                if r>1 or rng.random()<max(0,(r-.5)*1.5) or occ(xx,yy) or wd[I]>-34 or slope[I]>.4:continue
                CIT.append((xx,yy,th,bw,bd,stw,-1. if r>.3 else 0.))
        B.append((x,y,th,8,15,11,3))
    nz=0
    for x,y,th,bw,bd,stw,core in CIT:
        if occ2(x,y):continue
        c,s=np.cos(th),np.sin(th)
        for mm,e,val in((street,stw/2,255),(urb,0,int(150+100*rng.random()))):
            q=np.array([[px(x+dx*c-dy*s,y+dx*s+dy*c) for dx,dy in((-bw/2-e,-bd/2-e),(bw/2+e,-bd/2-e),(bw/2+e,bd/2+e),(-bw/2-e,bd/2+e))]]);cv2.fillPoly(mm,[np.round(q*16).astype(np.int32)],val,cv2.LINE_AA,4)
        big=core>=0 and bw>60
        if big and rng.random()<.07:
            for _ in range(14):TREE.append((x+(rng.random()-.5)*bw*.9,y+(rng.random()-.5)*bd*.9,.8+.5*rng.random(),1))
            continue
        if big and core>.35 and rng.random()<p['vez']*(1+core*2) and abs(y)>420:B.append((x,y,th,20+8*rng.random(),18+6*rng.random(),28+38*rng.random()*core,2));continue
        fl=1 if p['st'] in(RP,) else 0;pf=.75 if fl else .1
        if (big and core>.22+.3*rng.random()) or(not big and core==0):
            hb=7.5+5*max(core,0);nx_=max(2,int(bw/13));ny_=max(2,int(bd/13));lw=bw/nx_;ld=11
            for e in(-1,1):
                for q_ in range(nx_):
                    if rng.random()<.07:continue
                    dx=-bw/2+(q_+.5)*lw;dy=e*(bd/2-ld/2);B.append((x+dx*c-dy*s,y+dx*s+dy*c,th,lw*.99,ld,hb*(.8+.5*rng.random()),1 if rng.random()<pf else 0))
                for q_ in range(1,ny_-1):
                    dy=-bd/2+(q_+.5)*bd/ny_;dx=e*(bw/2-ld/2);B.append((x+dx*c-dy*s,y+dx*s+dy*c,th+np.pi/2,bd/ny_*.99,ld,hb*(.8+.5*rng.random()),1 if fl else 0))
        else:
            for e in(-1,1):
                for q_ in range(2):
                    if rng.random()<.2:continue
                    dx=-bw/2+(q_+.5)*bw/2+rng.normal()*2;dy=e*(bd*.24)+rng.normal()*2;B.append((x+dx*c-dy*s,y+dx*s+dy*c,th+(np.pi/2 if rng.random()<.3 else 0),9+4*rng.random(),7.5+2*rng.random(),4.6+2*rng.random(),1 if rng.random()<pf else 0))
                    if rng.random()<(.8 if not p['poust'] else .1):TREE.append((x+dx*c-(dy+9)*s,y+dx*s+(dy+9)*c,.45+.35*rng.random(),1))
    # rozptylene domy po svazich
    if p['rozp']:
        lim_=360 if p['svah'] else 200;n=int(24000*p['rozp']);xs=rng.uniform(S0+100,S0+W*G-100,n);ys=rng.uniform(-2600,2600,n)
        for x,y in zip(xs,ys):
            I=gi(x,y);k=np.clip(1.15-h[I]/lim_,0,1)*sm(.38,.62,n2[I]+.12)
            if wd[I]>-24 or slope[I]>.75 or occ(x,y) or occ2(x,y) or rng.random()>k or mst[I]>127:continue
            B.append((x,y,np.arctan2(gy[I],gx[I])+np.pi/2+rng.normal()*.15,9+6*rng.random(),8+3*rng.random(),5+3.5*rng.random(),1 if p['st']==RP and rng.random()<.75 else 0));nz+=1
            jx,jy=px(x,y);cv2.circle(urb,(int(jx),int(jy)),3,190,-1)
            if rng.random()<.6:TREE.append((x+rng.normal()*13,y+rng.normal()*13,.45+.4*rng.random(),1))
    # silnice: spojnice sidel, pobrezni silnice
    uzly=[(q[0],q[1]) for q in sidla]+[(22300,-560 if not water[gi(22300,-560)] else 640),(24400,640)]
    if CIT:
        for i in rng.integers(0,len(CIT),7):uzly.append(CIT[i][:2])
    U_=np.array(uzly,float);CEST=[]
    for i in range(len(U_)):
        d=np.hypot(*(U_-U_[i]).T)
        for j in np.argsort(d)[1:4]:
            if j<i and i in np.argsort(np.hypot(*(U_-U_[j]).T))[1:4]:continue
            n_=max(3,int(d[j]/420));t=np.linspace(0,1,n_)[:,None];q=U_[i]*(1-t)+U_[j]*t;q[1:-1]+=rng.normal(0,80,(n_-2,2));cs=CubicSpline(np.arange(n_),q);z_=cs(np.linspace(0,n_-1,96))
            if np.any([(a-300<v[0]<b+300 and -110<v[1]<470) for v in z_]):continue
            if water[gi(z_[:,0],z_[:,1])].mean()>.12:continue
            CEST.append(np.round(z_).astype(int).ravel().tolist());q=cs(np.linspace(0,n_-1,n_*24));cv2.polylines(road,[np.round(np.stack(px(q[:,0],q[:,1]),-1)*16).astype(np.int32)],False,255,2,cv2.LINE_AA,4)
    up=lambda a_,i=cv2.INTER_LINEAR:cv2.resize(a_.astype(np.float32),(W*2,H*2),interpolation=i)
    WD=up(wd,cv2.INTER_CUBIC);HH=up(h);SL=up(slope);XX=up(X);YY=up(Y);one=np.ones((*h2,3),np.float32)
    F2=noise(260,6,shape=h2,k=2);F3=noise(60,4,shape=h2,k=2);F1=noise(1300,6,shape=h2,k=2);SP=np.clip(p['such']+.5*(F1-.5),0,1)*np.ones(h2,np.float32)
    q_=21000;sx=rng.integers(0,W*2,q_);sy=rng.integers(0,H*2,q_);gy2,gx2=np.mgrid[0:H*2,0:W*2]
    Dd,I=cKDTree(np.stack([sx*.62,sy*1.25],-1)).query(np.stack([gx2.ravel()*.62+F2.ravel()*7,gy2.ravel()*1.25+F2.ravel()*7],-1),k=2);edge=(Dd[:,1]-Dd[:,0]).reshape(h2);I=I[:,0].reshape(h2)
    pal=np.array([[.33,.40,.21],[.40,.45,.25],[.48,.47,.30],[.56,.51,.36],[.28,.36,.19],[.45,.39,.29],[.36,.43,.23],[.52,.49,.33]],np.float32);pes=np.array([[.68,.52,.31],[.76,.60,.37],[.58,.44,.27],[.70,.58,.36],[.50,.45,.24],[.79,.66,.44],[.62,.42,.26],[.55,.50,.27]],np.float32)
    pk=rng.integers(0,8,q_)[I];pt=(.88+.24*rng.random(q_))[I];g=mx(pal[pk],pes[pk],SP)*pt[...,None]
    grass=mx(wk(.31,.38,.20)*one,wk(.60,.50,.32),SP*.85);far=np.clip(sm(.10,.24,SL)+min(1,(p['svah'])/400)+p['poust']+p['lava'],0,1);g=mx(g,grass*(.8+.5*F2[...,None]),far)
    g*=(1-.14*np.clip(1-edge/1.3,0,1)*(1-far))[...,None]
    if p['poust']:g=mx(g,mx(wk(.80,.66,.46)*one,wk(.70,.54,.36),np.clip(F2*1.6-.4,0,1))*(.85+.3*F3[...,None]),np.full(h2,.94,np.float32))
    if p['lava']:g=mx(g,mx(wk(.24,.21,.19)*one,wk(.38,.40,.24) if kod=='KEF' else wk(.40,.30,.22),np.clip(F1*2-.6,0,1))*(.7+.6*F3[...,None]),np.full(h2,.92*p['lava'],np.float32))
    fm=np.clip((F1*.55+F2*.45+.16*sm(.06,.25,SL)-.62+.24*p['les'])/.045,0,1)*(1-sm(.75,1.1,SL))*(WD<-14)*(p['les']>.02)
    if p['svah'] and p['les']>.3:fm=np.maximum(fm,sm(210,330,HH+120*(F2-.5))*(1-sm(.95,1.3,SL)))
    Uu=cv2.GaussianBlur(np.maximum(urb,street),(0,0),2)/255.;fm=fm*(1-np.clip(Uu*3,0,1))*(1-road/255.);nr=(XX>a-420)&(XX<b+420)&(YY>-150)&(YY<520)|((np.abs(YY)<90)&(XX>a-900)&(XX<b+900));fm*=~nr
    g=mx(g,mx(wk(.15,.21,.115)*one,wk(.27,.30,.14),SP),fm*.9)
    rk_=mx(wk(.43,.39,.35)*one,wk(.62,.50,.38),SP);rk_=mx(rk_,wk(.27,.21,.19),np.full(h2,min(1,p['lava']+(.55 if kod=='FNC' else 0)),np.float32))
    g=mx(g,rk_*(.65+.7*F3[...,None])*(.8+.4*F2[...,None]),np.clip(sm(.55,.95,SL+.3*(F3-.5)),0,1))
    if kod=='KEF':g=mx(g,wk(.93,.95,.99)*one,sm(75,110,HH+40*(F2-.5)))
    if kod=='ZRH':g=mx(g,wk(.93,.95,.99)*one,sm(190,240,HH+60*(F2-.5)))
    g=mx(g,wk(.46,.45,.44)*one,street/255.*.95);g=mx(g,mx(wk(.55,.53,.47)*one,wk(.40,.47,.27) if not p['poust'] else wk(.70,.60,.45),(F3>.60)*.8),urb/255.*.85*(urb>0));g=mx(g,wk(.60,.58,.53)*one,road/255.*.8*(WD<0))
    dd=np.maximum(np.maximum(a-240-XX,XX-b-240),np.maximum(-YY-95,YY-460));ap=wk(.345,.385,.25) if p['such']<.6 else wk(.58,.52,.36);g=mx(g,ap*(.85+.3*F3[...,None])*one,1-sm(-60,20,dd+90*(F2-.5)))
    pl=sm(-26,-6,WD)*(WD<0)*(SL<.35)*up(~ri)*(up(z==0).max()>0);g=mx(g,(wk(.90,.80,.60) if not p['lava']>.3 and kod!='FNC' else wk(.30,.27,.26))*one,np.clip(pl,0,1))
    riv=up(ri)>.5;deep=np.exp(-np.clip(WD,0,900)/75);tyr=wk(.07,.46,.48) if p['such']>.3 or kod=='FNC' else wk(.10,.30,.34);s3=mx(wk(.012,.105,.205)*one,tyr,deep*.85);s3=mx(s3,wk(.09,.22,.25)*one,riv*.9)
    foam=np.exp(-((WD-9-6*F3)/5)**2)*~riv*.8+.4*np.exp(-((WD-34-14*F2)/5)**2)*(F3>.5)*~riv;s3=mx(s3,wk(.95,.97,.97)*one,np.clip(foam,0,1));wm=np.clip(WD/3+.5,0,1);g=mx(g,s3,wm)
    ao=np.clip(1-.0085*np.clip(cv2.GaussianBlur(h,(0,0),9)-h,-20,60)-.006*np.clip(cv2.GaussianBlur(h,(0,0),3)-h,-10,40),.35,1.15)
    def shad(s_,c_,u_):
        o=np.zeros((H,W),np.float32);lib.shad(fp(np.ascontiguousarray(h)),W,H,ctypes.c_float(G),ctypes.c_float(s_),ctypes.c_float(c_),ctypes.c_float(u_),fp(o));return np.clip(o*1.6,0,1)
    SH=[[shad(q*-.45,q*-.62,.72),shad(q*.95,q*-.26,.22)] for q in(1,-1)]
    ty,tx=np.where(fm>.3);k=rng.random(len(tx))<.075*np.where(np.abs(YY[ty,tx])<1700,1,.3);tx,ty=tx[k],ty[k]
    for x,y in zip(tx,ty):TREE.append((x*P2+S0+rng.random()*4,y*P2+C0+rng.random()*4,.75+.65*rng.random(),0 if rng.random()<p['jeh'] or (F1[y,x]>.6 and p['jeh']>.3) else 1,1))
    n_=int(3600*min(1,p['les']*2.2+.12)) if not p['poust'] else 160
    for x,y in zip(rng.uniform(S0,S0+W*G,n_),rng.uniform(-1900,1900,n_)):
        I=gi(x,y)
        if wd[I]<-16 and slope[I]<.6 and not occ(x,y) and Uu[I[0]*2,I[1]*2]<.05 and road[I[0]*2,I[1]*2]==0:TREE.append((x,y,.45+.5*rng.random(),0 if rng.random()<p['jeh']*.5 else 1))
    TREE=[(*t,0)[:5] for t in TREE if not occ(t[0],t[1]) and not occ2(t[0],t[1]) and -3190<t[1]<3190];
    if len(TREE)>32000:TREE=[TREE[i] for i in rng.choice(len(TREE),32000,False)]
    st=(street>0).astype(np.float32);glow=cv2.GaussianBlur(st*(.35+.65*(F3>.5)),(0,0),1.2)*.75+cv2.GaussianBlur(st,(0,0),9)*.35+road/255.*.35+cv2.GaussianBlur((urb>0).astype(np.float32),(0,0),5)*.2;glow=cv2.resize(glow,(W,H),interpolation=cv2.INTER_AREA)
    H16=np.clip(h/1000*4095,0,4095).astype(np.uint16);img=np.zeros((H,W,3),np.uint8);img[...,2]=H16>>4;img[...,1]=(H16&15)*16+8;img[...,0]=np.clip(cv2.resize(wm,(W,H),interpolation=cv2.INTER_AREA),0,1)*255
    cv2.imwrite(f'{out}{kod}_v.webp',img,[cv2.IMWRITE_WEBP_QUALITY,101])
    for n,(sd,sk) in zip('ab',SH):cv2.imwrite(f'{out}{kod}_m{n}.webp',(np.stack([np.clip(glow,0,1),sk,sd],-1)*255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,76])
    g8=(np.clip(g*np.clip(up(ao),.3,1.2)[...,None],0,1)[...,::-1]*255).astype(np.uint8);cv2.imwrite(f'{out}{kod}_p.webp',g8,[cv2.IMWRITE_WEBP_QUALITY,78])
    A=lambda L:np.array(sorted(L,key=lambda q:q[0]),np.float32);B=A(B);T=A(TREE);u16=lambda v:np.clip(v,0,65535).astype('<u2');e=lambda v:base64.b64encode(v.tobytes()).decode()
    bb=np.stack([u16((B[:,0]-S0)*2),u16((B[:,1]-C0)*8),u16((B[:,2]%(2*np.pi))/(2*np.pi)*65535),u16(B[:,3]*100),u16(B[:,4]*100),u16(B[:,5]*100),u16(B[:,6])],-1);tt=np.stack([u16((T[:,0]-S0)*2),u16((T[:,1]-C0)*8),u16(T[:,2]*1000)+u16(T[:,3])*32768+u16(T[:,4])*16384],-1)
    op=ident[:2].lstrip('LRC');n=int(''.join(q for q in ident if q.isdigit()) or 9);n2_=(n+17)%36+1
    json.dump(dict(domy=e(bb),stromy=e(tt),cesty=CEST,draha=[f'{n2_:02d}',f'{n:02d}'],st=p['st'],bila=p['bila'],such=max(p['such'],p['poust'])),open(f'{out}{kod}.json','w'),separators=(',',':'))
    pv=np.clip(g8*(.5+.65*np.repeat(up(SH[0][0])[...,None],3,2)),0,255).astype(np.uint8)
    for q in B:cv2.circle(pv,(int((q[0]-S0)/4),int((q[1]-C0)/4)),1,(60,90,170) if q[6]==0 else (210,215,220),-1)
    cv2.rectangle(pv,(int((a-S0)/4),int((-30-C0)/4)),(int((b-S0)/4),int((30-C0)/4)),(60,60,60),-1);cv2.putText(pv,kod,(20,90),0,3,(255,255,255),6);cv2.imwrite(f'/tmp/pv_{kod}.jpg',cv2.resize(pv,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA))
    sz=sum(os.path.getsize(f'{out}{kod}{x}') for x in('_v.webp','_ma.webp','_mb.webp','_p.webp','.json'));print(kod,ident,'domy',len(B),nz,'stromy',len(T),'max',int(h.max()),'KB',sz//1024,flush=True)
if __name__=='__main__':
    RW=runways();V=vektory();from multiprocessing import Pool
    ks=sys.argv[1:] or [k for k in P if k in RW];print('chybi',[k for k in P if k not in RW])
    with Pool(2) as po:[po.apply_async(bake,(k,RW[k],V),error_callback=lambda e:print('CHYBA',repr(e))) for k in ks];po.close();po.join()
