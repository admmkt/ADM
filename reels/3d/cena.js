// Doze camadas: a mesma cena 3D, do "massinha" ao acabamento de cinema. Tudo é gerado por código (geometria e texturas).
import * as T from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {Reflector} from 'three/addons/objects/Reflector.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {FullScreenQuad} from 'three/addons/postprocessing/Pass.js';
await document.fonts.load('700 60px Chakra');await document.fonts.load('30px Plex');
const Q=new URLSearchParams(location.search),W=+(Q.get('w')||810),H=Math.round(W*16/9),V=13; // V: metros por segundo
const R=new T.WebGLRenderer({canvas:document.getElementById('c'),preserveDrawingBuffer:true});R.setSize(W,H,false);R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;R.toneMapping=T.NoToneMapping;
const S=new T.Scene(),cam=new T.PerspectiveCamera(50,9/16,.1,400);
const col=(a,b,k)=>new T.Color(a).lerp(new T.Color(b),k),cv=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'),w,h);return c};
const tex=(c,srgb=1,rx=1,ry=1)=>{const t=new T.CanvasTexture(c);t.wrapS=t.wrapT=T.RepeatWrapping;t.repeat.set(rx,ry);t.anisotropy=8;if(srgb)t.colorSpace=T.SRGBColorSpace;return t};
let sd=7;const rn=()=>{sd=(sd*16807)%2147483647;return sd/2147483647};
// altura (cinza) -> mapa de normais
function normais(c,f){const w=c.width,h=c.height,d=c.getContext('2d').getImageData(0,0,w,h).data,o=cv(w,h,()=>{}),x=o.getContext('2d'),I=x.createImageData(w,h),g=(i,j)=>d[(((j+h)%h)*w+(i+w)%w)*4]/255;
  for(let j=0;j<h;j++)for(let i=0;i<w;i++){const a=(g(i-1,j)-g(i+1,j))*f,b=(g(i,j+1)-g(i,j-1))*f,l=Math.hypot(a,b,1),k=(j*w+i)*4;I.data[k]=(a/l*.5+.5)*255;I.data[k+1]=(b/l*.5+.5)*255;I.data[k+2]=(1/l*.5+.5)*255;I.data[k+3]=255}x.putImageData(I,0,0);return o}
const nAsf=normais(cv(512,512,(x,w,h)=>{x.fillStyle='#777';x.fillRect(0,0,w,h);for(let i=0;i<15000;i++){const v=70+rn()*140|0;x.fillStyle=`rgb(${v},${v},${v})`;x.beginPath();x.arc(rn()*w,rn()*h,1+rn()*2.6,0,7);x.fill()}x.strokeStyle='#111';x.lineWidth=3;for(let q=0;q<4;q++){x.beginPath();let a=rn()*w,b=rn()*h;x.moveTo(a,b);for(let i=0;i<9;i++){a+=(rn()-.5)*70;b+=rn()*40;x.lineTo(a,b)}x.stroke()}}),2.6);
const nCou=normais(cv(256,256,(x,w,h)=>{const g=x.createImageData(w,h);for(let j=0;j<h;j++)for(let i=0;i<w;i++){const u=(i/w*4)%1-.5,k=(j*w+i)*4,v=Math.pow(Math.cos(u*Math.PI),.45)*205+rn()*34;g.data[k]=g.data[k+1]=g.data[k+2]=v;g.data[k+3]=255}x.putImageData(g,0,0)}),3);
const nMur=normais(cv(256,256,(x,w,h)=>{x.fillStyle='#ccc';x.fillRect(0,0,w,h);for(let r=0;r<16;r++)for(let c=0;c<9;c++){const v=150+rn()*90|0;x.fillStyle='#222';x.fillRect(c*32-(r%2)*16,r*16,32,16);x.fillStyle=`rgb(${v},${v},${v})`;x.fillRect(c*32-(r%2)*16+2,r*16+2,28,12)}}),2);

// ---------- materiais: cada um guarda o estado "massinha" e o estado final ----------
const MATS=[];const mat=(base,fim,o={})=>{const m=new T.MeshPhysicalMaterial({color:base,roughness:.62,metalness:0,...o});m.userData={base:new T.Color(base),fim:new T.Color(fim.c??base),r:fim.r??.6,m:fim.m??0,cc:fim.cc??0,e:fim.e??0,n:fim.n??0,env:fim.env??1};MATS.push(m);return m};
const M={
 pint:mat('#e0a21c',{c:'#ffae0a',r:.5,m:.1,cc:1,env:1}),cromo:mat('#b9b9b9',{c:'#f4f4f4',r:.07,m:1}),couro:mat('#8a5535',{c:'#6b2f12',r:.46,n:1.1},{normalMap:tex(nCou,0)}),
 preto:mat('#3a3a3a',{c:'#0c0c0c',r:.55}),borr:mat('#444444',{c:'#111111',r:.85}),pele:mat('#c98f68',{c:'#b87850',r:.6}),jaq:mat('#d8d0c0',{c:'#d9cdb4',r:.85}),cab:mat('#2d221b',{c:'#120c08',r:.7}),
 lant:mat('#a83232',{c:'#8a0d08',r:.25,e:1},{emissive:'#ff1a08'}),farol:mat('#d8d8d0',{c:'#fff6dd',r:.15,e:1},{emissive:'#ffe2a8'}),
 vidro:new T.MeshPhysicalMaterial({color:'#9fb4c0',transparent:true,opacity:.22,roughness:.05,metalness:0,side:T.DoubleSide,depthWrite:false}),
 tronco:mat('#7a6350',{c:'#4a3524',r:.95,n:1},{normalMap:tex(nMur,0,1,2)}),poste:mat('#555a5e',{c:'#26282a',r:.4,m:.7}),calc:mat('#a9a6a0',{c:'#6d675e',r:.85,n:.8},{normalMap:tex(nMur,0,.5,.5)}),
 lamp:mat('#dddddd',{c:'#ffffff',r:.4,e:1},{emissive:'#ffc873'})};
