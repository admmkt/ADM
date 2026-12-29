// Elenco e objetos da Pires Film em 3D. Direção: "papel entalhado" — poucos planos, quina macia, fibra de papel, uma trilha âmbar por peça.
import {T,malha,ell,cap,un,sub,normais,cv,tex,rn} from './base3d.js';
import {ConvexHull} from 'three/addons/math/ConvexHull.js';
const L=Math.hypot,Pi=Math.PI;
export const COR={tinta:'#15110c',papel:'#efe6d2',ambar:'#ffb000',mel:'#7a4b00',sombra:'#cdb98d',cobre:'#a34a12',musgo:'#57503a',metal:'#b9b2a4'};
// ---------- entalhe ----------
const casco=(P,m,r)=>{const V=(m==='s'?[...P,...P.map(([x,y,z])=>[-x,y,z])]:P).map(p=>new T.Vector3(...p)),h=new ConvexHull().setFromPoints(V),N=[];for(const f of h.faces){const q=[f.normal.x,f.normal.y,f.normal.z,f.constant];if(!N.some(n=>n[0]*q[0]+n[1]*q[1]+n[2]*q[2]>.9995&&Math.abs(n[3]-q[3])<.004))N.push(q)}
  const b=new T.Box3().setFromPoints(V);return{N,r,b,m,d(x,y,z,lim){if(m==='p')x=Math.abs(x);const bx=Math.max(b.min.x-x,x-b.max.x,0),by=Math.max(b.min.y-y,y-b.max.y,0),bz=Math.max(b.min.z-z,z-b.max.z,0);const o=L(bx,by,bz);if(o>lim)return o;let M=-9;const D=[];for(const n of N){const v=n[0]*x+n[1]*y+n[2]*z-n[3];D.push(v);if(v>M)M=v}let s=0;for(const v of D)if(v>M-4*r)s+=Math.exp((v-M)/r);return M+r*Math.log(s)}}};
// peça: lista de [modo, pontos, suavidade?]; modo s=simétrico p=par (um de cada lado) a=assimétrico; '-' na frente retira material. Função no lugar de pontos também vale.
export function peca(L0,{h=.028,r=.013,k=.025}={}){const O=L0.map(([m,P,q])=>{const neg=m[0]==='-',mo=m.replace('-','');return{neg,k:q??k,f:typeof P==='function'?{d:(x,y,z)=>P(mo==='p'?Math.abs(x):x,y,z)}:casco(P,mo,r)}});
  const f=(x,y,z)=>{let d=9;for(const o of O){if(o.neg)d=sub(d,o.f.d(x,y,z,9),o.k);else{const v=o.f.d(x,y,z,d+o.k);d=d>8?v:un(d,v,o.k)}}return d};
  const b=new T.Box3();for(const o of O)if(o.f.b){b.union(o.f.b);if(o.f.m==='p')b.union(new T.Box3(new T.Vector3(-o.f.b.max.x,o.f.b.min.y,o.f.b.min.z),new T.Vector3(-o.f.b.min.x,o.f.b.max.y,o.f.b.max.z)))}
  const e=h*3,g=malha(f,[b.min.x-e,b.min.y-e,b.min.z-e],[b.max.x+e,b.max.y+e,b.max.z+e],h);
  // fibra do papel projetada pelo eixo dominante
  const p=g.attributes.position,n=g.attributes.normal,u=g.attributes.uv;for(let i=0;i<p.count;i++){const X=Math.abs(n.getX(i)),Y=Math.abs(n.getY(i)),Z=Math.abs(n.getZ(i));u.setXY(i,X>Y&&X>Z?p.getZ(i):p.getX(i),Y>X&&Y>Z?p.getZ(i):p.getY(i))}g.f=f;return g}
const fibra=(()=>{rn(31);return normais(cv(512,512,(x,w,h)=>{x.fillStyle='#808080';x.fillRect(0,0,w,h);for(let i=0;i<5200;i++){const v=110+rn()*50|0,a=rn()*6.28,l=6+rn()*22,X=rn()*w,Y=rn()*h;x.strokeStyle=`rgba(${v},${v},${v},.55)`;x.lineWidth=.7+rn()*1.3;x.beginPath();x.moveTo(X,Y);x.quadraticCurveTo(X+Math.cos(a)*l*.5+rn()*6,Y+Math.sin(a)*l*.5,X+Math.cos(a)*l,Y+Math.sin(a)*l);x.stroke()}}),1.5)})();
export const papel=(c,o={})=>new T.MeshPhysicalMaterial({color:c,roughness:.82,sheen:.08,sheenRoughness:.7,sheenColor:c,normalMap:tex(fibra,0,o.esc||.7,o.esc||.7),normalScale:new T.Vector2(1,1),...(delete o.esc,o)});
const MAT={};const M=n=>MAT[n]??=papel(COR[n]);
export const metal=(c,r=.38)=>new T.MeshPhysicalMaterial({color:c,roughness:r,metalness:.75});
export const acesa=(c='#ffcf7a',i=4)=>new T.MeshStandardMaterial({color:'#000',emissive:c,emissiveIntensity:i});
const põe=(g,ge,m,x=0,y=0,z=0,rx=0,ry=0,rz=0)=>{const o=new T.Mesh(ge,typeof m==='string'?M(m):m);o.position.set(x,y,z);o.rotation.set(rx,ry,rz);o.castShadow=o.receiveShadow=true;g.add(o);return o};
// assinatura: trilha de circuito com nó na ponta, pousada na superfície
export function trilha(g,f,P,{dir=[0,0,1],r=.017,no=.045,m='ambar',de=3}={}){const D=new T.Vector3(...dir).normalize(),q=[];for(let i=0;i<P.length-1;i++){const a=new T.Vector3(...P[i]),b=new T.Vector3(...P[i+1]),n=Math.max(2,Math.ceil(a.distanceTo(b)/.05));for(let j=i?1:0;j<=n;j++){const p=a.clone().lerp(b,j/n).addScaledVector(D,de);let s=0;for(let t=0;t<90&&s<de*2;t++){const d=f(p.x,p.y,p.z);if(d<.002)break;p.addScaledVector(D,-d*.8);s+=d*.8}if(s<de*2)q.push(p)}}
  const c=new T.CurvePath();for(let i=0;i<q.length-1;i++)c.add(new T.LineCurve3(q[i],q[i+1]));põe(g,new T.TubeGeometry(c,q.length*2,r,8),m);if(no)põe(g,new T.SphereGeometry(no,18,14),m,...q[q.length-1].toArray())}
