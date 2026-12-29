"""Obrázek shora: čtverce se skutečným provozem (zeleně), čáry letiště (šedě), trasy bez provozu (červeně) a s provozem (modře). python data/zem/kresli.py t.json obr.png"""
import json,sys,base64,struct
from PIL import Image,ImageDraw
d=json.load(open(sys.argv[1],encoding='utf-8'));b=base64.b64decode(d['t']);C=[struct.unpack_from('<hhB',b,i) for i in range(0,len(b)-4,5)]
X=[c[0]*25 for c in C]+d['uz'][0::2];Y=[c[1]*25 for c in C]+d['uz'][1::2];x0,x1,y0,y1=min(X)-50,max(X)+50,min(Y)-50,max(Y)+50;m=min(2400/(x1-x0),2400/(y1-y0))
P=lambda x,y:((x-x0)*m,(y1-y)*m);im=Image.new('RGB',(int((x1-x0)*m),int((y1-y0)*m)),(18,22,34));g=ImageDraw.Draw(im)
for c in C:
    a=P(c[0]*25,c[1]*25+25);g.rectangle([a[0],a[1],a[0]+25*m,a[1]+25*m],fill=(30,84,50))
N=[tuple(s) for s in d['st']]+list(zip(d['uz'][0::2],d['uz'][1::2]))
for i in range(0,len(d['hr']),2):g.line([P(*N[d['hr'][i]]),P(*N[d['hr'][i+1]])],fill=(110,116,130),width=1)
for r in d['dr']:g.line([P(r[0],r[1]),P(r[2],r[3])],fill=(200,200,200),width=3)
for o in d['O']:
    if not o['toky']:g.line([P(*p) for p in o['P']],fill=(235,70,60),width=4)
for o in d['O']:
    if o['toky']:g.line([P(*p) for p in o['P']],fill=(80,160,255),width=2)
im.save(sys.argv[2]);print(im.size,len(d['O']))