// ---------- carro ----------
const curva=(pts,n=30)=>new T.CatmullRomCurve3(pts.map(p=>new T.Vector3(p[0],p[1],0)),false,'catmullrom',.35).getPoints(n);
const sec=(w,yb,ys,yt)=>curva([[0,yb],[w*.8,yb],[w*.97,yb+.06],[w,yb+(ys-yb)*.5],[w*.985,ys-.04],[w*.9,ys+.035],[w*.6,yt-.012],[0,yt]]);
const secA=(w,yb,ys)=>curva([[0,yb],[w*.8,yb],[w*.97,yb+.06],[w,yb+(ys-yb)*.5],[w*.985,ys-.03],[w*.93,ys+.012],[w*.86,ys-.03],[w*.84,ys-.3],[0,ys-.42]]);
function loft(L,caps){const P=L.map(([z,s])=>{const r=s.map(v=>[v.x,v.y,z]);return [...r,...r.slice(0,-1).reverse().map(v=>[-v[0],v[1],v[2]])]}),n=P[0].length,v=[],ix=[];P.forEach(r=>r.forEach(q=>v.push(...q)));
  for(let i=0;i<P.length-1;i++)for(let j=0;j<n-1;j++){const a=i*n+j,b=a+n;ix.push(a,a+1,b,a+1,b+1,b)}
  caps.forEach(i=>{const o=v.length/3,r=P[i];let cy=0;r.forEach(q=>cy+=q[1]/n);v.push(0,cy,r[0][2]);r.forEach(q=>v.push(...q));for(let j=0;j<n-1;j++)i?ix.push(o,o+2+j,o+1+j):ix.push(o,o+1+j,o+2+j)});
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(v,3));g.setIndex(ix);g.computeVertexNormals();return g}
const suave=(K,n)=>{const c=[1,2,3,4].map(i=>new T.CatmullRomCurve3(K.map(k=>new T.Vector3(k[0],k[i],0)),false,'catmullrom',.4));return [...Array(n+1)].map((_,q)=>{const P=c.map(x=>x.getPoint(q/n));return [P[0].x,sec(...P.map(p=>p.y))]})};
const RODAS=[];
function carro(pint,det=1){const g=new T.Group(),add=(ge,m,x=0,y=0,z=0,rx=0,ry=0,rz=0)=>{const o=new T.Mesh(ge,m);o.position.set(x,y,z);o.rotation.set(rx,ry,rz);o.castShadow=o.receiveShadow=true;g.add(o);return o},rb=(a,b,c,r=.03)=>new RoundedBoxGeometry(a,b,c,3,Math.min(r,a/2.01,b/2.01,c/2.01));
  pint.side=T.DoubleSide;
  add(loft(suave([[-2.25,.66,.40,.56,.62],[-2.16,.79,.31,.67,.75],[-1.7,.87,.27,.74,.85],[-1.2,.885,.26,.78,.90],[-.72,.89,.26,.82,.93]],22),[0,22]),pint);
  add(loft([[-.72,secA(.89,.26,.84)],[.1,secA(.895,.26,.83)],[1.05,secA(.89,.26,.85)]],[]),pint);
  add(loft(suave([[1.05,.89,.26,.85,.95],[1.5,.885,.27,.85,.95],[1.95,.84,.30,.81,.88],[2.2,.77,.36,.73,.78],[2.3,.66,.42,.62,.67]],22),[0,22]),pint);
  for(const s of[-1,1]){add(rb(.018,.022,3.7,.009),M.cromo,s*.897,.60,0);add(rb(.012,.42,.012,.005),M.preto,s*.893,.6,-.62);add(rb(.012,.42,.012,.005),M.preto,s*.893,.6,.62);add(rb(.03,.03,.16,.014),M.cromo,s*.905,.70,.42);
    for(const z of[-1.42,1.42]){add(new T.CylinderGeometry(.405,.405,.12,40),M.preto,s*.845,.36,z,0,0,Math.PI/2);add(new T.TorusGeometry(.42,.034,12,40,Math.PI),pint,s*.905,.36,z,0,Math.PI/2,0);
      const w=new T.Group();w.position.set(s*.85,.36,z);g.add(w);RODAS.push(w);const pn=new T.Mesh(new T.TorusGeometry(.275,.085,14,40),M.borr);pn.rotation.y=Math.PI/2;pn.castShadow=true;w.add(pn);
      const aro=new T.Mesh(new T.CylinderGeometry(.2,.2,.1,36),M.preto);aro.rotation.z=Math.PI/2;w.add(aro);const an=new T.Mesh(new T.TorusGeometry(.2,.016,8,36),M.cromo);an.rotation.y=Math.PI/2;an.position.x=s*.055;w.add(an);
      for(let i=0;i<10;i++){const r=new T.Mesh(rb(.022,.19,.02,.008),M.cromo);r.position.set(s*.058,Math.cos(i*Math.PI/5)*.1,Math.sin(i*Math.PI/5)*.1);r.rotation.x=i*Math.PI/5;w.add(r)}
      const cu=new T.Mesh(new T.SphereGeometry(.05,16,12),M.cromo);cu.position.x=s*.06;w.add(cu)}
    // traseira e frente
    for(const k of[.4,.6]){add(new T.CylinderGeometry(.078,.078,.05,28),M.cromo,s*k,.62,2.285,Math.PI/2);add(new T.SphereGeometry(.063,22,14),M.lant,s*k,.62,2.302).scale.z=.5}
    add(new T.CylinderGeometry(.135,.12,.12,32),M.cromo,s*.56,.62,-2.2,Math.PI/2);add(new T.SphereGeometry(.11,24,16),M.farol,s*.56,.62,-2.245).scale.z=.45;
    add(new T.CylinderGeometry(.03,.03,.22,16),M.cromo,s*.42,.29,2.28,Math.PI/2);
    add(rb(.13,.085,.05,.03),M.cromo,s*.98,1.0,-.52);add(rb(.12,.018,.02,.008),M.cromo,s*.9,.93,-.54)}
  add(rb(1.56,.11,.1,.05),M.cromo,0,.42,2.36);add(rb(1.5,.11,.1,.05),M.cromo,0,.41,-2.3);for(const s of[-1,1]){add(rb(.07,.2,.09,.03),M.cromo,s*.34,.43,2.4);add(rb(.07,.2,.09,.03),M.cromo,s*.34,.42,-2.34)}
  add(rb(.78,.17,.05,.05),M.preto,0,.6,-2.24);for(let i=0;i<5;i++)add(rb(.74,.014,.03,.006),M.cromo,0,.535+i*.032,-2.265);
  const pl=new T.MeshStandardMaterial({map:tex(cv(256,96,(x,w,h)=>{x.fillStyle='#efe6d2';x.fillRect(0,0,w,h);x.strokeStyle='#0b0906';x.lineWidth=6;x.strokeRect(5,5,w-10,h-10);x.fillStyle='#0b0906';x.font='700 62px Chakra';x.textAlign='center';x.fillText('PIRES',w/2,70)})),roughness:.6});add(rb(.4,.14,.02,.01),M.preto,0,.62,2.31);add(new T.PlaneGeometry(.38,.13),pl,0,.62,2.323);
  add(rb(1.42,.05,.08,.02),M.cromo,0,.94,-.66);for(const s of[-1,1])add(rb(.04,.46,.04,.018),M.cromo,s*.68,1.14,-.57,.42);add(rb(1.4,.04,.04,.018),M.cromo,0,1.35,-.475);const vi=add(new T.PlaneGeometry(1.34,.44),M.vidro,0,1.15,-.565,.42);vi.castShadow=false;
  add(rb(1.4,.2,.25,.08),M.couro,0,.8,-.5);
  for(const s of[-1,1]){add(rb(.6,.16,.58,.07),M.couro,s*.36,.6,.28);const e=add(rb(.6,.62,.17,.08),M.couro,s*.36,.9,.66,.16);for(let i=0;i<5;i++)add(new T.CapsuleGeometry(.05,.36,6,10),M.couro,s*.36-.2+i*.1,.92,.585,.16);for(let i=0;i<5;i++)add(new T.CapsuleGeometry(.05,.36,6,10),M.couro,s*.36-.2+i*.1,.92,.745,.16)}
  add(rb(1.42,.07,.26,.03),M.couro,0,.885,.97);
  if(det){// motorista
    const x=-.36;add(new T.CapsuleGeometry(.19,.3,10,20),M.jaq,x,1.02,.4,.1).scale.set(1.08,1,.72);add(new T.TorusGeometry(.1,.045,10,24),M.jaq,x,1.31,.4,1.4);add(new T.CylinderGeometry(.06,.065,.12,16),M.pele,x,1.35,.4);add(new T.SphereGeometry(.125,28,22),M.pele,x,1.5,.385).scale.set(.92,1.12,1);
    add(new T.SphereGeometry(.137,28,22,0,6.3,0,1.75),M.cab,x,1.52,.4,.28).scale.set(.96,1.08,1.02);for(const s of[-1,1]){add(new T.SphereGeometry(.028,10,8),M.pele,x+s*.118,1.49,.39);const a=new T.Vector3(x+s*.2,1.2,.36),b=new T.Vector3(x+s*.17,.98,-.18),c=a.clone().lerp(b,.5);c.x+=s*.07;c.y-=.07;add(new T.TubeGeometry(new T.CatmullRomCurve3([a,c,b]),14,.058,12),M.jaq);add(new T.SphereGeometry(.055,14,10),M.pele,b.x,b.y,b.z-.03)}
    add(new T.TorusGeometry(.18,.017,10,36),M.preto,x,.99,-.25,-.35);
    // câmera de cinema no banco do passageiro
    const X=.36;add(rb(.2,.27,.4,.03),M.preto,X,1.12,.22);for(const [z,y]of[[.06,1.40],[.36,1.40]]){add(new T.CylinderGeometry(.145,.145,.07,36),M.preto,X,y,z,0,0,Math.PI/2);for(const s of[-1,1]){add(new T.TorusGeometry(.142,.012,8,36),M.cromo,X+s*.036,y,z,0,Math.PI/2);add(new T.CylinderGeometry(.03,.03,.02,16),M.cromo,X+s*.042,y,z,0,0,Math.PI/2)}}
    add(new T.CylinderGeometry(.06,.075,.18,28),M.preto,X,1.13,-.07,Math.PI/2);add(new T.TorusGeometry(.075,.01,8,28),M.cromo,X,1.13,-.16);add(new T.CylinderGeometry(.03,.035,.12,16),M.preto,X-.05,1.18,.47,Math.PI/2);add(new T.CylinderGeometry(.04,.12,.32,20),M.cromo,X,.86,.22)}
  g.traverse(o=>o.layers.enable(0));return g}
