# Amsterdam Schiphol (AMS): průvodce a části letiště. Zdroje jsou u záznamu, stav 29. 12. 2026.
# Nespouštěj mapy.py, přepsal by všechna letiště. Tento skript doplní jen AMS.
# Web schiphol.nl se nepodařilo otevřít (odmítá automatické čtení), oficiální údaje jsou proto z news.schiphol.com, NS, Connexxion a pohraniční policie.
import json
D='2026-12-29'
Z=[['Schiphol, čekání na kontrole a kdy přijet (květen 2026)','https://news.schiphol.com/security-wait-times/'],
   ['Schiphol, rezervace času na kontrolu','https://news.schiphol.com/pre-booked-time-slot-for-security-check-now-available-for-all-destinations/'],
   ['Schiphol, jak se vybírá gate','https://news.schiphol.com/how-your-gate-number-is-selected/'],
   ['Schiphol, co vědět před cestou (červenec 2025)','https://news.schiphol.com/schiphol-is-ready-for-the-summer-holiday-everything-you-need-to-know-as-a-traveller/'],
   ['NS, vlakem na letiště','https://www.ns.nl/en/travel/destinations/taking-the-train-to-the-airport'],
   ['Connexxion, Amsterdam Airport Express 397','https://www.connexxion.nl/en/shop/e-tickets/amsterdam-airport-express-return-ticket'],
   ['Koninklijke Marechaussee, přestup a pasová kontrola','https://english.marechaussee.nl/topics/b/border-control-passengers/for-international-travellers/transit-at-a-dutch-airport'],
   ['Amsterdam Tips, ze Schipholu do města (prosinec 2026)','https://www.amsterdamtips.com/schiphol-airport-to-amsterdam'],
   ['Wikivoyage, Amsterdam Airport Schiphol','https://en.wikivoyage.org/wiki/Amsterdam_Airport_Schiphol'],
   ['Wikipedie, Luchthaven Schiphol','https://nl.wikipedia.org/wiki/Luchthaven_Schiphol'],
   ['Wikipedie, Amsterdam Airport Schiphol','https://en.wikipedia.org/wiki/Amsterdam_Airport_Schiphol'],
   ['Schiphol, molo A je postavené (prosinec 2026)','https://news.schiphol.com/construction-of-new-pier-a-complete-schiphol-prepares-pier-for-its-first-travellers/'],
   ['Amsterdam Tourism, úschovna zavazadel (září 2026)','https://www.amsterdamtourism.org/schiphol-luggage-storage/'],
   ['Priority Pass, Aspire Lounge 26','https://www.prioritypass.com/en/lounges/netherlands/amsterdam-schiphol/ams2-aspire-lounge-no26'],
   ['Priority Pass, Aspire Lounge 41','https://www.prioritypass.com/en/lounges/netherlands/amsterdam-schiphol/ams-aspire-lounge-no41'],
   ['Sleeping in Airports, průvodce Schipholem (prosinec 2026)','https://www.sleepinginairports.net/guides/amsterdam-airport-guide.htm'],
   ['DutchNews, k nejvzdálenějšímu gatu (2024)','https://dutchnews.nl/2024/08/schiphol-travellers-have-a-long-walk-to-the-furthest-gate'],
   ['Amsterdam Tips, průvodce Schipholem (listopad 2026)','https://www.amsterdamtips.com/amsterdam-schiphol-airport-guide']]
