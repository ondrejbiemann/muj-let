import sys,json,re,math,unicodedata;sys.path.insert(0,'data/osm')
from pudorys import udelej,KON
from shapely.geometry import Point,LineString,Polygon
from shapely.ops import unary_union,nearest_points
nz=lambda s:re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFD',s.lower()).encode('ascii','ignore').decode())
def hod(o):
    o=(o or '').replace('PH,','').replace(',PH','').replace('Su-Sa','Mo-Su').strip()
    if o=='24/7': return '0000-2400'
    o=o.replace(' "tilausten mukaan"','');P=[x.strip() for x in re.split(r';|,(?=\s*(?:Mo|Tu|We|Th|Fr|Sa|Su|PH))',o) if x.strip() and not x.strip().startswith('PH') or 'PH,' in x];A=[re.fullmatch(r'(?:[A-Za-z,\- ]+ )?(\d\d):(\d\d)-(\d\d):(\d\d)',x) for x in P]
    if not A or not all(A): return ''
    a=max(int(m[1]+m[2]) for m in A);b=min((int(m[3]+m[4]) if int(m[3]+m[4])>int(m[1]+m[2]) else 9999) for m in A)
    if b==9999: m=min(A,key=lambda m:int(m[3]+m[4]));b=int(m[3]+m[4])
    return f'{a:04d}-{b:04d}'
DR={'restaurant':'jidlo','fast_food':'jidlo','bar':'jidlo','pub':'jidlo','cafe':'kava','bakery':'kava','coffee':'kava','toilets':'wc','atm':'sluzba','bureau_de_change':'sluzba','pharmacy':'sluzba','drinking_water':'voda','smoking_area':'kourit','police':'sluzba','lounge':'sluzba','bank':'sluzba','place_of_worship':'sluzba'}
SL={'toilets':'WC','atm':'Bankomat','bureau_de_change':'Směnárna','drinking_water':'Pitná voda','smoking_area':'Kuřárna','police':'Policie'}
ALI={'VIE':{'heinemann':'Vienna Duty Free','heinemanndutyfree':'Vienna Duty Free','thetravellerselectronicscompany':'Capi','capielectronics':'Capi','flightbar':'Do & Co Flight Bar','welcomeshop':'Welcome Fashion','bierbar':'Bierbar Oida!','hugoboss':'Boss','wolfgangpuckkitchenandbar':'Wolfgang Puck','veganistalala':'Veganista','flughafenapotheke':'Lékárna','zapfmeisterei':'Leberkas-Pepi','interchange':'Směnárna Interchange','jamieoliversbar':"Jamie Oliver's Bar",'boutiquevienna':'Boutique Vienna','juicythebowl':'Juicy and the Bowl','samsonite':'','simlocal':'','costa':'Costa Coffee','burgerking':'Burger King'},
     'PRG':{'aeliadutyfree':'Aelia Duty Free','aeliadutyfree2':'','restauracerunwayletistevaclavahavlapraha':'Restaurace Runway','pilsnerurquelloriginalrestaurant':'Pilsner Urquell','csob':'Bankomat ČSOB','costa':'Costa Coffee','breadco':'Bread & Co','travelex':'Směnárna Travelex','aliadutyfree':'Aelia Duty Free','orijinalrestaurant':'Orijinal Restaurant','bottegaproseccobarcafer':'Bottega Prosecco Bar','dufryarrivalshop':'Duty Free pro přílety'}}
import math as _m
def P_inv(a,q): z=KON[a]['z'];return (z[0]+q.y/111320,z[1]+q.x/(111320*_m.cos(_m.radians(z[0]))))
def z_hel(q,t,T,L,g):
    la,lo=g
    if L=='-1' or L=='11' or 'Arrival Shop' in (t.get('name') or ''): return 'zav' if 'Arrival' in (t.get('name') or '') else ''
    if L=='0': return 'pr,t2' if la<60.3181 and 24.9666<lo<24.9695 else 'gN' if lo<24.9636 else 'gS' if lo>24.9705 else 'zav' if la>60.3181 else ''
    if L=='1' and la<60.3181 and 24.9665<lo<24.9690: return 't2'
    if la<60.3163 and 24.9636<lo<24.9705: return ''
    return 'gN' if lo<24.9636 else 'gS'
def z_krk(q,t,T,L,g):
    la,lo=g;n=t.get('name') or ''
    if n=='Awiteks': return ''
    if n in('Amundsen','Eat & fly'): return 'pr,t'
    if L=='0' or la<50.07216: return 'pr,t' if lo>19.8020 else 't,pr'
    if t.get('amenity')=='place_of_worship': return 't'
    return 'gN' if lo>19.8024 else 'gS'
