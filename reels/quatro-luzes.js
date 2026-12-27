// Rosto em facetas 3D: cada plano tem uma direção e recebe luz conforme a posição da lâmpada.
const VT={top:[0,-176,52],tl:[-100,-170,30],fc:[0,-105,92],fl:[-88,-105,72],te:[-152,-95,-12],gb:[0,-34,94],bi:[-38,-38,92],bm:[-88,-48,80],bo:[-140,-32,28],nb:[0,2,86],si:[-32,4,56],sm:[-78,2,46],so:[-128,8,18],nt:[0,84,156],nw:[-36,96,86],ns:[0,108,98],ch:[-100,58,78],co:[-156,44,-14],nl:[-56,112,82],mc:[-52,150,76],ul:[0,136,106],ll:[0,150,98],lb:[0,172,102],lm:[-40,176,84],jo:[-146,134,-22],jm:[-108,150,42],jc:[-112,202,2],cs:[-46,236,66],cf:[0,206,90],cc:[0,242,88]};
const TRI='top tl fl|top fl fc|tl te fl|fc fl bm|fc bm bi|fc bi gb|fl te bm|te bo bm|gb bi nb|bi si nb|bi bm sm|bi sm si|bm bo sm|bo so sm|bo te co|bo co so|nb si nw|nb nw nt|nt nw ns|si sm ch|si ch nw|sm so ch|so co ch|nw ch nl|nw nl ns|ns nl ul|nl mc ul|ch co jm|co jo jm|ch jm nl|nl jm mc|ul mc ll|ll mc lb|mc lm lb|mc jm lm|jm jo jc|jm jc cs|jm cs lm|lb lm cf|lm cs cf|cf cs cc'.split('|').map(s=>s.split(' '));
const unit=v=>{const l=Math.hypot(...v);return v.map(x=>x/l)};
const FAC=[];for(const s of[1,-1])for(const f of TRI){const q=f.map(k=>[VT[k][0]*s,VT[k][1],VT[k][2]]),[A,B,D]=q,u=B.map((x,i)=>x-A[i]),w=D.map((x,i)=>x-A[i]);let nn=unit([u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]]);if(nn[2]<0)nn=nn.map(x=>-x);FAC.push([q,nn,f])}
const hx=(a,b,k)=>'#'+[1,3,5].map(i=>Math.round(mix(parseInt(a.slice(i,i+2),16),parseInt(b.slice(i,i+2),16),k)).toString(16).padStart(2,'0')).join('');
const TONE=['#1d1306','#5f431a',SHADE,PAPER],LIM=[.14,.4,.66];
const tone=d=>{let c=TONE[0];LIM.forEach((l,i)=>{c=hx(c,TONE[i+1],cl((d-l+.03)/.06))});return c};
function lit(L,tl=0,bgk=1){L=unit(L);const dot=n=>n[0]*L[0]+n[1]*L[1]+n[2]*L[2];
  const front=cl(L[2]),bg=hx('#120c04','#5c3b08',front*bgk),bl=cl((tl%3.1-2.9)/.06)-cl((tl%3.1-3.0)/.06);
  let g=`<rect width="960" height="820" fill="${bg}"/><g transform="translate(480 392) scale(1.42)">`;
  const sL=tone(dot(unit([-.5,-.5,.7]))),sR=tone(dot(unit([.5,-.5,.7]))),shirt=c=>c===PAPER?C:c===SHADE?'#c98b00':c===TONE[1]?DEEP:'#241704';
  const sh=n=>{const d=dot(unit(n));let c='#241704';[DEEP,'#c98b00',C].forEach((q,i)=>{c=hx(c,q,cl((d-LIM[i]+.03)/.06))});return c};
  g+=`<path d="M0 262L-70 240L-215 300L-260 420H0Z" fill="${sh([-.45,-.5,.75])}"/><path d="M0 262L70 240L215 300L260 420H0Z" fill="${sh([.45,-.5,.75])}"/>`;
  g+=`<path d="M-74 170H0V290L-74 246Z" fill="${tone(dot(unit([-.6,.35,.6]))-.15)}"/><path d="M74 170H0V290L74 246Z" fill="${tone(dot(unit([.6,.35,.6]))-.15)}"/><path d="M-80 236L0 292L80 236L92 256L0 330L-92 256Z" fill="${INK}"/>`;
  for(const s of[-1,1])g+=`<path d="M${s*150} -30L${s*182} -38L${s*188} 30L${s*168} 78L${s*148} 74Z" fill="${tone(dot(unit([s*.75,0,.6])))}"/>`;
  for(const [q,nn] of FAC){const c=tone(dot(nn));g+=`<path d="M${q.map(v=>v[0]+' '+v[1]).join('L')}Z" fill="${c}" stroke="${c}" stroke-width="1.2" stroke-linejoin="round"/>`}
  for(const s of[-1,1]){const e=dot(unit([s*.15,.5,.9])),w=tone(e+.12),dark=e<.05;
    g+=`<g transform="translate(${s*78} 6)"><path d="M-34 2L-16 -12H18L34 0L18 12H-16Z" fill="${dark?'#4a3514':w}"/><circle r="13" fill="${INK}"/>${dark?'':`<circle cx="${L[0]*6}" cy="${L[1]*6}" r="4" fill="#fffaf0"/>`}${bl>0?`<path d="M-38 -16H38V14H-38Z" fill="${w}"/>`:''}<path d="M-36 ${bl>0?10:-10}H36" stroke="${INK}" stroke-width="7" stroke-linecap="round"/></g><path d="M${s*40} -40L${s*124} -46" stroke="${INK}" stroke-width="13"/>`}
  g+=`<path d="M-46 151H46" stroke="${INK}" stroke-width="7" stroke-linecap="round"/><path d="M-160 -20L-178 -110L-150 -190L-80 -232H60L130 -205L176 -130L162 -20H150L138 -96L84 -132L-34 -120L-98 -138L-134 -92L-148 -20Z" fill="${INK}"/><path d="M-60 -206H50L92 -182" fill="none" stroke="${L[1]<-.3||front>.8?DEEP:'#2a1c07'}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/></g>`;
  return g}