# Nepodařilo se ověřit: nejkratší čas na přestup, kdy zavírají přepážky, rozsahy čísel gatů u mol (beru je z OSM), časy chůze k molům, otevírací doby salonků KLM (zdroje se liší),
# přesná místa kontrol a které molo patří ke které příletové hale. Cena vlaku 5,50 € je z neoficiálního webu, NS má na stránce ještě cenu z roku 2025 (5,20 €).
odb='Odletové haly jsou tři a leží v 1. patře. Hala 1 slouží hlavně letům do Schengenu, haly 2 a 3 ostatním.'
bez='Kontrolou projdeš hned za odletovou halou. Elektroniku necháš v tašce, tekutiny smíš mít jen v nádobkách do 100 ml.'
L=dict(overeno=D,predstih=120,
 doprava=[['Vlak do Amsterdam Centraal','asi 17 min','asi 5,50 €','Sprinter jede asi osmkrát za hodinu. Nádraží je přímo pod letištěm.'],
  ['Autobus 397','něco přes 30 min','6,50 €','Jede každých 10 minut ze zastávky B17 k Rijksmuseu a na Leidseplein. Zpáteční lístek stojí 11,75 €.'],
  ['Taxi','25 až 45 min','asi 55 až 95 €','Ber jen vozy z oficiálního stanoviště před halou.'],
  ['Uber nebo Bolt','','asi 40 až 65 €','Řidiči nabírají na vyhrazeném místě u zastávek E1 až E6.']],
 doprava_poznamka='Metro na letiště nejezdí. V noci mezi 2:00 a 5:00 jede vlak jednou za hodinu a místo linky 397 jezdí N97.',
 tam=[['Vlak z Amsterdam Centraal','asi 17 min','asi 5,50 €','Sprinter jede asi osmkrát za hodinu. Vystoupíš přímo pod letištěm.'],
  ['Autobus 397','něco přes 30 min','6,50 €','Jede každých 10 minut od Leidseplein a Rijksmusea. Zpáteční lístek stojí 11,75 €.'],
  ['Taxi, Uber nebo Bolt','25 až 45 min','','Z letiště do města stojí taxi asi 55 až 95 €. Cenu opačným směrem zdroje neuvádějí.']],
 tam_poznamka='Metro na letiště nejezdí. V noci mezi 2:00 a 5:00 jede vlak jednou za hodinu.',
 S=dict(term='',poradi=['bezpecnost','cesta'],
  prijezd='Na lety do Schengenu radí letiště přijet 2 hodiny předem. Čas na bezpečnostní kontrolu si můžeš zdarma zamluvit, nejdřív 3 dny před odletem.',
  odbaveni=odb,bezpecnost=bez,pasy='',
  cesta='Do Schengenu se létá z mol B, C a M a z horního patra mola D, gaty D59 až D87. Molo M je oddělené a jinam se z něj nedostaneš.',chuze=12),
 N=dict(term='',poradi=['bezpecnost','pasy','cesta'],
  prijezd='Na lety mimo Schengen radí letiště přijet 3 hodiny předem. Čas na bezpečnostní kontrolu si můžeš zdarma zamluvit, nejpozději na 90 minut před odletem.',
  odbaveni=odb,bezpecnost=bez,
  pasy='Pasová kontrola je v 1. patře za bezpečnostní kontrolou. Cizinci mimo EU se při ní registrují v systému EES.',
  cesta='Mimo Schengen se létá z mol E, F, G a H a z dolního patra mola D, gaty D1 až D57. K nejvzdálenějšímu gatu je to od vstupu skoro 1,5 km.',chuze=15),
 prilet=dict(ven='Po vystoupení jdi podle cedulí k výdeji zavazadel. Výdej i čtyři příletové haly jsou v přízemí.',
  pasy='Z letu mimo Schengen projdeš pasovou kontrolou. Cizinci mimo EU se při ní registrují v systému EES.',
  zavazadla='Příletové haly jsou čtyři. Kterým východem vyjdeš, ukazují tabule s přílety. Mapa halu jen odhaduje podle mola.',
  cedule='',
  kontrola='Mezi dvěma lety mimo Schengen pasovou kontrolou neprocházíš, když zůstaneš v tranzitní zóně.',
  prestup='Mezi Schengenem a zbytkem světa projdeš při přestupu pasovou kontrolou. Nejkratší čas na přestup se nepodařilo ověřit, zeptej se aerolinky.',
  mesto='Vlaky jedou z nádraží pod halou Schiphol Plaza. Autobus 397 odjíždí ze zastávky B17 před ní.'),
 tipy=['Molo A se teprve chystá. První cestující má přivítat v dubnu 2027.',
  'Skříňky na zavazadla za kontrolou stojí 8,50 €. Úschovna s obsluhou je o patro níž mezi příletovými halami 1 a 2 a má otevřeno nonstop.',
  'Placené salonky Aspire mají otevřeno 6:00 až 21:00. Číslo 26 je v Schengenu, číslo 41 mimo Schengen ve 3. patře.',
  'Wi-Fi je na letišti zdarma.'],zdroje=Z[:9]+Z[11:13])
