# Hledání s přestupem a průvodce celou cestou: python testy/prestup.py [dotazy]
from spolecne import *
T=lambda g,s:jr(g.inner_text(s))
def hledej(g,q): g.fill('#cislo','');g.fill('#cislo',q);g.wait_for_timeout(300);g.wait_for_function("()=>!/Skládám/.test(document.getElementById('zprava').textContent)");g.wait_for_timeout(900)
with sync_playwright() as p:
    b=prohlizec(p);g=stranka(b);g.add_init_script("if(!localStorage.getItem('mujlet.auto')){localStorage.setItem('mujlet.auto','false');localStorage.setItem('mujlet.dopl','false')}");otevri(g);g.click('#zmen');F=[]
    def sn(): f=os.path.join(VYS,f'prestup{len(F)}.png');g.screenshot(path=f);F.append(f)
    if 'dotazy' in sys.argv:
        for q in ['Vídeň Lusaka','Vídeň Lusaka přes Dubaj','vídeň přes addis abeba lusaka','Praha Nairobi','Praha New York','Brno Lusaka','Praha Londýn s přestupem','Lusaka Vídeň']: hledej(g,q);print('==',q,'\n  ',T(g,'#vysl')[:700],'\n  >',T(g,'#zprava'))
        sys.exit()
    hledej(g,'Vídeň Lusaka');sn();g.click('#vysl .vl:has-text("Addis") >> nth=0');g.wait_for_timeout(600);g.wait_for_function(HOTOVO);g.wait_for_timeout(600);sn();print('KARTA',T(g,'.karta'))
    g.click('#bPlan');g.wait_for_timeout(500);sn();g.click('#uzly3 button >> nth=1');g.wait_for_timeout(500);sn();print('PŘESTUP',T(g,'#kroky')[:700]);g.click('#tM');g.wait_for_timeout(900);sn();print('MAPA',T(g,'#pudK')[:300]);vedle(F,'prestup.png')
