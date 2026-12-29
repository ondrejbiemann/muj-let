# Varšava Chopin (WAW): průvodce a části letiště. Zdroje jsou u záznamu, stav 29. 12. 2026.
# Nespouštěj mapy.py, přepsal by všechna letiště. Tento skript doplní jen WAW.
import json
D='2026-12-29'
W='https://www.lotnisko-chopina.pl/en/'
Z=[['Letiště Chopina, odbavení na letišti',W+'before-flight/check-in-at-the-airport/'],
   ['Letiště Chopina, průvodce cestujícího',W+'before-flight/passenger-guide/'],
   ['Letiště Chopina, přestupy',W+'before-flight/transfer-passenger-connecting-flight/'],
   ['Letiště Chopina, doprava na letiště a z něj',W+'to-and-from-the-airport/'],
   ['Letiště Chopina, mapa terminálu',W+'warsaw-chopin-airport-map/'],
   ['Letiště Chopina, salonky',W+'our-services/executive-lounges/'],
   ['Warszawa 19115, dojezd na letiště (leden 2026)','https://warszawa19115.pl/-/dojazd-na-lotnisko'],
   ['Warszawa 19115, jízdní řád SKM 2026/2027 (prosinec 2026)','https://warszawa19115.pl/-/nowy-rozk%C5%82ad-jazdy-skm-2026/2027'],
   ['Pasazer.com, mezi gaty na Letišti Chopina (březen 2026)','https://www.pasazer.com/news/469445/miedzy,gate,ami,lotnisko,chopina,w,warszawie.html'],
   ['Wikipedie, Lotnisko Chopina w Warszawie','https://pl.wikipedia.org/wiki/Lotnisko_Chopina_w_Warszawie']]
# Ceny jízdenek MHD a dobu jízdy vlakem se nepodařilo ověřit z oficiálního zdroje, proto chybí.
L=dict(overeno=D,predstih=120,
 doprava=[['Vlak S2 nebo RL','','','Stanice je v podzemí hned u terminálu. S2 jezdí každých 30 minut, vlaky RL na nádraží Warszawa Centralna také.'],
  ['Autobus 175','asi 30 min na zastávku Centrum','','Jezdí každý den až na náměstí Piłsudského. Letiště radí koupit aspoň 75minutový lístek.'],
  ['Autobusy 188 a 148','','','Jedou na pravý břeh Visly, 188 kolem metra Politechnika. Do středu města se nehodí.'],
  ['Taxi','','asi 50 zł do centra','Ber jen licencované taxi ze stanoviště u terminálu. Ceník má mít vůz za oknem.'],
  ['Uber nebo Bolt','','','Kiosky Uber jsou u výdeje zavazadel a v příletové hale. Objednat jde i v aplikaci.']],
 doprava_poznamka='Autobusy do města odjíždějí z dolní úrovně u příletové haly. V noci jede linka N32 na zastávku Centrum.',
 tam=[['Vlak S2 nebo RL','','','S2 jede přes Warszawa Śródmieście, RL z Warszawa Centralna. Vystup na konečné Warszawa Lotnisko Chopina, stanice je v podzemí u terminálu.'],
  ['Autobus 175','asi 30 min ze zastávky Centrum','','Jede z náměstí Piłsudského přes Nowy Świat a kolem hlavního nádraží. Zastaví nahoře u odletové haly.'],
  ['Autobusy 188 a 148','','','Jedou z pravého břehu Visly, 188 kolem metra Politechnika, 148 kolem metra Imielin.'],
  ['Taxi, Uber nebo Bolt','','','Z letiště do centra stojí taxi asi 50 zł. Cenu opačným směrem letiště neuvádí.']],
 tam_poznamka='Linka 331 od metra Wilanowska jezdí jen ve všední dny ve špičce. V noci jede N32 od hlavního nádraží.',
 S=dict(term='',poradi=['bezpecnost','cesta'],
  prijezd='Letiště radí přijet aspoň 2 hodiny před odletem. Přepážky otevírají 2 hodiny předem a zavírají 30 minut před odletem.',
  odbaveni='Přepážky jsou v zónách A až E, svou najdeš na tabuli v hale. Jen s příručním zavazadlem a palubním lístkem můžeš jít rovnou na kontrolu.',
  bezpecnost='Kontroly jsou dvě, jedna u zón A a B, druhá u zón C až E. U vstupu si načteš palubní lístek na automatické bráně.',
  pasy='',
  cesta='Gaty do Schengenu mají jen číslo, 1 až 8 a 23 až 45. Hala s gaty je dlouhá 725 metrů a nástup začíná asi 40 minut před odletem.',chuze=7),
 N=dict(term='',poradi=['bezpecnost','pasy','cesta'],
  prijezd='Na krátké a střední lety přijeď 2 hodiny předem, na dálkové 3 hodiny. Po bezpečnostní kontrole tě čeká ještě pasová.',
  odbaveni='Přepážky jsou v zónách A až E, svou najdeš na tabuli v hale. Na dálkové lety zavírají hodinu před odletem, na evropské 30 minut.',
  bezpecnost='Kontroly jsou dvě, jedna u zón A a B, druhá u zón C až E. U vstupu si načteš palubní lístek na automatické bráně.',
  pasy='Pasová kontrola je až za bezpečnostní. Letiště radí jít na ni hned a nečekat v obchodech.',
  cesta='Gaty mimo Schengen mají za číslem písmeno N, od 1N do 26N. Gaty 1N až 4N jsou v přízemí.',chuze=7),
 prilet=dict(ven='Po vystoupení jdi podle cedulí k výdeji zavazadel v přízemí. Z letu ze Schengenu neprocházíš žádnou kontrolou.',
  pasy='Z letu mimo Schengen projdeš nejdřív pasovou kontrolou.',
  zavazadla='Pásy jsou v přízemí. Do příletové haly z nich vedou dva východy.',
  cedule='',
  kontrola='Mezi dvěma lety mimo Schengen projdeš jen bezpečnostní kontrolou, pasovou ne.',
  prestup='Ze Schengenu do Schengenu jdeš rovnou ke gatu. Na let mimo Schengen projdeš pasovou kontrolou, opačně pasovou i bezpečnostní. Nejkratší čas na přestup letiště neuvádí, zeptej se aerolinky.',
  mesto='Vlaky jedou ze stanice v podzemí u terminálu. Autobusy odjíždějí z dolní úrovně u příletové haly.'),
 tipy=['Linka S3 jezdí na letiště jen do 16. ledna 2027. Potom zůstanou vlaky S2 a RL.',
  'V hale s gaty je několik kohoutků s pitnou vodou. Vezmi si přes kontrolu prázdnou lahev.',
  'Placené salonky stojí od 210 zł a pobyt v nich je omezený na 3 hodiny.'],zdroje=Z[:4]+Z[6:])
