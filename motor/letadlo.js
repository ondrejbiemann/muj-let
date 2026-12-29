import * as T from 'three';
export function loft(secs,close=true){const n=secs[0].length,p=[],ix=[];secs.forEach(s=>s.forEach(v=>p.push(...v)));
 for(let i=0;i<secs.length-1;i++)for(let j=0;j<n;j++){const a=i*n+j,b=i*n+(j+1)%n,c=a+n,d=b+n;ix.push(a,c,b,b,c,d);}
 if(close)[0,secs.length-1].forEach((k,q)=>{const m=p.length/3;let c=[0,0,0];secs[k].forEach(v=>v.forEach((x,i)=>c[i]+=x/n));p.push(...c);for(let j=0;j<n;j++){const a=k*n+j,b=k*n+(j+1)%n;q?ix.push(m,b,a):ix.push(m,a,b);}});
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setIndex(ix);g.computeVertexNormals();return g;}
const foil=(c,t)=>{const a=[];const N=18;const y=x=>5*t*c*(.2969*Math.sqrt(x)-.126*x-.3516*x*x+.2843*x**3-.1036*x**4);
 for(let i=0;i<=N;i++){const x=.5*(1+Math.cos(Math.PI*i/N));a.push([x*c,y(x)]);}for(let i=1;i<N;i++){const x=.5*(1-Math.cos(Math.PI*i/N));a.push([x*c,-y(x)*.7]);}return a;};