def z_arn(q,t,T,L,g):
    la,lo=g;n=t.get('name') or '';v=lambda i:i in T and T[i][0].buffer(1).contains(q)
    if n in('7-Eleven',): return 't5,h5' if la>59.65 else ''
    if v('24478732') or v('727421426'): return 't5,h5'
    if v('415508405'): return 'F'
    if v('24478711') or v('104015759'): return 'C'
    if v('4967023'): return 't2,h2' if n=='Pressbyrån' else '' if n=='Espresso House' else 'g2'
    if v('727421425'): return 'D' if lo<17.9296 else 'E' if lo<17.9315 and la>59.6518 else 'trh'
    return ''
def z_wro(q,t,T,L,g):
    la,lo=g;n=t.get('name') or ''
    if 'přílet' in (t.get('description') or '') or 'przylot' in (t.get('description') or '') or 'hala příl' in (t.get('description') or '') or (L=='0' and la<51.1094 and lo>16.8806 and n==''): return 'zav'
    if L=='1': return 'gN' if lo>16.8811 else 'gS'
    if n=='Baltona': return ''
    return 'pr,t' if lo>16.8808 else 't,pr'
def z_add(q,t,T,L,g): return 'A' if L=='2' else 'C' if L=='0' else ''
def z_waw(q,t,T,L,g):
    # u = jak hluboko k ulici (metry napříč budovou), y = sever. Za kontrolou jistě jen to, co to má v popisu nebo leží zřetelně za ní; nejasná místa u hranice vynechávám.
    n=t.get('name') or '';x,y=q.x,q.y;u=.889*x+.457*y;za='Po kontroli' in (t.get('description') or '')
    if t.get('amenity')=='police' or t.get('disused:shop') or t.get('disused:amenity'): return ''
    if t.get('amenity')=='lounge': return ('gN' if y>140 else 'gS') if n else ''
    if L in('-1','2','3'): return ''
    sev=y>150 and x<-105 # severní molo za pasovou kontrolou
    if L=='0':
        if y>200 and x<-125: return 'gN'
        if y>140: return ''
        if y<-40: return 'pr' if u>24 and y>-110 else ''
        return 'zav' if 20<u<48 else 'pr' if u>58 else ''
    if sev: return 'gN'
    if za or y<-130: return 'gS'
    if y>120: return 't' if u>40 else ''
    if y<-70: return 'gS' if u<0 else 't' if u>20 else ''
    return 'gS' if u<14 else 't' if u>32 else ''
def z_zrh(q,t,T,L,g):
    # podle budovy z OSM: Airside Center a doky jsou za kontrolou, Terminal 1 a 2 před ní. Dok B/D: 1. patro gaty B, přízemí gaty D, 2. patro je vyhlídková terasa.
    n=t.get('name') or '';x,y=q.x,q.y;v=lambda i:i in T and T[i][0].buffer(1).contains(q)
    if t.get('amenity')=='police' or L in('-1','-2','0.5'): return ''
    if v('10676878'): return 'E'
    if v('29492352') or v('924402828') or v('44351977') or v('44000076'): return 'A'
    if v('44000065'): return 'D'
    if v('239912294'): return 'B'
    if v('29492353'): return 'B' if L=='1' else 'D' if L=='0' else 't' if x>-130 else ''
    if 'Aspire' in n: return 'ac'
    if v('927813296'): return ''
    if v('634617986') and not (v('4684660') and x<-80):
        if L=='0': return 'pr' if y<-205 else 'zav' if t.get('shop')=='gift' or t.get('amenity')=='bureau_de_change' else ''
        return 't'
    if v('4684660'): return 'ac'
    if L=='0': return 'pr' if x>35 else 'zav' if t.get('shop')=='gift' else ''
    return 't'
def z_ams(q,t,T,L,g):
    # mola podle budovy z OSM; zóny za kontrolou podle polohy vůči plochám Lounge a Departures v OSM. Co nemá patro a leží u hranice, vynechávám.
    n=t.get('name') or '';x,y=q.x,q.y;v=lambda i:i in T and T[i][0].buffer(1).contains(q);PL='t1,t2,t3,h1,h2,h3,h4'
    if t.get('amenity')=='police' or L in('-1','-2') or (L=='3' and 'Lounge' not in n): return ''
    if v('268641325'): return 'B'
    if v('268641326'): return 'C'
    if v('268641332'): return 'E'
    if v('268641334'): return 'F'
    if v('268641335'): return 'G'
    if v('268641337'): return ('H' if (x+403)*(-138)-(y-170)*(-220)>0 else 'M') if x<-330 else '' # zeď uprostřed mola: H na sever, M na jih
    if v('268641330'): return 'Ds' if L=='2' else 'Dn' if L=='1' else ''
    if v('268641346') or v('1468985448') or v('923134614'): return 'l1' if L in('1','2') else ''
    if y<-95 and (v('268641352') or v('268641409') or v('268641405')): return 'l1' if x>150 else ''
    if v('749201920'): return ''
    if v('268641362') or (y>229 and x<20): return 'l2'
    if L=='0': return PL if x<112 and y<150 else ''
    if x>184: return 'l1' if y<-86 or (y<-47 and x<222) else 'l2' if y>-45 else ''
    if x>168 and y<-47: return 'l1'
    if x>45 and y>160: return 'l2'
    if x<100 and y<128: return PL
    return ''
