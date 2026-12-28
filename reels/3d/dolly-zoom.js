// Dolly zoom de verdade: a câmera anda no corredor e a lente abre na mesma proporção. O rosto fica do mesmo tamanho; o fundo não.
import {pessoa,camera,peca,papel,metal,acesa,COR} from './modelos.js';import {T,R,W,H,filma,poe,legenda,escuro,rn} from './base3d.js';
const S=new T.Scene();S.background=new T.Color('#140c04');S.fog=new T.Fog('#3a2208',60,330);
const P=pessoa('ele');P.br.forEach(b=>{b.o.rotation.z=.07});S.add(P);
const Y0=-8.98,LX=8.2,TETO=8.5,FIM=-84,INI=60,L=INI-FIM,M=c=>papel(c,{esc:.35});
const add=(g,m,x,y,z,sh=1)=>{const o=new T.Mesh(g,m);o.position.set(x,y,z);o.receiveShadow=true;o.castShadow=!!sh;S.add(o);return o};
// corredor: piso xadrez, rodapé, portas iguais, painéis de luz
{const zc=(INI+FIM)/2,q=4.1,a=[],b=[];for(let i=0;i<4;i++)for(let k=0;k<L/q;k++)((i+k)%2?a:b).push([-LX+q*(i+.5),Y0,INI-q*(k+.5)]);
 const pl=new T.BoxGeometry(q-.05,.3,q-.05),I=(g,m,P,sh)=>{const n=new T.InstancedMesh(g,m,P.length),x=new T.Matrix4();P.forEach((p,i)=>n.setMatrixAt(i,x.makeTranslation(...p)));n.receiveShadow=true;n.castShadow=!!sh;n.frustumCulled=false;S.add(n);return n};
 I(pl,M('#c98a1c'),a.map(p=>[p[0],Y0-.15,p[2]]));I(pl,M('#3a2408'),b.map(p=>[p[0],Y0-.15,p[2]]));
 add(new T.BoxGeometry(.6,TETO-Y0,L),M('#8a5a14'),-LX-.3,(TETO+Y0)/2,zc,0);add(new T.BoxGeometry(.6,TETO-Y0,L),M('#8a5a14'),LX+.3,(TETO+Y0)/2,zc,0);add(new T.BoxGeometry(LX*2,.6,L),M('#4d3003'),0,TETO+.3,zc,0);
 for(const s of[-1,1]){add(new T.BoxGeometry(.3,1.2,L),M(COR.tinta),s*(LX-.1),Y0+.6,zc,0);add(new T.BoxGeometry(.25,.35,L),M(COR.ambar),s*(LX-.08),1.6,zc,0)}
 const Z=[];for(let z=INI-7;z>FIM+3;z-=12)Z.push(z);const dois=f=>[-1,1].flatMap(s=>Z.map(z=>f(s,z)));
 I(peca([['a',[[-.35,-6.9,-2.75],[-.35,6.9,-2.75],[-.35,-6.9,2.75],[-.35,6.9,2.75],[.35,-6.9,-2.6],[.35,6.75,-2.6],[.35,-6.9,2.6],[.35,6.75,2.6]]]],{h:.12,r:.03}),M(COR.tinta),dois((s,z)=>[s*(LX-.05),Y0+6.9,z]));
 I(peca([['a',[[-.4,-6.2,-2.1],[-.4,6.2,-2.1],[-.4,-6.2,2.1],[-.4,6.2,2.1],[.4,-6.2,-2.0],[.4,6.1,-2.0],[.4,-6.2,2.0],[.4,6.1,2.0]]]],{h:.12,r:.03}),M('#d8c69c'),dois((s,z)=>[s*(LX-.22),Y0+6.2,z]));
 I(new T.SphereGeometry(.24,14,10),M(COR.ambar),dois((s,z)=>[s*(LX-.85),Y0+6,z+1.5]));
 const LZ=[];for(let z=INI-7;z>FIM+3;z-=12)LZ.push([0,TETO-.08,z+6]);I(new T.BoxGeometry(5.2,.3,3.4),acesa('#ffe2ae',2.4),LZ);I(new T.BoxGeometry(5.8,.22,4),M(COR.tinta),LZ);
 // porta do fundo, acesa
 add(new T.BoxGeometry(LX*2,TETO-Y0,.6),M('#7a4b00'),0,(TETO+Y0)/2,FIM,0);add(new T.BoxGeometry(8.4,14.6,.5),M(COR.tinta),0,Y0+7.3,FIM+.4,0);add(new T.BoxGeometry(7,13.6,.5),acesa('#ff9d1a',1.7),0,Y0+6.8,FIM+.6,0);add(new T.BoxGeometry(.25,13.6,.6),M(COR.tinta),0,Y0+6.8,FIM+.7,0);add(new T.BoxGeometry(5,1.6,.4),acesa('#ff5a1a',1.4),0,Y0+16,FIM+.5,0)}
