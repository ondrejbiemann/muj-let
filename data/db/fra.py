# Frankfurt (FRA): průvodce a části letiště. Zdroje jsou u záznamu, stav 29. 12. 2026.
# Nespouštěj mapy.py, přepsal by všechna letiště. Tento skript doplní jen FRA.
# Mapa pokrývá jen Terminál 1 (haly A, B, C, gaty A, Z, B, C). Terminál 2 je od 9. 6. 2026 zavřený. Terminál 3 (gaty G, H, J) v mapě není:
# leží 2,5 km jinde a letiště k němu neuvádí čísla gatů ani polohu kontrol. Pole mimo říká appce, že pro tyto terminály a gaty nemá trasu hledat v Terminálu 1.
import json
D='2026-12-29';F='https://www.frankfurt-airport.com/en/'
Z=[['Letiště Frankfurt, průvodce cestou',F+'travel-planning/travel-guide.html'],
   ['Letiště Frankfurt, FRA SmartWay',F+'travel-planning/check-in-luggage-and-controls/fra-smartway.html'],
   ['Letiště Frankfurt, bezpečnostní kontrola',F+'travel-planning/check-in-luggage-and-controls/security-check.html'],
   ['Letiště Frankfurt, pasová kontrola',F+'travel-planning/check-in-luggage-and-controls/border-control.html'],
   ['Letiště Frankfurt, orientace a Sky Line',F+'at-the-airport/orientation.html'],
   ['Letiště Frankfurt, přestup',F+'flights-and-transfer/transferring-at-fra.html'],
   ['Letiště Frankfurt, aerolinky podle terminálů',F+'flights-and-transfer/airlines-a-to-z.html'],
   ['Letiště Frankfurt, vlakem',F+'transport-and-parking/to-and-from-the-airport/travel-by-train.html'],
   ['Letiště Frankfurt, autobusem',F+'transport-and-parking/to-and-from-the-airport/travel-by-bus.html'],
   ['Letiště Frankfurt, taxi',F+'transport-and-parking/to-and-from-the-airport/travel-by-ride-hailing-and-car-sharing.html'],
   ['Letiště Frankfurt, salonky',F+'at-the-airport/lounges.html'],
   ['Letiště Frankfurt, Luxx Lounge',F+'locations/l/luxx-lounge.html'],
   ['Letiště Frankfurt, úschovna zavazadel',F+'locations/g/gepaeckaufbewahrung.html'],
   ['Letiště Frankfurt, sprchy',F+'locations/d/duschen/dusche-1.html'],
   ['Letiště Frankfurt, služby na letišti',F+'at-the-airport/facilities-and-services.html'],
   ['Fraport, Terminál 2 je zavřený (červen 2026)','https://www.fraport.com/en/newsroom/press-releases/2026/q2/terminal-2-closed-for-refurbishment-starting-today.html'],
   ['Fraport, Terminál 3','https://www.fraport.com/en/newsroom/press-kit/press-kits/terminal-3.html'],
   ['Billig Flughafentransfer, cena S-Bahn (říjen 2026)','https://www.billig-flughafentransfer.de/flughafentransfer-festpreise/s-bahn-flughafen-frankfurt/'],
   ['Lufthansa Experts, čas na přestup (září 2024)','https://irreg.lufthansaexperts.com/en/news/frankfurt-airport-increase-of-the-minimum-connecting-time-mct-to-60-minutes.html'],
   ['Wikipedie, Frankfurt Airport','https://en.wikipedia.org/wiki/Frankfurt_Airport']]
