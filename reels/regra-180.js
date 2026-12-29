const HE={shirt:C,hair:INK,collar:INK},SHE={shirt:PAPER,hair:DEEP,bun:1,collar:C};
// close de perfil: who 0 = ele, 1 = ela · dir 1 olha para a direita, -1 para a esquerda
function close(who,dir,tl,talk=1,bg=who){const o={...(who?SHE:HE),talk:talk?Math.max(0,Math.sin(tl*17))*(.55+.45*Math.sin(tl*6.3)):0,blink:tl%2.6>2.45},x=dir>0?-70:1030;
  const W=bg?'#2a1c07':STAGE;return `<rect width="960" height="820" fill="${W}"/>`+(bg?`<rect x="620" y="90" width="230" height="300" fill="${INK}"/><rect x="636" y="106" width="198" height="268" fill="#7d705b"/><path d="M735 106V374M636 240H834" stroke="${INK}" stroke-width="12"/>`:`<rect x="640" y="140" width="220" height="160" fill="${SHADE}" stroke="${INK}" stroke-width="12"/><path d="M660 284L730 200L780 250L806 226L842 284Z" fill="${DEEP}"/>`).replace(/^/,dir<0?'<g transform="translate(960 0) scale(-1 1)">':'<g>')+`</g><g transform="translate(${x} ${40+Math.sin(tl*2)*3}) scale(${dir*1.05} 1.05)">${bust(o)}</g>`}
const arrow=(x,y,dir,k=1,c=C)=>`<g transform="translate(${x} ${y}) scale(${dir*k} ${k})"><path d="M-80 0H60M24 -40L66 0L24 40" fill="none" stroke="${INK}" stroke-width="38" stroke-linejoin="round" stroke-linecap="round"/><path d="M-80 0H60M24 -40L66 0L24 40" fill="none" stroke="${c}" stroke-width="20" stroke-linejoin="round" stroke-linecap="round"/></g>`;
function wide(tl){const kk=.62;return `<rect width="960" height="820" fill="${STAGE}"/><rect y="640" width="960" height="180" fill="${DEEP}"/><path d="M0 640H960" stroke="${INK}" stroke-width="8"/><rect x="385" y="110" width="190" height="230" fill="${INK}"/><rect x="399" y="124" width="162" height="202" fill="#7d705b"/><path d="M480 124V326M399 225H561" stroke="${INK}" stroke-width="10"/>
  <g transform="translate(-30 210) scale(${kk})">${bust({...HE,talk:tl%1.6<.8?Math.max(0,Math.sin(tl*17)):0})}</g><g transform="translate(990 210) scale(${-kk} ${kk})">${bust({...SHE,talk:tl%1.6>=.8?Math.max(0,Math.sin(tl*17)):0})}</g>
  <path d="M250 640H710L740 690H220Z" fill="${SHADE}"/><path d="M220 690H740V712H220Z" fill="${INK}"/><rect x="270" y="712" width="26" height="108" fill="${INK}"/><rect x="664" y="712" width="26" height="108" fill="${INK}"/><rect x="400" y="600" width="44" height="46" rx="6" fill="${PAPER}"/><rect x="530" y="600" width="44" height="46" rx="6" fill="${C}"/>`}
// mapa visto de cima: ele à esquerda, ela à direita, linha horizontal em y=LY
const LY=400;
const person=(x,dir,c,hair)=>`<g transform="translate(${x} ${LY}) scale(${dir} 1)"><rect x="-32" y="-74" width="64" height="148" rx="30" fill="${c}"/><circle r="44" fill="${hair}"/><path d="M40 -16L66 0L40 16Z" fill="${PAPER}"/></g>`;
function cam(x,y,tx,ty,c=PAPER,cone=1){const a=Math.atan2(ty-y,tx-x)*180/Math.PI;return `<g transform="translate(${x} ${y}) rotate(${a})">${cone?`<path d="M30 0L420 -120V120Z" fill="${c}" opacity=".16"/>`:''}<rect x="-46" y="-32" width="64" height="64" rx="8" fill="${c}"/><path d="M14 0L42 -24V24Z" fill="${c}"/></g>`}
function map(line,side=0,sc='#2a1c07'){let g=`<rect width="960" height="820" fill="${CARD}"/>`;
  if(side)g+=`<rect y="${LY}" width="960" height="${820-LY}" fill="${sc}" opacity="${side}"/>`;
  g+=`<rect x="410" y="${LY-90}" width="140" height="180" rx="12" fill="${LINE}"/>`;
  if(line)g+=`<path d="M${480-440*line} ${LY}H${480+440*line}" stroke="${C}" stroke-width="9" stroke-dasharray="26 16"/>`;
  return g+person(250,1,C,INK).replace(`fill="${INK}"`,`fill="${INK}" stroke="${DEEP}" stroke-width="5"`)+person(710,-1,PAPER,DEEP)}
