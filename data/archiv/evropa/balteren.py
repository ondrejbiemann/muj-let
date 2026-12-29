import os,struct,shutil
A='/home/claude/let/app/';O='/home/claude/let/dl/'
os.makedirs(O,exist_ok=True)
for d in('snimek','relief'):
    if os.path.isdir(A+d):shutil.rmtree(O+d,ignore_errors=True);shutil.move(A+d,O+d)
shutil.rmtree(A+'teren',ignore_errors=True);os.makedirs(A+'teren');t=0
for i in range(18):
    for J in range(6):
        b=[]
        for j in(2*J,2*J+1):
            for d in('snimek','relief'):p=O+f'{d}/{i}_{j}.webp';b.append(open(p,'rb').read() if os.path.exists(p) else b'')
        q=struct.pack('<4I',*map(len,b))+b''.join(b);t+=len(q);open(A+f'teren/{i}_{J}.bin','wb').write(q)
if os.path.exists(A+'relief.json'):os.remove(A+'relief.json')
print(len(os.listdir(A+'teren')),t/1e6)
