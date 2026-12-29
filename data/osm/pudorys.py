# Z výřezu OpenStreetMap udělá podklad mapy terminálu: budovy, místnosti, gaty, podniky, vchody, chodby, letadla. Souřadnice v decimetrech od počátku.
import sys,math,json,re;sys.path.insert(0,'data/osm')
from cti import nacti
from shapely.geometry import Polygon,LineString,Point,MultiPolygon
from shapely.ops import unary_union,polygonize,linemerge
KON={
 'PRG':dict(z=(50.1073,14.2662),bez=[],body={ # body cesty: místa z dat, '~' = přibližně
   't2':(50.10540,14.26723),'b2':(50.10525,14.26666),'z2':(50.10490,14.26612),'t1':(50.10838,14.26903),'p1':(50.10878,14.26916),'z1':(50.10800,14.26735),
   'v2':(50.10527,14.26612),'h2':(50.10552,14.26672),'v1':(50.10815,14.26752),'h1':(50.10794,14.26818)},pr=['v2','v1','z1'],
   patra={'t2':'','b2':'','z2':'2','D':'2','C':'1','C12-C23':'0'}),
 'VIE':dict(z=(48.1195,16.5630),bez=['23772513','136991746','30171952'],body={
   't1':(48.12106,16.56079),'b1':(48.12025,16.56135),'plaza':(48.11994,16.56052),'pd':(48.11945,16.56128),'t3':(48.11960,16.56345),'b3':(48.11925,16.56382),'pg':(48.11930,16.56485),
   'zav':(48.11935,16.56290),'pr':(48.11962,16.56325)},pr=['pd','pg'],patra={'t1':'1','b1':'1','plaza':'1','C':'1','D':'1','t3':'1','b3':'1','F':'1','G':'3','zav':'0','pr':'0'})}
