# Navigace krok za krokem: python testy/navigace.py prgC,addT
from spolecne import *
with sync_playwright() as p:
    b=prohlizec(p)
    for k in (sys.argv[1] if len(sys.argv)>1 else 'prgC,addT').split(','):
        g=scena(b,k);g.click('#pudK .hl2');g.wait_for_timeout(150);print('==',k)
        for n in range(20):
            print('  ',g.inner_text('.krokT'));q=g.inner_text('#pudK .pudT .hl2 >> nth=0');g.click('#pudK .pudT .hl2 >> nth=0');g.wait_for_timeout(100)
            if q=='Hotovo': break
        g.context.close()