# Nepodařilo se ověřit: cenu taxi, cenu jízdenky u dopravce (rmv.de se neotevřel, 6,90 € je z neoficiálního webu), oficiální nejkratší čas na přestup (60 minut uvádí jen Lufthansa, 2024),
# časy chůze, čísla gatů v Terminálu 3, kde jsou pasové kontroly, výdej zavazadel a východy, které gaty B a C slouží Schengenu (jen Wikipedie) a podrobnosti o Wi-Fi. Proto v textu chybí nebo jsou označené.
odb='Terminál 1 má odletové haly A, B a C ve 2. patře. Lufthansa a Austrian odbavují v halách A a B. Část aerolinek létá z Terminálu 3, terminál si ověř na letence.'
bez='Na většině kontrol v Terminálu 1 necháš elektroniku i tekutiny do 2 litrů v tašce. U gatů C1, C2, C4 a C6 pořád platí nádobky do 100 ml.'
L=dict(overeno=D,predstih=120,
 doprava=[['Vlak S8 nebo S9 na hlavní nádraží','asi 12 min','asi 6,90 €','Jede každých 10 minut z regionálního nádraží pod Terminálem 1.'],
  ['Dálkové vlaky IC a ICE','','','Dálkové nádraží je asi 5 minut pěšky od Terminálu 1. Mezi 0:30 a 4:30 je zavřené.'],
  ['Autobus 61','','','Jede na Frankfurt Südbahnhof. Staví u obou terminálů na příletovém patře.'],
  ['Taxi','20 až 30 min','','Stojí u obou terminálů i u dálkového nádraží ve dne v noci. Cenu letiště neuvádí.']],
 doprava_poznamka='Z Terminálu 3 se na obě nádraží dostaneš zdarma vlakem Sky Line, trvá to 10 až 15 minut.',
 tam=[['Vlak S8 nebo S9 z hlavního nádraží','asi 12 min','asi 6,90 €','Jede každých 10 minut. Vystoupíš na regionálním nádraží pod Terminálem 1.'],
  ['Dálkové vlaky IC a ICE','','','Z dálkového nádraží je to do Terminálu 1 asi 5 minut pěšky.'],
  ['Autobus 61','','','Jede z Frankfurt Südbahnhof a staví u obou terminálů.'],
  ['Taxi','20 až 30 min','','Cenu letiště neuvádí.']],
 tam_poznamka='Na Terminál 3 pokračuj od nádraží vlakem Sky Line podle cedulí Terminal 3 G, H, J. Počítej s 10 až 15 minutami.',
 S=dict(term='',poradi=['bezpecnost','cesta'],
  prijezd='Na lety do Schengenu radí letiště přijet 2 hodiny předem. Čas na bezpečnostní kontrolu si můžeš zdarma zamluvit ve službě FRA SmartWay, nejdřív 72 hodin před odletem.',
  odbaveni=odb,bezpecnost=bez,pasy='',
  cesta='Do Schengenu se létá hlavně od gatů A ve 2. patře. Oblasti A a B spojuje za kontrolou tunel mezi gaty A15 a B19. Čas chůze ke gatu svítí oranžově na tabulích za kontrolou.',chuze=12),
 N=dict(term='',poradi=['bezpecnost','pasy','cesta'],
  prijezd='Na lety mimo Schengen radí letiště přijet 2,5 hodiny předem, cestujícím bez pasu EU 3 hodiny. Čas na kontrolu si můžeš zdarma zamluvit ve službě FRA SmartWay, v Terminálu 1 jen na kontrolách v hale B.',
  odbaveni=odb,bezpecnost=bez,
  pasy='Občané EU od 12 let můžou na pasové kontrole použít automatické brány EasyPASS. Cizinci mimo EU se registrují v systému EES a můžou čekat déle.',
  cesta='Mimo Schengen se létá od gatů Z ve 3. patře nad gaty A a od části gatů B a C. Čas chůze ke gatu svítí oranžově na tabulích za kontrolami.',chuze=15),
 prilet=dict(ven='Po vystoupení jdi podle cedulí k výdeji zavazadel. Přílety jsou v Terminálu 1 v 1. patře.',
  pasy='Z letu mimo Schengen projdeš pasovou kontrolou. Cizinci mimo EU se registrují v systému EES, ve špičce se čeká déle.',
  zavazadla='Kde přesně se kufry vydávají, letiště na webu neuvádí. Mapa místo výdeje i východ jen odhaduje, řiď se cedulemi.',
  cedule='',
  kontrola='Při přestupu tě může čekat další bezpečnostní kontrola. Když tvůj let svítí na tabuli u kontroly, můžeš jít rychlejší frontou. Kufr většinou letí až do cíle.',
  prestup='Oblasti A a B spojuje za kontrolou tunel od gatu A15 ke gatu B19. Mezi Terminály 1 a 3 jede zdarma vlak Sky Line. Lufthansa počítá na přestup běžně 60 minut.',
  mesto='Vlaky S8 a S9 jedou z regionálního nádraží pod Terminálem 1. Autobusy staví před příletovým patrem.'),
 tipy=['Terminál 2 je od 9. června 2026 zavřený kvůli přestavbě. Jeho aerolinky se přestěhovaly do Terminálu 3.',
  'Mezi Terminály 1 a 3 jezdí zdarma vlak Sky Line. Jede od 4:00 do 23:00 každé 2 až 3 minuty a cesta trvá asi 8 minut. V noci ho nahrazuje autobus.',
  'Mapa v aplikaci ukazuje jen Terminál 1. Terminál 3 s gaty G, H a J v ní zatím není.',
  'Pitná voda je za kontrolou zdarma v oblastech A, B, C i Z.',
  'Sprcha stojí 15 € a má otevřeno 6:00 až 23:00. Jedna je u gatu A50, druhá ve 3. patře oblasti B naproti salonku Air Canada.',
  'Úschovna zavazadel je v 1. patře oblasti B a má otevřeno nonstop. Kufr stojí 9 € do 4 hodin, potom 12 € za každý započatý den.'],zdroje=Z[:19])