const C1=carro(M.pint);S.add(C1);
const TR=[['#8c9095','#5d666e'],['#b5b0a6','#b9ad97']].map(([a,b])=>{const m=mat(a,{c:b,r:.4,m:.4,cc:.8});const g=carro(m,0);S.add(g);return g});
// ---------- cidade: blocos de 40 m que se repetem ----------
const FACH=[['#8c7a66','#4a3a2c'],['#93897d','#54493e'],['#7d746b','#3b342e']].map(([a,b],q)=>{const lit=[],w=256,h=256,J=(x,f)=>{for(let r=0;r<4;r++)for(let c=0;c<4;c++)f(x,c*64+14,r*64+12,36,40,r*4+c)};for(let i=0;i<16;i++)lit.push(rn());
  const map=tex(cv(w,h,x=>{x.fillStyle='#fff';x.fillRect(0,0,w,h);J(x,(x,a,b,c,d)=>{x.fillStyle='#2b3138';x.fillRect(a,b,c,d);x.fillStyle='#d8d2c8';x.fillRect(a-4,b+d,c+8,5)})})),em=tex(cv(w,h,x=>{x.fillStyle='#000';x.fillRect(0,0,w,h);J(x,(x,a,b,c,d,i)=>{if(lit[i]>.5){x.fillStyle=lit[i]>.8?'#ffc48a':lit[i]>.62?'#ff8a3a':'#a8521c';x.fillRect(a,b,c,d);x.fillStyle='rgba(0,0,0,.45)';x.fillRect(a+c/2-1,b,2,d)}})}));
  return mat(a,{c:b,r:.8,n:.7,e:.75},{map,emissiveMap:em,emissive:'#ffffff',normalMap:tex(nMur,0,2,2)})});