const cil=(r1,r2,h,n=8,b=0)=>{const g=b?new T.LatheGeometry([[0,-h/2],[r1-b,-h/2],[r1,-h/2+b],[r2,h/2-b],[r2-b,h/2],[0,h/2]].map(p=>new T.Vector2(...p)),n):new T.CylinderGeometry(r2,r1,h,n);const q=n<14?g.toNonIndexed():g;if(n<14)q.computeVertexNormals();return q};
// ---------- elenco ----------
export const ESC=1.24;const TIPO={
 ele:{jx:1,qy:0,nar:1,olho:.2,lab:.0,cab:'tinta',roupa:'ambar',gola:'tinta',calca:'tinta',sap:'papel',larg:1,sob:.075},
 ela:{jx:.86,qy:.07,nar:.72,olho:.225,lab:1,cab:'mel',roupa:'papel',gola:'ambar',calca:'mel',sap:'tinta',larg:.80,sob:.05},
 outro:{jx:1.06,qy:-.10,nar:1.18,olho:.165,lab:0,cab:'cobre',roupa:'musgo',gola:'musgo',calca:'tinta',sap:'mel',larg:1.12,sob:.115}};
const cache={};
function geos(tipo){if(cache[tipo])return cache[tipo];const q=TIPO[tipo],j=q.jx,y=q.qy,n=q.nar,G={};
  G.rosto=peca([
   ['s',[[.44,.92,.68],[.50,.22,.72],[.74,.22,.42],[.78,.5,-.1],[.70,.95,.1],[.4,1.12,.1],[.4,1.1,-.6],[.72,.5,-.7],[.4,.4,-.98],[.45,-.3,-.85],[.76,0,-.2]]],
   ['s',[[.77,-.02,.24],[.77*j,-.45,.04],[.62*j*j,-.86-y*-.6,.08],[.26*j,-1.13+y,.56],[.24*j,-1.13+y,.28],[.50,.2,.56],[.30*j,-.62,.74],[.24*j,-.98+y,.71],[.5*j,-.4,.6],[.6*j,-.5,-.5],[.5,.1,-.5]]],
   ['p',[[.25,-.20,.70],[.60,-.13,.56],[.765,-.08,.30],[.34*j,-.52,.76],[.60*j,-.48,.42],[.7,-.3,.1],[.3,-.3,.4]],.10],
   ['p',[[.10,.36,.80],[.10,.16,.77],[.62,.32,.64],[.64,.17,.58],[.12,.3,.5],[.6,.3,.3],[.36,.44,.76]],.07],
   ['-p',(X,Y,Z)=>ell(X,Y,Z,.38,-.005,.80,.25,.155,.2),.05],
   ['s',[[.075*n,.24,.76],[.10,.04,.83],[.075*n,-.36+(1-n)*.14,.80+.34*n],[.17*n,-.42,.74+.2*n],[.17*n,-.47,.72],[.06*n,-.47+(1-n)*.05,.76+.26*n],[.2*n,-.4,.66],[.1,.2,.5]],.05],
   ['s',[[.24*j,-1.0+y,.77],[.14,-.90+y,.76],[.26*j,-1.13+y,.66],[.2*j,-1.13+y,.4]],.12],
   ...(q.lab?[]:[['s',[[.23,-.725,.74],[.09,-.62,.80],[.03,-.70,.85],[.21,-.725,.6]]],['s',[[.17,-.775,.76],[.07,-.775,.825],[.12,-.86,.78],[.1,-.8,.6]]]]),
   ['p',[[.72,.16,.04],[.92,.20,-.08],[.95,-.14,-.08],[.82,-.38,.0],[.72,-.36,.06],[.74,.1,-.2],[.9,.16,-.17],[.86,-.2,-.17]]],
   ['-p',[[.86,.10,.02],[1.0,.12,-.04],[1.0,-.14,-.02],[.86,-.20,.05],[.90,.0,-.09]],.02],
   ['s',[[.33*j,-.6,.10],[.36*j,-.6,-.58],[.33*j,-1.75,.16],[.38*j,-1.75,-.50],[.2,-1.7,.34],[.02,-2.15,.44]],.05]]);
  if(tipo==='ele')G.cabelo=peca([
    ['s',[[.79,.42,.27],[.85,.62,-.2],[.87,.1,-.55],[.80,.9,.3],[.62,1.28,.2],[.6,1.3,-.5],[.46,-.45,-.95],[.5,.6,-1.14],[.78,.3,-.3],[.5,1.0,.72],[.5,.74,.75]]],
    ['a',[[-.68,.60,.62],[-.22,.72,.90],[.46,.78,.90],[.76,.62,.58],[-.64,1.18,.60],[-.32,1.44,.5],[.5,1.48,.54],[.82,1.2,.5],[.62,1.4,-.2],[-.5,1.36,-.2]]],
    ['a',[[-.05,.76,.90],[.40,.80,.93],[.62,.98,.86],[.55,1.40,.74],[.05,1.38,.72],[.2,1.0,.4],[.5,1.0,.4]]],
    ['p',[[.70,.6,.42],[.81,.6,.1],[.80,-.10,.18],[.765,-.04,.32],[.7,.5,.2]]]],{h:.021});
  if(tipo==='ela')G.cabelo=peca([
    ['s',[[.80,.42,.25],[.88,.55,-.2],[.89,.0,-.5],[.82,.9,.3],[.6,1.22,.2],[.6,1.24,-.5],[.44,-.55,-.92],[.5,.6,-1.16],[.78,.3,-.3],[.5,1.0,.70],[.5,.82,.74]]],
    ['a',[[-.30,1.0,.84],[-.36,.90,.80],[.74,.46,.62],[.84,.50,.36],[.60,1.16,.62],[-.2,1.32,.5],[.7,1.1,-.1],[-.2,1.32,-.2],[.3,.80,.86]]],
    ['a',[[-.16,1.04,.86],[-.30,.86,.84],[-.70,.40,.70],[-.92,.40,.34],[-.70,1.12,.58],[-.2,1.32,.4],[-.74,1.1,-.1],[-.3,.9,.4]]],
    ['p',[[.66,.62,.62],[.92,.60,.10],[.70,.5,.1],[.94,-.10,.12],[.92,-.10,.40],[.72,-.10,.46],[.72,-.1,.16],[.84,-.66,.34]]],
    ['a',[[.30,1.30,-.35],[-.30,1.05,-.45],[.48,1.40,-.50],[-.48,1.40,-.50],[.32,1.80,-.66],[-.32,1.80,-.66],[.46,1.30,-1.12],[-.46,1.30,-1.12],[.28,.95,-1.05],[-.28,.95,-1.05],[.0,1.55,-.25],[.0,1.58,-1.22]],.02]],{h:.021,r:.016});
  if(tipo==='outro')G.cabelo=peca([
    ['s',[[.79,.50,.22],[.84,.60,-.2],[.87,.1,-.55],[.78,.9,.25],[.56,1.18,.2],[.6,1.22,-.5],[.46,-.40,-.95],[.5,.6,-1.12],[.78,.3,-.3],[.44,1.02,.62],[.40,.92,.66]]],
    ['a',[[-.72,.74,.50],[-.30,.98,.74],[.60,.90,.70],[.80,.70,.40],[-.62,1.16,.4],[.1,1.34,.42],[.95,1.22,.2],[.7,1.3,-.4],[-.5,1.24,-.4]]],
    ['a',[[.50,.92,.66],[.84,.80,.40],[1.06,1.16,.36],[.7,1.3,.1],[.4,1.2,.5]]],
    ['p',[[.72,.7,.38],[.81,.6,.1],[.82,-.42,.14],[.70,-.60,.34],[.72,-.05,.36],[.72,.5,.2]]],
    ['s',[[.06,-.50,.93],[.16,-.52,.90],[.10,-.67,.93],[.24,-.68,.86],[.2,-.6,.7]]],['p',[[.14,-.52,.90],[.14,-.67,.90],[.30,-.62,.82],[.40,-.88,.68],[.30,-.84,.74],[.2,-.6,.6],[.32,-.8,.6]]]],{h:.021});
  const w=q.larg;
  G.torso=peca([['s',[[.46,-1.60,.08],[.5,-1.60,-.6],[1.24*w,-1.95,.05],[1.24*w,-1.95,-.55],[1.14*w,-2.9,.46],[1.1*w,-2.9,-.72],[.5*w,-2.5,.58],[(tipo==='ela'?.72:.96)*w,-4.0,.36],[(tipo==='ela'?.72:.96)*w,-4.0,-.56]]],
    ['s',[[(tipo==='ela'?.72:.96)*w,-3.9,.36],[(tipo==='ela'?.72:.96)*w,-3.9,-.56],[1.0*w,-4.75,.40],[1.0*w,-4.75,-.6]]],...(tipo==='outro'?[['s',[[1.0*w,-4.6,.40],[1.0*w,-4.6,-.6],[1.18*w,-6.7,.52],[1.18*w,-6.7,-.72]]],['-s',[[.03,-4.6,.3],[.03,-4.6,.9],[.26,-6.9,.2],[.26,-6.9,.9]],.02]]:[]),
    ...(tipo!=='outro'?[['-s',[[.30,-1.45,.20],[.30,-1.45,.9],[.0,-2.28,.40],[.0,-2.28,.9]],.03]]:[])],{h:.045,k:.06,r:.03});
  G.gola=tipo==='outro'?peca([['p',[[.34,-1.32,.60],[.72,-1.18,.10],[.68,-1.08,-.84],[.56,-1.10,-.70],[.60,-1.2,.05],[.62,-1.85,-.86],[.80,-1.9,.1],[.22,-2.05,.66],[.5,-1.8,.1]]],['s',[[.66,-1.08,-.70],[.62,-1.85,-.72],[.62,-1.08,-.88],[.6,-1.85,-.92]]]],{h:.04}):
    peca([['p',[[.40,-1.36,.16],[.56,-1.62,.16],[.0,-2.14,.52],[.0,-2.42,.52],[.0,-2.16,.68],[.0,-2.42,.68],[.48,-1.40,.26],[.60,-1.66,.24]]],['p',[[.42,-1.34,.26],[.62,-1.68,.26],[.52,-1.26,-.78],[.66,-1.72,-.82],[.34,-1.34,.2],[.36,-1.26,-.74],[.36,-1.7,-.2]]],['s',[[.52,-1.26,-.66],[.64,-1.72,-.62],[.50,-1.26,-.82],[.62,-1.72,-.86]]]],{h:.035});
  // braço esquerdo da cena (x>0), ombro na origem
  G.braco=peca([['a',[[-.18,.22,.22],[-.18,.22,-.24],[.30,.10,.24],[.32,.10,-.26],[.30,-1.4,.20],[-.12,-1.4,.20],[.28,-1.4,-.22],[-.12,-1.4,-.22]]]],{h:.045,r:.03});
  G.ante=peca([['a',[[.28,.14,.22],[-.15,.14,.22],[.28,.14,-.22],[-.15,.14,-.22],[.20,-1.22,.17],[-.10,-1.22,.17],[.20,-1.22,-.16],[-.10,-1.22,-.16]]]],{h:.045,r:.03});
  G.mao=peca([['a',[[.14,.05,.12],[-.06,.05,.12],[.14,.05,-.12],[-.06,.05,-.12],[.16,-.32,.22],[-.08,-.30,.22],[.16,-.30,-.18],[-.08,-.28,-.18]]],['a',[[.15,-.24,.21],[-.07,-.24,.21],[.15,-.24,-.18],[-.07,-.24,-.18],[.08,-.66,.12],[-.10,-.62,.12],[.08,-.64,-.12],[-.10,-.60,-.12]]],['a',[[.0,-.08,.12],[.0,-.24,.14],[.10,-.1,.14],[-.04,-.46,.32],[.06,-.44,.34],[-.04,-.36,.36]]]],{h:.03});
  const a=tipo==='ela'?.88:1;G.perna=peca([['p',[[.04,-4.45,.34],[.98*w,-4.55,.32],[.04,-4.45,-.52],[.98*w,-4.55,-.54],[.14,-6.5,.24],[.80*a,-6.5,.22],[.14,-6.5,-.46],[.80*a,-6.5,-.44]]],['p',[[.14,-6.4,.24],[.80*a,-6.4,.22],[.14,-6.4,-.46],[.80*a,-6.4,-.44],[.20,-8.42,.14],[.70*a,-8.42,.14],[.20,-8.42,-.42],[.70*a,-8.42,-.42]]]],{h:.05,r:.03});
  G.pe=peca([['p',[[.18,-8.34,.16],[.72,-8.34,.16],[.18,-8.34,-.46],[.72,-8.34,-.46],[.14,-8.86,-.5],[.78,-8.86,-.5],[.12,-8.86,.70],[.80,-8.86,.70],[.24,-8.64,.78],[.68,-8.64,.78],[.3,-8.86,.96],[.62,-8.86,.96]]]],{h:.04});G.sola=peca([['p',[[.12,-8.84,-.52],[.80,-8.84,-.52],[.12,-8.98,-.52],[.80,-8.98,-.52],[.10,-8.84,.72],[.82,-8.84,.72],[.10,-8.98,.72],[.82,-8.98,.72],[.3,-8.84,1.0],[.64,-8.84,1.0],[.3,-8.98,1.0],[.64,-8.98,1.0]]]],{h:.04});
  return cache[tipo]=G}