const pip=(x,inner,c)=>`<svg x="${x}" y="1364" width="272" height="196" viewBox="60 60 840 605" preserveAspectRatio="xMidYMid slice">${inner}</svg><rect x="${x}" y="1364" width="272" height="196" fill="none" stroke="${c}" stroke-width="7"/>`;
const tag=(s,c)=>`<g>${txt(660,1450,s[0],42,c)}${txt(660,1504,s[1],42,c)}</g>`;
function draw(t){const [n,a,tl,d]=cena(t);let v='',h='',b='';
  const plan=s=>txt(60,1440,s,40,MUTED,'m');
  if(n===0){const c=Math.floor(tl/1.07)%2;v=close(c,1,tl);b=plan(c?'> câmera 2: ela':'> câmera 1: ele');h=title(t,-1,[['Tem algo estranho'],['nessa conversa.',C]])}
  if(n===1){const e=out(p(tl,.05,.3)),k=back(p(tl,1.1,.25));v=`<rect width="960" height="820" fill="${INK}"/><svg x="${-480*(1-e)}" width="474" height="820" viewBox="180 0 474 820">${close(0,1,tl,tl%1.6<.8)}</svg><svg x="${486+480*(1-e)}" width="474" height="820" viewBox="180 0 474 820">${close(1,1,tl,tl%1.6>=.8,0)}</svg>`;
    if(k>0)v+=arrow(240,74,1,k)+arrow(726,74,1,k);b=plan('> ninguém se olha');h=title(t,a+.05,[['Os dois olham pro'],['mesmo lado.',C]])}
  if(n===2){v=wide(tl);b=plan('> plano aberto: frente a frente');h=title(t,a+.05,[['Na sala,'],['eles se olham.',C]])}
  if(n===3){v=map(io(p(tl,1.1,.9)));if(tl>1.6)v+=pop(tl,1.6,480,LY-230,txt(480,LY-200,'linha dos 180°',54,C,'mb','middle'));b=plan('> a mesma sala, vista de cima');h=title(t,a+.05,[['Existe uma linha'],['entre eles.',C]])}
  if(n===4){const s=CENAS[4][2]-a,q=CENAS[4][3],k1=tl>s+q*.36,k2=tl>s+q*.68;v=map(1,.9*p(tl,.1,.4))+txt(40,780,'lado escolhido',36,MUTED)+cam(560,700,250,LY,k1&&!k2?C:PAPER,k1&&!k2)+cam(400,700,710,LY,k2?C:PAPER,k2);
    b=(k1?pip(60,close(0,1,tl,!k2),C):'')+(k2?pip(350,close(1,-1,tl),C)+tag(['✓ eles','se olham'],'#33ff99'):'');h=title(t,a+.05,[['Câmera sempre'],['do mesmo lado.',C]])}
  if(n===5){const k=io(p(tl,.45,1.15)),y=LY+300*Math.cos(k*Math.PI),cr=y<LY; // a câmera dela atravessa a linha
    v=map(1,.9)+cam(560,700,250,LY,PAPER,0)+cam(400,y,710,LY,cr?'#ff4d3d':C,1);
    b=pip(60,close(0,1,tl,0),C)+pip(350,close(1,cr?1:-1,tl),cr?'#ff4d3d':C)+(cr?tag(['✗ mesmo','lado'],'#ff4d3d'):tag(['✓ eles','se olham'],'#33ff99'));h=title(t,a+.05,[['Cruzou a linha:'],['quebrou.',C]])}
  if(n===6){const c=Math.floor(tl/1.15)%2;v=close(c,c?-1:1,tl);b=plan('> dá pra quebrar, mas de propósito');h=title(t,a+.05,[['Regra dos 180°',C]],150)}
  show(t,n===7?endcard(t,a,[['Escolhe um lado'],['e fica nele.',C]],'> salva pra sua próxima gravação'):h+view(v)+FRAME+b)}
