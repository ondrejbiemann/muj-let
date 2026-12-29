# Curych (ZRH): průvodce a části letiště. Zdroje jsou u záznamu, stav 29. 12. 2026.
# Nespouštěj mapy.py, přepsal by všechna letiště. Tento skript doplní jen ZRH.
import json
D='2026-12-29'
F='https://www.flughafen-zuerich.ch/'
V=F+'en/passengers/shopping-and-enjoy/services/all-services/'
Z=[['Letiště Curych, odbavení',F+'en/passengers/fly/all-about-the-flight/check-in'],
   ['Letiště Curych, aerolinky a odbavení',F+'en/passengers/fly/flightinformation/airlines'],
   ['Letiště Curych, bezpečnostní kontrola',F+'en/passengers/fly/all-about-the-flight/security-check'],
   ['Letiště Curych, pasová kontrola',F+'en/passengers/fly/all-about-the-flight/border-control'],
   ['Letiště Curych, přestup',F+'en/passengers/fly/all-about-the-flight/transfer'],
   ['Letiště Curych, vlak, tramvaj a autobus',F+'en/passengers/practical/parking-and-transport/train-tram-and-bus'],
   ['Letiště Curych, taxi',F+'de/passagiere/praktisches/parking-und-transport/taxi-und-limousinen'],
   ['Lufthansa Group, letiště Curych: gaty a časy přestupu','https://business.lufthansagroup.com/ch/en/program/experts/at-the-airport/hubs/zurich-airport'],
   ['ZVV, jednotlivé jízdenky','https://www.zvv.ch/de/abos-und-tickets/tickets/einzelbillette.html'],
   ['Jízdní řád na 30. 12. 2026 (transport.opendata.ch)','https://transport.opendata.ch/v1/connections'],
   ['Letiště Curych, Skymetro (listopad 2026)',F+'de/passagiere/news/newsletter/uebersichtsseite/20261103-skymetro'],
   ['Letiště Curych, Wi-Fi',F+'en/passengers/practical/services/wifi-and-internet'],
   ['Letiště Curych, vyhlídková terasa B',F+'en/passengers/experience/experiences/observation-deck-b'],
   ['Letiště Curych, salonky a služby',V+'swiss-business-and-senator-lounge-airside-center'],
   ['SWISS, salonky v Curychu','https://www.swiss.com/ch/en/fly/airport/lounges-zurich'],
   ['Letiště Curych, dok E',F+'en/company/flughafen-zuerich/airport-development/old-conctruction-projects/dock-e'],
   ['Uber, letiště Curych','https://www.uber.com/global/en/r/airports/zrh/']]
