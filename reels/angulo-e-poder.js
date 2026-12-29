// Câmera 3D de verdade: posição (altura e distância), mira e perspectiva. O personagem é sempre o mesmo desenho.
const HID=document.createElementNS('http://www.w3.org/2000/svg','svg');HID.setAttribute('width',0);HID.setAttribute('height',0);HID.style.position='absolute';document.body.append(HID);
function flat(str){ // achata o SVG em polígonos no espaço do desenho
  HID.innerHTML=str;const o=[];HID.querySelectorAll('path,circle').forEach(e=>{const m=e.getCTM(),T=(x,y)=>[m.a*x+m.c*y+m.e,m.b*x+m.d*y+m.f];const subs=[];
    if(e.tagName==='circle'){const x=+e.getAttribute('cx')||0,y=+e.getAttribute('cy')||0,r=+e.getAttribute('r');subs.push([[...Array(24)].map((_,i)=>T(x+Math.cos(i*Math.PI/12)*r,y+Math.sin(i*Math.PI/12)*r)),1])}
    else{let x=0,y=0,cur=null;for(const [,c,arg] of e.getAttribute('d').matchAll(/([MLHVZ])([^MLHVZ]*)/g)){const q=(arg.match(/-?\d*\.?\d+(?:e-?\d+)?/g)||[]).map(Number);
      if(c==='Z'){cur[1]=1;continue}if(c==='H'){for(x of q)cur[0].push(T(x,y));continue}if(c==='V'){for(y of q)cur[0].push(T(x,y));continue}
      for(let i=0;i<q.length;i+=2){x=q[i];y=q[i+1];if(c==='M'&&!i){cur=[[],0];subs.push(cur)}cur[0].push(T(x,y))}}}
    o.push({subs,fill:e.getAttribute('fill')||'#000',st:e.getAttribute('stroke'),sw:(+e.getAttribute('stroke-width')||0)*Math.sqrt(Math.abs(m.a*m.d-m.b*m.c)),op:e.getAttribute('opacity')||1})});return o}
const FIG=(tl)=>`<path d="M256 1150H470V1880H256Z M490 1150H704V1880H490Z" fill="${INK}"/><path d="M226 1850H466V1912H206Z M494 1850H734L754 1912H494Z" fill="${DEEP}"/>
  <path d="M150 829L104 1190H196L250 880Z" fill="${C}"/><path d="M810 829L856 1190H764L710 880Z" fill="#c98b00"/><path d="M108 1190H194L186 1290H120Z M852 1190H766L774 1290H840Z" fill="${SHADE}"/>
  <path d="M150 829L155 814H805L810 829L752 1180H208Z" fill="${C}"/><path d="M206 1160H754V1200H206Z" fill="${DEEP}"/>${face(tl%3)}<path d="M480 820H806L810 829L754 1160H480Z" fill="#d39201"/>`;
