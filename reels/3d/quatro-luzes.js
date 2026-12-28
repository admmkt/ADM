// O mesmo rosto 3D, parado. Só um refletor com sombra real anda em volta dele.
import {pessoa,refletor,celular} from './modelos.js';import {T,R,W,H,feixe,filma,tex,cv,normais,rn,a2,tela,poe,legenda,escuro} from './base3d.js';
const S=new T.Scene(),cam=new T.PerspectiveCamera(34,9/16,.1,100);S.background=new T.Color('#050403');
const P=pessoa();S.add(P);
const nP=normais(cv(256,256,(x,w,h)=>{x.fillStyle='#888';x.fillRect(0,0,w,h);for(let i=0;i<2600;i++){const v=90+rn()*90|0;x.fillStyle=`rgb(${v},${v},${v})`;x.beginPath();x.arc(rn()*w,rn()*h,2+rn()*7,0,7);x.fill()}}),1);
const par=new T.Mesh(new T.PlaneGeometry(40,30),new T.MeshStandardMaterial({color:'#7a4a10',roughness:.95,normalMap:tex(nP,0,10,8)}));par.position.z=-5.5;par.receiveShadow=true;S.add(par);
const fill=new T.HemisphereLight('#ffc890','#402008',.05),rim=new T.DirectionalLight('#ff9a3c',.16);rim.position.set(3,2.5,-4);S.add(fill,rim);
const luz=new T.SpotLight('#ffe3bd',0,40,.62,.55,1.6);luz.castShadow=true;luz.shadow.mapSize.set(2048,2048);luz.shadow.bias=-.0004;luz.shadow.normalBias=.022;luz.shadow.radius=3;luz.shadow.camera.near=.6;luz.shadow.camera.far=22;S.add(luz,luz.target);
const lampada=refletor(0),cel=celular();lampada.scale.setScalar(2.1);cel.scale.setScalar(1.9);S.add(lampada,cel);for(const g of[lampada,cel])g.traverse(o=>{o.castShadow=false});
const fx=feixe(1.9,.21,.80,'#ffcf90');fx.position.z=.1;lampada.add(fx);const fc=feixe(1.7,.02,.68,'#fff0d8');fc.position.set(-.03,.27,.05);cel.add(fc);
// posição da luz e quanto ela ilumina
const LUZ={frente:[.5,1.1,9.6,135],lado:[-4.3,.7,.75,46],baixo:[0,-4.1,3.3,62],cima:[.3,4.9,2.5,46]},ORD=['frente','lado','baixo','cima'];
const orb=(w,z=1.5,r=4.2)=>[Math.sin(w)*r*.72,Math.cos(w)*r+.4,z,42];
function monta(q,mode,t){const [x,y,z,i]=q;for(const g of[lampada,cel]){g.position.set(x,y,z);g.lookAt(0,.3,.45)}lampada.visible=mode===0&&z<6;cel.visible=mode===1;luz.position.set(x,y,z);const d=new T.Vector3(0,.3,.45).sub(luz.position).normalize();luz.position.addScaledVector(d,mode?.15:.3);luz.target.position.set(0,.3,.45);luz.angle=z>6?.36:mode?.7:.66;luz.intensity=i*(mode?.8:1);luz.color.set(mode?'#fff3e0':'#ffe3bd');fx.material.uniforms.o.value=.30;fc.material.uniforms.o.value=.34;fx.material.uniforms.t.value=fc.material.uniforms.t.value=t}
const mira=(an,r=11.6,y=.5,ty=.02)=>{an*=Math.PI/180;cam.position.set(Math.sin(an)*r,y,Math.cos(an)*r);cam.lookAt(0,ty,0);cam.updateProjectionMatrix()};
const misto=(a,b,k)=>{const A=LUZ[a],B=LUZ[b],v=A.map((q,i)=>mix(q,B[i],k)),s=1+.35*Math.sin(k*Math.PI);if(A[2]<6&&B[2]<6){v[0]*=s;v[1]*=s}return v};
const btns=on=>ORD.map((s,i)=>`<rect x="${60+i*243}" y="1530" width="231" height="84" rx="10" fill="${on===s?C:CARD}" stroke="${LINE}" stroke-width="2"/>${txt(175+i*243,1585,s,40,on===s?INK:PAPER,'mb','middle')}`).join('');
window.draw=t=>{const [n,a,tl,d]=cena(t);let s='',b='';a2.clearRect(0,0,1080,1920);P.pisca(t+.6);P.olha(0,0);const base=k=>{fill.intensity=k};base(.05);
  const pos=(q,ant,ls,an)=>{const k=io(cl((tl-.02)/.5));monta(misto(ant,q,k),0,t);mira(mix(an[0],an[1],tl/d),11.6-.7*tl/d);s=title(t,a+.05,ls,130,430);b=btns(q);filma(S,cam,t,.16)};
  if(n===0){const w=tl*2.05-1.2;monta(orb(w),0,t);mira(-6+tl*3);filma(S,cam,t,.16);const q=((w/(Math.PI/2))%4+4)%4;b=btns(q<.5||q>3.5?'cima':q>1.5&&q<2.5?'baixo':'lado');s=title(t,-1,[['Herói ou vilão?'],['Depende da luz.',C]],124,430)}
  if(n===1)pos('frente','cima',[['Luz de frente:'],['confiável.',C]],[8,-4]);
  if(n===2)pos('lado','frente',[['Luz de lado:'],['esconde algo.',C]],[-6,14]);
  if(n===3)pos('baixo','lado',[['Luz de baixo:'],['vilão.',C]],[8,-6]);
  if(n===4){pos('cima','baixo',[['Luz de cima:'],['mistério.',C]],[-8,6]);s+=legenda(t,a+.5,'> O Poderoso Chefão (1972)',492)}
  if(n===5){ORD.forEach((q,i)=>{const e=out(cl((tl-.05-i*.16)/.25));if(e<=0)return;monta(LUZ[q],0,t);lampada.visible=false;fx.visible=false;mira(0,11.6);filma(S,cam,t,.2);const x=(i%2)*546,y=520+(i>>1)*500;a2.globalAlpha=e;a2.drawImage(tela,W*.03,H*.205,W*.94,W*.94*494/534,x,y,534,494);a2.globalAlpha=1;s+=`<g opacity="${e}"><rect x="${x}" y="${y+424}" width="190" height="70" fill="${INK}"/>${txt(x+20,y+473,q,42,C)}</g>`});R.setRenderTarget(null);R.setClearColor('#0b0906');R.clear();s=title(t,a+.05,[['O rosto é'],['o mesmo.',C]],150,430)+s;b=''}
  if(n===6){const on=tl>.4,w=-.95+Math.max(0,tl-.4)*1.42;if(on){monta(orb(w,2.1,3.7),1,t);base(.035)}else{monta(LUZ.frente,0,t)}mira(-5+tl*2.6);filma(S,cam,t,on?.16:.12,1);b=txt(60,1585,'&gt; quarto escuro + lanterna do celular',40,PAPER,'m');s=title(t,a+.05,[['Apaga tudo.'],['Usa a lanterna.',C]],130,430)}
  if(n===7){monta(orb(t*1.1),0,t);mira(0);filma(S,cam,t,.25);s=escuro(.74*cl(tl/.4))+endcard(t,a,[['Herói ou vilão?'],['Você escolhe.',C]],'> salva e testa com a lanterna')}
  fx.visible=true;poe(s+b)};
window.pronto=1;