const POS={frente:[0,-.12,1],lado:[-1,-.08,.12],baixo:[0,1,.42],cima:[0,-1,.2]},ORD=['frente','lado','baixo','cima'];
const lamp=(x,y,ang,k=1)=>`<g transform="translate(${x} ${y}) rotate(${ang}) scale(${k})"><path d="M20 -18L74 -46V46L20 18Z" fill="${C}"/><path d="M-26 -18H20V18H-26Z" fill="${PAPER}"/><path d="M-26 0H-52" stroke="${PAPER}" stroke-width="9" stroke-linecap="round"/></g>`;
const LP={frente:[104,716,-52],lado:[74,392,0],baixo:[480,768,-90],cima:[480,50,90]};
const btns=on=>ORD.map((s,i)=>`<rect x="${60+i*224}" y="1392" width="208" height="84" rx="10" fill="${on===s?C:CARD}" stroke="${LINE}" stroke-width="2"/>${txt(164+i*224,1447,s,38,on===s?INK:MUTED,'mb','middle')}`).join('');
function draw(t){const [n,a,tl]=cena(t);let v='',h='',b='';
  const pos=(s,prev,ls,y)=>{const k=io(p(tl,.02,.45)),L=POS[prev].map((x,i)=>mix(x,POS[s][i],k));v=lit(L,tl);const [x,yy,r]=LP[s];v+=pop(tl,.2,x,yy,s==='frente'?`<circle cx="${x}" cy="${yy}" r="52" fill="${C}"/><circle cx="${x}" cy="${yy}" r="30" fill="${PAPER}"/>`:lamp(x,yy,r));b=btns(s);h=title(t,a+.05,ls,130,y)};
  if(n===0){const w=tl*2.05-1.2,L=[Math.sin(w),-Math.cos(w)*.95,.32];v=lit(L,tl);const x=480+Math.sin(w)*395,y=410-Math.cos(w)*350;v+=lamp(x,y,Math.atan2(400-y,480-x)*180/Math.PI);
    const q=((w/(Math.PI/2))%4+4)%4;b=btns(q<.5||q>3.5?'cima':q>1.5&&q<2.5?'baixo':'lado');h=title(t,-1,[['Herói ou vilão?'],['Depende da luz.',C]])}
  if(n===1)pos('frente','cima',[['Luz de frente:'],['confiável.',C]]);
  if(n===2)pos('lado','frente',[['Luz de lado:'],['esconde algo.',C]]);
  if(n===3)pos('baixo','lado',[['Luz de baixo:'],['vilão.',C]]);
  if(n===4){pos('cima','baixo',[['Luz de cima:'],['mistério.',C]],404);h+=mono(t,a+.6,'> O Poderoso Chefão (1972)')}
  if(n===5){v=`<rect width="960" height="820" fill="${INK}"/>`+ORD.map((s,i)=>{const e=out(p(tl,.05+i*.16,.25)),x=(i%2)*484,y=(i>>1)*414;return `<g opacity="${e}"><svg x="${x}" y="${y}" width="476" height="406" viewBox="130 60 700 597" preserveAspectRatio="xMidYMid slice">${lit(POS[s],1)}</svg><rect x="${x}" y="${y+350}" width="170" height="56" fill="${INK}"/>${txt(x+18,y+390,s,34,C)}</g>`}).join('');b=btns('').replace(/fill="#9c8f78"/g,`fill="${PAPER}"`);h=title(t,a+.05,[['O rosto é'],['o mesmo.',C]],150)}
  if(n===6){const w=-.9+tl*1.35,L=[Math.sin(w),-Math.cos(w)*.95,.3];const on=p(tl,.35,.12);v=on?lit(L,tl,.3):lit(POS.frente,tl);if(on){const x=480+Math.sin(w)*385,y=410-Math.cos(w)*330,r=Math.atan2(400-y,480-x)*180/Math.PI;v+=`<g transform="translate(${x} ${y}) rotate(${r})"><path d="M30 -10L110 -60V60L30 10Z" fill="${PAPER}" opacity=".3"/><rect x="-86" y="-34" width="116" height="68" rx="12" fill="${LINE}" stroke="${PAPER}" stroke-width="6"/><circle cx="12" cy="-14" r="9" fill="${C}"/></g>`}
    b=txt(60,1447,'> quarto escuro + lanterna do celular',36,MUTED,'m');h=title(t,a+.05,[['Apaga tudo.'],['Usa a lanterna.',C]])}
  show(t,n===7?endcard(t,a,[['Herói ou vilão?'],['Você escolhe.',C]],'> salva e testa com a lanterna'):h+view(v)+FRAME+b)}
