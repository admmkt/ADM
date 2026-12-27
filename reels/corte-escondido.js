// Plano de acompanhamento: ele anda, o cenário corre. A coluna cobre a tela em CORTE e ali os takes trocam.
const V=300,FLOOR=700,CORTE=3.3,CW=1260,CV=1500; // CV: velocidade da coluna em primeiro plano
function limb(x0,y0,x1,y1,l,dir,w,c){ // cinemática inversa simples de duas partes
  const dx=x1-x0,dy=y1-y0,d=Math.min(Math.hypot(dx,dy),2*l-.5),a=Math.atan2(dy,dx),k=Math.acos(d/(2*l)),kx=x0+Math.cos(a-dir*k)*l,ky=y0+Math.sin(a-dir*k)*l;
  return `<path d="M${x0} ${y0}L${kx} ${ky}L${x0+Math.cos(a)*d} ${y0+Math.sin(a)*d}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linejoin="round" stroke-linecap="round"/>`}
function foot(ph){ph=((ph%1)+1)%1;return ph<.5?[75-300*ph,0,0]:(k=>[-75+150*(k*k*(3-2*k)),-Math.sin(k*Math.PI)*46,Math.sin(k*Math.PI)*-16])((ph-.5)*2)}
function walker(ts,tk){const bob=Math.abs(Math.sin(ts*2*Math.PI))*-9,hx=480,hy=512+bob;
  const leg=(ph,c)=>{const [x,y,r]=foot(ph),ax=hx+x,ay=FLOOR-20+y;return limb(hx,hy,ax,ay,92,1,44,c)+`<g transform="translate(${ax} ${ay}) rotate(${-r})"><path d="M-24 -14H18L52 6V22H-24Z" fill="${tk===1?INK:PAPER}" stroke="${tk===1?DEEP:INK}" stroke-width="4"/></g>`};
  const sw=Math.sin(ts*2*Math.PI),arm=(s,c,item)=>{const x=hx+4+s*62,y=hy-32+Math.abs(s)*-10;let g=limb(hx+4,hy-168,x,y,72,-1,34,c)+`<circle cx="${x}" cy="${y}" r="17" fill="${PAPER}"/>`;
    if(item)g+=tk===1?`<g transform="translate(${x} ${y})"><path d="M-24 14V-4H24V14" fill="none" stroke="${INK}" stroke-width="9"/><rect x="-66" y="14" width="132" height="88" rx="8" fill="${DEEP}" stroke="${INK}" stroke-width="6"/><path d="M-66 50H66" stroke="${INK}" stroke-width="6"/><rect x="-11" y="42" width="22" height="18" fill="${PAPER}"/></g>`
      :`<g transform="translate(${x} ${y})"><path d="M-14 8V-6H14V8" fill="none" stroke="${INK}" stroke-width="7"/><path d="M-46 8H46L58 108H-58Z" fill="${SHADE}" stroke="${INK}" stroke-width="6"/><circle cx="0" cy="58" r="20" fill="${DEEP}"/></g>`;return g};
  return `<ellipse cx="490" cy="${FLOOR+6}" rx="150" ry="13" fill="${INK}" opacity=".4"/>${arm(-sw,'#b37b00')}${leg(ts+.5,'#1a130b')}${leg(ts,INK)}
  <path d="M${hx-54} ${hy+16}L${hx-60} ${hy-150}L${hx-30} ${hy-196}H${hx+38}L${hx+64} ${hy-150}L${hx+52} ${hy+16}Z" fill="${C}"/>
  ${tk===2?[-128,-86,-44].map(y=>`<path d="M${hx-58} ${hy+y}H${hx+60}" stroke="${INK}" stroke-width="15"/>`).join(''):''}
  <g transform="translate(${hx-155} ${hy-400}) scale(.33)">${head({})}</g><path d="M${hx-34} ${hy-190}L${hx+34} ${hy-182}" stroke="${INK}" stroke-width="17"/>${arm(sw,C,1)}`}