S.add(new T.HemisphereLight('#ffe0b0','#8a5210',1.15));const k=new T.SpotLight('#fff0d8',900,60,.5,.8,1.7);k.position.set(-7,7.5,15);k.target.position.set(0,-1.5,0);k.castShadow=true;k.shadow.mapSize.set(2048,2048);k.shadow.bias=-.0004;k.shadow.normalBias=.03;k.shadow.radius=4;S.add(k,k.target);
const rim=new T.DirectionalLight('#ffb040',1.5);rim.position.set(5,7,-9);S.add(rim);for(const z of[-14,-38,-62]){const p=new T.PointLight('#ffcf90',160,34,1.6);p.position.set(0,6,z);S.add(p)}
const cam=new T.PerspectiveCamera(30,9/16,.15,260),FOCO=.75,CY=.36,ALT=9.9; // ALT = altura visível no plano do rosto
function lente(d,alt,mov=0){cam.position.set(0,CY,FOCO+d);cam.rotation.set(0,0,0);cam.fov=2*Math.atan(alt/2/d)*180/Math.PI;cam.updateProjectionMatrix();cam.projectionMatrix.elements[9]=-.03;cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert()}
const LONGE=44,PERTO=3.5,geo=(a,b,k)=>a*Math.pow(b/a,k);
// ---------- vista de cima (em metros) ----------
const V=new T.Scene();V.background=new T.Color('#4d3003');V.add(new T.HemisphereLight('#ffe8c8','#7a4b10',1.3));{const l=new T.DirectionalLight('#fff0da',2.4);l.position.set(-5,9,4);l.castShadow=true;l.shadow.mapSize.set(2048,2048);l.shadow.camera.left=l.shadow.camera.bottom=-6;l.shadow.camera.right=l.shadow.camera.top=6;l.shadow.normalBias=.015;V.add(l)}
const vadd=(g,m,x=0,y=0,z=0)=>{const o=new T.Mesh(g,m);o.position.set(x,y,z);o.castShadow=o.receiveShadow=true;V.add(o);return o};vadd(new T.PlaneGeometry(40,40).rotateX(-Math.PI/2),M('#7a4b00'));
const P2=pessoa('ele');{const g=new T.Group();g.add(P2);P2.position.y=8.98;g.scale.setScalar(.1675);V.add(g)}const CM=camera();CM.rotation.y=Math.PI;V.add(CM);for(const x of[-.28,.28])vadd(new T.BoxGeometry(.06,.04,5),M(COR.tinta),x,.02,3.2);
const FZ=-1.8,BL=[],apag=M('#2a1a06'),acs=new T.MeshStandardMaterial({color:'#ffb000',emissive:'#ff9a00',emissiveIntensity:.55,roughness:.8});{const g=peca([['s',[[.19,0,.10],[.19,0,-.1],[.19,1.3,.1],[.19,1.3,-.1]]]],{h:.03,r:.01});for(let i=-5;i<=5;i++)BL.push([i*.44,vadd(g,apag,i*.44,0,FZ)])}
const cone=new T.Mesh(new T.BufferGeometry(),new T.MeshBasicMaterial({color:'#efe6d2',transparent:true,opacity:.26,side:2,depthWrite:false}));V.add(cone);const bordas=[0,1].map(()=>vadd(new T.BoxGeometry(.035,.02,1),new T.MeshBasicMaterial({color:'#efe6d2'})));
const vc=new T.PerspectiveCamera(30,9/16,.1,60);vc.position.set(0,16.6,7.4);vc.lookAt(0,0,.16);vc.updateMatrixWorld();
function cima(k){const z=mix(2.95,1.3,k),h=.42,sx=(z-FZ)/z*h,z0=z-.62;CM.position.set(0,0,z);const q=y=>[0,y,z0,sx,y,FZ,-sx,y,FZ];cone.geometry.setAttribute('position',new T.Float32BufferAttribute(q(.05),3));cone.geometry.attributes.position.needsUpdate=true;cone.geometry.computeBoundingSphere();
  bordas.forEach((b,i)=>{const s=i?-1:1,l=Math.hypot(sx,z0-FZ);b.scale.z=l;b.position.set(s*sx/2,.06,(z0+FZ)/2);b.rotation.y=-s*Math.atan2(sx,z0-FZ)});let n=0;BL.forEach(([x,o])=>{const on=Math.abs(x)<sx-.05;o.material=on?acs:apag;n+=on});return n}