# Nepodařilo se ověřit: nejkratší čas na přestup, jak často jede Skymetro, patra, které lety míří do které příletové haly a pitná voda. Proto v textu chybí.
odb='Odbavení jsou tři. SWISS, Lufthansa a Austrian mají Check-in 1 a 3, easyJet Check-in 3, British Airways nebo Emirates Check-in 2. Check-in 3 je nad nádražím.'
bez='Kontrola je pro všechny společná, v budově mezi odbavením a halou Airside Center. Nic nevybaluješ a tekutiny smíš mít až do 2 litrů.'
L=dict(overeno=D,predstih=120,
 doprava=[['Vlak','asi 15 min na Zürich HB','7,40 CHF','Jezdí asi každých 10 minut z nádraží v podzemí. Lístek na 3 zóny platí hodinu.'],
  ['Tramvaj 10','asi 35 min na Bahnhofplatz/HB','7,40 CHF','Jede každých 7 až 8 minut. Platí na ni stejný lístek ZVV.'],
  ['Tramvaj 12','24 min do Stettbachu','','Jede každých 15 minut. Do středu města nejede.'],
  ['Taxi','','asi 65 CHF do centra','Stanoviště jsou u východů Arrival 1 a Arrival 2. Jezdí denně od 6:00 do 23:30.'],
  ['Uber','','','Podle Uberu jezdí na letiště nonstop.']],
 doprava_poznamka='Ve všední noc vlaky asi mezi 0:45 a 4:45 nejedou. V pátek a v sobotu v noci jede autobus N10, na zastávku Central asi 31 minut.',
 tam=[['Vlak','asi 15 min ze Zürich HB','7,40 CHF','Jezdí asi každých 10 minut. Vystup na stanici Zürich Flughafen, je v podzemí přímo u odbavení.'],
  ['Tramvaj 10','asi 35 min od hlavního nádraží','7,40 CHF','Jede každých 7 až 8 minut. Platí na ni stejný lístek ZVV.'],
  ['Taxi nebo Uber','','','Z letiště do centra stojí taxi asi 65 CHF. Cenu opačným směrem letiště neuvádí.']],
 tam_poznamka='Ve všední noc vlaky asi mezi 0:45 a 4:45 nejedou.',
 S=dict(term='',poradi=['bezpecnost','cesta'],
  prijezd='Letiště radí přijet 2 až 3 hodiny před odletem. Přepážky mají otevřeno nejdřív od 4:00 a nejdéle do 22:00.',
  odbaveni=odb,bezpecnost=bez,pasy='',
  cesta='Do Schengenu se létá od gatů A a B. Od odbavení ke gatu to podle Lufthansy trvá nejvýš 30 minut.',chuze=10),
 N=dict(term='',poradi=['bezpecnost','pasy','cesta'],
  prijezd='Letiště radí přijet 2 až 3 hodiny před odletem. Po bezpečnostní kontrole tě čeká ještě pasová a ke gatům E jízda vláčkem Skymetro.',
  odbaveni=odb,bezpecnost=bez,
  pasy='Pasová kontrola je v hale mezi Airside Center a doky. S biometrickým pasem EU můžeš od 18 let projít automatickou bránou.',
  cesta='Mimo Schengen se létá od gatů D a E. K doku E jede z podzemí haly Airside Center Skymetro, cesta trvá asi 3 minuty.',chuze=15),
 prilet=dict(ven='Po vystoupení jdi podle cedulí k výdeji zavazadel. Z doku E tě do hlavní budovy sveze Skymetro.',
  pasy='Z letu mimo Schengen projdeš pasovou kontrolou. Cizinci mimo EU se při vstupu registrují a ve špičce se čeká déle.',
  zavazadla='Příletové haly jsou dvě, Arrival 1 a Arrival 2. Mapa vede k první z nich. Ztracená zavazadla řeší přepážky v obou.',
  cedule='',
  kontrola='Při přestupu můžeš jít znovu přes bezpečnostní kontrolu. Záleží na zemi, odkud letíš.',
  prestup='Gate dalšího letu se ukáže nejpozději hodinu před odletem. Z gatů A a B k doku E počítej 10 až 15 minut, z doku E ke gatům A 25 až 30 minut.',
  mesto='Vlaky jedou z nádraží v podzemí. Tramvaje 10 a 12 staví venku u autobusového nádraží.'),
 tipy=['Skymetro k doku E se do jara 2027 opravuje. Jezdí jen jedním tunelem a ve špičce ho doplňují autobusy.',
  'Wi-Fi je 8 hodin zdarma, síť se jmenuje Zurich Airport. Přihlásíš se přes SMS nebo palubní lístek.',
  'Vyhlídková terasa B je u Check-in 2. Dospělí platí 5 CHF, s palubním lístkem na ten den je zdarma. Do 25. března má otevřeno 10:00 až 17:00.',
  'Sprchu najdeš v Transit Hotelu u gatů D za 25 CHF.'],zdroje=Z[:9]+[Z[10]])
