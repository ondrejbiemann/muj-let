import cv2,json,base64,os
from gen import P
os.makedirs('app/letiste',exist_ok=True);tot=0
for k in P:
    d=json.load(open(f'L/{k}.json'));
    def e(n,q):
        im=cv2.imread(f'L/{k}_{n}.webp');return base64.b64encode(cv2.imencode('.webp',im,[cv2.IMWRITE_WEBP_QUALITY,q])[1].tobytes()).decode()
    d.update(v=base64.b64encode(open(f'L/{k}_v.webp','rb').read()).decode(),ma=e('ma',58),mb=e('mb',58),p=e('p',60));f=f'app/letiste/{k}.json';json.dump(d,open(f,'w'),separators=(',',':'));s=os.path.getsize(f);tot+=s;print(k,s//1024,end=' ')
print('\nMB',tot/1e6)
