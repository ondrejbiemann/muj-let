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
 'WAW':dict(z=(52.1715,20.9715),bez=['1071333243'],body={'t':(52.17212,20.97261),'b':(52.17197,20.97155),'p':(52.17285,20.96994),'zav':(52.17201,20.97164),'pr':(52.17216,20.97250)},pr=['zav','pr'],patra={'t':'1','b':'1','gS':'1','p':'1','gN':'1','zav':'0','pr':'0'},dl=['1',''])})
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
        if (t.get('aeroway')=='terminal' or 'terminal' in t.get('building','')) and i not in k['bez'] and len(r)>3: T[i]=(pol(r),t)
    for i,(m,t) in R.items():
        if t.get('aeroway')=='terminal' or 'terminal' in t.get('building',''): T[i]=(rel(i),t)
    T={i:v for i,v in T.items() if v[0] is not None and not v[0].is_empty}
    U=unary_union([v[0].buffer(1.2) for v in T.values()]).buffer(-1.2); U=max(U.geoms,key=lambda g:g.area) if U.geom_type=='MultiPolygon' else U
    return N,W,R,T,U,P,L,dm,pol,rel,k
if __name__=='__main__':
    for a in KON:
        N,W,R,T,U,P,L,dm,pol,rel,k=udelej(a);print(a,'plocha',round(U.area),U.geom_type,[round(v) for v in U.bounds]);
        for i,(p,t) in T.items(): print('  ',i,t.get('name') or t.get('ref'),t.get('loc_name',''),round(p.area),'uvnitř' if U.contains(p.centroid.buffer(.1)) or U.intersects(p) else 'mimo',[round(v) for v in p.bounds])
        for n,q in k['body'].items(): print('   bod',n,[round(v) for v in P(*q)],round(U.distance(Point(P(*q))),1))
        for i,(la,lo,t) in N.items():
            am=t.get('amenity');
            if t.get('aeroway')=='gate' or not('shop' in t or am in('restaurant','cafe','bar','fast_food','pub','toilets','atm','bureau_de_change','pharmacy','drinking_water','smoking_area','place_of_worship','police','bank') or t.get('leisure')=='indoor_play' or t.get('tourism') in('information','hotel')or t.get('office')=='lost_property'): continue
            q=Point(P(la,lo));
            if U.distance(q)<6: print('  p',i,[round(q.x),round(q.y)],[ (T[j][1].get('loc_name') or T[j][1].get('name') or j)[:12] for j in T if T[j][0].buffer(1).contains(q)],(t.get('name') or am or '')[:26],'| L',t.get('level'),'|',t.get('shop') or am,'|',(t.get('opening_hours') or '')[:26])