const etiq=(x,y,z,s,c,dx=0,dy=0)=>{const v=new T.Vector3(x,y,z).project(vc),X=(v.x+1)*540+dx,Y=(1-v.y)*960+dy;return `<rect x="${X-14}" y="${Y-40}" width="${s.length*25+28}" height="56" rx="8" fill="${INK}" opacity=".82"/>`+txt(X,Y,s,40,c)};
function sliders(cam,zoom){const row=(y,n,k,a,b)=>txt(60,y+12,n,38,PAPER)+`<rect x="236" y="${y-6}" width="500" height="12" rx="6" fill="${PAPER}" opacity=".28"/><rect x="236" y="${y-6}" width="${500*k}" height="12" rx="6" fill="${C}"/><rect x="${221+500*k}" y="${y-25}" width="30" height="50" rx="6" fill="${C}"/>`+txt(776,y+12,k<.5?a:b,38,PAPER);return `<rect x="0" y="1524" width="1080" height="190" fill="${INK}" opacity=".78"/>`+row(1575,'CÂMERA',cam,'longe','perto')+row(1661,'ZOOM',zoom,'fechado','aberto')}
window.draw=t=>{const [n,a,tl]=cena(t);let s='',b='',cena2=0;P.pisca(t+.5);P.olha(0,0);P.position.y=Math.sin(t*2.2)*.012;P.expr0??=(P.expr('neutro'),1);
  const dz=(k,al=ALT)=>{lente(geo(LONGE,PERTO,k),al);b=sliders(k,k)},su=k=>P.sobr.forEach(o=>{o.position.y=.30+.10*k});su(0);
  if(n===0){dz(io(p(tl,.25,2.7)));su(p(tl,1,.6));s=title(t,-1,[['Ele não se mexeu.'],['O mundo sim.',C]],118,430)}
  if(n===1){dz(1-io(p(tl,.3,2.7)));const o=cl(tl*5);s=title(t,a+.05,[['Olha o rosto:'],['mesmo tamanho.',C]],122,430);const Y=v=>960*(1-(v-CY)/(ALT/2)+.0)-29,g=(y,l)=>`<path d="M60 ${y}H1020" stroke="${PAPER}" stroke-width="6" stroke-dasharray="18 12" opacity="${o}"/>`;s+=g(Y(2.02))+g(Y(-1.15))}
  if(n===2){const k=io(p(tl,.7,2)),d=geo(20,7.5,k);lente(d,ALT*1.55*d/20);b=sliders(k,0);s=title(t,a+.05,[['Câmera perto:'],['ele cresce.',C]],126,430)}
  if(n===3){const k=io(p(tl,.6,1.9)),h=ALT*1.55*7.5/20;lente(7.5,geo(h,h*20/7.5,k));b=sliders(1,k);s=title(t,a+.05,[['Zoom abre:'],['ele diminui.',C]],126,430)}
  if(n===4){dz(tl<2.2?io(p(tl,.35,1.75)):1-io(p(tl,2.3,1.5)));s=title(t,a+.05,[['Os dois juntos:'],['só o fundo muda.',C]],120,430)}
  if(n===5){const k=io(p(tl,.7,2.3)),q=cima(k);cena2=1;b=sliders(k,k);s=title(t,a+.05,[['Lente aberta'],['mostra mais fundo.',C]],110,430)+etiq(.45,0,CM.position.z,'câmera',PAPER)+etiq(.45,0,0,'ele',C)+etiq(-2.2,0,FZ+.45,'fundo',C)}
  if(n===6){dz(io(p(tl,.4,3)));su(.8*p(tl,1.4,.6));s=title(t,a+.05,[['Dolly zoom',C]],170,380)+legenda(t,a+.4,'> Um Corpo que Cai (1958) · Tubarão (1975)',450).replace('font-size="40"','font-size="37"')}
  if(n===7){dz(.5+.45*Math.sin(t*1.1));b='';s=escuro(.76*cl(tl/.4))+endcard(t,a,[['Vai andando'],['e abrindo'],['o zoom.',C]],'> salva pra testar no celular')}
  R.shadowMap.needsUpdate=true;if(cena2)filma(V,vc,t,.05,.95);else filma(S,cam,t,.12,.95);poe(b+s)};
window.pronto=1;