def z_fra(q,t,T,L,g):
    # u = napříč hlavní budovou (metry od jižní stěny s gaty A1 až A5 k silnici), w = podél ní. Plochy přepážek v OSM leží na u=68, kontrola A na u=17.
    # Mola jsou jistě za kontrolou. V hale beru jen to, co leží zřetelně před kontrolou; pás u kontrol vynechávám. Patra v oblasti A jsou v OSM značená nejednotně, proto tam rozhoduje jen 3. patro (gaty Z).
    n=t.get('name') or '';x,y=q.x,q.y;u=-.351*x+.936*y;w=.936*x+.351*y;v=lambda *I:any(i in T and T[i][0].buffer(1).contains(q) for i in I);po=t.get('description') or ''
    if t.get('amenity')=='police' or L in('-1','-2','0','4') or t.get('disused:shop') or t.get('disused:amenity'): return ''
    if 'Luxx' in n: return 'hC' # letiště ho uvádí v oblasti C ve veřejné části
    if v('1307457494') or (v('34852264') and u<-20): return 'C'
    if v('50084049') or (v('34851898','706128649') and u<-30): return 'A,Z' if 'both' in po else 'Z' if L=='3' else 'A'
    if v('69086') and u<-40:
        if y<-150 or 'Non-Schengen' in po: return 'Bn' # hvězda mola B, salonky mají v OSM v popisu Non-Schengen
        return 'Bs' if y>-100 and L in('2','') else '' # kořen mola před uzlem pasové kontroly
    h='A' if w<-80 else 'B' if w<120 else 'C'
    if u>30 or (h=='B' and u>-5 and -70<w<90): return 'x'+h if L=='1' else 'h'+h if L=='2' else f'h{h},x{h}' if L=='' else ''
    return ''
