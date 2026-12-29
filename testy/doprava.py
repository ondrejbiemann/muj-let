# Cesta k dopravě po příletu: python testy/doprava.py prilet,vieP,berP,bruP [šířka výška]  -> obrázky a texty
# U každého příletu: tlačítka u „Jak do města“, mapa okolí pro každý druh dopravy a pokyny pro chůzi.
from spolecne import *
J=(sys.argv[1] if len(sys.argv)>1 else 'prilet,vieP,berP,bruP').split(',');W=int(sys.argv[2]) if len(sys.argv)>2 else 393;H=int(sys.argv[3]) if len(sys.argv)>3 else 750
def kroky(g):
    for n in range(30):
        print('     ',g.inner_text('.krokT'));q=g.inner_text('#pudK .pudT .hl2 >> nth=0');g.click('#pudK .pudT .hl2 >> nth=0');g.wait_for_timeout(120)
        if q=='Hotovo': break
def mesto(g): # otevře Krok za krokem a v něm krok Do města
    g.click('#tK');g.wait_for_timeout(250)
    for z in g.query_selector_all('#kroky .zahl'):
        if 'Do města' in z.inner_text() and z.get_attribute('aria-expanded')!='true': z.click();break
    g.wait_for_timeout(250)
with sync_playwright() as p:
    b=prohlizec(p)
    for k in J:
        g=scena(b,k,W,H);g.wait_for_timeout(600);F=[];f=lambda n:os.path.join(VYS,f'doprava-{k}-{n}-{W}.png')
        def snimek(n): g.wait_for_timeout(700);g.screenshot(path=f(n));F.append(f(n))
        print('==',k,W,'×',H)
        # 1) Krok za krokem: řádky dopravy a tlačítka Kudy
        mesto(g);R=g.query_selector_all('#kroky .dopr>div:not(.s)');print('   řádky:',[jr(r.inner_text())[:60] for r in R]);print('   šířka',g.evaluate("document.getElementById('plan').scrollWidth"))
        m=g.query_selector('#kroky .dopr');m and m.scroll_into_view_if_needed();snimek('kroky')
        n=len(g.query_selector_all('#kroky .kudy'))
        for j in range(n):
            mesto(g);q=g.query_selector_all('#kroky .kudy')[j];tx=q.inner_text();q.click();g.wait_for_timeout(500)
            print('  ',j,tx,'|',jr(g.inner_text('#pudK'))[:520])
            if j<2: snimek(f'radek{j}')
        # 2) mapa: všechny druhy dopravy a pokyny k první zastávce každého druhu
        mesto(g);q=g.query_selector('#kroky .tx .hl2.ved:has-text("Zastávky")')
        if q:
            q.click();g.wait_for_timeout(500);snimek('vse');print('   přehled |',jr(g.inner_text('#pudK'))[:300])
            for j in range(len(g.query_selector_all('#pudF button'))):
                c=g.query_selector_all('#pudF button')[j];tx=c.inner_text();c.click();g.wait_for_timeout(500);print('  ',tx,'|',jr(g.inner_text('#pudK'))[:520],'| šířka',g.evaluate("document.getElementById('plan').scrollWidth"));snimek('druh-'+tx)
                if g.query_selector('#pudK .pudT .hl2:not(.ved)'): g.click('#pudK .pudT .hl2:not(.ved)');g.wait_for_timeout(300);snimek('krok-'+tx);kroky(g)
        vedle(F,f'doprava-{k}-{W}.png');g.context.close()