// câmera: h = altura (+ embaixo, - em cima), d = distância, ly = ponto mirado, f = foco
function shot(cm,tl,skin){const {h,d,ly,f}=cm,th=Math.atan2(ly-h,d),co=Math.cos(th),si=Math.sin(th);
  const cam=([X,Y,Z])=>{const y=Y-h,z=Z+d;return[X,y*co-z*si,z*co+y*si]},near=60;
  const prj=pts=>{const c=pts.map(cam),o=[];c.forEach((q,i)=>{const r=c[(i+1)%c.length];if(q[2]>near)o.push(q);if((q[2]>near)!==(r[2]>near)){const k=(near-q[2])/(r[2]-q[2]);o.push([mix(q[0],r[0],k),mix(q[1],r[1],k),near])}});return o.map(q=>[480+f*q[0]/q[2],410+f*q[1]/q[2]])};
  const quad=(pts,c)=>{const q=prj(pts);return q.length>2?poly(q,c):''};
  const W=1500,TOP=-1700,B=1500,E=1700,N=-3000;let g=`<rect width="960" height="820" fill="${INK}"/>`;
  g+=quad([[-W,TOP,E],[W,TOP,E],[W,B,E],[-W,B,E]],STAGE);
  for(let i=0;i<10;i++)for(let j=0;j<16;j++){const x=-W+i*300,z=N+j*300;if(z>=E)continue;const z2=Math.min(E,z+300);g+=quad([[x,B,z],[x+300,B,z],[x+300,B,z2],[x,B,z2]],(i+j)&1?DEEP:'#4d3003')}
  for(let j=0;j<8;j++){const z=N+j*600,z2=Math.min(E,z+600);if(z>=E)continue;g+=quad([[-W,TOP,z],[W,TOP,z],[W,TOP,z2],[-W,TOP,z2]],j&1?'#1b1307':'#231808')+quad([[-300,TOP,z+150],[300,TOP,z+150],[300,TOP,z2-150],[-300,TOP,z2-150]],PAPER);
    for(const s of[-1,1])g+=quad([[s*W,TOP,z],[s*W,TOP,z2],[s*W,B,z2],[s*W,B,z]],(j&1)^(s>0)?'#35240a':'#2a1c07')}
  for(const x of[-1150,650])g+=quad([[x,-900,E-1],[x+500,-900,E-1],[x+500,200,E-1],[x,200,E-1]],INK)+quad([[x+40,-860,E-2],[x+460,-860,E-2],[x+460,160,E-2],[x+40,160,E-2]],'#7d705b');
  g+=quad([...Array(20)].map((_,i)=>[Math.cos(i*Math.PI/10)*420,B-1,Math.sin(i*Math.PI/10)*170]),'#1d1303');
  for(const e of flat(skin?skin(FIG(tl)):FIG(tl))){let dd='',z=0,c=0;for(const [pts,cl_] of e.subs){const q=pts.map(([x,y])=>{const r=cam([x-480,y-412,0]);z+=r[2];c++;return[480+f*r[0]/r[2],410+f*r[1]/r[2]]});dd+='M'+q.map(v=>v.map(u=>u.toFixed(1)).join(' ')).join('L')+(cl_?'Z':'')}
    g+=`<path d="${dd}" fill="${e.fill}" opacity="${e.op}" ${e.st?`stroke="${e.st}" stroke-width="${(e.sw*f/(z/c)).toFixed(2)}" stroke-linejoin="round" stroke-linecap="round"`:''}/>`}
  return g}
const LOW={h:1330,d:1100,ly:420,f:800},MID={h:0,d:1500,ly:60,f:1000},HIGH={h:-1480,d:1050,ly:330,f:640};
const mc=(a,b,k)=>Object.fromEntries(Object.keys(a).map(q=>[q,mix(a[q],b[q],k)]));
const path=k=>k<.5?mc(LOW,MID,k*2):mc(MID,HIGH,k*2-1); // 0 baixa · .5 olhos · 1 alta
const SHESKIN=s=>s.split(C).join('@').split(PAPER).join('~').split('@').join('#d9cfba').split('~').join(PAPER).split('#c98b00').join('#a99f8a').split('#d39201').join('#b4ab9a');
const height=k=>txt(60,1445,'CÂMERA',36,PAPER)+`<rect x="236" y="1429" width="460" height="10" rx="5" fill="${LINE}"/><path d="M466 1416V1452" stroke="${MUTED}" stroke-width="5"/><rect x="${222+460*k}" y="1410" width="28" height="48" rx="6" fill="${C}"/>`+txt(726,1445,k<.33?'baixa':k>.67?'alta':'nos olhos',36,C);
function side(k){const y=mix(655,70,k),x=250-Math.sin(k*Math.PI)*70,tx=690,ty=mix(330,330,k),a=Math.atan2(ty-y,tx-x)*180/Math.PI;
  return `<rect width="960" height="820" fill="${CARD}"/><path d="M0 730H960" stroke="${DEEP}" stroke-width="12"/><path d="M250 655Q110 360 250 70" fill="none" stroke="${LINE}" stroke-width="10" stroke-dasharray="4 18" stroke-linecap="round"/>
  <g transform="translate(${tx} 0)"><path d="M-52 500H-6V720H-52Z M6 500H52V720H6Z" fill="${INK}" stroke="${LINE}" stroke-width="4"/><path d="M-62 290H62L54 510H-54Z" fill="${C}"/></g><g transform="translate(${tx+145} 92) scale(-.33 .33)">${head({})}</g>
  <g transform="translate(${x} ${y}) rotate(${a})"><path d="M40 0L520 -170V170Z" fill="${PAPER}" opacity=".14"/><rect x="-62" y="-42" width="86" height="84" rx="10" fill="${PAPER}"/><path d="M18 0L56 -32V32Z" fill="${PAPER}"/></g>`+txt(40,790,k<.33?'de baixo':k>.67?'de cima':'na altura dos olhos',38,MUTED)}