KON.update({
 'HEL':dict(z=(60.3170,24.9650),bez=[],body={'t2':(60.31743,24.96842),'b':(60.31814,24.96691),'p':(60.31709,24.96365),'zav':(60.31848,24.96735),'pr':(60.31790,24.96745)},pr=[],patra={'t2':'1','b':'1','gS':'1','p':'1','gN':'1','zav':'0','pr':'0'},dl=['1','']),
 'KRK':dict(z=(50.0725,19.8015),bez=[],body={'t':(50.07207,19.80173),'b':(50.07224,19.80000),'p':(50.07252,19.80243),'zav':(50.07243,19.80215),'pr':(50.07221,19.80256)},pr=['b','p','zav'],patra={'t':'0','gS':'1','p':'1','zav':'0','pr':'0'}),
 'ARN':dict(z=(59.6490,17.9300),bez=['227068742','487787883'],body={'t5':(59.65110,17.93081),'b5':(59.65178,17.93480),'pd':(59.65090,17.92745),'pf':(59.65245,17.93660),'Fn':(59.65370,17.93658),'v5':(59.65128,17.93045),'h5':(59.65100,17.93068),
   't2':(59.64453,17.92866),'b2':(59.64432,17.92830),'p2':(59.64405,17.92850),'g2n':(59.64385,17.92900),'v2':(59.64420,17.92870),'h2':(59.64424,17.92928)},pr=['b5','pd','pf','v5','b2','p2','v2'],patra={'t2':'3','b2':'3','g2':'3','p2':'4'},la=['727421426','24478732','227068741'],dl=None),
 'ADD':dict(z=(8.9832,38.7962),bez=['27509240','890759505'],body={'t':(8.98397,38.79484),'p':(8.98325,38.79443),'b':(8.98298,38.79458),'pk':(8.98287,38.79492),'B':(8.98255,38.79430),'zav':(8.98345,38.79400),'pr':(8.98385,38.79430)},pr=['p','b','pk','B','zav','pr'],patra={'t':'2','p':'2','b':'2','pk':'1','A':'2','C':'0','zav':'0','pr':'0'}),
 'WRO':dict(z=(51.1093,16.8802),bez=[],body={'t':(51.10996,16.88006),'b':(51.10984,16.87915),'p':(51.10905,16.88092),'zav':(51.10930,16.88092),'pr':(51.10958,16.88120)},pr=['b','p','zav'],patra={'t':'0','b':'0','gS':'1','p':'1','gN':'1','zav':'0','pr':'0'}),
 # WAW: vchod (zóna C), kontrola a pasy jsou body z OSM; výdej zavazadel a východ z příletové haly jsou odhad podle plánku letiště
 'WAW':dict(z=(52.1715,20.9715),bez=['1071333243'],body={'t':(52.17212,20.97261),'b':(52.17197,20.97155),'p':(52.17285,20.96994),'zav':(52.17201,20.97164),'pr':(52.17216,20.97250)},pr=['zav','pr'],patra={'t':'1','b':'1','gS':'1','p':'1','gN':'1','zav':'0','pr':'0'},dl=['1','']),
 # ZRH: všechny body jsou z OSM (Check-in 1, budova kontroly, pasové kontroly D a E při odletu i příletu, výdej zavazadel 1 a východ Arrival 1). Dok E stojí zvlášť, proto vse.
 # zav je označený jako přibližný: letiště má dvě příletové haly a neuvádí, které lety do které míří. Patra jsou z OSM, dok E a kontrola E záměrně chybí (jede se Skymetrem).
 'ZRH':dict(z=(47.4525,8.5620),bez=[],vse=2000,bezp=('-2','-3'),body={'t':(47.45239,8.56219),'b':(47.45217,8.56143),'pD':(47.45094,8.5598),'pE':(47.45245,8.56056),'pEv':(47.45221,8.56054),'pDv':(47.45092,8.56008),'zav':(47.45219,8.56212),'pr':(47.45192,8.56226)},pr=['zav'],
   patra={'t':'1','A':'1','B':'1','pD':'1','D':'0','zav':'0','pr':'0'},dl=None),
 # AMS: haly (t1–t3) jsou středy oblastí Departures 1–3 z OSM, východy z výdeje zavazadel (h1–h4) celní průchody z OSM. Kontroly b1, b2 a p2 leží v plochách, které OSM vede jako kontrolu mezi halou a zónou za ní.
 # Odhad (pr): všechny kontroly (v OSM nejsou jako bezpečnostní), kontrola a pasy u haly 3, kontrola k molu M a také to, do které haly se zavazadly (z1–z4) které molo patří. Spojka AB vede k molu A, které ještě není otevřené.
 'AMS':dict(z=(52.3090,4.7620),bez=['923134613'],bezp=('-1','-2','-3'),body={'t1':(52.30849,4.76384),'t2':(52.30949,4.76398),'t3':(52.31044,4.76106),'b1':(52.30839,4.76441),'b2':(52.30893,4.76476),'p2':(52.30893,4.76503),'b3':(52.31092,4.76106),'p3':(52.31105,4.76106),'bM':(52.31091,4.75759),
   'z1':(52.30863,4.76406),'h1':(52.30845,4.76375),'z2':(52.30950,4.76417),'h2':(52.30979,4.76388),'z3':(52.31066,4.76147),'h3':(52.31041,4.76140),'z4':(52.31060,4.76002),'h4':(52.31036,4.75993)},pr=['b1','b2','p2','b3','p3','bM','z1','z2','z3','z4'],
   patra={'t1':'1','t2':'1','t3':'1','Ds':'2','Dn':'1','z1':'0','z2':'0','z3':'0','z4':'0','h1':'0','h2':'0','h3':'0','h4':'0'},dl=None),
 # FRA: jen Terminál 1 (Terminál 2 je od června 2026 zavřený, Terminál 3 leží 2,5 km jinde a ve výřezu není). Budova 186 je konec mola C, v OSM není označená jako terminál.
 # Z OSM jsou jen hA (plochy přepážek 10 až 12) a bA (Sicherheitskontrolle A). pB je uzel border_control beze jména. Všechno ostatní je odhad podle tvaru budovy:
 # odbavení leží asi 68 m od jižní stěny hlavní budovy, veřejná chodba příletů v 1. patře (cesta v OSM) asi 26 m od severní stěny. Letiště polohu kontrol, výdeje zavazadel ani východů neuvádí.
 'FRA':dict(z=(50.0500,8.5720),bez=['124998679','449557297'],plus=['1307457494'],bezp=('-1','-2','-1.5','-0.5','0','0.7','1.3','4'),body={'hA':(50.04997,8.56923),'hB':(50.05066,8.57206),'hC':(50.05123,8.57442),'bA':(50.04954,8.56941),'pZ':(50.04919,8.56924),'bB':(50.04957,8.57256),'pB':(50.04899,8.57305),'bC':(50.05072,8.57463),'pC':(50.05057,8.57474),'zA':(50.04975,8.56937),'zB':(50.05043,8.57220),'zC':(50.05100,8.57456),'xA':(50.05009,8.56917),'xB':(50.05077,8.57200),'xC':(50.05135,8.57435)},
   pr=['hB','hC','pZ','bB','pB','bC','pC','zA','zB','zC','xA','xB','xC'],
   patra={'hA':'2','hB':'2','hC':'2','bA':'2','bB':'2','bC':'2','pZ':'2','pB':'2','pC':'2','A':'2','Z':'3','Bs':'2','Bn':'2','C':'2','zA':'1','zB':'1','zC':'1','xA':'1','xB':'1','xC':'1'},dl=None)})