const bocaG={};
function boca(q,tipo,e){const k=tipo+e;if(bocaG[k])return bocaG[k];const [rx,dy,ab,as]={neutro:[.23,0,0,0],riso:[.29,.075,0,0],raiva:[.21,-.05,0,0],susto:[.12,0,.10,0],ironia:[.25,.02,0,.06],medo:[.22,-.05,.03,0]}[e],y=q.lab?-.70:-.75,z=.80,r=[];
  const barra=(a,b,h)=>['a',[a,b].flatMap(([X,Y,Z])=>[[X,Y+h,Z],[X,Y-h,Z],[X,Y+h,Z-.12],[X,Y-h,Z-.12]])];
  const P=[[-rx,y+dy-as*.4,.755-rx*.12],[-rx*.45,y+dy*.12,.85],[rx*.45,y+dy*.12,.85],[rx,y+dy+as,.755-rx*.12]];
  if(ab)r.push(['s',[[rx*.6,y+ab,.86],[rx,y,.80],[rx*.6,y-ab*1.2,.86],[rx*.6,y+ab,.7],[rx,y,.7],[rx*.6,y-ab*1.2,.7]]]);else for(let i=0;i<3;i++)r.push(barra(P[i],P[i+1],.016));
  const o={linha:peca(r,{h:.014,r:.006,k:.01})};if(q.lab){const u=ab*.9;o.labio=peca([['a',[P[0],[-.07,y+.09+u,.83],[0,y+.065+u,.855],[.07,y+.09+u,.83],P[3],[0,y+u*.4,.885],[-.1,y,.74],[.1,y,.74]]],['a',[[P[0][0]*.8,P[0][1],.77],[-.09,y-.10-u,.82],[.09,y-.10-u,.82],[P[3][0]*.8,P[3][1],.77],[-.08,y-.03-u,.885],[.08,y-.03-u,.885],[0,y-.03,.72]]]],{h:.018,r:.012,k:.01})}return bocaG[k]=o}