function draw(t){const [n,a,tl]=cena(t);let v='',h='',b='';
  const go=(k,sk)=>{v=shot(path(k),t,sk);b=height(k)};
  if(n===0){go(1-io(p(tl,.35,2.5)));h=title(t,-1,[['Quem manda'],['nessa cena?',C]],150)}
  if(n===1){const c=mc(LOW,{h:1400,d:960,ly:400,f:780},io(p(tl,0,3.6)));v=shot(c,t);b=height(0);h=title(t,a+.05,[['Câmera baixa:'],['gigante.',C]],150)}
  if(n===2){const c=mc(HIGH,{h:-1700,d:1000,ly:380,f:560},io(p(tl,0,3.6)));v=shot(c,t);b=height(1);h=title(t,a+.05,[['Câmera alta:'],['indefeso.',C]],150)}
  if(n===3){v=shot(mc(MID,{h:0,d:1350,ly:60,f:1000},io(p(tl,0,3.4))),t);b=height(.5);h=title(t,a+.05,[['Na altura dos olhos:'],['iguais.',C]])}
  if(n===4){const k=tl<1.9?io(p(tl,.4,1.4)):1-io(p(tl,2.4,1.4));v=side(k)+`<svg x="24" y="24" width="0" height="0"></svg>`;b=height(k);h=title(t,a+.05,[['Só a câmera'],['mudou de altura.',C]]);
    v+=`<svg x="330" y="420" width="250" height="250" viewBox="140 80 680 680">${shot(path(k),t)}</svg><rect x="330" y="420" width="250" height="250" fill="none" stroke="${C}" stroke-width="7"/>`}
  if(n===5){const vo=CENAS[5][2]-a,q=CENAS[5][3],e1=out(p(tl,.05,.3)),e2=out(p(tl,vo+q*.32,.3)),z=io(p(tl,0,4.6))*.6;
    const A=shot(mc(LOW,{h:1400,d:960,ly:400,f:780},z),t),B=shot(mc(HIGH,{h:-1700,d:1000,ly:380,f:560},z),t,SHESKIN);
    v=`<rect width="960" height="820" fill="${INK}"/><svg x="${-480*(1-e1)}" width="474" height="820" viewBox="243 0 474 820">${A}</svg><svg x="${486+480*(1-e2)}" width="474" height="820" viewBox="243 0 474 820">${B}</svg>`;
    const g=p(tl,vo+q*.72,.2),L=(x,s,on,c,f)=>`<rect x="${x}" y="1392" width="430" height="84" rx="10" fill="${on?c:CARD}" stroke="${LINE}" stroke-width="2"/>${txt(x+215,1447,s,38,on?f:MUTED,'mb','middle')}`;
    b=L(60,g?'manda':'de baixo',g,C,INK)+L(510,g?'obedece':'de cima',g,LINE,PAPER);h=title(t,a+.05,[['Um de baixo,'],['outro de cima.',C]])}
  if(n===6){const c=mc({h:1420,d:1500,ly:480,f:800},{h:1420,d:980,ly:400,f:780},io(p(tl,0,4.2)));v=shot(c,t);b=height(0);h=title(t,a+.05,[['Cidadão Kane',C]],150,404)+mono(t,a+.4,'> 1941, famoso pela câmera baixa')}
  show(t,n===7?endcard(t,a,[['Quem manda'],['na sua cena?',C]],'> salva pra próxima gravação'):h+view(v)+FRAME+b)}
