# Nakreslí letiště shora s trasami pojíždění z trasa.mjs: červeně uzly sítě, žlutě skutečný pohyb letadla. Vypíše, kolik metrů vede mimo dlažbu.
import sys,json,math
from PIL import Image,ImageDraw
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
O=json.load(open(sys.argv[1],encoding='utf-8'));k=O[0]['k'];NS=40;h=lambda k:sum((i*7+1)*ord(c) for i,c in enumerate(k));a=json.load(open(f'app/real/{h(k)%NS}.json',encoding='utf-8'))[k]
def pl(S):return unary_union([Polygon([(r[i],r[i+1]) for i in range(0,len(r),2)],[[(q[i],q[i+1]) for i in range(0,len(q),2)] for q in p[1:]]).buffer(0) for p in S for r in [p[0]]])
RU=unary_union([LineString([r[:2],r[2:4]]).buffer(r[4]/2,cap_style=2) for r in a['dr']]);P=pl(a['pa']).union(pl(a['pb'])).union(RU)
A=[x for x in sys.argv[3:] if not x.startswith('r=')];OK=([float(x[2:]) for x in sys.argv[3:] if x.startswith('r=')]+[1e9])[0]
vyb=[o for o in O if not A or (o['n']+('o' if o['odlet'] else 'p')) in A]
R=[q for o in vyb for q in o['po'] if math.hypot(q[0]-o['stred'][0],q[1]-o['stred'][1])<OK];X=[q[0] for q in R];Y=[q[1] for q in R];x0,x1,y0,y1=min(X)-120,max(X)+120,min(Y)-120,max(Y)+120;m=min(4,1700/max(x1-x0,y1-y0));W=lambda p:((p[0]-x0)*m,(y1-p[1])*m)
im=Image.new('RGB',(int((x1-x0)*m),int((y1-y0)*m)),(120,160,90));d=ImageDraw.Draw(im)
for S,c in((a['pa'],(110,115,122)),(a['pb'],(190,192,190))):
    for p in S:
        d.polygon([W((p[0][i],p[0][i+1])) for i in range(0,len(p[0]),2)],fill=c)
        for q in p[1:]: d.polygon([W((q[i],q[i+1])) for i in range(0,len(q),2)],fill=(120,160,90))
for r in a['dr']: d.line([W(r[:2]),W(r[2:4])],fill=(40,40,44),width=max(2,int(r[4]*m)))
for b in a['bu']: d.polygon([W((b[i],b[i+1])) for i in range(2,len(b),2)],fill=(60,95,140) if b[1]<2 else (170,90,60))
N=[s[:2] for s in a['st']]+[a['uz'][i:i+2] for i in range(0,len(a['uz']),2)]
for i in range(0,len(a['hr']),2): d.line([W(N[a['hr'][i]]),W(N[a['hr'][i+1]])],fill=(70,90,200),width=1)
for s in a['st']: d.ellipse([W((s[0]-3,s[1]+3)),W((s[0]+3,s[1]-3))],fill=(255,255,255))
for o in vyb:
    d.line([W(q) for q in o['tr']],fill=(220,40,40),width=1);d.line([W(q) for q in o['po']],fill=(255,220,0),width=2)
    t=LineString(o['po']);mimo=round(t.difference(P.buffer(.5)).length);print(f"{k} {o['n']:>4} {'odlet ' if o['odlet'] else 'přílet'} stání {o['st'] or '?':>5} délka {round(t.length):>5} mimo dlažbu {mimo:>4} m nejdál {round(max(P.distance(Point(q)) for q in o['po']),1):>5} od čáry sítě nejdál {round(max(LineString(o['tr']).distance(Point(q)) for q in o['po'])):>4}")
im.save(sys.argv[2])
