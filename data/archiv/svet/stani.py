# spravne nazvy stani: slozi nazev a cislo z groundnetu
import pickle,json,re,glob,os,math,collections,sys
sys.argv=['x'];os.environ['NAC']='0'
src=open('/home/claude/svet/letpol.py').read().split("if __name__=='__main__':")[0];exec(src)
def nm(n,u):
    n=(n or '').strip();u=(u or '').strip()
    if u.lower() in('undefined','undef','none'):u=''
    if u:
        if re.fullmatch(r'[A-Z]{0,2}\d{0,2}',n) and len(n)<=3:
            if re.match(r'[A-Z]',u) or(len(re.sub(r'\D','',u))>=3) or not n:r=u
            elif re.fullmatch(r'[A-Z]\d{2}',n) and u=='1':r=n
            else:r=n+u
        else:
            m=re.search(r'(?:gate|concourse|pier|apron|^)[ _-]*([A-Z]{1,2})[-_ ]*$',n,re.I);r=(m[1].upper() if m and not u[0].isalpha() else '')+u
            if re.fullmatch(r'[A-Z]\d{2,3}[A-Z]?',n) and u in('0','1'):r=n
    else:
        m=re.search(r'(?:gate|stand)[ _-]*([A-Z]{0,2})[ _-]?(\d{1,3}[A-Z]?)',n,re.I)
        if m:r=m[1].upper()+m[2].upper()
        else:
            q=[x for x in re.findall(r'(?<![A-Za-z0-9])([A-Z]{0,2}\d{1,3}[A-Z]{0,2})(?![A-Za-z0-9])',n.replace('_',' ')) if not re.fullmatch(r'T\d',x)];r=q[-1] if q else ''
    r=re.sub(r'^([A-Z]*)0+(?=\d)',r'\1',r.upper());return r if re.fullmatch(r'[A-Z]{0,2}\d{1,3}[A-Z]{0,2}',r) else ''
L=pickle.load(open('/home/claude/svet/letpol.pkl','rb'));ch=0;po=0
for ic,a in LE.items():
    v=L.get(a[0])
    if not v or ic not in GN:continue
    la0,lo0=v['z'];kx=111320*math.cos(la0*D);ky=110950;N=[]
    try:t=ET.fromstring(re.sub(r'<\?xml[^>]*\?>','',open(GN[ic],encoding='utf-8',errors='ignore').read()))
    except ET.ParseError:continue
    for p in t.iter('Parking'):
        try:x,y=(ll(p.get('lon'))-lo0)*kx,(ll(p.get('lat'))-la0)*ky;float(p.get('heading') or 0)
        except(TypeError,ValueError):continue
        if math.hypot(x,y)>7000:continue
        N.append((round(x),round(y),nm(p.get('name'),p.get('number'))))
    if len(N)!=len(v['st']):ch+=1;continue
    if any(abs(n[0]-s[0])>9 or abs(n[1]-s[1])>9 for n,s in zip(N,v['st'])):ch+=1;continue
    C=collections.Counter(n[2] for n in N)
    for n,s in zip(N,v['st']):s[5]=n[2] if C[n[2]]<=2 else ''
    po+=1
pickle.dump(L,open('/home/claude/svet/letpol.pkl','wb'));print('opraveno',po,'nesedi',ch)
for k in('HEL','LHR','PRG','VIE','CAI','CDG','JFK','ZRH','MUC'):print(k,[s[5] for s in L[k]['st'] if s[4]==0][:14])