NOVE={'ADD':z_add,'HEL':z_hel,'KRK':z_krk,'ARN':z_arn,'WRO':z_wro,'WAW':z_waw,'ZRH':z_zrh,'AMS':z_ams,'FRA':z_fra}
ALI.update({'ADD':{'ethiopiancustomerservicedesk':'Přepážka Ethiopian','prayerroomforfemales':'Modlitebna pro ženy','prayerroomformales':'Modlitebna pro muže','dashenforex':'Směnárna Dashen','lalibelajewelery':'Lalibela Jewelry','alfaragdutyfree':'Alfarag Duty Free','alfaraqaddisababadutyfree':'Alfarag Duty Free','eskedarstraditionalclothssouvenirs':"Eskedar's Souvenirs",'wbcrealleathershop':'WBC Leather','pharesmobileaccessories':'Phares Mobile','ethiopianleatherproducts':'Ethiopian Leather','millenniumdutyfree':'Millennium Duty Free','milleniumdutyfree':'Millennium Duty Free','bewellnessandspa':'Be Wellness & Spa'},'KRK':{'boccone':'Boccone Trattoria','sandwichsnack':'Sandwich & Snack Track','subtilite':'Subtilité Wine & Bar','americanrestaurant':'Big Bite','keramiss':'Keraniss','dutyfreebybalton':'Duty Free Baltona','jewelry':'Šperky','swbarbara':'Lékárna Św. Barbara','wbarbara':'Lékárna Św. Barbara','coffeeminute':'Coffee Minute','eatfly':'Eat & Fly','iqos':''},
 'WRO':{'wrocawdutyfree':'Baltona Duty Free','polishfolk':'Polski Folk','zabkanano':'Żabka Nano','abkanano':'Żabka Nano','checkinbar':'Check-in Bar','spiritofpoland':'Spirit of Poland'},
 'WAW':{'fantazjalounge':'Fantazja Executive Lounge','preludiumlounge':'Preludium Executive Lounge','lotbusinessloungepolonez':'Polonez Business Lounge','lotpolonezloungegold':'','lotbusinessloungemazurek':'Mazurek Business Lounge','aelia':'Aelia Duty Free','baltona':'Baltona Duty Free','costa':'Costa Coffee','ameliabeauty':'Aelia Beauty','espressamente':'Espressamente illy','ice':'Směnárna ICE','internationalcurrencyexchange':'Směnárna ICE','moneyworld':'Směnárna Money World','airtourspoland':'Směnárna Air Tours','bankpekao':'Banka Pekao','superpharm':'Lékárna Superpharm','drogeria':'Drogerie','1minute':'1 Minute'},
 'ZRH':{'amavita':'Lékárna Amavita','travelex':'Směnárna Travelex','globalblue':'Vrácení DPH Global Blue','ubsag':'Banka UBS','creditsuisse':'','safebag':'Balení zavazadel Safe Bag','airportviplounge':'','kkiosk':'k kiosk','steinerflughafebeck':'Pekárna Steiner','steiner':'Pekárna Steiner','coffeeandfriendscafesnackbar':'Coffee and Friends','confiseriesprunglicafebar':'Sprüngli Café','confiseriesprungliisland':'Confiserie Sprüngli','aspireloungeairsidecenter':'Aspire Lounge','aspireloungee':'Aspire Lounge','aspireloungegatese':'','primeclasslounge':'','swissloungea':'SWISS Business a Senator Lounge','gebetsraum':'Modlitebna','flughafenkirche':'Kaple','suncatcher':'Sun Catcher'},
 'FRA':{'luxxlounge':'Luxx Lounge','aircanadamapleleaflounge':'Air Canada Lounge','lufthansabusinessloungeatgatec16':'','lufthansabusinesloungeatgatec14c15':'','cmtnaillounge':'','vipterminal':'','metropolitanpharmacythesquaire':'Lékárna Metropolitan',
  'travelex':'Směnárna Travelex','reisebank':'Směnárna Reisebank','internationalcurrencyexchange':'Směnárna ICE','bankomatreisebankatm':'Bankomat Reisebank','reisebankatm':'Bankomat Reisebank','hubconvenience2':'Hub Convenience','hubconvenience':'Hub Convenience',
  'gebenertraditionalbakery':'Pekárna Heberer','geberertraditionalbakery':'Pekárna Heberer','heberertraditionsbacker':'Pekárna Heberer','hebererstraditionalbakery':'Pekárna Heberer','fotofixfotoautomat':'Fotoautomat','hausmanns':"Hausmann's"},
 'AMS':{'schipholplaza':'','ford':'','nsinternationallounge':'','lockers':'Skříňky na zavazadla','bootsapotheekschipholplaza':'Lékárna Boots','travelex':'Směnárna Travelex','gwktravelex':'Směnárna GWK Travelex','gassan':'Gassan','vzzt':'V!zz!t',
  'booksmagazines':'Knihy a časopisy','electronics':'Elektronika','fashion':'Móda','perfumescosmetics':'Parfémy a kosmetika','liquorchocolates':'Alkohol a čokoláda','flowersbulbs':'Květiny a cibulky','sunglasses':'Sluneční brýle','newsbooks':'Tisk a knihy','finefood':'Lahůdky',
  'souvenirssports':'Suvenýry a sport','chocolatesliquortobacco':'Čokoláda, alkohol a tabák','liquortobaccochocolates':'Čokoláda, alkohol a tabák','fashiontravel':'Móda a cestování','thefashiongallery':'Móda The Fashion Gallery','mediterraneansandwichbar':'Mediterranean Sandwich Bar','outlet':'Outlet'},
 'ARN':{'dutyfreeexpress':'Stockholm Duty Free','eatery':'Eatery','waycup':'WayCup','corneluiscafe':'Cornelius Coffee','premiertaxfree':'','forexbank':'Směnárna Forex','forex':'Směnárna Forex','kronansapotek':'Lékárna Kronans','arlandacentralstation':'','brewedcoffeebeer':"Brew'd Beans & Hopes"},
 'HEL':{'lentoasemansivuapteekki':'Lékárna','lentoasemanapteekki':'Lékárna','apteekkiplus':'Lékárna Apteekkiplus','travelmoney':'Směnárna Travel Money','rkioski':'R-Kioski','finaviavipmeetings':'','ravintolathefirst':'','ravintolafactory':'','forex':'Bankomat Forex','otto':'Bankomat Otto','wurthcentervantaalentokentta':'','scandichelsinkiairport':'','excessbaggagecompany':'Úschovna zavazadel','oplounge':'OP Lounge'}})
