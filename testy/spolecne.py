# Společné pro testy: server nad složkou app/, prohlížeč, ukázkové lety. Spouští se z kořene projektu.
import sys,os,threading,http.server,functools,json
from playwright.sync_api import sync_playwright
from PIL import Image
KOREN=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));VYS=os.path.join(KOREN,'testy','vystup');os.makedirs(VYS,exist_ok=True)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=os.path.join(KOREN,'app')));PORT=sv.server_address[1];threading.Thread(target=sv.serve_forever,daemon=True).start()
URL=f'http://127.0.0.1:{PORT}/'
HOTOVO="()=>!document.getElementById('platno').hidden&&!/map|Načít|Stav|Stah/.test(document.getElementById('stit').textContent)"
def prohlizec(p): return p.chromium.launch(executable_path=os.environ.get('CHROME') or None,args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
def stranka(b,W=390,H=844):
    c=b.new_context(viewport=dict(width=W,height=H),device_scale_factor=2,reduced_motion='reduce',timezone_id='Europe/Prague',locale='cs-CZ',has_touch=True);g=c.new_page();g.set_default_timeout(200000)
    g.add_init_script("sessionStorage.setItem('mujlet.uvodS','1')");g.route('**/fonts.g*',lambda r:r.abort());g.on('pageerror',lambda e:print('CHYBA STRÁNKY',e,(e.stack or '')[:500]));return g
def otevri(g): g.goto(URL,wait_until='domcontentloaded');g.wait_for_function(HOTOVO)
# otevře ukázkový let v daném čase a přepne na mapu terminálu
def scena(b,k,W=390,H=844):
    L,i,ted=S[k];g=stranka(b,W,H)
    g.add_init_script("{const d=Date.now;window.POS="+str(t(ted))+"-d();Date.now=()=>d()+POS;sessionStorage.setItem('mujlet.uvodS','1');localStorage.setItem('mujlet.lety',"+json.dumps(json.dumps(L))+");localStorage.setItem('mujlet.aktivni',"+json.dumps(json.dumps(L[0]))+")}")
    otevri(g);g.click('#bPlan');g.wait_for_timeout(300);g.click('#pKam' if i else '#pOd');g.click('#tM');g.wait_for_timeout(900);return g
def vedle(F,cil):
    I=[Image.open(f).convert('RGB') for f in F];o=Image.new('RGB',(sum(i.width for i in I),max(i.height for i in I)));x=0
    for i in I:o.paste(i,(x,0));x+=i.width
    o.save(os.path.join(VYS,cil));print('obrázek: testy/vystup/'+cil)
jr=lambda x:x.replace('\n',' / ')
# ---- ukázkové lety: název: ([lety], 0 odlet / 1 přílet, čas, kolik je hodin)
A={'PRG':('Praha',50.1008,14.26,'Europe/Prague'),'VIE':('Vídeň',48.1103,16.5697,'Europe/Vienna'),'MUC':('Mnichov',48.3538,11.7861,'Europe/Berlin'),'CAI':('Káhira',30.1219,31.4056,'Africa/Cairo'),'LHR':('Londýn',51.47,-.4543,'Europe/London'),'HEL':('Helsinky',60.3172,24.9633,'Europe/Helsinki'),'FCO':('Řím',41.8003,12.2389,'Europe/Rome')}
def let(c,kod,a,b,dep,arr,g1='',g2='',t1='',t2=''):
    f=lambda x:dict(iata=x,mesto=A[x][0],lat=A[x][1],lon=A[x][2],tz=A[x][3])
    return dict(cislo=c,dop=kod,kod=kod,typk='A320',od=f(a),kam=f(b),dep=dep,arr=arr,g1=g1,g2=g2,t1=t1,t2=t2)
import datetime as D
def t(s):return int(D.datetime.fromisoformat('2026-12-30T'+s+':00+01:00').timestamp()*1000)
S={'vieF':([let('OS863','OS','VIE','CAI',t('10:20'),t('13:55'),'G12')],0,'08:35'),'vieC':([let('FR7','FR','VIE','FCO',t('10:20'),t('12:00'),'C36')],0,'07:00'),'prgC':([let('AY1222','AY','PRG','HEL',t('11:35'),t('13:40'),'C15')],0,'06:00'),'prgN':([let('FR5007','FR','PRG','LHR',t('11:35'),t('13:40'),'')],0,'09:50'),
 'muc':([let('LH5','LH','MUC','FCO',t('11:35'),t('13:10'),'K12')],0,'09:50'),'prilet':([let('LH1','LH','CAI','PRG',t('08:00'),t('12:10'),'','B8')],1,'12:15'),'prestup':([let('OS706','OS','PRG','VIE',t('09:00'),t('09:50'),'C5','F8'),let('OS863','OS','VIE','CAI',t('12:20'),t('15:55'),'G12')],1,'08:00'),'obec':([let('AY7','AY','HEL','LHR',t('11:35'),t('14:40'),'32')],0,'08:00')}
S.update({'prgB':([let('FR5007','FR','PRG','LHR',t('11:35'),t('13:40'),'B4')],0,'09:50'),'prgD':([let('AF1','AF','PRG','FCO',t('11:35'),t('13:40'),'D6')],0,'10:00'),'vieD':([let('EK1','EK','VIE','CAI',t('11:35'),t('15:40'),'D25')],0,'09:10'),'vieF2':([let('OS1','OS','VIE','FCO',t('11:35'),t('13:40'),'F27')],0,'09:50'),'prC':([let('AY1','AY','HEL','PRG',t('08:00'),t('10:10'),'','C9')],1,'10:15')})

A.update({'KRK':('Krakov',50.0777,19.7848,'Europe/Warsaw'),'ARN':('Stockholm',59.6519,17.9186,'Europe/Stockholm'),'WRO':('Vratislav',51.1027,16.8858,'Europe/Warsaw')})
S.update({'helS':([let('AY1','AY','HEL','PRG',t('11:35'),t('13:40'),'21')],0,'09:50'),'helN':([let('AY2','AY','HEL','LHR',t('11:35'),t('13:40'),'46')],0,'09:30'),'helP':([let('AY3','AY','PRG','HEL',t('08:00'),t('10:10'),'','27')],1,'10:15'),
 'krkS':([let('LO1','LO','KRK','PRG',t('11:35'),t('13:40'),'8')],0,'10:00'),'krkN':([let('FR2','FR','KRK','LHR',t('11:35'),t('13:40'),'20')],0,'09:50'),'krkP':([let('LO3','LO','PRG','KRK',t('08:00'),t('10:10'),'','6')],1,'10:15'),
 'arnD':([let('SK1','SK','ARN','PRG',t('11:35'),t('13:40'),'D16')],0,'09:50'),'arnF':([let('SK2','SK','ARN','LHR',t('11:35'),t('13:40'),'F62')],0,'09:50'),'arnC':([let('FR1','FR','ARN','PRG',t('11:35'),t('13:40'),'C36')],0,'09:50'),'arn2':([let('AF1','AF','ARN','PRG',t('11:35'),t('13:40'),'65','','2')],0,'10:00'),'arnP':([let('SK3','SK','PRG','ARN',t('08:00'),t('10:10'),'','E5')],1,'10:15'),
 'wroS':([let('LO2','LO','WRO','PRG',t('11:35'),t('13:40'),'5')],0,'10:00'),'wroN':([let('FR3','FR','WRO','LHR',t('11:35'),t('13:40'),'9')],0,'10:00'),'wroP':([let('LO4','LO','PRG','WRO',t('08:00'),t('10:10'),'','8')],1,'10:15')})
A.update({'ADD':('Addis Abeba',8.9779,38.7993,'Africa/Addis_Ababa'),'LUN':('Lusaka',-15.3308,28.4527,'Africa/Lusaka')})
S.update({'addD':([let('ET724','ET','ADD','VIE',t('11:35'),t('18:00'),'A14')],0,'09:50'),'addT':([let('ET725','ET','VIE','ADD',t('03:00'),t('09:20'),'','A9'),let('ET863','ET','ADD','LUN',t('12:05'),t('16:10'),'C5')],1,'09:30'),'addP':([let('ET725','ET','VIE','ADD',t('03:00'),t('09:20'),'','C10')],1,'09:30')})
A.update({'WAW':('Varšava',52.1657,20.9671,'Europe/Warsaw')})
A.update({'LIS':('Lisabon',38.7742,-9.1342,'Europe/Lisbon')})
S.update({'wawS':([let('LO523','LO','WAW','PRG',t('11:35'),t('12:55'),'38')],0,'10:00'),'wawN':([let('LO281','LO','WAW','LHR',t('11:35'),t('13:25'),'12N')],0,'09:50'),'wawP':([let('LO524','LO','PRG','WAW',t('08:00'),t('09:15'),'','30')],1,'09:20')})
A.update({'ZRH':('Curych',47.4647,8.5492,'Europe/Zurich'),'AMS':('Amsterdam',52.3086,4.7639,'Europe/Amsterdam'),'FRA':('Frankfurt',50.0333,8.5706,'Europe/Berlin')})
S.update({'zrhS':([let('LX1486','LX','ZRH','PRG',t('11:35'),t('12:55'),'A74')],0,'10:00'),'zrhN':([let('LX318','LX','ZRH','LHR',t('11:35'),t('13:25'),'E35')],0,'09:30'),'zrhD':([let('BA711','BA','ZRH','LHR',t('11:35'),t('13:25'),'D34')],0,'09:50'),'zrhB':([let('OK1','OK','ZRH','PRG',t('11:35'),t('12:55'),'B33')],0,'10:00'),'zrhP':([let('LX1487','LX','PRG','ZRH',t('08:00'),t('09:20'),'','A66')],1,'09:25'),'zrhPE':([let('LX319','LX','LHR','ZRH',t('07:00'),t('09:20'),'','E35')],1,'09:25')})
S.update({'zrhT':([let('LX1487','LX','PRG','ZRH',t('08:00'),t('09:20'),'','A66'),let('LX318','LX','ZRH','LHR',t('11:35'),t('13:25'),'E35')],1,'09:25')})
S.update({'amsS':([let('KL1351','KL','AMS','PRG',t('11:35'),t('13:00'),'C8')],0,'10:00'),'amsD':([let('KL1353','KL','AMS','PRG',t('11:35'),t('13:00'),'D62')],0,'10:00'),'amsB':([let('KL1355','KL','AMS','PRG',t('11:35'),t('13:00'),'B20')],0,'10:00'),'amsM':([let('U21','U2','AMS','PRG',t('11:35'),t('13:00'),'M4')],0,'10:00'),
 'amsN':([let('KL1001','KL','AMS','LHR',t('11:35'),t('12:00'),'D8')],0,'09:30'),'amsE':([let('KL1003','KL','AMS','LHR',t('11:35'),t('12:00'),'E18')],0,'09:30'),'amsF':([let('KL1005','KL','AMS','LHR',t('11:35'),t('12:00'),'F5')],0,'09:30'),'amsG':([let('KL1007','KL','AMS','LHR',t('11:35'),t('12:00'),'G6')],0,'09:30'),'amsH':([let('U22','U2','AMS','LHR',t('11:35'),t('12:00'),'H3')],0,'09:30'),
 'amsP':([let('KL1352','KL','PRG','AMS',t('08:00'),t('09:30'),'','C10')],1,'09:35'),'amsPN':([let('KL1002','KL','LHR','AMS',t('08:00'),t('10:20'),'','E6')],1,'10:25'),'amsT':([let('KL1352','KL','PRG','AMS',t('08:00'),t('09:30'),'','C10'),let('KL1003','KL','AMS','LHR',t('11:35'),t('12:00'),'E18')],1,'09:35')})
S.update({'amsT2':([let('KL1002','KL','LHR','AMS',t('08:00'),t('09:30'),'','E6'),let('KL1007','KL','AMS','LHR',t('11:35'),t('12:00'),'G6')],1,'09:35')})
S.update({'fraS':([let('LH1392','LH','FRA','PRG',t('11:35'),t('12:40'),'A22')],0,'10:00'),'fraN':([let('LH900','LH','FRA','LHR',t('11:35'),t('12:20'),'Z58')],0,'09:30'),'fraZ':([let('LH902','LH','FRA','LHR',t('11:35'),t('12:20'),'Z17')],0,'09:30'),
 'fraB':([let('LH904','LH','FRA','LHR',t('11:35'),t('12:20'),'B44')],0,'09:30'),'fraBs':([let('LH1394','LH','FRA','PRG',t('11:35'),t('12:40'),'B12')],0,'10:00'),'fraC':([let('LH906','LH','FRA','LHR',t('11:35'),t('12:20'),'C14')],0,'09:30'),'fraCs':([let('EW1','EW','FRA','PRG',t('11:35'),t('12:40'),'C2')],0,'10:00'),
 'fraP':([let('LH1393','LH','PRG','FRA',t('08:00'),t('09:10'),'','A16')],1,'09:15'),'fraPN':([let('LH901','LH','LHR','FRA',t('07:00'),t('09:40'),'','B44')],1,'09:45'),'fraPC':([let('EW2','EW','PRG','FRA',t('08:00'),t('09:10'),'','C6')],1,'09:15'),
 'fraT':([let('LH1393','LH','PRG','FRA',t('08:00'),t('09:10'),'','A16'),let('LH900','LH','FRA','LHR',t('11:35'),t('12:20'),'Z58')],1,'09:15'),'fraTB':([let('LH1393','LH','PRG','FRA',t('08:00'),t('09:10'),'','A16'),let('LH904','LH','FRA','LHR',t('11:35'),t('12:20'),'B44')],1,'09:15'),
 'fraT3':([let('BA901','BA','FRA','LHR',t('11:35'),t('12:20'),'H12','','3')],0,'09:30'),'fraP3':([let('BA902','BA','LHR','FRA',t('07:00'),t('09:40'),'','J5','','3')],1,'09:45'),'fraT13':([let('LH1393','LH','PRG','FRA',t('08:00'),t('09:10'),'','A16'),let('BA901','BA','FRA','LHR',t('11:35'),t('12:20'),'G4','','3')],1,'09:15'),
 'wawN1':([let('LO281','LO','WAW','LHR',t('11:35'),t('13:25'),'2N')],0,'09:50')})
# přílety pro cestu k dopravě (testy/doprava.py): letiště s mapou terminálu i bez ní
A.update({'BER':('Berlín',52.3667,13.5033,'Europe/Berlin'),'BRU':('Brusel',50.9014,4.4844,'Europe/Brussels'),'CPH':('Kodaň',55.618,12.656,'Europe/Copenhagen'),'CDG':('Paříž',49.0097,2.5479,'Europe/Paris')})
S.update({'lisP':([let('TP1241','TP','PRG','LIS',t('08:00'),t('10:20'),'','14','','1')],1,'10:25'),'vieP':([let('OS706','OS','PRG','VIE',t('09:00'),t('09:50'),'C5','F8')],1,'09:55'),'prgP2':([let('AY1','AY','HEL','PRG',t('08:00'),t('10:10'),'','C9')],1,'10:15'),'berP':([let('EJU5','U2','PRG','BER',t('08:00'),t('09:00'),'','B12','','1')],1,'09:05'),'bruP':([let('SN2810','SN','PRG','BRU',t('08:00'),t('09:30'),'','A52')],1,'09:35'),'cphP':([let('SK768','SK','PRG','CPH',t('08:00'),t('09:20'),'','B8','','3')],1,'09:25'),'lhrP':([let('BA855','BA','PRG','LHR',t('08:00'),t('09:10'),'','A10','','5')],1,'09:15'),'fraP':([let('LH1393','LH','PRG','FRA',t('08:00'),t('09:15'),'','A13','','1')],1,'09:20'),'krkP':([let('LO3906','LO','WAW','KRK',t('08:00'),t('08:55'),'','5')],1,'09:00'),'amsP':([let('KL1352','KL','PRG','AMS',t('08:00'),t('09:35'),'','C7')],1,'09:40'),'mucP':([let('LH1691','LH','PRG','MUC',t('08:00'),t('09:00'),'','G28','','2')],1,'09:05'),'cdgP':([let('AF1383','AF','PRG','CDG',t('08:00'),t('09:45'),'','F30','','2F')],1,'09:50')})
