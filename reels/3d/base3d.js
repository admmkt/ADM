// Base comum dos reels 3D: renderizador, pós-processamento, escultura por função de distância e o personagem.
import * as T from 'three';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {FullScreenQuad} from 'three/addons/postprocessing/Pass.js';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
await document.fonts.load('700 60px Chakra');await document.fonts.load('30px Plex');
export {T,RoundedBoxGeometry};
export const W=+(new URLSearchParams(location.search).get('w')||810),H=+(new URLSearchParams(location.search).get('h')||Math.round(W*16/9));
export const R=new T.WebGLRenderer({canvas:document.getElementById('c'),preserveDrawingBuffer:true});R.setSize(W,H,false);R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;
export const cv=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'),w,h);return c};
export const tex=(c,srgb=1,rx=1,ry=1)=>{const t=new T.CanvasTexture(c);t.wrapS=t.wrapT=T.RepeatWrapping;t.repeat.set(rx,ry);t.anisotropy=8;if(srgb)t.colorSpace=T.SRGBColorSpace;return t};
let sd=7;export const rn=s=>{if(s)sd=s;sd=(sd*16807)%2147483647;return sd/2147483647};
export function normais(c,f){const w=c.width,h=c.height,d=c.getContext('2d').getImageData(0,0,w,h).data,o=cv(w,h,()=>{}),x=o.getContext('2d'),I=x.createImageData(w,h),g=(i,j)=>d[(((j+h)%h)*w+(i+w)%w)*4]/255;
  for(let j=0;j<h;j++)for(let i=0;i<w;i++){const a=(g(i-1,j)-g(i+1,j))*f,b=(g(i,j+1)-g(i,j-1))*f,l=Math.hypot(a,b,1),k=(j*w+i)*4;I.data[k]=(a/l*.5+.5)*255;I.data[k+1]=(b/l*.5+.5)*255;I.data[k+2]=(1/l*.5+.5)*255;I.data[k+3]=255}x.putImageData(I,0,0);return o}
// pós: brilho HDR, tom de filme, vinheta e grão
const A=new T.WebGLRenderTarget(W,H,{type:T.HalfFloatType,samples:4}),bloom=new UnrealBloomPass(new T.Vector2(W/2,H/2),.25,.6,1.4);
const fin=new FullScreenQuad(new T.ShaderMaterial({uniforms:{t:{value:A.texture},s:{value:0},e:{value:1}},vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:`varying vec2 u;uniform sampler2D t;uniform float s,e;vec3 aces(vec3 x){return clamp(x*(2.51*x+.03)/(x*(2.43*x+.59)+.14),0.,1.);}
 void main(){vec3 c=max(texture2D(t,u).rgb,0.)*e;vec3 m=vec3(max(max(c.r,c.g),max(c.b,1e-4)));c=mix(aces(c),aces(m)*c/m,.5);c*=1.-.4*pow(length((u-.5)*vec2(1.,1.1))*1.35,3.);c=mix(c*12.92,1.055*pow(max(c,1e-5),vec3(1./2.4))-.055,step(.0031308,c));c+=(fract(sin(dot(u+s,vec2(12.9898,78.233)))*43758.5453)-.5)*.03;gl_FragColor=vec4(c,1.);}`}));
