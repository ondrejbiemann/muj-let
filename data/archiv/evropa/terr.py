import struct,zlib,numpy as np
# dlazdice 1x1 stupen, 240x240 bodu, vyska v krocich 20 stop
def nacti(f):
    b=open(f,'rb').read();v,n,u=struct.unpack('<HHH',b[4:10]);c,=struct.unpack('<I',b[10:14]);o={}
    for i in range(c):
        la,lo,mi,ma,a,s=struct.unpack('<hhHHII',b[16+i*16:32+i*16]);o[la,lo]=(mi,ma,a,s)
    return b,n,u,o
if __name__=='__main__':
    b,n,u,o=nacti('/tmp/dem/eu.bin')
    for k in((50,14),(45,6),(50,15)):
        mi,ma,a,s=o[k];d=b[a:a+s];print(k,mi,ma,d[:16].hex(' '))
        for w in(15,-15,31):
            try:q=zlib.decompress(d,w);print(w,len(q));break
            except Exception as e:print(w,e)
        else:continue
        q=np.frombuffer(q,np.uint8);print(q[:12],q[57600:57612] if len(q)>57600 else '')
        if len(q)==115200:
            for t in('<i2','<u2'):
                x=q.view(t);print(t,x.min(),x.max(),x[:8]);
def vyt(b,t):
    mi,ma,a,s=t
    if not s:return np.full((240,240),mi,np.int32)
    q=np.frombuffer(zlib.decompress(b[a:a+s],-15),np.uint8).astype(np.int64);k=q<128;e=np.flatnonzero(k);z=np.concatenate([[0],e[:-1]+1]);L=e-z
    v=q[z]&127
    for j in(1,2):
        m=L>=j;v[m]|=(q[z[m]+j]&127)<<(7*j)
    return (v>>1)^-(v&1)
if __name__=='__main__':
    for k in((50,14),(45,6),(50,15)):
        d=vyt(b,o[k]);print(k,o[k][:2],len(d));A=np.cumsum(d);print('raster',A.min(),A.max())
        D=d.reshape(240,240);R=np.cumsum(D,1);print('radek od nuly',R.min(),R.max())
        c0=np.cumsum(D[:,0]);R2=np.cumsum(np.column_stack([c0,D[:,1:]]),1);print('radek od prvniho',R2.min(),R2.max())
        P=np.cumsum(np.cumsum(D,1),0);print('2D',P.min(),P.max())
