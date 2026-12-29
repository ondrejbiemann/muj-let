# Mapa terminálu: python testy/mapa.py prgC,addT,helN [šířka výška]  -> obrázek a texty
from spolecne import *
J=(sys.argv[1] if len(sys.argv)>1 else 'prgC,addT,helN').split(',');W=int(sys.argv[2]) if len(sys.argv)>2 else 390;H=int(sys.argv[3]) if len(sys.argv)>3 else 844
with sync_playwright() as p:
    b=prohlizec(p);F=[]
    for k in J:
        g=scena(b,k,W,H);f=os.path.join(VYS,k+'.png');g.screenshot(path=f);F.append(f);print(k,'|',jr(g.inner_text('#pudK'))[:420],'| šířka',g.evaluate("document.getElementById('plan').scrollWidth"));g.context.close()
    vedle(F,'mapa.png')