def udelej(a):
    k=KON[a];N,W,R,b=nacti(f'data/osm/{a}.osm');z=k['z'];mx=111320*math.cos(math.radians(z[0]))
    P=lambda la,lo:((lo-z[1])*mx,(la-z[0])*111320); L=lambda r:[P(*N[i][:2]) for i in r if i in N]; dm=lambda q:[v for x,y in q for v in(round(x*10),round(y*10))]
    def pol(r):
        q=L(r);return Polygon(q).buffer(0) if len(q)>3 and r[0]==r[-1] else None
    def rel(i):
        o=[LineString(L(W[rf][0])) for ty,rf,ro in R[i][0] if ty=='way' and rf in W and ro in('outer','','outline') and len(L(W[rf][0]))>1];o_=[LineString(L(W[rf][0])) for ty,rf,ro in R[i][0] if ty=='way' and rf in W and ro=='inner' and len(L(W[rf][0]))>1]
        p=unary_union(list(polygonize(unary_union(o))));return p.difference(unary_union(list(polygonize(unary_union(o_))))) if o_ else p
    T={}
    for i,(r,t) in W.items():
        if (t.get('aeroway')=='terminal' or 'terminal' in t.get('building','') or i in k.get('plus',())) and i not in k['bez'] and len(r)>3: T[i]=(pol(r),t) # plus = budovy terminálu, které v OSM nejsou označené jako terminál
    for i,(m,t) in R.items():
        if t.get('aeroway')=='terminal' or 'terminal' in t.get('building',''): T[i]=(rel(i),t)
    T={i:v for i,v in T.items() if v[0] is not None and not v[0].is_empty}
    U=unary_union([v[0].buffer(1.2) for v in T.values()]).buffer(-1.2)
    if U.geom_type=='MultiPolygon': # vse = nech i oddělené budovy větší než tolik m² (dok za tunelem, druhý terminál)
        V=[g for g in U.geoms if g.area>k['vse']] if k.get('vse') else [];U=MultiPolygon(V) if len(V)>1 else max(U.geoms,key=lambda g:g.area)
    return N,W,R,T,U,P,L,dm,pol,rel,k
if __name__=='__main__':
    for a in (sys.argv[1:] or KON):
        N,W,R,T,U,P,L,dm,pol,rel,k=udelej(a);print(a,'plocha',round(U.area),U.geom_type,[round(v) for v in U.bounds]);
        for i,(p,t) in T.items(): print('  ',i,t.get('name') or t.get('ref'),t.get('loc_name',''),round(p.area),'uvnitř' if U.contains(p.centroid.buffer(.1)) or U.intersects(p) else 'mimo',[round(v) for v in p.bounds])
        for n,q in k['body'].items(): print('   bod',n,[round(v) for v in P(*q)],round(U.distance(Point(P(*q))),1))
        for i,(la,lo,t) in N.items():
            am=t.get('amenity');
            if t.get('aeroway')=='gate' or not('shop' in t or am in('restaurant','cafe','bar','fast_food','pub','toilets','atm','bureau_de_change','pharmacy','drinking_water','smoking_area','place_of_worship','police','bank') or t.get('leisure')=='indoor_play' or t.get('tourism') in('information','hotel')or t.get('office')=='lost_property'): continue
            q=Point(P(la,lo));
            if U.distance(q)<6: print('  p',i,[round(q.x),round(q.y)],[ (T[j][1].get('loc_name') or T[j][1].get('name') or j)[:12] for j in T if T[j][0].buffer(1).contains(q)],(t.get('name') or am or '')[:26],'| L',t.get('level'),'|',t.get('shop') or am,'|',(t.get('opening_hours') or '')[:26])