function room(ts){let g=`<rect width="960" height="820" fill="${STAGE}"/><rect y="${FLOOR-40}" width="960" height="200" fill="${DEEP}"/><path d="M0 ${FLOOR-40}H960" stroke="${INK}" stroke-width="8"/>`;const ox=ts*V;
  for(let i=Math.floor((ox-500)/310);i*310<ox+1100;i++){const x=i*310-ox,m=((i%4)+4)%4;
    g+=`<path d="M${x} ${FLOOR-36}L${x-90} 820" stroke="#5c3902" stroke-width="5"/>`;
    if(m===0)g+=`<rect x="${x}" y="150" width="190" height="250" fill="${INK}"/><rect x="${x+14}" y="164" width="162" height="222" fill="#7d705b"/><path d="M${x+95} 164V386M${x+14} 275H${x+176}" stroke="${INK}" stroke-width="10"/>`;
    if(m===1)g+=`<rect x="${x+20}" y="190" width="150" height="110" fill="${SHADE}" stroke="${INK}" stroke-width="10"/><path d="M${x+34} 288L${x+80} 230L${x+112} 262L${x+132} 244L${x+158} 288Z" fill="${DEEP}"/>`;
    if(m===2)g+=`<path d="M${x+80} 0V120" stroke="${INK}" stroke-width="8"/><path d="M${x+30} 170L${x+58} 116H${x+102}L${x+130} 170Z" fill="${C}"/>`;
    if(m===3)g+=`<path d="M${x+50} 660L${x+38} 570H${x+122}L${x+110} 660Z" fill="${SHADE}"/><path d="M${x+80} 570V430M${x+80} 540L${x+26} 470M${x+80} 520L${x+136} 450" stroke="${MUTED}" stroke-width="16" stroke-linecap="round"/>`}
  return g}
const pillar=(x,w)=>x>970||x+w<-10?'':`<rect x="${x}" y="-10" width="${w}" height="840" fill="#171008"/><rect x="${x}" y="-10" width="14" height="840" fill="${DEEP}"/><rect x="${x+w-14}" y="-10" width="14" height="840" fill="${LINE}"/>`;
const colX=ts=>480-CW/2-(ts-CORTE)*CV;
function scene(ts,tk,cols=1){tk=tk||(ts<CORTE?1:2);
  return room(ts)+walker(ts,tk)+(cols?pillar(480-(ts-1.35)*CV,150)+pillar(colX(ts),CW)+pillar(480-(ts-5.05)*CV,150):'')}
// timeline: mostra um clipe só até o corte ser revelado
function strip(ts,split){const y=1392,h=84,W=880,X=60,k=cl(ts/5.6),cx=X+W*CORTE/5.6,g=10*split;const clip=(x,w,s,c,f)=>`<rect x="${x+3}" y="${y+6}" width="${w-6}" height="${h-12}" rx="6" fill="${c}"/>`+txt(x+w/2,y+53,s,32,f,'mb','middle');
  let r=`<rect x="${X}" y="${y}" width="${W}" height="${h}" fill="${CARD}" stroke="${LINE}" stroke-width="2"/>`;
  r+=split?clip(X,cx-X-g,'TAKE 1',DEEP,PAPER)+clip(cx+g,X+W-cx-g,'TAKE 2',C,INK):clip(X,W,'CENA_01',C,INK);
  const x=X+W*k;return r+`<path d="M${x} ${y-18}V${y+h+12}" stroke="${PAPER}" stroke-width="5"/><path d="M${x-14} ${y-30}h28v14l-14 14l-14-14z" fill="${PAPER}"/>`}