const LET=[['CINEMA','#ff5a1f'],['PIRES film_','#ff9a00'],['FOTO','#ffe2a8'],['24 QPS','#ff5a1f'],['CORTA!','#ff9a00']].map(([s,c])=>{const t=tex(cv(512,128,(x,w,h)=>{x.fillStyle='#0b0906';x.fillRect(0,0,w,h);x.strokeStyle=c;x.lineWidth=7;x.strokeRect(9,9,w-18,h-18);x.fillStyle=c;x.font='700 82px Chakra';x.textAlign='center';x.fillText(s,w/2,93)}));return mat('#ffffff',{r:.5,e:1.5},{map:t,emissiveMap:t,emissive:'#ffffff'})});
// flores de ipê: cartões com mapa alfa
const flor=cv(256,256,(x,w,h)=>{x.clearRect(0,0,w,h);for(let i=0;i<190;i++){const a=rn()*6.28,r=Math.sqrt(rn())*112,X=128+Math.cos(a)*r,Y=128+Math.sin(a)*r,s=6+rn()*9;x.fillStyle=['#ffc21a','#ffae00','#e08a00','#ffd860','#a86a08'][rn()*5|0];for(let p=0;p<5;p++){x.beginPath();x.ellipse(X+Math.cos(p*1.257+a)*s*.6,Y+Math.sin(p*1.257+a)*s*.6,s*.62,s*.42,p*1.257+a,0,7);x.fill()}}});
const alfa=cv(256,256,(x,w,h)=>{x.fillStyle='#000';x.fillRect(0,0,w,h);const d=flor.getContext('2d').getImageData(0,0,w,h),o=x.createImageData(w,h);for(let i=0;i<d.data.length;i+=4){o.data[i]=o.data[i+1]=o.data[i+2]=d.data[i+3];o.data[i+3]=255}x.putImageData(o,0,0)});
const florC=cv(256,256,(x,w,h)=>{x.fillStyle='#d99000';x.fillRect(0,0,w,h);x.drawImage(flor,0,0)});
const MF=mat('#ffffff',{r:.75,env:.6},{map:tex(florC),alphaMap:tex(alfa,0),side:T.DoubleSide});
const petF=(()=>{const a=[];for(let i=0;i<46;i++){const g=new T.PlaneGeometry(1.35,1.35),u=rn()*6.28,v=Math.acos(2*rn()-1),r=1.5+rn()*.5;g.applyMatrix4(new T.Matrix4().makeRotationFromEuler(new T.Euler(rn()*3,rn()*6,rn()*3)));g.translate(Math.sin(v)*Math.cos(u)*r*1.15,4.9+Math.cos(v)*r*.72,Math.sin(v)*Math.sin(u)*r*1.15);const n=g.attributes.normal,p=g.attributes.position;for(let k=0;k<n.count;k++){const q=new T.Vector3(p.getX(k),p.getY(k)-4.4,p.getZ(k)).normalize();n.setXYZ(k,q.x,q.y,q.z)}a.push(g)}return mergeGeometries(a)})();
const tron=(()=>{const T1=(a,b,r1,r2)=>{const d=new T.Vector3().subVectors(b,a),g=new T.CylinderGeometry(r2,r1,d.length(),10);g.applyQuaternion(new T.Quaternion().setFromUnitVectors(new T.Vector3(0,1,0),d.clone().normalize()));const c=a.clone().lerp(b,.5);g.translate(c.x,c.y,c.z);return g},v=(...q)=>new T.Vector3(...q);return mergeGeometries([T1(v(0,0,0),v(.06,2.9,0),.17,.11),T1(v(.06,2.8,0),v(.9,4.6,.3),.09,.04),T1(v(.06,2.8,0),v(-.8,4.7,-.4),.09,.04),T1(v(.06,2.8,0),v(.1,5.1,.7),.08,.03)])})();
const N=7,CH=40,BL=[];
const merge=(p,m,gs)=>{if(!gs.length)return;const o=new T.Mesh(mergeGeometries(gs),m);o.castShadow=o.receiveShadow=true;p.add(o);return o};
for(let b=0;b<N;b++){const g=new T.Group(),fa=[[],[],[]],ca=[],po=[],la=[],fl=[],tr=[];sd=100+b*977;
  for(const s of[-1,1]){let z=0;while(z<CH-1){const d=Math.min(CH-z,8+rn()*7),h=9+rn()*24,w=9,q=rn()*3|0,ge=new T.BoxGeometry(w,h,d-.25).toNonIndexed(),u=ge.attributes.uv,n=ge.attributes.normal;for(let i=0;i<u.count;i++)u.setXY(i,Math.round((Math.abs(n.getX(i))>.5?d:w)/7)*u.getX(i),Math.round(h/12.5*4)/4*u.getY(i));ge.translate(s*(12.2+w/2),h/2,z+d/2-CH/2);fa[q].push(ge);
      if(rn()>.25){const l=new T.Mesh(new T.BoxGeometry(.12,1.05,4.2),LET[(b*2+(s>0)+(z>12?2:0))%5]);const pl=new T.Mesh(new T.PlaneGeometry(4.2,1.05),l.material);pl.position.set(s*12.1,3.7,z+d/2-CH/2);pl.rotation.y=-s*Math.PI/2+s*.0;g.add(pl);if(rn()>.45){const v=new T.Mesh(new T.PlaneGeometry(2.6,.65),l.material);v.position.set(s*10.9,5.2,z+d/2-CH/2);g.add(v)}}
      z+=d}
    ca.push(new T.BoxGeometry(4.8,.16,CH).translate(s*9.9,.08,0));
    for(const z of[-15,-5,5,15]){const X=s*8.7,rot=new T.Matrix4().makeRotationY(rn()*6),k=.85+rn()*.35;tr.push(tron.clone().applyMatrix4(rot).scale(k,k,k).translate(X,.1,z));fl.push(petF.clone().applyMatrix4(rot).scale(k,k,k).translate(X,.1,z))}
    for(const z of[-10,10]){const X=s*7.8;po.push(new T.CylinderGeometry(.05,.08,6,10).toNonIndexed().translate(X,3,z),new T.BoxGeometry(1.5,.07,.07).toNonIndexed().translate(X-s*.7,6,z));la.push(new T.BoxGeometry(.6,.07,.24).translate(X-s*1.3,5.95,z))}}
  fa.forEach((q,i)=>merge(g,FACH[i],q));merge(g,M.calc,ca);merge(g,M.poste,po);merge(g,M.lamp,la);merge(g,M.tronco,tr);const f=merge(g,MF,fl);f.customDepthMaterial=new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking,alphaMap:MF.alphaMap,alphaTest:.5});S.add(g);BL.push(g)}