s='sluzba'
# Oblasti: minuty chůze jsou odhad podle vzdáleností na mapě. Že Z leží nad A a že gaty B a C slouží zčásti letům mimo Schengen, je z Wikipedie; trasu B a C proto appka vybírá podle druhu letu, ne podle čísla gatu.
# sA a sB jsou prostor hned za kontrolou. Jsou tu jen proto, aby přestup mezi A a Z nebo mezi oběma částmi B vedl přes pasovou kontrolu.
bk=['Bezpečnostní kontrola','bezpecnost','2. patro',1];pk=['Pasová kontrola','pasy','',1];vz=lambda h:['Výdej zavazadel '+h,'zavazadla','1. patro',3];ph=lambda h:['Příletová hala '+h,'prilety','1. patro',2]
M=dict(overeno=D,uplne=0,mimo=dict(ter=['2','3'],g=['D','E','G','H','J']),
 oblasti={'hA':['Odletová hala A','hala','2. patro',3],'hB':['Odletová hala B','hala','2. patro',3],'hC':['Odletová hala C','hala','2. patro',3],
  'bA':bk,'bB':bk,'bC':bk,'sA':['Za kontrolou A','zona','',1],'sB':['Za kontrolou B','zona','',1],'pZ':pk,'pB':pk,'pC':pk,
  'A':['Gaty A','gaty','2. patro',10],'Z':['Gaty Z','gaty','3. patro',10],'Bs':['Gaty B do Schengenu','gaty','2. patro',3],'Bn':['Gaty B mimo Schengen','gaty','2. patro',6],'C':['Gaty C','gaty','2. patro',8],
  'zA':vz('A'),'zB':vz('B'),'zC':vz('C'),'xA':ph('A'),'xB':ph('B'),'xC':ph('C')},
 trasy=[dict(g='A',pro='S',t=['hA','bA','sA','A'],v=['zA','xA'],r='A1-A69',vs=0),dict(g='Z',pro='N',t=['hA','bA','sA','pZ','Z'],v=['zA','xA'],r='Z11-Z69',vs=0),
  dict(g='B',pro='S',t=['hB','bB','sB','Bs'],v=['zB','xB'],r='B1-B19',vs=0),dict(g='B',pro='N',t=['hB','bB','sB','pB','Bn'],v=['zB','xB'],r='B20-B62',vs=0),
  dict(g='C',pro='S',t=['hC','bC','C'],v=['zC','xC'],r='C1-C20',vs=0),dict(g='C',pro='N',t=['hC','bC','pC','C'],v=['zC','xC'],r='C1-C20',vs=0)],
 mista=[['Lufthansa Business Lounge','A',s,'0500-2200','Salonek Lufthansy ve 2. patře'],
  ['Lufthansa Panorama Lounge','A',s,'0600-2130','Salonek Lufthansy u gatu A26'],
  ['Lufthansa Senator Lounge','A',s,'0500-2200','Salonek Lufthansy'],
  ['Lufthansa First Class Lounge','A',s,'0530-2130','Salonek Lufthansy pro první třídu'],
  ['Lufthansa Business Lounge','Z',s,'0500-2200','Salonek Lufthansy ve 3. patře'],
  ['Lufthansa Business Lounge','Bn',s,'0600-2130','Dva salonky Lufthansy, jeden má otevřeno do 22:00'],
  ['Lufthansa Senator Lounge','Bn',s,'0600-2200','Salonek Lufthansy ve 3. patře'],
  ['Lufthansa First Class Lounge','Bn',s,'0600-2130','Salonek Lufthansy pro první třídu'],
  ['Air Canada Lounge','Bn',s,'0600-1700','Salonek ve 3. patře'],
  ['Lufthansa Bistro Lounge','C',s,'0730-2200','Salonek Lufthansy pro lety mimo Schengen'],
  ['Lufthansa Welcome Lounge','xB',s,'0515-1230','Salonek po příletu ve veřejné části, 1. patro'],
  ['Luxx Lounge','hC',s,'0630-2130','Placený salonek ve 3. patře, 39 € na 3 hodiny']],
 zdroje=[Z[10],Z[11],Z[6],Z[1],Z[5],Z[19],['OpenStreetMap, obchody a gaty','https://www.openstreetmap.org/copyright']])
for x in [L['prilet'][k] for k in L['prilet']]+[L[d][k] for d in('S','N') for k in('prijezd','odbaveni','bezpecnost','pasy','cesta')]: assert len(x)<=220,(len(x),x)
for x in L['doprava']+L['tam']: assert len(x[0])<=60 and len(x[1])<=60 and len(x[2])<=40 and len(x[3])<=140,x
assert len(L['doprava_poznamka'])<=160 and len(L['tam_poznamka'])<=160 and all(len(x)<=180 for x in L['tipy'])
assert all(len(x[4])<=60 for x in M['mista'])
json.dump(M,open('data/db/mapy/FRA.json','w',encoding='utf8'),ensure_ascii=False);json.dump(L,open('data/db/zaznamy/letiste-FRA.json','w',encoding='utf8'),ensure_ascii=False)
p='app/databaze.json';d=json.load(open(p,encoding='utf8'));d['mapy']['FRA']=M;d['letiste']['FRA']=L;json.dump(d,open(p,'w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
print('FRA zapsáno: oblastí',len(M['oblasti']),'tras',len(M['trasy']),'míst',len(M['mista']))
