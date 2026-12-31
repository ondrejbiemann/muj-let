// Jeden souvislý terén pod letadlem: skutečný reliéf (USGS GMTED2010) a snímky NASA v pásu podél trasy.
// (s,c) = podél / vpravo v soustavě letiště, (u,w) = podél / vpravo od trasy, vše v metrech scény
export const ODR = `vec3 odr(vec3 a){vec3 al=pow(a,vec3(1.62))*vec3(1.22,1.05,1.22)+vec3(.006,.006,.005);return mix(vec3(dot(al,vec3(.3,.55,.15))),al,.80);}`;
export const PAS = `
uniform highp sampler2D uZs,uZn,uZh;uniform vec4 uZa,uVy;uniform vec2 uFr,uPs,uPc;uniform vec3 uEr;
vec2 zuv(vec2 S){vec2 p=vec2((S.x-uZa.x)/uZa.y,S.y/uZa.y+512.);float k=step(4064.,p.x);p=vec2(clamp(p.x-k*4032.,1.,4095.),clamp(p.y,3.,1021.)+k*1024.);return p/vec2(4096.,2048.);}
vec2 naPas(vec2 q){return vec2(uFr.x*q.x-uFr.y*q.y,uFr.y*q.x+uFr.x*q.y);}
vec2 zPasu(vec2 q){return vec2(uFr.x*q.x+uFr.y*q.y,uFr.x*q.y-uFr.y*q.x);}
float vyk(float e){float d=e-uEr.x;return 26.+(d>0.?d*uEr.y:d*uEr.z);}
float tk(vec2 S,float c,float p,float R,float amp){vec2 u=S/c;vec2 i=floor(u),o=vec2(h21(i+5.),h21(i+11.))*.5+.25;float r=length(u-i-o)*c;return step(h21(i),p)*(.5+h21(i+3.))*exp(-r*r/(R*R))*amp;}
vec4 tk4(vec2 S,float c,float p,float R){vec2 u=S/c;vec2 i=floor(u),o=vec2(h21(i+5.),h21(i+11.))*.6+.2;float r=length(u-i-o)*c,k=h21(i+3.);return vec4(step(h21(i),p)*(.35+1.1*k*k)*(exp(-r*r/(R*R))*min(1.,c*.12/R)*1.05+.035*smoothstep(c*.36,c*.05,r)),h21(i+2.),0.,0.);}
float okr(vec2 P){vec2 a=min(P-vec2(uVy.x,-3120.),vec2(uVy.y,3120.)-P);float d=min(a.x,a.y);if(d<=0.)return 1.;if(d>1500.)return 0.;return 1.-smoothstep(0.,1.,d*(.55+.9*vn(P*.0035))/700.);}
`;
export const TEREN_VS = `attribute vec2 ij;uniform vec4 uGi;varying vec3 w;varying vec2 S,P;
void main(){float x=exp(uGi.y*ij.x),r=uGi.x*(x-1.),fm=mix(3.14159,.86,smoothstep(.2,1.,r/uGi.z)),f=uGi.w+ij.y*fm;vec2 q=r*vec2(cos(f),sin(f));S=uPs+naPas(q);P=uPc+q;
 float st=max(uGi.x*x*uGi.y/300.,r*fm/70.);float y=vyk(textureLod(uZh,zuv(S),clamp(log2(st/(uZa.y*2.)),0.,6.)).r),m=okr(P);if(m<1.)y=mix(hAt(vec2(P.y,-P.x)),y,m);
 w=vec3(uCam.x+q.y,y,uCam.z-q.x);vec4 g=projectionMatrix*viewMatrix*vec4(bend(w),1.);g.z=.99995*g.w;gl_Position=g;}`;
