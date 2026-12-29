# skutecna letiste a lety -> soubory aplikace
import json,pickle,os,shutil,collections
O='/home/claude/let/app/';A={a[0]:a for a in json.load(open('out_letiste.json'))['letiste']};L=pickle.load(open('letpol.pkl','rb'));DB,DR,PR,DO,NA=pickle.load(open('db.pkl','rb'))
NS=40;h=lambda k:sum((i*7+1)*ord(c) for i,c in enumerate(k))
def top(d):
    q=sorted(d.items(),key=lambda x:-x[1])[:5];m=q[0][1] if q else 1;return {str(k):round(v/m,2) for k,v in q if v>=m*.04}
for d in('real','lety','cisla','trasy'):shutil.rmtree(O+d,ignore_errors=True);os.makedirs(O+d)
B=collections.defaultdict(dict)
for k,v in L.items():
    v={x:y for x,y in v.items() if x!='sk'};
    if all(q[3]==20 and q[5]==str(i+1) for i,q in enumerate(v['st'])):v['sa']=1
    if k in DR:v['vo']=top(DR[k])
    if k in PR:v['vp']=top(PR[k])
    B[h(k)%NS][k]=v
t=0
for i in range(NS):
    s=json.dumps(B[i],ensure_ascii=False,separators=(',',':'));t+=len(s);open(O+f'real/{i}.json','w').write(s)
print('letist',len(L),'MB',t/1e6,'nej KB',max(os.path.getsize(O+f'real/{i}.json') for i in range(NS))//1024)
# lety podle letiste odletu: [kam, znak, cislo, vzlet (min mistni), doba ve vzduchu, dny, typy, hladiny, rychlost, teplota, pojizdeni ven, dovnitr, pocet]
C=collections.defaultdict(list);n=0
for od,R in DB.items():
    if od not in A:continue
    q=[r for r in R if r[0] in A];q.sort(key=lambda r:(r[0],r[3]));C[h(od)%NS].append((od,[[r[0],r[1],r[2] if r[2]!=r[1] else '',r[3],r[4],r[5],'/'.join(r[6]),r[7],r[8],r[9],r[10],r[11],r[12]] for r in q]));n+=len(q)
R_=json.load(open('/tmp/q/routes.json'));T={}
for k,v in R_.items():
    if k in A:T[k]=[[x['iata'],x['min'],','.join(sorted({c['iata'] for c in x['carriers']})[:6])] for x in v['routes'] if x['iata'] in A]
D2={k:v for i in C for k,v in C[i]};t=0;Q=collections.defaultdict(dict)
for k in sorted(set(D2)|set(T)):Q[h(k)%NS][k]=[D2.get(k,[]),T.get(k,[])]
for i in range(NS):
    s=json.dumps(Q[i],ensure_ascii=False,separators=(',',':'));t+=len(s);open(O+f'lety/{i}.json','w').write(s)
print('letu',n,'MB',t/1e6,'nej KB',max(os.path.getsize(O+f'lety/{i}.json') for i in range(NS))//1024)
# hledani podle cisla: IATA/ICAO dopravce -> cislo -> letiste odletu a priletu
N=collections.defaultdict(lambda:collections.defaultdict(list));pou=set()
for od,R in DB.items():
    for r in R:
        a=r[1][:3];pou.add(a)
        if od in A and r[0] in A:N[a][r[1][3:]].append(od+r[0])
M=collections.defaultdict(dict)
for a,v in N.items():M[h(a)%10][a]={k:x for k,x in v.items()}
for i in range(10):open(O+f'cisla/{i}.json','w').write(json.dumps(M[i],separators=(',',':')))
D={a:[DO[a][0],DO[a][1]] for a in sorted(pou) if a in DO};json.dump(D,open(O+'spolecnosti.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump({k:v for k,v in NA.items() if k},open(O+'jmenaspol.json','w'),ensure_ascii=False,separators=(',',':'))
print('spolecnosti',len(D),{k:sum(os.path.getsize(O+k+'/'+f) for f in os.listdir(O+k))//1024 for k in('real','lety','cisla')})