s='sluzba'
# Oblasti: minuty chůze jsou odhad podle vzdáleností na mapě. Rozdělení mol je z webu Schipholu, čísla D z Wikipedie, zóny Lounge 1 až 3 z Wikivoyage. Lounge 2 a 3 jsou obě mimo Schengen a propojené, proto tvoří jednu oblast (jinak by přestup mezi moly E a F až H nešel vést budovou). Rozsahy čísel u ostatních mol jsou podle gatů v OSM.
vz=['Výdej zavazadel','zavazadla','přízemí',3];bk=['Bezpečnostní kontrola','bezpecnost','',1];pk=['Pasová kontrola','pasy','',1]
M=dict(overeno=D,uplne=0,oblasti={'t1':['Odletová hala 1','hala','1. patro',3],'t2':['Odletová hala 2','hala','1. patro',3],'t3':['Odletová hala 3','hala','1. patro',3],
  'b1':bk,'b2':bk,'b3':bk,'bM':bk,'p2':pk,'p3':pk,'l1':['Lounge 1','zona','',4],'l2':['Lounge 2 a 3','zona','',5],
  'B':['Gaty B','gaty','',6],'C':['Gaty C','gaty','',5],'Ds':['Gaty D59–D87','gaty','2. patro',8],'Dn':['Gaty D1–D57','gaty','1. patro',8],'E':['Gaty E','gaty','',7],
  'F':['Gaty F','gaty','',4],'G':['Gaty G','gaty','',5],'H':['Gaty H','gaty','',6],'M':['Gaty M','gaty','',6],
  'z1':vz,'z2':vz,'z3':vz,'z4':vz,'h1':['Příletová hala 1','prilety','přízemí',2],'h2':['Příletová hala 2','prilety','přízemí',2],'h3':['Příletová hala 3','prilety','přízemí',2],'h4':['Příletová hala 4','prilety','přízemí',2]},
 trasy=[dict(g='B',pro='S',t=['t1','b1','l1','B'],v=['z1','h1'],r='B1-B36',vs=0),dict(g='C',pro='S',t=['t1','b1','l1','C'],v=['z1','h1'],r='C4-C18',vs=0),
  dict(g='D',pro='S',t=['t1','b1','l1','Ds'],v=['z1','h1'],r='D59-D87',vs=0),dict(g='D',pro='N',t=['t2','b2','p2','l2','Dn'],v=['z2','h2'],r='D1-D57',vs=0),
  dict(g='E',pro='N',t=['t2','b2','p2','l2','E'],v=['z2','h2'],r='E2-E24',vs=0),dict(g='F',pro='N',t=['t3','b3','p3','l2','F'],v=['z3','h3'],r='F2-F9',vs=0),
  dict(g='G',pro='N',t=['t3','b3','p3','l2','G'],v=['z3','h3'],r='G2-G9',vs=0),dict(g='H',pro='N',t=['t3','b3','p3','l2','H'],v=['z4','h4'],r='H1-H7',vs=0),
  dict(g='M',pro='S',t=['t3','bM','M'],v=['z4','h4'],r='M1-M7',vs=0)],
 mista=[['Aspire Lounge 26','l1',s,'0600-2100','Placený salonek, vstup nejdřív 3 hodiny před odletem'],
  ['KLM Crown Lounge 25','l1',s,'','Salonek KLM ve 2. patře naproti molu D'],
  ['KLM Crown Lounge 52','l2',s,'','Salonek KLM na Holland Boulevard naproti molu F']],
 zdroje=[Z[2],Z[9],Z[8],Z[13],Z[15],['OpenStreetMap, obchody a gaty','https://www.openstreetmap.org/copyright']])
for x in [L['prilet'][k] for k in L['prilet']]+[L[d][k] for d in('S','N') for k in('prijezd','odbaveni','bezpecnost','pasy','cesta')]: assert len(x)<=220,(len(x),x)
for x in L['doprava']+L['tam']: assert len(x[0])<=60 and len(x[1])<=60 and len(x[2])<=40 and len(x[3])<=140,x
assert len(L['doprava_poznamka'])<=160 and len(L['tam_poznamka'])<=160 and all(len(x)<=180 for x in L['tipy'])
assert all(len(x[4])<=60 for x in M['mista'])
json.dump(M,open('data/db/mapy/AMS.json','w',encoding='utf8'),ensure_ascii=False);json.dump(L,open('data/db/zaznamy/letiste-AMS.json','w',encoding='utf8'),ensure_ascii=False)
p='app/databaze.json';d=json.load(open(p,encoding='utf8'));d['mapy']['AMS']=M;d['letiste']['AMS']=L;json.dump(d,open(p,'w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
print('AMS zapsáno: oblastí',len(M['oblasti']),'tras',len(M['trasy']),'míst',len(M['mista']))