const POSE=CORTE+.02;
const half=(tk,x,w,ts=POSE)=>`<svg x="${x}" y="0" width="${w}" height="820" viewBox="250 0 470 820" preserveAspectRatio="xMidYMid slice">${scene(ts,tk,0)}</svg>`;
function draw(t){const [n,a,tl,d]=cena(t);let v='',h='',b='';
  if(n===0){v=scene(tl);b=strip(tl,0);h=tl<4.35?title(t,-1,[['Tem um corte'],['nessa cena.',C]]):title(t,a+4.35,[['Você viu?',C]],170)}
  if(n===1){const ts=1.9+tl*.62;v=scene(Math.min(ts,CORTE+.45));b=strip(ts,0);h=title(t,a+.05,[['Olha de novo.']],150)}
  if(n===2){const k=p(tl,0,2.2),ts=2.55+(CORTE-2.55)*(1-Math.pow(1-k,1.6)),on=p(tl,2.25,.2);v=scene(ts,1);
    if(on)v+=`<g opacity="${on}"><path d="M480 0V820" stroke="${C}" stroke-width="8" stroke-dasharray="26 18"/><rect x="330" y="350" width="300" height="120" rx="10" fill="${C}"/>${txt(480,434,'CORTE',74,INK,'h','middle')}</g>`;
    b=strip(ts,out(on));h=title(t,a+.05,[['O corte está'],['atrás da coluna.',C]])}
  if(n===3){const e=out(p(tl,.1,.35)),run=tl*.8;v=`<rect width="960" height="820" fill="${INK}"/>`+half(1,-476*(1-e),474,POSE+run)+half(2,486+476*(1-e),474,POSE+run)+`<g opacity="${e}"><rect x="0" y="0" width="190" height="66" fill="${INK}"/>${txt(24,46,'TAKE 1',36,PAPER)}<rect x="486" y="0" width="190" height="66" fill="${INK}"/>${txt(510,46,'TAKE 2',36,C)}</g>`;b=strip(CORTE,1);h=title(t,a+.05,[['São dois takes.'],['O passo continua.',C]])}
  if(n===4){v=`<rect width="960" height="820" fill="${INK}"/>`+half(1,0,474)+half(2,486,474);
    const [dy,ab]=[CENAS[4][2]-a,CENAS[4][3]],at=[.44,.62,.8].map(q=>dy+ab*q);
    [['camisa',240,392,120],['mala',290,524,112],['sapato',270,662,112]].forEach(([s,x,y,r],i)=>{const k=p(tl,at[i],.25);if(!k)return;const q=back(k);
      for(const o of[0,486])v+=`<ellipse cx="${o+x}" cy="${y}" rx="${r*q}" ry="${r*.8*q}" fill="none" stroke="${PAPER}" stroke-width="7"/>`});
    b=[0,1,2].map(i=>{const k=p(tl,at[i],.2);return `<g opacity="${.25+.75*k}"><rect x="${60+i*300}" y="1392" width="280" height="84" rx="10" fill="${k?C:CARD}" stroke="${LINE}" stroke-width="2"/>${txt(200+i*300,1447,['1 camisa','2 mala','3 sapato'][i],38,k?INK:MUTED,'mb','middle')}</g>`}).join('');
    h=title(t,a+.05,[['Mudaram'],['3 coisas.',C]],150)}
  if(n===5){const L=[['Cobre a lente','coluna, parede, uma pessoa'],['Corta nesse quadro','com a tela toda escura'],['Retoma o movimento','mesmo lado, mesmo ritmo']],s=CENAS[5][2]-a,q=[.16,.4,.68].map(k=>s+CENAS[5][3]*k);
    v=`<rect width="960" height="820" fill="${CARD}"/>`+L.map(([x,y],i)=>pop(tl,q[i],480,150+i*260,`<rect x="40" y="${50+i*258}" width="140" height="200" rx="14" fill="${C}"/>${txt(110,188+i*258,i+1,130,INK,'h','middle')}${txt(216,146+i*258,x,70,PAPER,'h')}${txt(218,206+i*258,y,37,MUTED,'m')}`)).join('');
    b=strip(CORTE,1);h=title(t,a+.05,[['A receita',C]],170)}
  if(n===6){const ts=(tl*1.02)%5.6;v=scene(ts);b=strip(ts,1);h=title(t,a+.05,[['Corte escondido',C]],150,404)+mono(t,a+.5,'> Festim Diabólico, Hitchcock (1948)')}
  show(t,n===7?endcard(t,a,[['Quantas'],['mudanças'],['você viu?',C]],'> comenta: 0, 1, 2 ou 3'):h+view(v)+FRAME+b,shake(t,[CENAS[2][0]+2.25]))}