// ---------- asfalto com reflexo planar ----------
const refl=new Reflector(new T.PlaneGeometry(16,300),{textureWidth:Math.round(W*.6),textureHeight:Math.round(H*.6),clipBias:.002});refl.rotation.x=-Math.PI/2;refl.updateMatrixWorld();
const asf=tex(cv(512,640,(x,w,h)=>{x.fillStyle='#fff';x.fillRect(0,0,w,h);x.fillStyle='#8c8c8c';x.fillRect(0,0,w,h);for(let i=0;i<5000;i++){const v=115+rn()*50|0;x.fillStyle=`rgb(${v},${v},${v})`;x.fillRect(rn()*w,rn()*h,2,2)}x.fillStyle='#f4efe2';const X=m=>(m+7.5)/15*w;for(const m of[-2.5,2.5]){x.fillRect(X(m)-3,60,6,200);x.fillRect(X(m)-3,380,6,200)}x.fillRect(X(-7.1)-3,0,6,h);x.fillRect(X(7.1)-3,0,6,h)}),1,1,15);
const nA=tex(nAsf,0,5,100);const MR=mat('#b5b5b5',{c:'#4a4744',r:.8,n:1.3,env:.5},{map:asf,normalMap:nA});
const U={tR:{value:refl.getRenderTarget().texture},mR:{value:new T.Matrix4()},uW:{value:0},uD:{value:0}};
MR.onBeforeCompile=s=>{Object.assign(s.uniforms,U);s.vertexShader='uniform mat4 mR;varying vec4 vR;varying vec3 vP;\n'+s.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\nvec4 wq=modelMatrix*vec4(transformed,1.);vP=wq.xyz;vR=mR*wq;');
 s.fragmentShader=`uniform sampler2D tR;uniform float uW,uD;varying vec4 vR;varying vec3 vP;
 float h2(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5);}float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+1.),f.x),f.y);}
 `+s.fragmentShader.replace('#include <opaque_fragment>',`vec2 wp=vec2(vP.x,mod(vP.z-uD,200.));float pz=smoothstep(.36,.62,.6*ns(wp*vec2(.55,.3))+.4*ns(wp*vec2(1.7,.9)));
 vec2 ru=vR.xy/vR.w+(normal.xy-nonPerturbedNormal.xy)*mix(.024,.005,pz);vec3 rc=vec3(0.);for(int i=-2;i<=2;i++)rc+=min(texture2D(tR,ru+vec2(0.,float(i)*mix(.011,.0025,pz))).rgb,vec3(6.));rc/=5.;
 float fr=pow(1.-saturate(dot(normalize(vViewPosition),nonPerturbedNormal)),2.5);float k=uW*mix(.16,.42,pz)+uW*fr*mix(.35,.55,pz);outgoingLight=mix(outgoingLight*(1.-.35*uW),rc,saturate(k));\n#include <opaque_fragment>`)};
const road=new T.Mesh(new T.PlaneGeometry(15,300),MR);road.rotation.x=-Math.PI/2;road.receiveShadow=true;S.add(road);
// ---------- céu, luz e IBL ----------
const sky=new T.Mesh(new T.SphereGeometry(300,32,24),new T.ShaderMaterial({side:T.BackSide,depthWrite:false,uniforms:{k:{value:0},n:{value:0},sd:{value:new T.Vector3(.33,.2,-1).normalize()}},vertexShader:'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
 fragmentShader:`varying vec3 d;uniform float k,n;uniform vec3 sd;void main(){vec3 v=normalize(d);float y=max(v.y,0.);vec3 a=vec3(.50,.55,.60);vec3 h=mix(vec3(1.15,.44,.11),vec3(.62,.19,.05),n),z=mix(vec3(.20,.20,.30),vec3(.025,.05,.13),n);
 vec3 s=mix(h,z,pow(y,.42));float c=max(dot(v,sd),0.);s+=vec3(1.,.55,.18)*(pow(c,6.)*.5+pow(c,60.)*1.6)*(1.-.6*n);s*=.85+.3*sin(v.x*7.+sin(v.y*30.)*1.4+v.z*3.)*smoothstep(.02,.2,y)*smoothstep(.6,.2,y);gl_FragColor=vec4(mix(a,s,k),1.);}`}));S.add(sky);
