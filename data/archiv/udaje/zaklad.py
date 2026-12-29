import csv,json,math,collections,glob,unicodedata,re
N=lambda s:re.sub(r'[^a-z0-9 ]+',' ',unicodedata.normalize('NFD',s).encode('ascii','ignore').decode().lower()).strip()
L=json.load(open('/home/claude/let/app/letiste.json'))['letiste'];A={r['iata_code']:r for r in csv.DictReader(open('ap.csv')) if r['iata_code']}
M=collections.defaultdict(list)
for m in json.load(open('mesta.json')):m[0]='New York' if m[0]=='New York City' else m[0];M[m[1]].append(m)
def d(a,b,c,e):
    p=math.pi/180;x=math.sin((c-a)*p/2)**2+math.cos(a*p)*math.cos(c*p)*math.sin((e-b)*p/2)**2;return 12742*math.asin(math.sqrt(x))
O={};bez=0
SK=collections.defaultdict(list)
for a in L:SK[(a[1],a[6])].append(a)
for a in L:
    k,cz,la,lo,z=a[0],a[1],a[2],a[3],a[6];r=A.get(k,{});mu=re.split(r'[(/,]',r.get('municipality') or '')[0].strip();km=None
    B=[(m,d(la,lo,m[2],m[3])) for m in M[z] if abs(m[2]-la)<1.1 and abs(m[3]-lo)<1.8]
    q=[x for x in B if N(x[0][0]) in (N(mu),N(cz)) and x[1]<110]
    if not q:q=[x for x in B if x[1]<60 and x[0][4]>40000]
    if q:
        m=max(q,key=lambda x:x[0][4]*(1 if N(x[0][0])in(N(mu),N(cz)) else .3)/(5+x[1]));km=round(m[1],1)
    else:bez+=1
    if len(SK[(cz,z)])>1:
        jm={N(cz)}|{N(re.split(r'[(/,]',A.get(x[0],{}).get('municipality') or '')[0].strip()) for x in SK[(cz,z)]}
        Q=[(m,d(la,lo,m[2],m[3])) for m in M[z] if N(m[0]) in jm and abs(m[2]-la)<1.6 and abs(m[3]-lo)<2.4]
        if Q:
            m=max(Q,key=lambda x:x[0][4]);km=round(m[1],1) if m[1]<160 else km
    w=(r.get('home_link') or '').strip();w=w if w.startswith('http') else ''
    w=re.sub(r'^http://','https://',w);O[k]=[km,w,mu if mu and N(mu)!=N(cz) else '']
print('bez vzdálenosti',bez,{k:O[k] for k in('PRG','VIE','CAI','LHR','CDG','HEL','LIS','JFK','BRQ','OSL','NRT','HND','STN','BGY','CIA','BVA','EWR')})
C=json.load(open('x_cldr-numbers-full-49.1.0/package/main/cs/currencies.json'))['main']['cs']['numbers']['currencies'];Z=json.load(open('zeme.json'));P={}
for r in csv.DictReader(open('pass.csv')):
    v=list(r.values())
    if v[0]=='CZ':P[v[1]]=v[2]
zeme={}
for x in Z:
    k=x['cca2'];cu=[c for c in x['currencies'] if c in C][:1] if x['currencies'] else [];zeme[k]=[f"{C[cu[0]]['displayName']} ({cu[0]})" if cu else '',P.get(k,'')]
print({k:zeme[k] for k in('EG','GB','US','AT','TR','AE','TH','JP','CN','IN','VN','CZ','BR')},len([1 for k in {a[6] for a in L} if k in zeme and not zeme[k][1]]))
print([k for k in {a[6] for a in L} if k not in zeme or not zeme[k][1]])
json.dump({'letiste':O,'zeme':zeme},open('/home/claude/let/app/zaklad.json','w'),ensure_ascii=False,separators=(',',':'))
fl=collections.Counter();sp=collections.Counter()
sj=json.load(open('/home/claude/let/app/spolecnosti.json'));
for f in glob.glob('/home/claude/let/app/lety/*.json'):
    for a,(x,_) in json.load(open(f)).items():
        for r in x:
            fl[a]+=1;fl[r[0]]+=1;q=sj.get(r[1][:3]) if isinstance(sj,dict) else None
            if q:sp[(q[0],q[1])]+=1
F=[a for a,_ in fl.most_common(1500)];S=[[k[0],k[1]] for k,_ in sp.most_common(400) if re.fullmatch(r'[A-Z0-9]{2}',k[0] or '')][:120]
# Česko a okolí napřed
pred='PRG VIE BRQ OSR PED BTS KTW KRK WRO WAW MUC FRA BER DRS LEJ NUE SZG LNZ BUD LHR STN LTN CDG AMS FCO BCN MAD LIS ATH HEL CPH ARN OSL DUB ZRH IST SAW AYT HRG CAI DXB LCA SKG HER RHO SPU DBV PMI AGP MXP BGY NAP CTA OPO FNC TFS EDI MAN BRU DUS HAM TIA KEF RIX TLL VNO OTP SOF VAR BOJ TLV DOH AUH BKK SIN JFK'.split()
F=pred+[a for a in F if a not in pred];cz=['FR','W6','QS','OK','OS','LH','EW','LX','LO','KL','AF','BA','U2','VY','IB','TP','AY','SK','DY','A3','TK','PC','EK','QR','FZ','EY','MS','AZ','SN','BT','UX','HV','TO','LS','XQ','SM','DL','UA','AA','RO']
nm={k:n for k,n in S};S=[k for k in cz]+[k for k,_ in S if k not in cz];json.dump({'letiste':F,'spolecnosti':S,'celkem':len(L)},open('fronta.json','w'));print(len(F),len(S),S[:60])
