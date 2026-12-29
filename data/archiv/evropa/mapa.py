import numpy as np,cv2,json,base64
from PIL import Image;Image.MAX_IMAGE_PIXELS=None
SD='/home/claude/sat/';l0,l1,b0,b1=-26,46,24,67;R=70;W=(l1-l0)*R;H=(b1-b0)*R
rng=np.random.default_rng(3)
lon=(np.arange(W)+.5)/R+l0;lat=b1-(np.arange(H)+.5)/R
def samp(f,sea=None,blur=0):
    i=Image.open(SD+f);w,h=i.size;q=2;c=np.asarray(i.crop((int((l0-q+180)/360*w),int((90-b1-q)/180*h),int((l1+q+180)/360*w),int((90-b0+q)/180*h)))).astype(np.float32)/255
    if sea is not None:
        m=(~sea(c)).astype(np.float32);a=c*m[...,None];o=c.copy();done=m>.5
        for r in(1,2,4,8,16):
            k=cv2.GaussianBlur(m,(0,0),r);v=cv2.GaussianBlur(a,(0,0),r)/np.maximum(k,1e-4)[...,None];ho=~done&(k>.02);o[ho]=v[ho];done|=ho
        c=o
    if blur:c=cv2.GaussianBlur(c,(0,0),blur)
    X=((lon+180)/360*w-int((l0-q+180)/360*w)-.5).astype(np.float32);Y=((90-lat)/180*h-int((90-b1-q)/180*h)-.5).astype(np.float32)
    return cv2.remap(c,np.repeat(X[None],H,0),np.repeat(Y[:,None],W,1),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
gc=lambda *a:np.array(a,np.float32)
bm=np.clip(samp('bmng.jpg',lambda c:(c[...,2]>c[...,0]*1.25+.02)&(c[...,2]>c[...,1])),0,1);bs=np.clip(samp('bmng.jpg',blur=3),0,1)
lc=np.clip(samp('NE1_HR_LC.tif',lambda c:c.min(-1)>.985),0,1);sr=samp('SR_HR.tif');nl=np.clip(samp('lights.jpg').mean(-1)*1.15-.06,0,1)
if sr.ndim==3:sr=sr[...,0]
inv=-np.clip((sr-.81)*3.2,-.85,.85);snow=np.clip((bm.min(-1)-.42)/.25,0,1)
g=bm**.60;L=g.mean(-1,keepdims=True);g=L+(g-L)*1.02
gl=lc.mean(-1);det=np.clip((gl-cv2.GaussianBlur(gl,(0,0),5))*2.6,-.42,.30)*(1-snow)
g=g*(1+det[...,None]*gc(1,.8,.75))*gc(.98,1,.9);s=(snow*.9)[...,None];g=g*(1-s)+gc(.95,.97,1)*s
g=np.clip(g*(1+.95*inv)[...,None]*gc(1.06,1.03,1),0,1)
aux=np.stack([np.clip(bs.mean(-1)*1.6,0,1),np.clip(.52+.8*inv,.02,1),nl],-1) # B=more,G=soumrak,R=svetla po ulozeni BGR
h=W//2;O=8
for n,i,qq in(('den',g[...,::-1],78),('aux',aux,72)):
    i=(np.clip(i,0,1)*255).astype(np.uint8)
    for k,(a,b) in enumerate(((0,h+O),(h-O,W))):cv2.imwrite(f'{n}{k}.webp',i[:,a:b],[cv2.IMWRITE_WEBP_QUALITY,qq])
cv2.imwrite('pv.jpg',cv2.resize(np.vstack([(g[...,::-1]*255).astype(np.uint8),(aux*255).astype(np.uint8)]),None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA))
# vektory: souradnice v 1/200 stupne, rozdily
def enc(P,tol=.004):
    P=np.asarray(P,float)[:,:2]
    if P[:,0].max()<l0-2 or P[:,0].min()>l1+2 or P[:,1].max()<b0-2 or P[:,1].min()>b1+2:return None
    P=np.clip(P,[l0-6,b0-6],[l1+6,b1+6]);A=cv2.approxPolyDP((P*1000).astype(np.int32).reshape(-1,1,2),tol*1000,False).reshape(-1,2)/1000
    I=np.round(A*200).astype(int);d=np.vstack([I[:1],np.diff(I,axis=0)]);return d.ravel().tolist() if len(I)>1 else None
def polys(g):return [g['coordinates']] if g['type']=='Polygon' else g['coordinates']
def lines(g):return [g['coordinates']] if g['type']=='LineString' else g['coordinates']
def ft(f):return [x for x in json.load(open(SD+f))['features'] if x['geometry']]
F=json.load(open('/home/claude/g/c.json'));V=dict(zeme=[],voda=[],reky=[],mesta=[])
CZ=dict(Czechia='Česko',Germany='Německo',Austria='Rakousko',Poland='Polsko',Slovakia='Slovensko',Hungary='Maďarsko',France='Francie',Spain='Španělsko',Portugal='Portugalsko',Italy='Itálie',Switzerland='Švýcarsko',Belgium='Belgie',Netherlands='Nizozemsko',Luxembourg='Lucembursko',Denmark='Dánsko',Norway='Norsko',Sweden='Švédsko',Finland='Finsko',Estonia='Estonsko',Latvia='Lotyšsko',Lithuania='Litva',Belarus='Bělorusko',Ukraine='Ukrajina',Moldova='Moldavsko',Romania='Rumunsko',Bulgaria='Bulharsko',Greece='Řecko',Turkey='Turecko',Albania='Albánie',Kosovo='Kosovo',Montenegro='Černá Hora',Serbia='Srbsko',Croatia='Chorvatsko',Slovenia='Slovinsko',Ireland='Irsko',Iceland='Island',Russia='Rusko',Georgia='Gruzie',Armenia='Arménie',Azerbaijan='Ázerbájdžán',Cyprus='Kypr',Malta='Malta',Morocco='Maroko',Algeria='Alžírsko',Tunisia='Tunisko',Libya='Libye',Egypt='Egypt',Israel='Izrael',Palestine='Palestina',Lebanon='Libanon',Syria='Sýrie',Jordan='Jordánsko',Iraq='Irák',Iran='Írán',Kuwait='Kuvajt',Mauritania='Mauritánie',Mali='Mali',Niger='Niger',Chad='Čad',Monaco='Monako',Andorra='Andorra',Liechtenstein='Lichtenštejnsko',Kazakhstan='Kazachstán')
CZ.update({'United Kingdom':'Británie','Bosnia and Herz.':'Bosna a Hercegovina','Macedonia':'Severní Makedonie','North Macedonia':'Severní Makedonie','Saudi Arabia':'Saúdská Arábie','W. Sahara':'Západní Sahara','N. Cyprus':'Kypr','San Marino':'San Marino','Vatican':'Itálie','Faeroe Is.':'Faerské ostrovy','Jersey':'Jersey','Guernsey':'Guernsey','Isle of Man':'Man','Gibraltar':'Gibraltar'})
GR=5;gw,gh=(l1-l0)*GR,(b1-b0)*GR;grid=np.zeros((gh,gw),np.uint8);jm=['']
for f in F:
    if not f['g']:continue
    hit=False
    for po in f['g']:
        for k,r in enumerate(po):
            e=enc(r)
            if e is None:continue
            V['zeme'].append(e);hit=True
            if k==0:
                nm=CZ.get(f['n'],f['n'])
                if nm not in jm:jm.append(nm)
                P=np.array(r)[:,:2];cv2.fillPoly(grid,[np.round(np.stack([(P[:,0]-l0)*GR-.5,(b1-P[:,1])*GR-.5],-1)*16).astype(np.int32)],jm.index(nm),cv2.LINE_8,4)
print([n for n in jm if n and n not in CZ.values()],len(jm))
for f in ('lakes.json','lakes_europe.json'):
    for x in ft(f):
        for p in polys(x['geometry']):
            e=enc(p[0]);e and V['voda'].append(e)
for f in ('rivers_europe.json','rivers_lake_centerlines.json'):
    for x in ft(f):
        sk=(x['properties'].get('scalerank') or 9);b=1 if f[7]=='e' else(2 if sk<=5 else 1)
        for p in lines(x['geometry']):
            e=enc(p,.006);e and V['reky'].append([b]+e)
for x in ft('urban_areas.json'):
    for p in polys(x['geometry']):
        q=np.array(p[0])[:,:2]
        if np.ptp(q[:,0])+np.ptp(q[:,1])<.05:continue
        e=enc(p[0],.008);e and V['mesta'].append(e)
a=grid.ravel();c=np.flatnonzero(np.diff(a))+1;st=np.r_[0,c];ln=np.diff(np.r_[st,len(a)])
V['staty']=dict(jmena=jm,w=gw,h=gh,rle=np.stack([a[st],ln],-1).ravel().tolist())
json.dump(V,open('vektory.json','w'),separators=(',',':'))
import airportsdata
CC={}
A=[[k,v['city'],round(v['lat'],3),round(v['lon'],3),v['tz'],v['name']] for k,v in airportsdata.load('IATA').items() if l0+3<v['lon']<l1-3 and b0+3<v['lat']<b1-2]
json.dump(A,open('letiste.json','w'),ensure_ascii=False,separators=(',',':'));print(len(A),W,H)