S.fog=new T.Fog('#888',30,150);
const hemi=new T.HemisphereLight('#ffffff','#8a8a8a',2.2),sun=new T.DirectionalLight('#fff',1.6);sun.position.set(7,11,-15);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);Object.assign(sun.shadow.camera,{left:-15,right:15,top:20,bottom:-16,near:1,far:60});sun.shadow.bias=-.0006;sun.shadow.normalBias=.03;S.add(hemi,sun,sun.target);
const spot=[-1,1].map(s=>{const l=new T.SpotLight('#ffdca0',0,34,.42,.7,1.4);l.position.set(s*.56,.66,-2.35);l.target.position.set(s*.9,0,-14);S.add(l,l.target);return l}),red=new T.PointLight('#ff2a10',0,6,1.8);red.position.set(0,.6,2.9);S.add(red);
const pm=new T.PMREMGenerator(R),envA=pm.fromScene(new RoomEnvironment(),.04).texture;let envB;{const s=new T.Scene(),k=sky.clone();k.material=sky.material.clone();k.material.uniforms.k.value=1;k.material.uniforms.n.value=.35;s.add(k);const p=new T.Mesh(new T.CircleGeometry(200,40),new T.MeshBasicMaterial({color:'#15100b'}));p.rotation.x=-Math.PI/2;p.position.y=-2;s.add(p);for(const q of[-1,1])for(let i=0;i<9;i++){const o=new T.Mesh(new T.BoxGeometry(9,8+((i*7)%5)*4,9),new T.MeshBasicMaterial({color:i%2?'#1c140d':'#2a1c10'}));o.position.set(q*17,3,-52+i*13);s.add(o);const l=new T.Mesh(new T.BoxGeometry(1.4,.4,3),new T.MeshBasicMaterial({color:new T.Color(16,11,6)}));l.position.set(q*7,6.5,-48+i*13);s.add(l)}envB=pm.fromScene(s,.01,.1,400).texture}
// ---------- chuva e pétalas: posição calculada na placa de vídeo ----------
function part(n,pet){const g=new T.InstancedBufferGeometry(),b=pet?new T.PlaneGeometry(.07,.05):new T.PlaneGeometry(.008,.55);g.index=b.index;g.attributes.position=b.attributes.position;const a=new Float32Array(n*4);for(let i=0;i<a.length;i++)a[i]=rn();g.setAttribute('a',new T.InstancedBufferAttribute(a,4));g.instanceCount=n;
  const m=new T.ShaderMaterial({transparent:true,depthWrite:false,side:T.DoubleSide,blending:pet?T.NormalBlending:T.AdditiveBlending,uniforms:{t:{value:0},o:{value:0}},vertexShader:`attribute vec4 a;uniform float t;varying float f;varying vec2 q;void main(){q=position.xy;vec3 p;`+(pet?`p=vec3((a.x-.5)*15.+sin(t*1.3+a.w*40.)*.6,mod(a.y*6.-t*(.5+a.w*.6),6.),mod(a.z*46.+t*${V}.,46.)-34.);float r=t*(3.+a.w*4.)+a.x*30.;vec3 l=vec3(position.x*cos(r),position.y,position.x*sin(r));l.yz=mat2(cos(r*.7),-sin(r*.7),sin(r*.7),cos(r*.7))*l.yz;vec4 v=viewMatrix*vec4(p+l,1.);`
  :`p=vec3((a.x-.5)*18.,mod(a.y*9.-t*(11.+a.w*3.),9.),mod(a.z*44.+t*${V}.*.55,44.)-32.);vec3 u=normalize(vec3(.05,1.,-.55));vec4 v=viewMatrix*vec4(p+u*position.y,1.);v.x+=position.x*(1.+max(0.,-v.z)*.12);`)+`f=smoothstep(.6,2.2,-v.z)*(1.-smoothstep(20.,36.,-v.z));gl_Position=projectionMatrix*v;}`,
  fragmentShader:`uniform float o;varying float f;varying vec2 q;void main(){`+(pet?`if(length(q*vec2(28.,40.))>1.)discard;gl_FragColor=vec4(vec3(1.,.58,.04),o*f);`:`float e=1.-abs(q.y)/.31;gl_FragColor=vec4(vec3(.85,.72,.55)*o*f*e*.27,1.);`)+`}`});const o=new T.Mesh(g,m);o.frustumCulled=false;o.renderOrder=5;S.add(o);return m}