export function pessoa(tipo='ele',inteiro=1){const q=TIPO[tipo],G=geos(tipo),g=new T.Group(),cab=new T.Group();g.add(cab);
  põe(cab,G.rosto,'papel');põe(cab,G.cabelo,q.cab);põe(g,G.torso,q.roupa);põe(g,G.gola,q.gola);
  if(tipo==='outro'){põe(g,peca([['p',[[.05,-1.98,.62],[.42,-1.80,.46],[.80,-2.12,.46],[.66,-2.34,.60],[.72,-2.46,.60],[.07,-3.30,.66],[.05,-2.0,.40],[.6,-2.3,.40],[.07,-3.2,.42]]]],{h:.03}),'musgo');for(const y of[-3.6,-4.15])põe(g,cil(.085,.085,.07,8,.015),'mel',.14,y,.56,Pi/2)}
  const F=G.cabelo.f;if(tipo==='ele')trilha(cab,F,[[-.30,1.22,0],[.30,1.22,0],[.62,1.02,0]]);if(tipo==='ela')trilha(cab,F,[[.62,.62,0],[.20,.92,0],[-.08,1.12,0]]);if(tipo==='outro')trilha(cab,F,[[-.38,1.06,0],[.36,1.10,0],[.62,.98,0]]);
  // olhos
  const olhos=[],palp=[],sobr=[],R=q.olho;for(const s of[-1,1]){const c=[s*.38,0,.700-R*.95],o=new T.Group();o.position.set(...c);cab.add(o);põe(o,new T.SphereGeometry(R,40,30),new T.MeshPhysicalMaterial({color:'#fffaf0',roughness:.35,clearcoat:.8,clearcoatRoughness:.1}));
    põe(o,new T.SphereGeometry(R*1.012,40,16,0,6.2832,0,.50).rotateX(Pi/2),new T.MeshPhysicalMaterial({color:'#c47400',roughness:.3,clearcoat:1}));põe(o,new T.SphereGeometry(R*1.02,40,16,0,6.2832,0,.40).rotateX(Pi/2),new T.MeshPhysicalMaterial({color:'#0b0906',roughness:.12,clearcoat:1}));
    const br=põe(o,new T.SphereGeometry(R*.13,16,12),new T.MeshStandardMaterial({color:'#ffffff',roughness:.4}),R*.24,R*.26,R*.96);br.castShadow=false;olhos.push(o);
    const a=1.10,p=new T.Group();p.position.set(...c);cab.add(p);põe(p,new T.SphereGeometry(R*1.07,40,20,0,6.2832,0,a),'papel');põe(p,new T.TorusGeometry(R*1.075*Math.sin(a),tipo==='ela'?.021:.017,10,48).rotateX(Pi/2),'tinta',0,R*1.07*Math.cos(a),0);if(tipo==='ela')põe(p,peca([['a',[[s*.17,.06,.10],[s*.17,.11,.08],[s*.31,.16,.0],[s*.20,.06,.02],[s*.2,.1,.0]]]],{h:.014,r:.008}),'tinta');palp.push(p);
    põe(cab,new T.SphereGeometry(R*1.06,40,20,0,6.2832,0,.92),'papel',...c).rotation.x=Pi;
    const b=põe(cab,peca([['a',[[-.21,.035,0],[.21,.035,-.03],[-.21,-.035,.0],[.21,-.035,-.03],[-.21,.035,-.12],[.21,.035,-.16],[-.21,-.035,-.12],[.21,-.035,-.16]].map(([x,y,z])=>[x*s,y*q.sob/.07*(x>0?.72:1),z])]],{h:.018,r:.012}),q.cab,s*.375,.30,.845,0,s*.26,0);b.lado=s;sobr.push(b)}
  let bl,bo=null;const ex={neutro:[0,0,0],riso:[.03,.05,.12],raiva:[-.05,-.32,.10],susto:[.12,.10,-.38],ironia:[.02,.0,.06],medo:[.10,.32,-.25]};
  g.expr=e=>{const m=boca(q,tipo,e);if(bo){cab.remove(bo)}bo=new T.Group();põe(bo,m.linha,'tinta');if(m.labio)põe(bo,m.labio,'cobre');cab.add(bo);const [dy,an,l]=ex[e];sobr.forEach(b=>{b.position.y=.30+dy+(e==='ironia'&&b.lado>0?.09:0);b.rotation.z=(.05-an)*b.lado+(e==='ironia'?b.lado*.08:0)});bl=l;g.pisca(0)};
  g.pisca=t=>{const w=((t%3.4)+3.4)%3.4,b=cl((w-2.9)/.07)-cl((w-3.02)/.1);palp.forEach(p=>p.rotation.x=-.10+bl+b*(1.05-bl))};g.olha=(x,y)=>olhos.forEach(o=>o.rotation.set(-y,x,0));g.cab=cab;cab.scale.setScalar(ESC);cab.position.y=-1.55*(1-ESC)-.12;g.sobr=sobr;
  g.br=[];for(const s of[1,-1]){const o=new T.Group(),c=new T.Group(),m=new T.Group();o.scale.x=s;o.position.set(s*1.16*q.larg,-2.12,-.24);põe(o,G.braco,q.roupa);c.position.set(.07,-1.36,0);põe(c,G.ante,q.roupa);m.position.set(.05,-1.2,0);põe(m,G.mao,'papel');c.add(m);o.add(c);g.add(o);o.rotation.z=.10;c.rotation.x=-.18;g.br.push({o,c,m})}
  if(tipo==='ele')trilha(g,G.torso.f,[[.62,-2.35,0],[.62,-2.9,0],[.36,-3.2,0]],{m:'tinta',r:.02,no:.055});if(tipo==='outro')trilha(g,G.torso.f,[[.62,-2.5,0],[.62,-3.4,0],[.40,-3.65,0]],{r:.02,no:.055});if(tipo==='ela')trilha(g,G.torso.f,[[.40,-2.5,0],[.40,-3.1,0],[.18,-3.35,0]],{r:.02,no:.055});
  if(inteiro){põe(g,G.perna,q.calca);põe(g,G.pe,q.sap);põe(g,G.sola,tipo==='ele'?'ambar':tipo==='ela'?'cobre':'tinta')}
  g.expr('neutro');return g}