export const TEREN_FS = ODR + `uniform vec3 uTn;uniform float uAz;uniform vec2 uKb[8];varying vec3 w;varying vec2 S,P;uniform sampler2D uPa,uN,uM;uniform float uKon,uZa2;
// kresba krajiny z okoli letiste poskladana z nahodne posunutych sestiuhelniku (bez opakovani a zrcadleni)
vec2 h22(vec2 p){return vec2(h21(p+3.1),h21(p.yx+17.7));}
vec3 dl(vec2 T,vec2 id,vec2 gx,vec2 gy){vec2 h=h22(id);float a=floor(h21(id+41.)*4.)*1.5708+.35*(h.x-.5),c=cos(a),n=sin(a);mat2 R=mat2(c,n,-n,c);vec2 q=R*T;gx=R*gx;gy=R*gy;vec2 m=uKb[int(floor(h.x*7.99))]+q,k=uKon<.5?vec2(1./15264.,1./6400.):vec2(1./15264.,1./6400.);vec2 uv=uKon<.5?(m+vec2(1200.,3200.))*k:vec2((m.x+1200.-15136.)*k.x,(m.y+3200.)*k.y);vec3 b=textureGrad(uPa,uv,gx*k,gy*k).rgb,e=textureLod(uPa,uv,6.6).rgb;b*=b;e=e*e+.004;float vo=smoothstep(.2,.5,textureLod(uN,(m+vec2(1200.,3200.))/vec2(30400.,6400.),1.).b);return mix(mix(vec3(dot(b,vec3(.33))/dot(e,vec3(.33))),b/e,.5),vec3(1.),vo);}
vec3 det(vec2 P_,vec2 gx,vec2 gy){vec2 g=mat2(1.,0.,-.57735,1.1547)*(P_/1500.),i=floor(g),f=fract(g);float z=1.-f.x-f.y;vec2 a,b,c;vec3 w_;if(z>0.){a=i;b=i+vec2(0,1);c=i+vec2(1,0);w_=vec3(z,f.y,f.x);}else{a=i+1.;b=i+vec2(1,0);c=i+vec2(0,1);w_=vec3(-z,1.-f.y,1.-f.x);}w_=pow(w_,vec3(5.));w_/=w_.x+w_.y+w_.z;mat2 M=mat2(1.,0.,.5,.8660)*1500.;vec3 r=vec3(0.);w_=max(w_-.05,0.);w_/=w_.x+w_.y+w_.z;if(w_.x>0.)r+=w_.x*dl(P_-M*a,a,gx,gy);if(w_.y>0.)r+=w_.y*dl(P_-M*b,b,gx,gy);if(w_.z>0.)r+=w_.z*dl(P_-M*c,c,gx,gy);return clamp(r,.3,2.6);}
void main(){vec3 V=w-uCam;float D=length(V);V/=D;vec2 px=dFdx(S),py=dFdy(S);float fp=min(length(px),length(py)),fq=max(length(px),length(py));vec2 k=1./(uZa.y*vec2(4096.,2048.)),z=zuv(S);vec4 a4=textureGrad(uZs,z,px*k,py*k),n4=textureGrad(uZn,z,px*k,py*k);
 vec3 a=a4.rgb;float se=max(smoothstep(.42,.58,n4.a),smoothstep(.012,.05,a.b-max(a.r,a.g))*(1.-smoothstep(.30,.48,a.g))*(1.-smoothstep(.10,.20,length((n4.rg*2.-1.)*abs(n4.rg*2.-1.))))*(1.-smoothstep(.01,.10,textureLod(uZn,z,4.5).a))),sne=(1.-se)*smoothstep(.42,.72,min(a.r,min(a.g,a.b)));
 a.b=mix(min(a.b,(a.r+a.g)*.48+.01),a.b,max(se,smoothstep(.40,.65,min(a.r,a.g))));vec2 g=n4.rg*2.-1.;g=sign(g)*g*g*1.6;float sk=length(g);
 // pod modelem letiste staci hruba barva (kresli se pres ni podrobny teren)
 float m=okr(P);if(abs(uAz)>.5&&m<=0.){vec2 r_=(P-uPc)*vec2(sign(uAz),1.);if(r_.x>-560.&&r_.x<6050.&&abs(r_.y)<3850.){vec3 h_=odr(a)*(uSunC*max(uSun.y,.1)*.9+uAmb*.9);gl_FragColor=vec4(fogc(h_,w),1.);return;}}
 // jemny relief v horach (hrebinky pod rozlisenim modelu)
 {vec2 q=S;float am=(.10+1.9*min(sk,.7))*(1.-se);for(int i=0;i<3;i++){if(se>.99||(i==2&&sk<.05))break;float f=i==0?.0021:i==1?.0053:.0137;float vw=clamp(1.3-fq*f*1.8,0.,1.);if(vw>0.){float e=.3/f,n0=vn(q*f+7.),n1=vn((q+vec2(e,0.))*f+7.),n2=vn((q+vec2(0.,e))*f+7.);g+=vec2(n1-n0,n2-n0)*am*vw*(i==0?.75:i==1?.6:.45);}}}
 g*=1.75;vec2 gf=zPasu(g);vec3 Nc=normalize(vec3(-gf.y,1.,gf.x));
 // barva: snimek + kresba poli, lesu a vsi z krajiny letiste
 vec3 al=odr(a);{vec2 rm=max(vec2(uVy.x,-3120.)-P,P-vec2(uVy.y,3120.));float rd=length(max(rm,0.));al*=mix(vec3(1.),uTn,exp(-rd/16000.)*(1.-sne));}
 float dw=(1.-se)*(1.-sne)*mix(1.,.55,smoothstep(.10,.45,sk))*clamp(1.3-fq/420.,0.,1.);
 if(dw>.01)al*=mix(vec3(1.),det(S,px,py),dw*mix(.85,.62,uNoc)*uKrD.y);
 al*=1.+(vn(S*.0011)*.6+vn(S*.0033)*.4-.5)*.22*(1.-se)*(1.-sne);
 float bs=1.,li=0.,q=0.,ro=mix(.94,.6,sne);vec3 N=Nc;
 if(m<1.&&uKrA>0.){q=(1.-m)*uKrA;vec2 uv=vec2((P.x+1200.)/30400.,(P.y+3200.)/6400.);vec3 c=texture2D(uPa,vec2(uKon<.5?(P.x+1200.)/15264.:((P.x+1200.)/4.-3784.)/3816.,uv.y)).rgb;vec4 nt=texture2D(uN,uv);vec3 mk=texture2D(uM,uv).rgb;c=c*c*1.08;vec2 gg=nt.rg*2.-1.;vec3 Na=normalize(vec3(-gg.y,sqrt(max(1.-dot(gg,gg),.02)),gg.x));al=mix(al,c,q);N=normalize(mix(Nc,Na,q));se=mix(se,smoothstep(.35,.65,nt.b),q);bs=mix(1.,mix(mix(mk.r,mk.g,uDsk),1.,uNoc),q);li=mk.b*mk.b*q;sne*=1.-q;}
 vec3 L=normalize(vec3(uSun.x,max(uSun.y,.30),uSun.z));{float t=uKg.z/L.y;float sd=hus(naPas(vec2(-w.z+uCam.z,w.x-uCam.x)+vec2(-L.z,L.x)*t*uCu)/uCu+uKp.xy,.36,0.);bs*=1.-.50*smoothstep(0.,.5,sd)*(1.-uNoc);}
 float ao=mix(.42,1.22,n4.b)*(1.-q)+q;vec3 c=pbr(al,ro,0.,N,V,bs,ao);c+=al*uSunC*pow(max(dot(V,uSun),0.),4.)*.22*bs*(1.-se)*(1.-uNoc);
 if(se>.01){float f1=exp(-fq/14.),f2=exp(-fq/60.);vec2 p=P;vec2 b=vec2(vn(p*.045+uT*.35)-vn(p*.045+vec2(5.,2.)-uT*.3),vn(p*.05+9.+uT*.33)-vn(p*.05-uT*.28))*.055*f1+(vec2(vn(p*.0045+uT*.03),vn(p*.0045+vec2(8.,3.)-uT*.03))-.5)*.05*f2;vec3 n=normalize(vec3(b.x,1.,b.y)),rf=reflect(V,n);rf.y=abs(rf.y)+.02;float fr=.03+.97*pow(1.-max(dot(-V,n),0.),5.);float ml=(1.-smoothstep(.58,.985,textureLod(uZn,z,2.6).a))*(1.-q);vec3 sa=mix(mix(mix(vec3(.012,.044,.076),min(a*a*vec3(.9,1.3,1.5),vec3(.05,.20,.26)),.5),vec3(.035,.185,.190),ml*.62)*mix(.66,.4,uNoc),al,q);
  vec3 wc=sa*(uSunC*max(uSun.y,.1)*.8*bs+uAmb*.9);wc=mix(wc,sky(normalize(vec3(rf.x,rf.y-uDip*.6,rf.z))),clamp(fr,0.,.85))+pbrS(n,-V,mix(mix(.22,.30,uDsk),.34,uNoc),vec3(.03),max(dot(n,uSun),.02))*uSunC*mix(mix(1.,.55,uDsk),.10,uNoc)*bs;c=mix(c,wc,se);}
 // mesta v noci
 {float l=a4.a*(1.-q)*(1.-smoothstep(.04,.30,se));if(l>.01&&uNoc+uDsk>.02){float sid=smoothstep(.36,.80,vn(S*.00125)*.45+vn(S*.0036)*.35+vn(S*.0098)*.20+(l-.55)*.34);sid*=.45+.55*smoothstep(.30,.70,vn(S*.00042+2.)*.6+vn(S*.0021+9.)*.4);/* ctvrti: i v nejjasnejsim meste jsou tmavsi mista */float pr_=l*l*sid,t=pr_*.17;
  // postupne zjednoduseni: zblizka jednotlive lampy (bunka 24 m), dal skupiny (58 m), jeste dal shluky (190 m), z dalky jen zare
  float wA=smoothstep(10.,4.,fq),wB=smoothstep(46.,16.,fq),wC=smoothstep(170.,60.,fq);vec3 lc=vec3(1.5,.80,.36);
  if(wC>0.){float ul=.20+1.05*smoothstep(.70,.96,max(1.-abs(vn(S*.013)*2.-1.),1.-abs(vn(S*.0045+7.)*2.-1.)));/* ulice: svetla se drzi car, mezi nimi je tma */float tc=tk(S,190.,min(1.,pr_*1.25)*(.30+.70*smoothstep(.42,.72,vn(S*.0023+5.))),max(88.,fq*1.3),.34)+pr_*.115;float tb=tc;
   if(wB>0.){vec4 b4=tk4(S,58.,pr_*1.05*ul+.02*l,max(2.4,fq*.9));tb=b4.x+pr_*.05;lc=mix(lc,mix(vec3(1.55,.74,.28),vec3(1.15,1.12,1.02),step(.78,b4.y)),wB);
    if(wA>0.){vec4 a4_=tk4(S+vec2(11.,7.),24.,pr_*.62*ul,max(1.2,fq*.8));tb=mix(tb,b4.x*.55+a4_.x*.9+pr_*.035,wA);lc=mix(lc,mix(vec3(1.6,.70,.24),vec3(1.1,1.15,1.1),step(.72,a4_.y)),wA*step(.02,a4_.x)*.6);}}
   t=mix(t,mix(tc,tb,wB),wC);}
  c+=lc*t*max(uNoc*1.1,uDsk*uDsk*.20);}c+=vec3(1.5,.62,.18)*li*max(uNoc*.10,uDsk*.03)*1.2;}
 c=fogc(c,w);float kr=smoothstep(440.,508.,abs(S.y/uZa.y));if(kr>0.){vec3 v2=w-uCam;c=mix(c,sky0(normalize(vec3(v2.x,-sin(uDip)*length(v2.xz)*.985,v2.z)),.12),kr);}gl_FragColor=vec4(c,1.);}`;
