# Ikona appky pro plochu telefonu: vlastní značka (oblouk letu), žádné cizí logo. Spusť z kořene: python data/ikona/ikona.py
import math
from PIL import Image,ImageDraw
def ikona(n,roh=True):
    k=4;N=n*k;im=Image.new('RGBA',(N,N),(0,0,0,0));d=ImageDraw.Draw(im)
    d.rounded_rectangle([0,0,N-1,N-1],radius=int(N*.22) if roh else 0,fill=(11,17,32,255))
    # obzor
    d.ellipse([-N*.6,N*.72,N*1.6,N*2.4],fill=(20,27,46,255))
    # oblouk letu
    A=(N*.22,N*.70);B=(N*.78,N*.34);C=(N*.40,N*.20);P=[]
    for i in range(81):
        t=i/80;P.append(((1-t)**2*A[0]+2*(1-t)*t*C[0]+t*t*B[0],(1-t)**2*A[1]+2*(1-t)*t*C[1]+t*t*B[1]))
    w=int(N*.055)
    for i in range(0,80):
        if i%8<5: d.line([P[i],P[i+1]],fill=(255,190,26,255),width=w)
    for p in P[::1]: pass
    r=N*.05;d.ellipse([A[0]-r,A[1]-r,A[0]+r,A[1]+r],fill=(255,255,255,255))
    # letadlo jako šipka ve směru letu
    a=math.atan2(P[-1][1]-P[-6][1],P[-1][0]-P[-6][0]);s=N*.13
    T=lambda x,y:(B[0]+x*math.cos(a)-y*math.sin(a),B[1]+x*math.sin(a)+y*math.cos(a))
    d.polygon([T(s,0),T(-s*.75,s*.7),T(-s*.35,0),T(-s*.75,-s*.7)],fill=(255,190,26,255))
    return im.resize((n,n),Image.LANCZOS)
ikona(512).save('app/ikona-512.png');ikona(192).save('app/ikona-192.png');ikona(512,False).convert('RGB').save('app/ikona-plna.png');ikona(180,False).convert('RGB').save('app/ikona-180.png');print('ok')
