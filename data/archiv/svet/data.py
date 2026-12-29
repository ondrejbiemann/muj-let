import json,csv,numpy as np,cv2,re,subprocess,unicodedata
NE='ne/';bez=lambda s:unicodedata.normalize('NFD',s).encode('ascii','ignore').decode().lower().strip()
EX={'Vienna':'Vídeň','Cairo':'Káhira'}
d=json.load(open('tzcs.json'))['main']['cs']['dates']['timeZoneNames']['zone']
def w(x,p):
    for k,v in x.items():
        if isinstance(v,dict):
            if 'exemplarCity' in v:
                a=k.replace('_',' ');b=re.sub(r' \(.*','',v['exemplarCity'])
                if a not in('Unknown','Center','Bahrain','Qatar','Kuwait','Saigon','Easter','Bahia','Mauritius','Jamaica','Puerto Rico','Coral Harbour','Athens','Mexico City','Petersburg','Knox','Marengo','Monticello','Vincennes'):EX.setdefault(a,b)
            else:w(v,p+[k])
w(d,[])
EX.update({'Athens':'Atény','Mexico City':'Ciudad de México','New Delhi':'Dillí','Delhi':'Dillí','Mumbai':'Bombaj','Kolkata':'Kalkata','Kathmandu':'Káthmándú','Male':'Male','Malé':'Male','Dubai':'Dubaj','Abu Dhabi':'Abú Zabí','Doha':'Dauhá','Jeddah':'Džidda','Mecca':'Mekka','Medina':'Medína','Beijing':'Peking','Guangzhou':'Kanton','Hanoi':'Hanoj','Ho Chi Minh City':'Ho Či Minovo Město','Yangon':'Rangún','Osaka':'Ósaka','Kyoto':'Kjóto','Nagoya':'Nagoja','Sapporo':'Sapporo','Fukuoka':'Fukuoka','Hiroshima':'Hirošima','Busan':'Pusan','Havana':'Havana','Cape Town':'Kapské Město','Marrakesh':'Marrákeš','Marrakech':'Marrákeš','Casablanca':'Casablanca','Djerba':'Džerba','Tunis':'Tunis','Alexandria':'Alexandrie','Luxor':'Luxor','Sharm el-Sheikh':'Šarm aš-Šajch','Sharm el Sheikh':'Šarm aš-Šajch','Marsa Alam':'Marsá Alam','Hurghada':'Hurghada','Philadelphia':'Filadelfie','Saint Petersburg':'Petrohrad','St. Petersburg':'Petrohrad','Cologne':'Kolín nad Rýnem','Munich':'Mnichov','Hamburg':'Hamburk','Hanover':'Hannover','Nuremberg':'Norimberk','Leipzig':'Lipsko','Dresden':'Drážďany','Basel':'Basilej','Geneva':'Ženeva','Milan':'Milán','Venice':'Benátky','Naples':'Neapol','Florence':'Florencie','Genoa':'Janov','Turin':'Turín','Verona':'Verona','Trieste':'Terst','Bologna':'Boloňa','Catania':'Katánie','Krakow':'Krakov','Kraków':'Krakov','Gdansk':'Gdaňsk','Gdańsk':'Gdaňsk','Wroclaw':'Vratislav','Wrocław':'Vratislav','Poznan':'Poznaň','Poznań':'Poznaň','Katowice':'Katovice','Thessaloniki':'Soluň','Corfu':'Korfu','Rhodes':'Rhodos','Seville':'Sevilla','Valencia':'Valencie','Málaga':'Málaga','Nice':'Nice','Bratislava':'Bratislava','Kosice':'Košice','Tel Aviv':'Tel Aviv','Izmir':'Izmir','Skopje':'Skopje','Pristina':'Priština','Podgorica':'Podgorica','Sarajevo':'Sarajevo','Lviv':'Lvov','Odessa':'Oděsa','Odesa':'Oděsa','Kharkiv':'Charkov','Minsk':'Minsk','Tbilisi':'Tbilisi','Samarkand':'Samarkand','Almaty':'Almaty','Isfahan':'Isfahán','Shiraz':'Šíráz','Mashhad':'Mašhad','Lahore':'Láhaur','Islamabad':'Islámábád','Chennai':'Čennaj','Bangalore':'Bengalúr','Bengaluru':'Bengalúr','Hyderabad':'Hajdarábád','Chengdu':'Čcheng-tu','Chongqing':'Čchung-čching','Xian':'Si-an',"Xi'an":'Si-an','Shenzhen':'Šen-čen','Wuhan':'Wu-chan','Hangzhou':'Chang-čou','Nanjing':'Nanking','Tianjin':'Tchien-ťin','Taipei':'Tchaj-pej','New York':'New York','Rio de Janeiro':'Rio de Janeiro','Mombasa':'Mombasa','Reykjavik':'Reykjavík','Gothenburg':'Göteborg','Antwerp':'Antverpy','Strasbourg':'Štrasburk','Brussels':'Brusel','Newcastle':'Newcastle','Lodz':'Lodž','Łódź':'Lodž','Lublin':'Lublin','Murmansk':'Murmansk','Vladivostok':'Vladivostok','Novosibirsk':'Novosibirsk','Kazan':'Kazaň','Sochi':'Soči','Nizhny Novgorod':'Nižnij Novgorod','Samara':'Samara','Constantinople':'Istanbul','Denpasar':'Denpasar (Bali)','Phuket':'Phuket','Zanzibar':'Zanzibar','Honolulu':'Honolulu'})
EXn={bez(k):v for k,v in EX.items()};cz=lambda s:EXn.get(bez(s),s)
P=json.loads(subprocess.check_output(['node','-e',"const d=new Intl.DisplayNames('cs',{type:'region'}),o={};for(let a=65;a<91;a++)for(let b=65;b<91;b++){const k=String.fromCharCode(a,b);try{const v=d.of(k);if(v&&v!==k)o[k]=v}catch{}}console.log(JSON.stringify(o))"]).decode())
P.update({'US':'USA','GB':'Velká Británie','CZ':'Česko','CD':'Demokratická republika Kongo','CG':'Kongo','AE':'Emiráty','PS':'Palestina','HK':'Hongkong','MO':'Macao','BA':'Bosna a Hercegovina','MK':'Severní Makedonie','CI':'Pobřeží slonoviny'})
MO={'INDIAN OCEAN':'Indický oceán','North Atlantic Ocean':'Atlantik','South Atlantic Ocean':'Atlantik','NORTH ATLANTIC OCEAN':'Atlantik','SOUTH ATLANTIC OCEAN':'Atlantik','North Pacific Ocean':'Tichý oceán','South Pacific Ocean':'Tichý oceán','NORTH PACIFIC OCEAN':'Tichý oceán','SOUTH PACIFIC OCEAN':'Tichý oceán','Arctic Ocean':'Severní ledový oceán','SOUTHERN OCEAN':'Jižní oceán','Southern Ocean':'Jižní oceán','Mediterranean Sea':'Středozemní moře','Adriatic Sea':'Jaderské moře','Aegean Sea':'Egejské moře','Ionian Sea':'Jónské moře','Tyrrhenian Sea':'Tyrhénské moře','Ligurian Sea':'Ligurské moře','Balearic Sea':'Baleárské moře','Alboran Sea':'Alboranské moře','Black Sea':'Černé moře','Sea of Azov':'Azovské moře','Sea of Marmara':'Marmarské moře','Red Sea':'Rudé moře','North Sea':'Severní moře','Baltic Sea':'Baltské moře','Norwegian Sea':'Norské moře','Greenland Sea':'Grónské moře','Barents Sea':'Barentsovo moře','White Sea':'Bílé moře','Kara Sea':'Karské moře','Laptev Sea':'moře Laptěvů','East Siberian Sea':'Východosibiřské moře','Chukchi Sea':'Čukotské moře','Bering Sea':'Beringovo moře','Sea of Okhotsk':'Ochotské moře','Sea of Japan':'Japonské moře','Yellow Sea':'Žluté moře','East China Sea':'Východočínské moře','South China Sea':'Jihočínské moře','Philippine Sea':'Filipínské moře','Java Sea':'Jávské moře','Banda Sea':'Bandské moře','Arafura Sea':'Arafurské moře','Timor Sea':'Timorské moře','Coral Sea':'Korálové moře','Tasman Sea':'Tasmanovo moře','Arabian Sea':'Arabské moře','Bay of Bengal':'Bengálský záliv','Andaman Sea':'Andamanské moře','Persian Gulf':'Perský záliv','Gulf of Oman':'Ománský záliv','Gulf of Aden':'Adenský záliv','Caribbean Sea':'Karibské moře','Gulf of Mexico':'Mexický záliv','Hudson Bay':'Hudsonův záliv','Baffin Bay':'Baffinův záliv','Labrador Sea':'Labradorské moře','Davis Strait':'Davisův průliv','Gulf of Alaska':'Aljašský záliv','Beaufort Sea':'Beaufortovo moře','English Channel':'Lamanšský průliv','Bay of Biscay':'Biskajský záliv','Irish Sea':'Irské moře','Gulf of Guinea':'Guinejský záliv','Mozambique Channel':'Mosambický průliv','Gulf of Thailand':'Thajský záliv','Gulf of Bothnia':'Botnický záliv','Gulf of Finland':'Finský záliv','Kattegat':'Kattegat','Skagerrak':'Skagerrak','Sea of Crete':'Krétské moře','Great Australian Bight':'Velký australský záliv','Celebes Sea':'Celebeské moře','Sulu Sea':'Suluské moře','Molucca Sea':'Molucké moře','Gulf of Suez':'Suezský záliv','Gulf of Aqaba':'Akabský záliv','Sargasso Sea':'Sargasové moře','Caspian Sea':'Kaspické moře','Strait of Gibraltar':'Gibraltarský průliv','Celtic Sea':'Keltské moře','Gulf of Saint Lawrence':'Záliv svatého Vavřince'}
K=5;H,W=180*K,360*K
def prsteny(g):return [g['coordinates']] if g['type']=='Polygon' else g['coordinates']
def vypln(im,g,v):
    for po in prsteny(g):
        t=[np.clip(np.round((np.array(r,float)[:,:2]+[180,0])*[K*16,0]+np.stack([np.zeros(len(r)),(90-np.array(r,float)[:,1])*K*16],-1)),-1e6,1e6).astype(np.int32) for r in po];cv2.fillPoly(im,t,v,cv2.LINE_8,4)