// ---------- objetos (em metros, y=0 no chão) ----------
const caixa=(x,y,z,c=.06)=>{x/=2;y/=2;z/=2;return[[x,y-c,z-c],[x-c,y,z-c],[x-c,y-c,z]].flatMap(([a,b,d])=>[1,-1].flatMap(i=>[1,-1].flatMap(j=>[1,-1].map(k=>[a*i,b*j,d*k]))))};
const desl=(P,x,y,z)=>P.map(p=>[p[0]+x,p[1]+y,p[2]+z]);
export function camera(){const g=new T.Group(),c=new T.Group();g.add(c);c.position.y=1.45;const corpo=peca([['a',caixa(.30,.34,.56,.05)],['a',desl(caixa(.22,.10,.30,.03),0,.20,-.02)],['a',desl(caixa(.10,.16,.22,.03),-.19,.05,-.06)]],{h:.012,r:.006,k:.01});põe(c,corpo,'tinta');trilha(c,corpo.f,[[0,.08,.16],[0,.08,-.06],[0,-.04,-.16]],{dir:[1,0,0],r:.008,no:.022});
  for(const [z,y]of[[.13,.45],[-.21,.43]]){põe(c,cil(.21,.21,.13,12,.02),'tinta',0,y,z,0,0,Pi/2);for(const s of[1,-1]){põe(c,cil(.15,.15,.012,12),'ambar',s*.068,y,z,0,0,Pi/2);põe(c,cil(.115,.115,.012,12),'tinta',s*.073,y,z,0,0,Pi/2);for(let i=0;i<3;i++){const a=i*2.094+z*3;põe(c,cil(.03,.03,.012,10),'papel',s*.077,y+Math.cos(a)*.062,z+Math.sin(a)*.062,0,0,Pi/2)}}}
  põe(c,cil(.095,.085,.16,12,.01),'tinta',0,-.02,.34,Pi/2);põe(c,cil(.105,.105,.03,12,.006),'ambar',0,-.02,.40,Pi/2);
  const pb=peca([['s',[[.11,.09,.42],[.11,-.13,.42],[.19,.15,.60],[.19,-.19,.60],[.19,.15,.62],[.19,-.19,.62]]],['-s',[[.07,.05,.38],[.07,-.09,.38],[.175,.135,.66],[.175,-.175,.66]],.004]],{h:.012,r:.005,k:.01});põe(c,pb,'tinta');põe(c,new T.SphereGeometry(.10,30,16,0,6.2832,0,.75).rotateX(Pi/2),new T.MeshPhysicalMaterial({color:'#2a1604',roughness:.05,clearcoat:1,metalness:.3}),0,-.02,.365);
  põe(c,cil(.045,.04,.20,10,.008),'tinta',-.19,.08,-.24,Pi/2);põe(c,cil(.055,.055,.03,10,.006),'ambar',-.19,.08,-.35,Pi/2);
  põe(g,cil(.09,.12,.12,8,.01),'mel',0,1.2,0);for(let i=0;i<3;i++){const a=i*2.094+.52,l=new T.Group();l.rotation.y=a;const p=põe(l,cil(.022,.04,1.24,6),'mel',0,.58,.24,-.40);põe(l,cil(.028,.026,.40,6),'tinta',0,.20,.40,-.40);põe(l,new T.SphereGeometry(.03,10,8),'ambar',0,.02,.47);g.add(l)}g.c=c;return g}