def zony(a,q,t,T,i):
    if a in NOVE: return NOVE[a](q,t,T,(t.get('level') or '').split(' ')[0].split(';')[0],P_inv(a,q))
    v=lambda n:any((x[1].get('loc_name') or x[1].get('name') or j)==n and x[0].buffer(1.5).contains(q) for j,x in T.items()); L=(t.get('level') or '').split(' ')[0]; x,y=q.x,q.y
    if a=='PRG':
        if v('Prst A'): return 'A'
        if v('Prst B'): return 'B'
        if v('Prst C'): return 'C'
        if v('Terminál 2'):
            if 'arriving' in t.get('note',''): return 'v2'
            if L=='2': return 'z2'
            if (t.get('name') or '') in('Bricco Express','Ice & Fruit','U Václava','Porto Café Restaurant','Paul') or (t.get('name')=='Costa' and L=='1') or t.get('amenity') in('smoking_area',) or L=='1' : return ''
            if y<-255: return 'z2' if t.get('amenity')=='drinking_water' else ''
            return 't2,h2'
        n=t.get('name') or ''
        if n.startswith('Restaurace Runway'): return 'z1,t1,h1'
        if n in('KFC','Pizza Hut Express','Pizza Hut'): return 't1,h1,t2,h2'
        if x<90 and y>70: return 'z1' if t.get('amenity')!='atm' else 'h1,t1'
        return 't1,h1' if y>-60 else 't1,t2,h1,h2'
    if v('Gates C'): return 'C'
    if v('Gates D'): return 'D'
    if v('Gates F, G'): return 'G' if L=='3' else 'F'
    if '7971109' in T and T['7971109'][0].buffer(1).contains(q): return 'plaza'
    if x>105 and y<20 and L in('1','2'): return 'F'
    if L=='3': return 'G'
    if x>105 and y<0 and L!='0': return ''
    if x<-120 and y>80: return 't1'
    if x<-90 and y>60: return 't1'
    return 'pr'