export function wing(list,vert){return loft(list.map(([x,y,z,c,t,cant=0])=>foil(c,t).map(([u,w])=>vert?[x+w,y,z+u]:[x-w*Math.sin(cant),y+w*Math.cos(cant),z+u])));}
const mir=g=>{const m=g.clone();m.scale(-1,1,1);const i=m.index.array;for(let k=0;k<i.length;k+=3){const t=i[k];i[k]=i[k+1];i[k+1]=t;}m.computeVertexNormals();return m;};
export function plane(mode,gear){const G=new T.Group();
 const wh=new T.MeshPhysicalMaterial({color:'#f1f3f6',roughness:.34,clearcoat:.6,clearcoatRoughness:.25,side:T.DoubleSide});
 const gy=new T.MeshPhysicalMaterial({color:'#c3cad3',roughness:.42,metalness:.25,side:T.DoubleSide});
 const nv=new T.MeshPhysicalMaterial({color:'#16305e',roughness:.35,clearcoat:.6,side:T.DoubleSide}),or=new T.MeshPhysicalMaterial({color:'#ff9d4a',roughness:.4,side:T.DoubleSide});
 const dk=new T.MeshStandardMaterial({color:'#12161d',roughness:.3,side:T.DoubleSide}),mt=new T.MeshStandardMaterial({color:'#aeb4bd',metalness:.85,roughness:.28,side:T.DoubleSide}),ln=new T.MeshStandardMaterial({color:'#8c96a3',roughness:.6,side:T.DoubleSide});
 const add=(g,m)=>{const o=new T.Mesh(g,m);o.castShadow=o.receiveShadow=true;G.add(o);return o;};
 const st=[[-18.8,.06,-.45],[-18.6,.42,-.43],[-18.1,.85,-.38],[-17.3,1.27,-.27],[-16.2,1.62,-.14],[-14.8,1.87,-.04],[-13,1.97,0],[-8,1.98,0],[0,1.98,0],[6,1.98,0],[8.5,1.93,.05],[11,1.73,.24],[13.5,1.36,.58],[15.8,.92,.95],[17.6,.5,1.25],[18.6,.24,1.4],[18.8,.12,1.42]];
 add(loft(st.map(([z,r,y])=>Array.from({length:48},(_,i)=>{const a=i/48*2*Math.PI;return[r*Math.cos(a),y+r*1.03*Math.sin(a),z];}))),wh);
 // kridla
 const wl=[[0,-1.0,-6.2,8.6,.13],[1.9,-.95,-5.1,7.4,.13],[6.2,-.5,-2.55,4.25,.115],[11.5,.1,.45,3.0,.105],[16.2,.72,3.1,1.75,.10],[16.8,.86,3.5,1.62,.10,.35],[17.25,1.2,3.95,1.45,.10,.85],[17.5,1.75,4.4,1.25,.09,1.2],[17.75,3.1,5.5,.6,.08,1.33]];
 const w1=wing(wl);add(w1,gy);add(mir(w1),gy);
 const hs=wing([[.2,.95,12.3,4.2,.10],[1,1.0,12.8,3.75,.10],[6.2,1.5,16.1,1.5,.09]]);add(hs,gy);add(mir(hs),gy);
 const fin=(y0,y1,m,e)=>{const f=y=>{const k=(y-1.4)/6.6;return[0,y,9.6+k*6.1,6.3-k*3.9,.10+e];};add(wing([f(y0),f(y1)],true),m);};
 fin(1.2,5.2,nv,0);fin(5.2,5.9,or,0);fin(5.9,8,nv,0);
 add(wing([[0,1.7,6.2,4.5,.05],[0,2.45,9.9,1.5,.1]],true),nv);
 if(gear){const tyre=new T.MeshStandardMaterial({color:'#15171b',roughness:.9});const leg=(x,z,y)=>{const a=add(new T.CylinderGeometry(.14,.14,2.6,10),mt);a.position.set(x,y,z);[-.42,.42].forEach(q=>{const w=add(new T.CylinderGeometry(.6,.6,.42,20),tyre);w.rotation.z=Math.PI/2;w.position.set(x+q,-3.4,z);});};leg(0,-13.2,-2.6);leg(-3.8,2,-2.2);leg(3.8,2,-2.2);}
 // spoje klapek
 const seg=(a,b,w)=>{const A=new T.Vector3(...a),B=new T.Vector3(...b),L=A.distanceTo(B);const g=new T.BoxGeometry(w,.03,L);const o=new T.Mesh(g,ln);o.position.copy(A).lerp(B,.5);o.lookAt(B);G.add(o);};
 [-1,1].forEach(s=>{seg([s*2.2,-.62,.75],[s*6.2,-.33,.75],.07);seg([s*6.2,-.33,.78],[s*12.2,.30,2.75],.07);seg([s*12.4,.32,2.8],[s*15.6,.74,4.0],.07);
  seg([s*3,-.42,-3.9],[s*15.9,.83,3.35],.05);
  // motory
  const ex=s*5.75,ey=-2.05,ez=-5.6;const ring=(z,r)=>Array.from({length:36},(_,i)=>{const a=i/36*2*Math.PI;return[ex+r*Math.cos(a),ey+r*Math.sin(a),ez+z];});
  add(loft([ring(0,.98),ring(.12,1.14),ring(.9,1.28),ring(2.2,1.25),ring(3.4,1.0)],false),wh);add(loft([ring(-.02,.99),ring(.1,1.145),ring(.38,1.225)],false),mt);
  add(loft([ring(.5,.96),ring(.52,.05)]),dk);add(loft([ring(3.38,.98),ring(3.2,.62)],false),dk);add(loft([ring(2.6,.68),ring(3.5,.62),ring(4.5,.4)]),mt);add(loft([ring(4.4,.26),ring(5.2,.05)]),dk);
  add(wing([[ex,ey+.9,ez+.9,5.4,.05],[ex,-.55,ez+2.4,4.4,.05]],true),gy);
  // aerodynamicke kryty
  [[3.6,-1.0,.6],[8,-.52,1.0],[11.6,-.1,2.3]].forEach(([x,y,z])=>{const g=new T.SphereGeometry(1,16,10);g.scale(.17,.24,1.7);const o=add(g,gy);o.position.set(s*x,y,z+.6);});
  // okenka
  const em=mode=='den'?0:mode=='soumrak'?1.6:3;const wm=new T.MeshStandardMaterial({color:'#1a212c',emissive:'#ffcf8a',emissiveIntensity:em,roughness:.2});
  const im=new T.InstancedMesh(new T.BoxGeometry(.05,.36,.25),wm,46);const q=new T.Object3D();for(let i=0;i<46;i++){const a=.22;q.position.set(s*1.985*Math.cos(a),2.03*Math.sin(a),-12.6+i*.535);q.rotation.z=s*a;q.updateMatrix();im.setMatrixAt(i,q.matrix);}G.add(im);
 });
 // kokpit
 const cp=[];for(const[z,r,y]of[[-17.55,1.18,-.3],[-17.0,1.40,-.22],[-16.45,1.57,-.165]]){cp.push(Array.from({length:20},(_,i)=>{const a=(.17+.66*i/19)*Math.PI;return[(r+.025)*Math.cos(a),y+(r+.025)*1.03*Math.sin(a),z+(i<4||i>15?.35:0)];}));}
 {const p=[],ix=[];cp.forEach(s=>s.forEach(v=>p.push(...v)));for(let i=0;i<2;i++)for(let j=0;j<19;j++){const a=i*20+j;ix.push(a,a+20,a+1,a+1,a+20,a+21);}const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setIndex(ix);g.computeVertexNormals();add(g,dk);}
 return G;}