export function refletor(tripe=1){const g=new T.Group(),c=new T.Group();g.add(c);c.position.y=tripe?1.9:0;const co=põe(c,cil(.24,.27,.34,8,.03),'tinta',0,0,-.12,Pi/2,0,0);co.rotation.set(Pi/2,Pi/8,0);põe(c,cil(.16,.24,.12,8,.02),'tinta',0,0,-.34,-Pi/2,Pi/8,0);põe(c,cil(.285,.285,.045,8,.01),'ambar',0,0,.06,Pi/2,Pi/8,0);
  g.lente=põe(c,cil(.215,.215,.02,24),acesa('#ffd691',6),0,0,.085,Pi/2);g.lente.castShadow=false;for(let i=1;i<4;i++)põe(c,new T.TorusGeometry(.055*i,.006,6,32),'mel',0,0,.098);
  for(let i=0;i<4;i++){const p=new T.Group();p.rotation.z=i*Pi/2;const a=põe(p,peca([['s',[[.17,0,0],[.27,.30,0],[.17,0,.015],[.27,.30,.015]]]],{h:.012,r:.004}),'tinta',0,.235,.08,.62);c.add(p)}
  for(let i=0;i<3;i++)põe(c,cil(.274-i*.008,.274-i*.008,.018,8),'mel',0,0,-.08-i*.065,Pi/2,Pi/8,0);
  if(tripe){põe(g,peca([['p',[[.30,.0,-.03],[.33,.0,-.03],[.30,.0,.03],[.33,.0,.03],[.30,-.34,-.03],[.33,-.34,.03],[.30,-.34,.03],[.33,-.34,-.03]]],['s',[[.33,-.31,-.03],[.33,-.35,-.03],[.33,-.31,.03],[.33,-.35,.03]]]],{h:.012,r:.004}),'mel',0,1.9,-.10);for(const s of[1,-1])põe(g,cil(.05,.05,.04,8,.008),'ambar',s*.35,1.9,-.10,0,0,Pi/2);põe(g,cil(.026,.022,1.45,8),'mel',0,.86,-.1);põe(g,cil(.04,.04,.10,8,.01),'ambar',0,1.0,-.1);for(let i=0;i<3;i++){const l=new T.Group();l.rotation.y=i*2.094;l.position.z=-.1;põe(l,cil(.018,.018,.78,6),'tinta',0,.28,.28,-.88);g.add(l)}}g.c=c;return g}