def smysl(a):
    N,W,R,T,U,P,L,dm,pol,rel,k=udelej(a);O=json.load(open(f'data/db/mapy/{a}.json'));near=U.buffer(260)
    g=lambda p,s:[[dm(list(q.simplify(s).exterior.coords)[:-1])]+[dm(list(h.simplify(s).coords)[:-1]) for h in q.interiors if Polygon(h).area>30] for q in(p.geoms if hasattr(p,'geoms') else [p]) if q.geom_type=='Polygon' and q.area>8]
    out={'iata':a,'zdroj':'OpenStreetMap','z':[k['z'][0],k['z'][1]],'ch':g(U,.35)}
    # části terminálu pro barvu a obrys, okolní budovy, silnice
    out['te']=[[ (t.get('loc_name') or t.get('name') or ''), p[0]] for q,t in T.values() if q.area>300 for p in [g(q,.35)[0]]]
    B=[]
    for i,(r,t) in W.items():
        if 'building' in t and i not in T and len(r)>3 and r[0]==r[-1]:
            q=pol(r)
            if q is None or q.is_empty or q.area<60 or not near.intersects(q) or t.get('building') in('roof',) and q.area<200: continue
            q=q.difference(U.buffer(.5))
            if q.area>50: B+=[x[0] for x in g(q,.8)]
    out['bu']=B
    H=[]
    pas=U.buffer(170).difference(U.buffer(1))
    for i,(r,t) in W.items():
        h=t.get('highway')
        if h in('secondary','tertiary','residential','secondary_link','unclassified','service','motorway_link','primary') and t.get('service') not in('parking_aisle',) and t.get('indoor')!='yes' and len(L(r))>1:
            q=LineString(L(r)).intersection(pas)
            for l in(q.geoms if hasattr(q,'geoms') else [q]):
                if l.geom_type=='LineString' and l.length>12: H.append([8 if h!='service' else 5,dm(l.simplify(1).coords)])
    out['si']=H
    # místnosti
    M=[]
    for i,(r,t) in W.items():
        if not(r[0]==r[-1] and (t.get('indoor') in('room','area') or 'shop' in t or t.get('amenity') in('check_in','toilets')) and 'building' not in t and t.get('highway') is None): continue
        q=pol(r)
        if q is None or q.is_empty or q.area>1200 or U.distance(q)>12: continue
        ty=t.get('shop') or t.get('amenity') or ''; M.append([DR.get(ty) or ('odbav' if ty in('check_in','ticket') else 'obchod' if 'shop' in t else ''),(t.get('level') or '').split(';')[-1],dm(list(q.simplify(.2).exterior.coords)[:-1])])
    if a in NOVE:
        for i,(mm,t) in R.items():
            if t.get('indoor') in('room','area') or ('level' in t and ('shop' in t or t.get('amenity') in DR)):
                q=rel(i); le=(t.get('level') or '').split(';')[0]
                if q.is_empty or q.area>1500 or le not in('0','1',''): continue
                ty=t.get('shop') or t.get('amenity') or ''
                for g_ in(q.geoms if hasattr(q,'geoms') else [q]):
                    if g_.area>6: M.append([DR.get(ty) or ('obchod' if 'shop' in t else ''),le,dm(list(g_.simplify(.3).exterior.coords)[:-1])])
    out['mi']=M
    # vnitřní chodby
    C=[];UB=U.buffer(2)
    for i,(r,t) in W.items():
        h=t.get('highway'); le=(t.get('level') or '').split(';')[-1]
        if h in('footway','steps','corridor') and (t.get('indoor')=='yes' or (a in NOVE and (h=='corridor' or 'level' in t or a=='ARN')) ) and (a!='VIE' or le in('1','3','')) and le not in k.get('bezp',('-1','-2','-3','2')) and len(L(r))>1:
            q=LineString(L(r))
            if UB.contains(q): C.append([1 if h=='steps' else 0,le,dm(q.coords)])
    out['tr']=C
    # gaty
    G={}
    for la,lo,t in N.values():
        if t.get('aeroway')=='gate' and t.get('ref'):
            x,y=P(la,lo)
            for ref in re.split(r'[;/]',t['ref']):
                m=re.fullmatch(r'\s*([A-Z])?0*(\d+)\s*',ref)
                if m and m[1] and a not in NOVE: G[m[1]+m[2]]=[m[1]+m[2],round(x*10),round(y*10),(t.get('level') or '').split(';')[0],m[1]]
                if a in NOVE:
                    m=re.fullmatch(r'\s*([A-Z])?0*(\d+)([A-Z])?(?:-[A-Z])?\s*',ref)
                    if not m: continue
                    L_,n_=m[1] or '',int(m[2])
                    if a=='WAW': # podle plánku letiště: jen číslo = Schengen (1–8, 23–45), s N = mimo Schengen (1N–26N); gaty 5–8 a 23–26 slouží obojímu; 1N–4N v přízemí v OSM nejsou
                        u_=(t.get('level') or ('0' if 33<=n_<=35 else '1')).split(';')[0]
                        if n_<=8 or n_>=23: G[str(n_)]=[str(n_),round(x*10),round(y*10),u_,'gS']
                        if 5<=n_<=26: G[f'{n_}N']=[f'{n_}N',round(x*10),round(y*10),u_,'gN']
                        continue
                    if a=='WRO': L_='';sk='gS,gN' if n_>=7 else 'gS'
                    elif a=='HEL': sk='gS' if n_<=36 else 'gN'
                    elif a=='KRK': sk='gS' if n_<=16 else 'gN'
                    elif a=='AMS': sk=('Ds' if n_>=59 else 'Dn') if L_=='D' else L_
                    elif a=='FRA': sk=('Bs' if n_<=19 else 'Bn') if L_=='B' else L_ # rozdělení B podle Wikipedie, neověřené
                    elif a in('ADD','ZRH'): sk=L_
                    else:
                        if not L_ and n_==24: L_='D'
                        if not L_ and n_==30: L_='C'
                        if not L_ and n_<61: continue
                        sk='Dn' if L_=='D' and 17<=n_<=20 else L_ or 'g2'
                    kk=L_+str(n_)+(m[3] or '');G[kk]=[kk,round(x*10),round(y*10),(t.get('level') or '').split(';')[0],sk]
    # Gaty, které v OSM chybí. Šestý prvek 1 = poloha je odhad, appka to u cesty napíše.
    if a=='WAW': # 1N až 4N: podle plánku letiště v přízemí na severním konci mola. Místo je odhad podle občerstvení v přízemí (So Coffee, Salad Story, Bistro Okienko), kde se čeká na autobus k letadlu.
        for n_,(x,y) in enumerate(((-184,277),(-187,283),(-190,289),(-193,295)),1): G[f'{n_}N']=[f'{n_}N',x*10,y*10,'0','gN',1]
    if a=='FRA': # Z11 až Z25: gaty Z leží nad gaty A a sdílejí s nimi nástupní mosty (Wikipedie), u Z50 až Z69 to OSM potvrzuje. Místo je odhad podle gatu A se stejným číslem.
        for n_ in range(11,26):
            if f'A{n_}' in G and f'Z{n_}' not in G: G[f'Z{n_}']=[f'Z{n_}',G[f'A{n_}'][1],G[f'A{n_}'][2],'3','Z',1]
    if a=='PRG':
        for r in G.values(): r[3]=r[3] or ('1' if r[0][0]=='C' else '2' if r[0][0]=='D' else '')
    elif a=='VIE':
        for r in G.values(): r[3]={'F':'1','G':'3','D':'1','C':'1'}.get(r[0][0],'') if r[3] in('','1','3') else r[3]
    out['ga']=sorted(G.values(),key=lambda r:(r[4],int(re.search(r'\d+',r[0])[0]),r[0]))
    # vchody
    V=[];UE=U.exterior if U.geom_type=='Polygon' else U.boundary
    for la,lo,t in N.values():
        if t.get('entrance') in('yes','main','exit') or t.get('railway')=='train_station_entrance':
            x,y=P(la,lo)
            if UE.distance(Point(x,y))<5 or (a=='PRG' and UE.distance(Point(x,y))<9): V.append([round(x*10),round(y*10),1 if t.get('entrance')=='exit' else 0,(t.get('level') or '')])
    out['vc']=V
    # letadla na stáních u budovy
    S=[]
    for i,(r,t) in W.items():
        if t.get('aeroway')!='parking_position': continue
        q=L(r)
        if len(q)<2: continue
        if U.distance(Point(q[0]))<U.distance(Point(q[-1])): q=q[::-1]
        n=q[-1]; o=next((p for p in q[-2::-1] if math.dist(p,n)>8),q[0]); h=math.atan2(n[0]-o[0],n[1]-o[1]); d=U.distance(Point(n))
        if d<70: S.append((d,n[0],n[1],h))
    S.sort();Z=[]
    for d,x,y,h in S:
        c=(x-20*math.sin(h),y-20*math.cos(h))
        if U.distance(Point(x,y))<3 or U.distance(Point(c))<14: continue
        if all(math.dist(c,(e[0]-20*math.sin(e[2]),e[1]-20*math.cos(e[2])))>38 for e in Z): Z.append((x,y,h))
    out['le']=[[round(x*10),round(y*10),round(math.degrees(h))%360] for x,y,h in Z]
    # podniky a služby
    E=[(i,Point(P(la,lo)),t) for i,(la,lo,t) in N.items() if 'shop' in t or t.get('amenity') in DR or t.get('leisure')=='indoor_play']
    E+=[('w'+i,pol(r).centroid,t) for i,(r,t) in W.items() if r[0]==r[-1] and len(r)>3 and ('shop' in t or t.get('amenity') in DR) and 'building' not in t and t.get('highway') is None]
    for i,(m,t) in R.items():
        if ('shop' in t or t.get('amenity') in DR) and 'building' not in t:
            q=rel(i)
            if not q.is_empty: E.append(('r'+i,q.representative_point(),t))
    ofi={}
    for n,x in enumerate(O['mista']): ofi.setdefault((nz(x[0]),x[1]),[]).append(n)
    poz={};X=[];vid=[]
    for i,q,t in E:
        if U.distance(q)>13: continue
        zo=zony(a,q,t,T,i)
        if not zo or (t.get('shop') in('travel_agency','ticket') and a!='ADD'): continue
        ty=t.get('amenity') if t.get('amenity') in DR and not('shop' in t and t['amenity']=='toilets') else t.get('shop') or t.get('leisure'); nm=t.get('name') or ''; al=ALI[a].get(nz(nm)); 
        if al=='' or t.get('shop') in('vacant','hardware') or t.get('disused:shop'): continue
        nm=re.sub(r'\s*\((Non-)?Schengen\)|\s*\([^)]*(Gate|Schengen)[^)]*\)','',nm)
        nm='Billa Corso' if a=='VIE' and nm=='Billa' and zo=='pr' else al or nm; d='sluzba' if ty=='indoor_play' else DR.get(ty,'obchod'); le=(t.get('level') or '').split(' ')[0].split(';')[0]; le=le if le in('0','1','2','3') else ''
        hit=[n for z in zo.split(',') for n in ofi.get((nz(nm),z),[])]
        rec=dict(x=q.x,y=q.y,zo=zo,le=le,i=i)
        if hit:
            for n in hit: poz.setdefault(n,[]).append(rec)
            continue
        if d in('wc','voda') or ty in('atm','bureau_de_change','smoking_area','police'): nm=SL[ty] if ty in('toilets','drinking_water','smoking_area','police') or not nm else nm if ty!='atm' or nm.startswith('Bankomat') else 'Bankomat '+nm
        elif a in NOVE and ty in('place_of_worship',): nm=nm if a=='ADD' and nm else 'Místo pro modlitbu' if a=='ADD' else 'Kaple'
        elif ty=='pharmacy' and not nm: nm='Lékárna'
        elif ty=='indoor_play': nm='Dětský koutek'
        elif a=='VIE' or not nm: vid.append((nm or ty,zo,round(q.x),round(q.y),le)); continue
        d='sluzba' if ty=='travel_agency' else d
        X.append([nm,zo,d,hod(t.get('opening_hours')),'',q.x,q.y,le,1])
    R_=[]
    for n,l in poz.items():
        x=O['mista'][n]
        for r in l: R_.append([x[0],r['zo'],x[2],x[3],x[4],r['x'],r['y'],r['le'],0])
    # totéž místo ve víc oblastech jen jednou
    A=[];see=set()
    for r in R_+X:
        key=(nz(r[0]),round(r[5]/6),round(r[6]/6))
        if key in see: continue
        if r[2] in('wc','voda','kourit') and any(e[2]==r[2] and math.dist((e[5],e[6]),(r[5],r[6]))<(24 if a in NOVE else 9) for e in A): continue
        if r[0].startswith('Bankomat') and any(e[0].startswith('Bankomat') and math.dist((e[5],e[6]),(r[5],r[6]))<12 for e in A): continue
        see.add(key);A.append(r)
    gp={r[0]:(r[1]/10,r[2]/10) for r in out['ga']}
    if a in NOVE:
        for e in A:
            if e[8] and re.search(r'Lounge|Wing$',e[0]): e[2]='sluzba';e[4]='Salonek'
    elif a=='PRG':
        for g_,z_,nm,po in(('C11','C','Dětský koutek','U gatu C11'),('C15','C','Dětský koutek','U gatu C15'),('D4','D','Místnost pro kojence','3. podlaží, po schodech za gatem D4'),('D6','D','Dětský koutek','Na konci chodby')): A.append([nm,z_,'sluzba','','%s.'%po,gp[g_][0]+(5 if z_=='C' else 3),gp[g_][1]+7,'',0])
    else:
        for q in[e for e in A if e[0]=='Veganista' and 'F' in e[1]][:1]: A.append(['The LaLa','F','jidlo','0200-2200','Zdravé misky, i vegansky',q[5]+7,q[6]-4,'1',0])
    DO={'PRG':[('Autobusy do města, Terminál 2','h2',111,-203),('Autobusy do města, Terminál 1','h1',152,16),('Taxi','h2',48,-191)],'VIE':[('Vlaky S7, CAT a railjet','pr',0,146),('Autobusy, Busterminal','pr',61,42),('Taxi','pr',-26,73)]}.get(a) or [(n_,z_,*P(*c_)) for n_,z_,c_ in {'HEL':[('Vlaky I a P do centra','pr',(60.31575,24.96856))],'KRK':[('Vlak SKA1 do centra','pr',(50.07094,19.80128))],'ARN':[('Arlanda Express, Terminál 5','h5',(59.65107,17.93114)),('Vlaky SL a SJ, Arlanda C','h5,h2',(59.64943,17.92850)),('Arlanda Express, Terminál 2','h2',(59.64660,17.92829))],'WRO':[('Autobusy 106 a 129','pr',BUS)],'ADD':[],'WAW':[('Vlaky do centra','pr',(52.16963,20.97533)),('Autobusy 175, 188 a 148','pr',(52.17076,20.97374))],
     'FRA':[('Regionální nádraží, vlaky S8 a S9','xA,xB,xC',(50.0513,8.57175)),('Dálkové nádraží','xA,xB,xC',(50.05293,8.56991)),('Sky Line na Terminál 3','hA,hB,hC,xA,xB,xC',(50.0515,8.57227))],
     'AMS':[('Vlaky do Amsterdamu','h1,h2,h3,h4',(52.3096,4.76207)),('Autobus 397, zastávka B17','h1,h2,h3,h4',(52.30941,4.76105))],
     'ZRH':[('Vlaky do centra','pr',(47.4501,8.5619)),('Tramvaje 10 a 12','pr',(47.45017,8.56411)),('Autobusy','pr',(47.4500,8.5635))]}[a]]
    for n,z,x,y in DO: A.append([n,z,'doprava','','',x,y,'',1])
    out['mista']=[[r[0],r[1],r[2],r[3],r[4],round(r[5]*10),round(r[6]*10),r[7],r[8]] for r in A]
    out['body']={n:[round(v*10) for v in P(*q)]+([1] if n in k['pr'] else []) for n,q in k['body'].items()}
    if a=='VIE': out['body']['zav']=[-50,-100];out['body']['pr']=[280,60]
    out['patra']=k['patra']
    if k.get('dl'): out['dl']=k['dl']
    if k.get('la'): out['la']=[dm(list(T[i][0].simplify(.35).exterior.coords)[:-1]) for i in k['la']]
    s=json.dumps(out,ensure_ascii=False,separators=(',',':'));open(f'app/pudorys/{a}.json','w').write(s)
    print(a,len(s)//1024,'kB; budov',len(B),'silnic',len(H),'místností',len(M),'chodeb',len(C),'gatů',len(G),'vchodů',len(V),'letadel',len(Z),'míst',len(A),'z toho ověřených',len(R_))
    print('  bez místa:',[(x[0],x[1]) for n,x in enumerate(O['mista']) if n not in poz]);print('  vynechané:',vid)
N_,W_,R_,b_=__import__('cti').nacti('data/osm/WRO.osm')
bs=[(la,lo) for la,lo,t in N_.values() if t.get('highway')=='bus_stop'];print('zastávky WRO',[(round(x,5),round(y,5)) for x,y in bs]);BUS=min(bs,key=lambda p:abs(p[0]-51.1101)+abs(p[1]-16.8805))
for a in (sys.argv[1:] or KON): smysl(a)