const chuva=part(5200,0),petal=part(260,1);
const gotas=(()=>{const g=new T.InstancedBufferGeometry(),b=new T.RingGeometry(.6,1,18);b.rotateX(-Math.PI/2);g.index=b.index;g.attributes.position=b.attributes.position;const n=700,a=new Float32Array(n*4);for(let i=0;i<a.length;i++)a[i]=rn();g.setAttribute('a',new T.InstancedBufferAttribute(a,4));g.instanceCount=n;const m=new T.ShaderMaterial({transparent:true,depthWrite:false,blending:T.AdditiveBlending,uniforms:{t:{value:0},o:{value:0}},vertexShader:`attribute vec4 a;uniform float t;varying float f;void main(){float c=t*2.6+a.w,q=fract(c),i=floor(c);vec2 r=fract(a.xy+i*vec2(.754,.569));vec3 p=vec3((r.x-.5)*14.,.02,r.y*26.-18.+(q-.5)*${V}./2.6)+position*(.008+q*.06);f=(1.-q);gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,fragmentShader:'uniform float o;varying float f;void main(){gl_FragColor=vec4(vec3(.9,.72,.5)*f*o*.4,1.);}'});const o=new T.Mesh(g,m);o.frustumCulled=false;S.add(o);return m})();
// ---------- luz volumétrica ----------
const cones=[];const cone=(p,x,y,z,L,r,rx,c,f)=>{const g=new T.CylinderGeometry(.09,r,L,40,24,true);g.translate(0,-L/2,0);const m=new T.ShaderMaterial({transparent:true,depthWrite:false,side:T.DoubleSide,blending:T.AdditiveBlending,uniforms:{o:{value:0},t:{value:0},c:{value:new T.Color(c)}},vertexShader:'varying vec3 N,E,P;varying float d;void main(){d=-position.y/'+L.toFixed(1)+';N=normalize(normalMatrix*normal);vec4 w=modelMatrix*vec4(position,1.);P=w.xyz;vec4 v=viewMatrix*w;E=normalize(-v.xyz);gl_Position=projectionMatrix*v;}',
  fragmentShader:'varying vec3 N,E,P;varying float d;uniform float o,t;uniform vec3 c;float h(vec3 p){return .5+.5*sin(p.x*2.1+sin(p.y*3.+t)+p.z*1.3+t*2.)*sin(p.y*2.7-p.z*.9+t*1.4);}void main(){float e=pow(abs(dot(normalize(N),normalize(E))),2.2);gl_FragColor=vec4(c*o*e*pow(1.-d,1.7)*(.65+.35*h(P))*smoothstep(0.,.03,d+.02),1.);}'});const o=new T.Mesh(g,m);o.position.set(x,y,z);o.rotation.x=rx;o.renderOrder=4;p.add(o);cones.push([m,f])};
for(const s of[-1,1])cone(S,s*.56,.64,-2.3,13,2.3,Math.PI/2-.0,'#ffd08a',.5);
BL.forEach(g=>{for(const s of[-1,1])for(const z of[-10,10])cone(g,s*6.5,5.9,z,5.9,2.3,0,'#ffb45a',.32)});
// ---------- pós ----------
const rt=()=>new T.WebGLRenderTarget(W,H,{type:T.HalfFloatType}),A=new T.WebGLRenderTarget(W,H,{type:T.HalfFloatType,samples:4,depthTexture:new T.DepthTexture(W,H)}),B=rt(),bloom=new UnrealBloomPass(new T.Vector2(W/2,H/2),0,.6,1.5);
const vs='varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}';
const blur=new FullScreenQuad(new T.ShaderMaterial({uniforms:{tA:{value:A.texture},tD:{value:A.depthTexture},iv:{value:new T.Matrix4()},vp:{value:new T.Matrix4()},m:{value:0}},vertexShader:vs,fragmentShader:`varying vec2 u;uniform sampler2D tA,tD;uniform mat4 iv,vp;uniform float m;
 vec3 wp(vec2 q){vec4 p=iv*vec4(vec3(q,texture2D(tD,q).r)*2.-1.,1.);return p.xyz/p.w;}bool car(vec3 p){return abs(p.x)<1.12&&p.y>.035&&p.y<1.75&&abs(p.z)<2.55;}
 void main(){vec3 c=texture2D(tA,u).rgb;vec3 p=wp(u);if(m<=0.||car(p)){gl_FragColor=vec4(c,1.);return;}vec4 q=vp*vec4(p-vec3(0.,0.,m),1.);vec2 d=(q.xy/q.w*.5+.5-u);if(q.w<.1)d=vec2(0.);float l=length(d);d*=min(1.,.16/max(l,1e-5));float j=fract(sin(dot(u,vec2(12.9898,78.233)))*43758.5453);vec3 s=c;float w=1.;for(int i=0;i<14;i++){vec2 k=u+d*((float(i)+j)/14.-.5);if(k.x<0.||k.x>1.||k.y<0.||k.y>1.||car(wp(k)))continue;s+=min(texture2D(tA,k).rgb,vec3(12.));w++;}gl_FragColor=vec4(s/w,1.);}`}));
const fin=new FullScreenQuad(new T.ShaderMaterial({uniforms:{t:{value:B.texture},g:{value:0},s:{value:0}},vertexShader:vs,fragmentShader:`varying vec2 u;uniform sampler2D t;uniform float g,s;vec3 aces(vec3 x){return clamp(x*(2.51*x+.03)/(x*(2.43*x+.59)+.14),0.,1.);}
 void main(){vec3 c=max(texture2D(t,u).rgb,0.);vec3 a=clamp(c*.8,0.,1.),m=vec3(max(max(c.r,c.g),max(c.b,1e-4))),b=mix(aces(c*1.05),aces(m*1.05)*c/m,.55);b=mix(b,b*b*(3.-2.*b),.35);c=mix(a,b,g);c*=1.-g*.42*pow(length((u-.5)*vec2(1.,1.1))*1.35,3.);c=mix(c*12.92,1.055*pow(max(c,1e-5),vec3(1./2.4))-.055,step(.0031308,c));c+=(fract(sin(dot(u+s,vec2(12.9898,78.233)))*43758.5453)-.5)*.035*g;gl_FragColor=vec4(c,1.);}`}));
// ---------- estado: k[1..12] liga cada item ----------
const NI=12;
function aplica(k,t,cor=1){const [,pbr,nor,alf,som,ibl,emi,ref,par,ver,vol,hdr]=k,noite=emi;
  for(const m of MATS){const u=m.userData;m.color.copy(u.base).lerp(u.fim,pbr);m.roughness=mix(.62,u.r,pbr);m.metalness=u.m*pbr;m.normalScale?.set(u.n*nor,u.n*nor);m.clearcoat=u.cc*ver;m.clearcoatRoughness=.04;m.emissiveIntensity=u.e?u.e*emi*(1+1.1*hdr):0;m.envMapIntensity=u.env}
  M.pint.color.lerp(new T.Color('#ffa800'),ver*.6);M.pint.roughness=mix(M.pint.roughness,.34,ver);M.pint.envMapIntensity=1+.7*ver;M.lant.emissiveIntensity*=2.6;M.farol.emissiveIntensity*=3.2;M.lamp.emissiveIntensity*=3;MF.alphaTest=alf>.5?.5:0;
  MR.roughness=mix(MR.roughness,.55,ref);
  S.environment=ibl>.5?envB:pbr>0?envA:null;S.environmentIntensity=ibl>.5?mix(1.1,1.15,noite):.55*pbr;hemi.intensity=mix(mix(2.3,1.5,pbr),mix(.5,.28,noite),ibl);hemi.color.set('#ffffff').lerp(new T.Color('#ffcf9a'),ibl);
  sun.castShadow=som>.02;sun.shadow.intensity=som;sun.intensity=mix(1.5,mix(4.2,1.5,noite),ibl);sun.color.set('#ffffff').lerp(new T.Color('#ff9d4a'),ibl);
  sky.material.uniforms.k.value=ibl;sky.material.uniforms.n.value=noite;S.fog.color.set('#8d959c').lerp(new T.Color('#b5602a').lerp(new T.Color('#2b1a22'),noite*.9),ibl);S.fog.near=mix(30,14,ibl);
  spot.forEach(l=>l.intensity=95*emi);red.intensity=.9*emi;U.uW.value=ref;chuva.uniforms.o.value=gotas.uniforms.o.value=par;petal.uniforms.o.value=par;cones.forEach(([m,f])=>{m.uniforms.o.value=vol*f;m.uniforms.t.value=t});bloom.strength=.30*hdr;fin.material.uniforms.g.value=ibl}
// órbita: [ângulo em graus, raio, altura, alvo x,y,z, fov]
const KF=[[20,7.6,2.1,0,.9,-1,46],[24,4.3,2.0,0,.85,.35,46],[-22,5.6,.62,-.7,.35,-4,50],[-8,7.4,1.5,3.4,3.3,-6,54],[34,8.2,4.4,0,.2,-.3,46],[8,7.8,1.7,.5,1.9,-6,54],[-14,7.4,1.5,.4,1.9,-6,56],[-6,6.6,.5,0,1.05,-5,54],[14,6.9,1.7,.2,1.35,-4,52],[38,5.6,2.0,.15,.72,.55,46],[152,8.6,1.05,0,.95,-1.3,48],[196,7.9,.9,0,1.05,-1.3,48],[356,6.6,1.35,0,1.3,-6,56],[376,7.3,1.75,0,1.15,-2,50],[380,8.6,2.2,0,1.1,-2,50]];
function camera(t){const [n,,tl,d]=cena(t),k=io(cl(tl/(n>=9&&n<=12?1.15:.8))),a=KF[Math.max(0,n-1)],b=KF[n],v=b.map((q,i)=>mix(n?a[i]+(i===0?3:0):q,q+(i===0?3*(tl/d):0),k)),an=v[0]*Math.PI/180;
  cam.fov=v[6];cam.position.set(Math.sin(an)*v[1],v[2]+Math.sin(t*2.1)*.012,Math.cos(an)*v[1]);cam.lookAt(v[3],v[4],v[5]);cam.updateProjectionMatrix();cam.updateMatrixWorld()}
const bias=new T.Matrix4().set(.5,0,0,.5,0,.5,0,.5,0,0,.5,.5,0,0,0,1);
function render3d(t,k){const D=V*t;aplica(k,t);camera(t);
  BL.forEach((g,i)=>g.position.z=((i*CH+D)%(N*CH))-N*CH+70);asf.offset.y=D/20;nA.offset.y=D/3;U.uD.value=D;RODAS.forEach(w=>w.rotation.x=-D/.36);C1.position.y=Math.sin(t*9)*.006;
  TR[0].position.set(-5,0,((D*.42)%70)-58);TR[1].position.set(5,0,((D*.3+30)%80)-62);
  for(const m of[chuva,petal,gotas])m.uniforms.t.value=t;fin.material.uniforms.s.value=t%7;
  if(k[7]>0){road.visible=false;refl.onBeforeRender(R,S,cam);road.visible=true;const rc=refl.camera;U.mR.value.copy(bias).multiply(rc.projectionMatrix).multiply(rc.matrixWorldInverse)}
  R.setRenderTarget(A);R.clear();R.render(S,cam);
  const u=blur.material.uniforms,vp=new T.Matrix4().multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse);u.vp.value.copy(vp);u.iv.value.copy(vp).invert();u.m.value=k[12]*V/30*1.9;R.setRenderTarget(B);blur.render(R);
  if(k[11]>0)bloom.render(R,null,B,0,false);R.setRenderTarget(null);fin.render(R)}
// ---------- textos ----------
const IT=[,['Materiais PBR','plástico vira cromo e couro'],['Mapa de normais','relevo sem polígono novo'],['Mapa alfa','o quadrado vira flor de ipê'],['Mapa de sombras','o carro encosta no chão'],['Luz baseada em imagem','o céu ilumina a cena'],['Materiais emissivos','a cidade acende'],['Reflexo planar','o chão vira espelho'],['Partículas na GPU','chuva e pétalas'],['Camada de verniz','a pintura ganha brilho'],['Luz volumétrica','o farol aparece no ar'],['Brilho HDR','a luz vaza na lente'],['Desfoque de movimento','agora parece cinema']];
const a2=document.getElementById('a').getContext('2d'),c3=document.getElementById('c'),SV=document.getElementById('s');
const cantos=`<path d="M60 236V190H106M974 190H1020V236M1020 1454V1500H974M106 1500H60V1454" fill="none" stroke="${C}" stroke-width="7"/>`;
const somb=`<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b0906" stop-opacity=".82"/><stop offset="1" stop-color="#0b0906" stop-opacity="0"/></linearGradient></defs><rect width="1080" height="640" fill="url(#g)"/>`;
window.estado=(n,tl)=>{const k=Array(NI+1).fill(0);for(let i=1;i<=NI;i++)k[i]=n>i?1:n===i?io(cl((tl-.12)/.55)):0;return k};
window.draw=t=>{const [n,a,tl,d]=cena(t);a2.clearRect(0,0,1080,1920);let s=somb+cantos,w=0;const cheio=Array(NI+1).fill(1);
  if(n<=NI)render3d(t,estado(n,tl));
  else if(n===NI+1){w=1080*(tl<1?mix(1,.42,io(cl(tl/.9))):tl<2.1?mix(.42,.74,io(cl((tl-1)/1))):mix(.74,.06,io(cl((tl-2.1)/1.3))));render3d(t,Array(NI+1).fill(0));a2.save();a2.beginPath();a2.rect(0,0,w,1920);a2.clip();a2.drawImage(c3,0,0,1080,1920);a2.restore();render3d(t,cheio);s+=`<rect x="${w-4}" width="8" height="1920" fill="${PAPER}"/><circle cx="${w}" cy="1000" r="34" fill="${PAPER}"/><path d="M${w-8} 986L${w-22} 1000L${w-8} 1014M${w+8} 986L${w+22} 1000L${w+8} 1014" stroke="${INK}" stroke-width="6" fill="none"/>`}
  else{render3d(t,cheio);s+=`<rect width="1080" height="1920" fill="${INK}" opacity="${.78*cl(tl/.4)}"/>`}
  if(n===0)s+=title(t,-1,[['Só código.'],['Faltam 12 itens.',C]],126,410)+mono(t,a+.3,'> ainda é massinha',470).replace(MUTED,PAPER).replace('font-size="36"','font-size="42"');
  else if(n<=NI){const [x,y]=IT[n];s+=`<g transform="translate(60 222)"><rect width="118" height="74" rx="8" fill="${C}"/>${txt(59,56,String(n).padStart(2,'0'),56,INK,'h','middle')}</g>`+title(t,a+.02,[[x]],112,400)+mono(t,a+.2,'> '+y,462).replace('font-size="36"','font-size="42"').replace(MUTED,PAPER)}
  else if(n===NI+1)s+=title(t,a+.02,[['Qual mudou'],['mais?',C]],140,430)+(w>300?txt(90,1460,'antes',44,PAPER):'')+(w<760?txt(990,1460,'depois',44,C,'mb','end'):'');
  if(n<=NI)for(let i=0;i<NI;i++)s+=`<rect x="${60+i*80.6}" y="1530" width="72" height="14" rx="4" fill="${i<n?C:'#3a2e1c'}"/>`;
  SV.innerHTML=s+(n===NI+2?endcard(t,a,[['Qual item'],['mudou mais?',C]],'> comenta o número'):'')};
window.pronto=1;