export function filma(S,cam,t,b=.25,e=1){R.setRenderTarget(A);R.clear();R.render(S,cam);bloom.strength=b;if(b)bloom.render(R,null,A,0,false);fin.material.uniforms.s.value=t%7;fin.material.uniforms.e.value=e;R.setRenderTarget(null);fin.render(R)}
// ---------- escultura: função de distância -> malha (surface nets) ----------
const L=Math.hypot;
export const ell=(x,y,z,cx,cy,cz,a,b,c)=>{x-=cx;y-=cy;z-=cz;const k=L(x/a,y/b,z/c),q=L(x/a/a,y/b/b,z/c/c);return q<1e-9?-Math.min(a,b,c):k*(k-1)/q};
export const cap=(x,y,z,ax,ay,az,bx,by,bz,r,r2=r)=>{const ux=bx-ax,uy=by-ay,uz=bz-az,h=Math.max(0,Math.min(1,((x-ax)*ux+(y-ay)*uy+(z-az)*uz)/(ux*ux+uy*uy+uz*uz)));return L(x-ax-ux*h,y-ay-uy*h,z-az-uz*h)-(r+(r2-r)*h)};
export const un=(a,b,k)=>{const h=Math.max(k-Math.abs(a-b),0)/k;return Math.min(a,b)-h*h*k*.25},sub=(a,b,k)=>-un(-a,b,k),inter=(a,b,k)=>-un(-a,-b,k);
export function malha(f,a,b,h){const N=a.map((q,i)=>Math.ceil((b[i]-q)/h)+1),[X,Y,Z]=N,v=new Float32Array(X*Y*Z),id=(i,j,k)=>i+X*(j+Y*k);for(let k=0;k<Z;k++)for(let j=0;j<Y;j++)for(let i=0;i<X;i++)v[id(i,j,k)]=f(a[0]+i*h,a[1]+j*h,a[2]+k*h);
  const c=new Int32Array(X*Y*Z).fill(-1),P=[],I=[],E=[[0,1],[2,3],[4,5],[6,7],[0,2],[1,3],[4,6],[5,7],[0,4],[1,5],[2,6],[3,7]];
  for(let k=0;k<Z-1;k++)for(let j=0;j<Y-1;j++)for(let i=0;i<X-1;i++){const g=[0,1,2,3,4,5,6,7].map(q=>v[id(i+(q&1),j+(q>>1&1),k+(q>>2))]);let s=0;for(const q of g)s+=q<0;if(!s||s===8)continue;let n=0,x=0,y=0,z=0;for(const [p,q] of E)if(g[p]<0!==g[q]<0){const t=g[p]/(g[p]-g[q]);x+=(p&1)+((q&1)-(p&1))*t;y+=(p>>1&1)+((q>>1&1)-(p>>1&1))*t;z+=(p>>2)+((q>>2)-(p>>2))*t;n++}c[id(i,j,k)]=P.length/3;P.push(a[0]+(i+x/n)*h,a[1]+(j+y/n)*h,a[2]+(k+z/n)*h)}
  const quad=(p,q,r,s,o)=>o?I.push(p,q,r,p,r,s):I.push(p,r,q,p,s,r);
  for(let k=1;k<Z-1;k++)for(let j=1;j<Y-1;j++)for(let i=1;i<X-1;i++){const o=v[id(i,j,k)]<0;if(o!==v[id(i+1,j,k)]<0)quad(c[id(i,j-1,k-1)],c[id(i,j,k-1)],c[id(i,j,k)],c[id(i,j-1,k)],o);if(o!==v[id(i,j+1,k)]<0)quad(c[id(i-1,j,k-1)],c[id(i-1,j,k)],c[id(i,j,k)],c[id(i,j,k-1)],o);if(o!==v[id(i,j,k+1)]<0)quad(c[id(i-1,j-1,k)],c[id(i,j-1,k)],c[id(i,j,k)],c[id(i-1,j,k)],o)}
  const n=new Float32Array(P.length),u=new Float32Array(P.length/3*2),e=h*.6;for(let i=0;i<P.length;i+=3){const [x,y,z]=[P[i],P[i+1],P[i+2]],d=[f(x+e,y,z)-f(x-e,y,z),f(x,y+e,z)-f(x,y-e,z),f(x,y,z+e)-f(x,y,z-e)],l=L(...d)||1;for(let q=0;q<3;q++)n[i+q]=d[q]/l;u[i/3*2]=Math.atan2(x,z)*1.2;u[i/3*2+1]=y}
  const G=new T.BufferGeometry();G.setAttribute('position',new T.Float32BufferAttribute(P,3));G.setAttribute('normal',new T.BufferAttribute(n,3));G.setAttribute('uv',new T.BufferAttribute(u,2));G.setIndex(I);return G}
// cone de luz visível no ar (ponta em 0, aberto para +z)
export function feixe(L,r0,r1,c){const g=new T.CylinderGeometry(r1,r0,L,48,20,true);g.translate(0,L/2,0);g.rotateX(Math.PI/2);const m=new T.ShaderMaterial({transparent:true,depthWrite:false,side:T.DoubleSide,blending:T.AdditiveBlending,uniforms:{o:{value:1},t:{value:0},c:{value:new T.Color(c)}},vertexShader:'varying vec3 N,E,P;varying float d;void main(){d=position.z/'+L.toFixed(2)+';N=normalize(normalMatrix*normal);vec4 w=modelMatrix*vec4(position,1.);P=w.xyz;vec4 v=viewMatrix*w;E=normalize(-v.xyz);gl_Position=projectionMatrix*v;}',fragmentShader:'varying vec3 N,E,P;varying float d;uniform float o,t;uniform vec3 c;void main(){float e=pow(abs(dot(normalize(N),normalize(E))),2.);float n=.7+.3*sin(P.x*3.+t)*sin(P.y*2.3-t*.8)*sin(P.z*2.+t*.6);gl_FragColor=vec4(c*o*e*n*pow(max(0.,1.-d),1.4),1.);}'});const q=new T.Mesh(g,m);q.renderOrder=4;return q}
// ---------- moldura e textos ----------
const SV=document.getElementById('s');export const a2=document.getElementById('a')?.getContext('2d'),tela=document.getElementById('c');
export const cantos=`<path d="M60 236V190H106M974 190H1020V236M1020 1454V1500H974M106 1500H60V1454" fill="none" stroke="${C}" stroke-width="7"/>`;
const somb=`<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b0906" stop-opacity=".85"/><stop offset=".55" stop-color="#0b0906" stop-opacity=".45"/><stop offset="1" stop-color="#0b0906" stop-opacity="0"/></linearGradient></defs><rect width="1080" height="640" fill="url(#g)"/>`;
export const poe=s=>{SV.innerHTML=somb+cantos+s};
export const legenda=(t,a,s,y=476)=>mono(t,a,s,y).replace('font-size="36"','font-size="40"').replace(MUTED,PAPER);
export const escuro=k=>`<rect width="1080" height="1920" fill="${INK}" opacity="${k}"/>`;