// --- skladani pasu
export const DL_VS = 'attribute vec2 uv2_;uniform vec4 T;varying vec2 q;void main(){q=uv2_;gl_Position=vec4((position.x-T.x)/2048.-1.,(position.y+T.y)/1024.-1.,0.,1.);}';
export const DL_SN = 'varying vec2 q;uniform sampler2D t;void main(){vec2 s=vec2(textureSize(t,0));gl_FragColor=vec4(textureLod(t,(q*(s-2.)+1.)/s,0.).rgb,0.);}';
export const DL_RE = `varying vec2 q;uniform highp sampler2D t;vec2 h(ivec2 p){vec4 a=texelFetch(t,clamp(p,ivec2(0),textureSize(t,0)-1),0);return vec2((a.r*256.+a.g)*255.*6.096,a.b);}vec4 bs(float f){float a=1.-f;return vec4(a*a*a,3.*f*f*f-6.*f*f+4.,3.*a*a*a-6.*a*a+4.,f*f*f)/6.;}
void main(){vec2 p=q*(vec2(textureSize(t,0))-2.)+.5,i=floor(p),f=p-i;vec4 x=bs(f.x),y=bs(f.y);vec2 s=vec2(0.);for(int b=0;b<4;b++)for(int a=0;a<4;a++)s+=h(ivec2(i)+ivec2(a-1,b-1))*x[a]*y[b];gl_FragColor=vec4(s,0.,1.);}`;
export const NO_FS = `uniform highp sampler2D t;uniform float dx;float h(vec2 p,float l){return textureLod(t,p/vec2(4096.,2048.),l).r;}void main(){vec2 p=gl_FragCoord.xy;float k=step(1024.,p.y);vec2 a=vec2(max(p.x-1.,.5),max(p.y-1.,k*1024.+.5)),b=vec2(min(p.x+1.,4095.5),min(p.y+1.,k*1024.+1023.5));vec2 g=vec2(h(vec2(b.x,p.y),0.)-h(vec2(a.x,p.y),0.),h(vec2(p.x,b.y),0.)-h(vec2(p.x,a.y),0.))/(dx*4.);g=sign(g)*sqrt(min(abs(g),1.));float c=h(p,0.)-h(p,3.6);gl_FragColor=vec4(g*.5+.5,clamp(.62+c/420.,0.,1.),textureLod(t,p/vec2(4096.,2048.),0.).g);}`;
export const mrizka = (T) => { const N = 300, M = 140, p = new Float32Array((N + 1) * (M + 1) * 2), ix = []; for (let i = 0, k = 0; i <= N; i++) for (let j = 0; j <= M; j++) { p[k++] = i / N; p[k++] = j / M * 2 - 1; } for (let i = N - 1; i >= 0; i--) for (let j = 0; j < M; j++) { const a = i * (M + 1) + j; ix.push(a, a + 1, a + M + 1, a + 1, a + M + 2, a + M + 1); } const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array((N + 1) * (M + 1) * 3), 3)); g.setAttribute('ij', new T.BufferAttribute(p, 2)); g.setIndex(ix); return g; };