s='sluzba'
# Oblasti: minuty chůze jsou odhad podle vzdáleností na mapě. Rozdělení gatů je z plánku letiště (Poziom 0 a 1).
M=dict(overeno=D,uplne=0,oblasti={'t':['Odletová hala','hala','1. patro',3],'b':['Bezpečnostní kontrola','bezpecnost','1. patro',1],'gS':['Gaty 1–45','gaty','1. patro',6],'p':['Pasová kontrola','pasy','1. patro',1],'gN':['Gaty 1N–26N','gaty','1. patro',4],'zav':['Výdej zavazadel','zavazadla','přízemí',3],'pr':['Příletová hala','prilety','přízemí',2]},
 trasy=[dict(g='',pro='S',t=['t','b','gS'],v=['zav','pr'],r='1-45',vs=18),dict(g='',pro='N',t=['t','b','gS','p','gN'],v=['zav','pr'],r='1-26',vs=22)],
 mista=[['Fantazja Executive Lounge','gS',s,'0500-2200','Placený salonek u gatů 36 a 37, vstup od 210 zł'],
  ['Preludium Executive Lounge','gS',s,'0500-2200','Placený salonek u gatů 34 a 35, vstup od 210 zł'],
  ['Polonez Business Lounge','gS',s,'0500-2300','Salonek pro cestující LOT a Star Alliance u gatů 24 a 26'],
  ['Etiuda Executive Lounge','gN',s,'0630-2200','Placený salonek u gatů 1N až 4N, vstup od 210 zł'],
  ['Mazurek Business Lounge','gN',s,'0600-2300','Salonek LOT v přízemí hned za pasovou kontrolou']],
 zdroje=[Z[4],Z[2],Z[5],Z[8],['OpenStreetMap, obchody a gaty','https://www.openstreetmap.org/copyright']])
for x in [L['prilet'][k] for k in L['prilet']]+[L[d][k] for d in('S','N') for k in('prijezd','odbaveni','bezpecnost','pasy','cesta')]: assert len(x)<=220,(len(x),x)
for x in L['doprava']+L['tam']: assert len(x[0])<=60 and len(x[1])<=60 and len(x[2])<=40 and len(x[3])<=140,x
assert len(L['doprava_poznamka'])<=160 and len(L['tam_poznamka'])<=160 and all(len(x)<=180 for x in L['tipy'])
json.dump(M,open('data/db/mapy/WAW.json','w',encoding='utf8'),ensure_ascii=False);json.dump(L,open('data/db/zaznamy/letiste-WAW.json','w',encoding='utf8'),ensure_ascii=False)
p='app/databaze.json';d=json.load(open(p,encoding='utf8'));d['mapy']['WAW']=M;d['letiste']['WAW']=L;json.dump(d,open(p,'w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
print('WAW zapsáno: oblastí',len(M['oblasti']),'tras',len(M['trasy']),'míst',len(M['mista']))