s='sluzba'
# Oblasti: minuty chůze jsou odhad podle vzdáleností na mapě, Skymetro podle letiště. Rozdělení gatů je ze stránky Lufthansa Group, patro doku E z webu letiště.
# Pasové kontroly po příletu (pDv, pEv) jsou ve v, aby je trasa vedla přes skutečné místo z OSM; appka je vynechá u letu ze Schengenu.
M=dict(overeno=D,uplne=0,oblasti={'t':['Odletová hala, Check-in 1','hala','',3],'b':['Bezpečnostní kontrola','bezpecnost','',1],'ac':['Airside Center','zona','',4],
  'A':['Gaty A','gaty','',7],'B':['Gaty B','gaty','',4],'pD':['Pasová kontrola','pasy','',1],'D':['Gaty D','gaty','',5],
  'pE':['Pasová kontrola','pasy','',1],'sky':['Skymetro k doku E','prejezd','',3],'E':['Gaty E','gaty','2. patro',5],
  'skyP':['Skymetro do hlavní budovy','prejezd','',3],'pEv':['Pasová kontrola','pasy','',1],'pDv':['Pasová kontrola','pasy','',1],
  'zav':['Výdej zavazadel','zavazadla','',3],'pr':['Příletová hala, Arrival 1','prilety','',2]},
 trasy=[dict(g='A',pro='S',t=['t','b','ac','A'],v=['zav','pr'],r='A1-A86',vs=0),dict(g='B',pro='S',t=['t','b','ac','B'],v=['zav','pr'],r='B1-B43',vs=0),
  dict(g='E',pro='N',t=['t','b','ac','pE','sky','E'],v=['skyP','pEv','zav','pr'],r='E16-E67',vs=0),dict(g='D',pro='N',t=['t','b','ac','pD','D'],v=['pDv','zav','pr'],r='D31-D58',vs=0)],
 mista=[['SWISS Business a Senator Lounge','ac',s,'0530-2200','Salonky SWISS v hale Airside Center'],
  ['SWISS Alpine Lounge','ac',s,'0530-1800','Salonek SWISS'],
  ['SWISS First Lounge A','ac',s,'0530-2200','Salonek pro první třídu'],
  ['Aspire Lounge','ac',s,'0515-2100','Placený salonek'],
  ['Marhaba Lounge','ac',s,'0515-2000','Placený salonek'],
  ['SWISS Lounge D','D',s,'0530-2200','Senator a Business, pro přestupující mimo Schengen'],
  ['SWISS Lounge E','E',s,'0600-2200','Salonek Business'],
  ['SWISS Senator Lounge E','E',s,'0600-2200','Salonek Senator'],
  ['SWISS First Lounge E','E',s,'0600-2230','Salonek pro první třídu'],
  ['Aspire Lounge','E',s,'0600-2100','Placený salonek, dospělí 48 CHF'],
  ['SWISS Arrival Lounge','pr',s,'0600-1300','Salonek po příletu, za celnicí u Arrival 2']],
 zdroje=[Z[7],Z[13],Z[14],Z[15],['Letiště Curych, Aspire Lounge E',V+'aspire-lounge-e'],['OpenStreetMap, obchody a gaty','https://www.openstreetmap.org/copyright']])
for x in [L['prilet'][k] for k in L['prilet']]+[L[d][k] for d in('S','N') for k in('prijezd','odbaveni','bezpecnost','pasy','cesta')]: assert len(x)<=220,(len(x),x)
for x in L['doprava']+L['tam']: assert len(x[0])<=60 and len(x[1])<=60 and len(x[2])<=40 and len(x[3])<=140,x
assert len(L['doprava_poznamka'])<=160 and len(L['tam_poznamka'])<=160 and all(len(x)<=180 for x in L['tipy'])
assert all(len(x[4])<=60 for x in M['mista'])
json.dump(M,open('data/db/mapy/ZRH.json','w',encoding='utf8'),ensure_ascii=False);json.dump(L,open('data/db/zaznamy/letiste-ZRH.json','w',encoding='utf8'),ensure_ascii=False)
p='app/databaze.json';d=json.load(open(p,encoding='utf8'));d['mapy']['ZRH']=M;d['letiste']['ZRH']=L;json.dump(d,open(p,'w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
print('ZRH zapsáno: oblastí',len(M['oblasti']),'tras',len(M['trasy']),'míst',len(M['mista']))