const plaqueta=(w,h,f)=>tex(cv(w,h,f));
export function claquete(){const g=new T.Group(),F="px Chakra";põe(g,peca([['a',caixa(.52,.40,.03,.012)]],{h:.012,r:.004}),'tinta',0,.20,0);const t=plaqueta(1040,760,(x,w,h)=>{x.fillStyle=COR.tinta;x.fillRect(0,0,w,h);x.strokeStyle=COR.papel;x.lineWidth=7;x.fillStyle=COR.papel;for(const y of[230,440])x.strokeRect(-10,y,w+20,1);for(const X of[350,690])x.strokeRect(X,230,1,210);x.font='700 96'+F;x.fillStyle=COR.ambar;x.fillText('PIRES film_',50,150);x.fillStyle=COR.papel;x.font='34px Plex';['cena','plano','tomada'].forEach((s,i)=>x.fillText(s,40+i*345,280));x.font='700 130'+F;['12','3','1'].forEach((s,i)=>x.fillText(s,40+i*345,415));x.font='34px Plex';x.fillText('direção',40,495);x.fillText('câmera',560,495);x.font='700 62'+F;x.fillText('Pires',40,570);x.fillText('24 qps',560,570)});
  const f=põe(g,new T.PlaneGeometry(.50,.365),new T.MeshStandardMaterial({map:t,roughness:.8}),0,.198,.0165);f.castShadow=false;
  const li=plaqueta(1040,120,(x,w,h)=>{x.fillStyle=COR.papel;x.fillRect(0,0,w,h);for(let i=-1;i<6;i++){x.fillStyle=i%2?COR.tinta:COR.ambar;x.beginPath();x.moveTo(i*200+60,h);x.lineTo(i*200+160,h);x.lineTo(i*200+240,0);x.lineTo(i*200+140,0);x.fill()}});const lm=new T.MeshStandardMaterial({map:li,roughness:.7});
  const b=new T.Group();b.position.set(-.26,.435,0);b.rotation.z=.42;for(const [p,y]of[[g,.425],[b,.03]]){const o=põe(p,peca([['a',caixa(.52,.06,.034,.01)]],{h:.01,r:.003}),'tinta',p===g?0:.26,y,0);const q=põe(p,new T.PlaneGeometry(.505,.05),lm,p===g?0:.26,y,.0185);q.castShadow=false}g.add(b);põe(g,cil(.022,.022,.05,8,.004),'ambar',-.235,.44,0,Pi/2);return g}
export function celular(){const g=new T.Group(),c=peca([['a',caixa(.36,.74,.05,.022)],['a',desl(caixa(.16,.17,.03,.014),-.07,.25,.028)]],{h:.012,r:.005,k:.008});põe(g,c,'tinta');for(const y of[.29,.215])põe(g,cil(.028,.028,.014,16,.003),new T.MeshPhysicalMaterial({color:'#050505',roughness:.05,clearcoat:1}),-.10,y,.05,Pi/2);g.luz=põe(g,cil(.02,.02,.008,16),acesa('#fff2d8',7),-.03,.27,.047,Pi/2);trilha(g,c.f,[[.10,.22,0],[.10,-.12,0],[-.02,-.24,0]],{r:.006,no:.016,de:.5});return g}
export function lanterna(){const g=new T.Group();põe(g,cil(.05,.05,.34,8,.008),'tinta',0,0,-.12,Pi/2);põe(g,cil(.052,.09,.12,8,.006),'tinta',0,0,.10,Pi/2);põe(g,cil(.094,.094,.025,8,.004),'ambar',0,0,.17,Pi/2);g.lente=põe(g,cil(.072,.072,.008,20),acesa('#ffe0a0',7),0,0,.183,Pi/2);põe(g,cil(.016,.016,.02,8,.003),'ambar',0,.055,-.04);return g}
export function ipe(s=1){rn(97*s+3);const g=new T.Group();põe(g,peca([['a',[[-.13,0,-.1],[.14,0,-.12],[.02,0,.15],[-.05,1.2,-.06],[.09,1.2,-.05],[.03,1.2,.08]]],['a',[[-.05,1.05,-.06],[.09,1.05,-.05],[.03,1.05,.08],[.52,2.0,.0],[.58,1.96,.05],[.50,1.95,.06]]],['a',[[-.05,1.0,-.06],[.09,1.05,-.05],[.03,1.05,.08],[-.52,2.1,.1],[-.46,2.12,.15],[-.52,2.05,.18]]],['a',[[-.05,1.1,-.06],[.09,1.1,-.05],[.03,1.1,.08],[.0,2.4,-.2],[.05,2.4,-.15],[.0,2.4,-.12]]]],{h:.03,r:.012}),'mel');
  for(const [x,y,z,r]of[[0,2.75,-.1,.72],[.68,2.3,.1,.58],[-.66,2.42,.15,.60],[.2,2.2,.55,.48],[-.15,2.25,-.6,.52],[.35,3.15,.1,.44],[-.35,3.1,-.05,.40]]){const P=[];for(let i=0;i<22;i++){const u=rn()*2-1,a=rn()*6.283,q=r*(.86+rn()*.2),w=Math.sqrt(1-u*u);P.push([x+w*Math.cos(a)*q,y+u*q*.78,z+w*Math.sin(a)*q])}põe(g,peca([['a',P]],{h:.045,r:.018}),'ambar')}
  for(let i=0;i<26;i++){const f=põe(g,cil(.035,.035,.012,5),'ambar',(rn()-.5)*2.6,.008,(rn()-.5)*2.6,rn()*.3,rn()*6,0)}return g}