if __name__=='__main__':
    st=np.zeros((H,W),np.uint8);mo=np.zeros((H,W),np.uint8);J=['']
    F=sorted(json.load(open(NE+'ne_10m_geography_marine_polys.json'))['features'],key=lambda f:f['properties']['scalerank']);M=['moře'];nez=[]
    for f in F:
        n=f['properties']['name'] or '';c=MO.get(n) or MO.get(n.title().replace(' Of ',' of '))
        if not c:nez.append(n);continue
        if c not in M:M.append(c)
        vypln(mo,f['geometry'],M.index(c))
    for f in json.load(open(NE+'ne_10m_admin_0_countries.json'))['features']:
        p=f['properties'];k=p.get('ISO_A2_EH') or '';n=P.get(k) or {'Northern Cyprus':'Kypr','N. Cyprus':'Kypr','Somaliland':'Somálsko','Kosovo':'Kosovo','Antarctica':'Antarktida'}.get(p['NAME'])
        if not n:continue
        if n not in J:J.append(n)
        vypln(st,f['geometry'],J.index(n))
    sys_=[n for n in nez if n and n.isupper()];print('statu',len(J),'mori',len(M),'nepojmenovana',len(nez),sys_[:20]);cv2.imwrite('out_staty.webp',np.stack([np.zeros_like(st),mo,st],-1),[cv2.IMWRITE_WEBP_QUALITY,101]);import os;print(os.path.getsize('out_staty.webp'))
    for n,la,lo in(('Brno',49.2,16.6),('Jadran',43,15.5),('Dubaj',25.2,55.4),('Atlantik',45,-35),('Tokio',35.7,139.7),('Kaspik',42,51)):y,x=int((90-la)*K),int((lo+180)*K);print(n,J[st[y,x]],M[mo[y,x]],end='; ')
    # letiste
    T=json.load(open('ne/ap_tz.json'));R=json.load(open('/tmp/q/routes.json'));tzi={v['iata']:v for v in T.values() if v.get('iata')};S={a[0]:a for a in json.load(open('/home/claude/let/letiste.json'))};O=[];TZ=[];bt=[]
    old=re.search(r"const CZ = \{([^}]*)\}",open('/home/claude/let/app/app.js').read()).group(1);CZ=dict(re.findall(r"(\w{3}): '([^']*)'",old))
    CZ.update(JFK='New York',EWR='New York',LGA='New York',HND='Tokio',NRT='Tokio',ICN='Soul',GMP='Soul',PEK='Peking',PKX='Peking',PVG='Šanghaj',SHA='Šanghaj',KIX='Ósaka',ITM='Ósaka',DXB='Dubaj',DWC='Dubaj',AUH='Abú Zabí',DOH='Dauhá',BAH='Bahrajn',KWI='Kuvajt',MLE='Maledivy',MRU='Mauricius',SEZ='Seychely',DPS='Bali',HKT='Phuket',RUN='Réunion',PUJ='Punta Cana',CUN='Cancún',VRA='Varadero',ZNZ='Zanzibar',SID='Sal (Kapverdy)',BVC='Boa Vista (Kapverdy)',DJE='Džerba',SSH='Šarm aš-Šajch',ORD='Chicago',MDW='Chicago',IAD='Washington',DCA='Washington',BWI='Baltimore',SVO='Moskva',DME='Moskva',VKO='Moskva',LED='Petrohrad',GRU='São Paulo',CGH='São Paulo',GIG='Rio de Janeiro',EZE='Buenos Aires',AEP='Buenos Aires',BKK='Bangkok',DMK='Bangkok',KUL='Kuala Lumpur',CGK='Jakarta',HEH='Heho',BSL='Basilej',NYO='Stockholm',BMA='Stockholm',TSF='Benátky (Treviso)',TRF='Oslo (Torp)',PDL='Azory (Ponta Delgada)',HHN='Hahn',MMX='Malmö',SPC='La Palma',JTR='Santorini',JMK='Mykonos',ZTH='Zakynthos',CHQ='Chania',OLB='Olbia (Sardinie)',CAG='Cagliari (Sardinie)',AHO='Alghero (Sardinie)',BIA='Bastia (Korsika)',AJA='Ajaccio (Korsika)',NBE='Enfidha',MIR='Monastir',TPE='Tchaj-pej',HAN='Hanoj',SGN='Ho Či Minovo Město',RGN='Rangún',SFO='San Francisco',DEL='Dillí',BOM='Bombaj',MAA='Čennaj',BLR='Bengalúr',HYD='Hajdarábád',CCU='Kalkata',CMB='Kolombo',KTM='Káthmándú')
    for r in csv.DictReader(open('/tmp/q/airports.csv')):
        k=r['iata_code']
        if not k or r['type'] in('heliport','closed','seaplane_base'):continue
        if not(k in R or k in S or (r['scheduled_service']=='yes')):continue
        la,lo=float(r['latitude_deg']),float(r['longitude_deg']);q=tzi.get(k) or T.get(r['ident']);tz=(S[k][4] if k in S else None) or (q and q.get('tz')) or ''
        if not tz or '\\' in tz:bt.append((k,la,lo));continue
        m=re.sub(r'\s*\(.*','',r['municipality'] or r['name'].replace(' Airport','')).split('/')[0].split(',')[0].strip();m=CZ.get(k) or cz(m)
        if tz not in TZ:TZ.append(tz)
        O.append([k,m,round(la,4),round(lo,4),TZ.index(tz),round(float(r['elevation_ft'] or 0)*.3048),r['iso_country'],r['icao_code'] or r['ident'],len(R[k]['routes']) if k in R else 0])
    for k,la,lo in bt: # pasmo podle nejblizsiho
        pass
    print('\nletist',len(O),'bez pasma',len(bt),[b[0] for b in bt][:12],'pasem',len(TZ));O.sort(key=lambda a:-a[8]);json.dump({'pasma':TZ,'letiste':O},open('out_letiste.json','w'),ensure_ascii=False,separators=(',',':'))
    json.dump({'staty':J,'more':M},open('out_jmena.json','w'),ensure_ascii=False,separators=(',',':'))
    # mista: mesta, hory
    Q=[]
    for f in json.load(open(NE+'ne_10m_populated_places.json'))['features']:
        p=f['properties'];s=p['SCALERANK'];o=p['POP_MAX'] or 0
        if s>8 and o<120000:continue
        Q.append([cz(p['NAME']),round(f['geometry']['coordinates'][1],3),round(f['geometry']['coordinates'][0],3),s])
    Q.sort(key=lambda q:q[3]);print('mist',len(Q),Q[:5]);json.dump(Q,open('out_mesta.json','w'),ensure_ascii=False,separators=(',',':'))
    print([o for o in O if o[0] in('PRG','JFK','DXB','SIN','CAI')]);print({k:os.path.getsize(k) for k in('out_letiste.json','out_mesta.json')})