export function carro(){const g=new T.Group(),oct=(z,r,x0,x1)=>[...Array(10)].flatMap((_,i)=>{const a=i/10*6.2832+.314;return[[x0,.36+Math.cos(a)*r,z+Math.sin(a)*r],[x1,.36+Math.cos(a)*r,z+Math.sin(a)*r]]});
  const C=peca([['s',[[.70,.27,2.02],[.78,.27,-1.98],[.80,.55,2.06],[.84,.60,-2.04],[.80,.70,1.2],[.84,.78,-1.0],[.70,.72,-2.08],[.68,.66,2.10]]],
   ['s',[[.44,.70,2.06],[.40,.78,1.95],[.62,.80,.5],[.42,.93,.45],[.30,.86,1.6],[.6,.6,.45]]],
   ['p',[[.52,.74,.55],[.84,.76,.55],[.60,.84,2.0],[.80,.82,2.0],[.58,.50,2.14],[.82,.50,2.12],[.62,.78,2.14],[.80,.76,2.13],[.85,.45,.55]]],
   ['p',[[.54,.76,-.75],[.85,.80,-.70],[.70,1.0,-2.10],[.82,.98,-2.12],[.58,.60,-2.10],[.85,.60,-2.08],[.85,.5,-.7]]],
   ['s',[[.60,.80,-.85],[.60,.90,-1.0],[.62,.78,-2.06],[.58,.84,-1.9]]],
   ['-s',[[.64,1.4,.40],[.62,.42,.30],[.64,1.4,-.88],[.60,.42,-.74]],.03],
   ['-p',oct(1.28,.44,.52,1.1),.02],['-p',oct(-1.28,.44,.52,1.1),.02],['-p',[[.835,.30,-.42],[.835,.86,-.42],[.9,.30,-.42],[.9,.86,-.42],[.835,.30,-.435],[.835,.86,-.435],[.9,.3,-.435],[.9,.86,-.435]],.004]],{h:.024,r:.016,k:.03});
  põe(g,C,'ambar');const lat={dir:[1,0,0],r:.011,no:.03,m:'tinta',de:1.5};trilha(g,C.f,[[0,.66,1.95],[0,.66,-.50],[0,.52,-.72]],lat);trilha(g,C.f,[[0,.66,1.95],[0,.66,-.50],[0,.52,-.72]],{...lat,dir:[-1,0,0]});trilha(g,C.f,[[0,0,.55],[0,0,1.5],[.14,0,1.75]],{...lat,dir:[0,1,0]});
  g.rodas=[];for(const z of[1.28,-1.28])for(const s of[1,-1]){const w=new T.Group();w.position.set(s*.72,.36,z);const i=new T.Group();w.add(i);põe(i,cil(.36,.36,.22,18,.035),'tinta',0,0,0,0,0,Pi/2);põe(i,cil(.265,.265,.232,18),'papel',0,0,0,0,0,Pi/2);põe(i,cil(.215,.215,.24,8,.01),'mel',0,0,0,0,0,Pi/2);põe(i,cil(.075,.075,.27,8,.015),'ambar',0,0,0,0,0,Pi/2);for(let k=0;k<4;k++){const a=k*Pi/2+.39;põe(i,cil(.03,.03,.25,8,.006),'papel',0,Math.cos(a)*.14,Math.sin(a)*.14,0,0,Pi/2)}g.add(w);g.rodas.push(i)}
  põe(g,peca([['s',[[.62,.44,.32],[.62,.44,-.80],[.62,.36,.32],[.62,.36,-.8]]],['s',[[.62,.92,.44],[.62,.72,.28],[.62,.93,.36],[.62,.7,.46]]],['p',[[.07,.44,.05],[.55,.44,.05],[.07,.60,.02],[.55,.60,.02],[.07,.58,-.48],[.55,.58,-.48],[.07,.4,-.5],[.55,.4,-.5]]],['p',[[.08,.55,-.42],[.54,.55,-.42],[.10,1.08,-.64],[.52,1.08,-.64],[.10,1.06,-.76],[.52,1.06,-.76],[.08,.5,-.62],[.54,.5,-.62]]]],{h:.022,r:.014,k:.02}),'mel');
  // para-brisa, volante, faróis, para-choques, lanternas, placa
  const pr=(a,b,r=.018,m='tinta')=>{const A=new T.Vector3(...a),B=new T.Vector3(...b),o=põe(g,cil(r,r,A.distanceTo(B),8),m);o.position.copy(A).lerp(B,.5);o.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),B.sub(A).normalize())};const q=[[-.66,.84,.46],[-.56,1.24,.20],[.56,1.24,.20],[.66,.84,.46]];for(let i=0;i<3;i++)pr(q[i],q[i+1]);pr(q[0],q[3]);
  const vg=new T.BufferGeometry().setFromPoints([0,1,2,0,2,3].map(i=>new T.Vector3(...q[i])));vg.computeVertexNormals();const vi=põe(g,vg,new T.MeshPhysicalMaterial({color:'#ffd9a0',transparent:true,opacity:.14,roughness:.05,side:2,depthWrite:false}));vi.castShadow=false;
  põe(g,new T.TorusGeometry(.17,.016,8,10),'tinta',-.31,.92,.16,-.45);pr([-.31,.92,.16],[-.31,.78,.42],.014);
  g.farol=[];for(const s of[1,-1]){põe(g,cil(.15,.15,.10,8,.02),'tinta',s*.70,.66,2.13,Pi/2,Pi/8,0);const f=põe(g,cil(.112,.112,.02,24),acesa('#ffe0a0',3),s*.70,.66,2.185,Pi/2);f.castShadow=false;g.farol.push(f);for(const y of[.86,.72]){const l=põe(g,cil(.05,.05,.03,8,.006),acesa('#ff3a14',1.6),s*.75,y,-2.115,Pi/2);l.castShadow=false}}
  for(const z of[2.17,-2.16])põe(g,peca([['s',[[.80,.36,-.03],[.80,.47,-.03],[.66,.36,.05],[.66,.47,.05]]],['p',[[.30,.33,.04],[.38,.33,.04],[.30,.56,.04],[.38,.56,.04],[.31,.36,.09],[.37,.36,.09],[.31,.53,.09],[.37,.53,.09]]]].map(([m,P])=>[m,P.map(([x,y,c])=>[x,y,z>0?c:-c])]),{h:.016,r:.008}),'papel',0,0,z);
  for(let i=0;i<4;i++)põe(g,peca([['a',caixa(.76,.022,.05,.008)]],{h:.008,r:.003}),'tinta',0,.54+i*.05,2.095);
  const pl=plaqueta(400,150,(x,w,h)=>{x.fillStyle=COR.papel;x.fillRect(0,0,w,h);x.strokeStyle=COR.tinta;x.lineWidth=10;x.strokeRect(10,10,w-20,h-20);x.fillStyle=COR.tinta;x.font='700 100px Chakra';x.textAlign='center';x.fillText('PIRES',w/2,110)});põe(g,new T.PlaneGeometry(.40,.15),new T.MeshStandardMaterial({map:pl,roughness:.7}),0,.70,-2.115,0,Pi);return g}
