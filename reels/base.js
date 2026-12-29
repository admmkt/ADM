// Identidade: Pires Softwares, "Circuito Âmbar". Para testar vermelho: C='#ff3b30', DEEP='#7a1410'
const C='#ffb000',DEEP='#7a4b00',INK='#0b0906',PAPER='#efe6d2',MUTED='#9c8f78',LINE='#3a2e1c',CARD='#14100a',SHADE='#cdb98d',STAGE='#35240a';
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),p=(t,a,d)=>cl((t-a)/d);
const out=x=>1-Math.pow(1-x,3),io=x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2,back=x=>1+2.2*Math.pow(x-1,3)+1.2*Math.pow(x-1,2);
const rnd=n=>{const x=Math.sin(n*127.1+11.7)*43758.5453;return x-Math.floor(x)};
const mctx=document.createElement('canvas').getContext('2d');
const width=(s,z)=>{mctx.font=`700 ${z}px Chakra`;return mctx.measureText(s).width};
const pop=(t,a,cx,cy,inner,from=.82)=>{const k=p(t,a,.22);return k<=0?'':`<g transform="translate(${cx} ${cy}) scale(${from+(1-from)*back(k)}) translate(${-cx} ${-cy})" opacity="${cl(k*4)}">${inner}</g>`};

// ---------- ROSTO ----------
function face(tl,brow=0){
  const b=p(tl,1.05,.07)-p(tl,1.17,.09), br=Math.sin(tl*2.2)*3;           // piscada e respiração sempre iguais
  const eye=x=>`<g transform="translate(${x} 412)"><path d="M-40 4 L-22 -16 H20 L40 2 L22 17 H-20 Z" fill="#fffaf0"/>
    <circle cx="0" cy="0" r="17" fill="${INK}"/><circle cx="6" cy="-6" r="4.5" fill="#fffaf0"/>
    <path d="M-44 -22 H44 V${-9+b*28} H-44 Z" fill="${x>480?SHADE:PAPER}"/><path d="M-42 ${-8+b*24} H42" stroke="${INK}" stroke-width="9" stroke-linecap="round"/></g>`;
  return `<g transform="translate(0 ${br*.6})"><path d="M150 830 L190 716 L390 640 H570 L770 716 L810 830 Z" fill="${C}"/>
    <path d="M480 640 H570 L770 716 L810 830 H480 Z" fill="${INK}" opacity=".18"/>
    <path d="M400 560 H560 V655 L480 722 L400 655 Z" fill="${SHADE}"/><path d="M400 610 L480 652 L560 610 V560 H400 Z" fill="${INK}" opacity=".25"/>
    <path d="M386 648 L480 724 L574 648 L596 676 L480 780 L364 676 Z" fill="${INK}"/></g>
  <g transform="translate(0 ${br})">
    <path d="M330 380 L296 372 L288 440 L312 484 H336 Z" fill="${PAPER}"/><path d="M630 380 L664 372 L672 440 L648 484 H624 Z" fill="${SHADE}"/>
    <path d="M328 240 H632 V500 L600 580 L528 632 H432 L360 580 L328 500 Z" fill="${PAPER}"/>
    <path d="M540 240 H632 V500 L600 580 L528 632 H488 L560 560 L580 470 L560 400 Z" fill="${SHADE}"/>
    <path d="M312 390 L304 250 L340 172 L420 134 H560 L632 176 L660 252 L648 390 H630 L618 306 L560 268 L440 286 L372 264 L344 312 L330 390 Z" fill="${INK}"/>
    <path d="M430 160 H548 L596 186" fill="none" stroke="${DEEP}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>
    ${eye(406)}${eye(554)}
    <path transform="translate(0 ${-brow})" d="M362 360 H446 M514 360 H598" stroke="${INK}" stroke-width="15" stroke-linecap="square"/>
    <path d="M486 412 L470 494 L484 508 H506" fill="none" stroke="${INK}" stroke-width="8" stroke-linejoin="round" stroke-linecap="round"/>
    <path d="M434 556 H526" stroke="${INK}" stroke-width="10" stroke-linecap="round"/><path d="M462 580 H500" stroke="${SHADE}" stroke-width="8" stroke-linecap="round"/>
  </g>`;
}
function chip(x,y,z,t,a){let q='';for(const k of[30,50,70])q+=`<path d="M${k} 4V12M${k} 88V96M4 ${k}H12M88 ${k}H96" stroke="${DEEP}" stroke-width="4" stroke-linecap="round"/>`;
  return `<g transform="translate(${x} ${y}) scale(${z/100})">${q}<rect x="12" y="12" width="76" height="76" rx="8" fill="none" stroke="${DEEP}" stroke-width="4"/>
  <g transform="translate(13 12) scale(.72)"><path d="M34 86V18H60L72 30V42L60 54H34" fill="none" stroke="${C}" stroke-width="9" stroke-linejoin="round" stroke-linecap="round" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="${1-io(p(t,a,.8))}"/><circle cx="34" cy="86" r="8" fill="${C}"/></g>
  ${t%1<.55?`<rect x="62" y="64" width="8" height="10" fill="${C}"/>`:''}</g>`}
function rain(t){const ch='01ABCDEF#$PIRESFILM<>/{}';let s='';const st=Math.floor(t*12);
  for(let i=0;i<27;i++){const sp=.35+rnd(i)*.5,h=Math.floor(st*sp+rnd(i+50)*70)%70;for(let k=0;k<13;k++){const r=h-k;if(r<0||r>49)continue;
    s+=`<text x="${i*40+10}" y="${r*40}" opacity="${(1-k/13)*.17}">${ch[Math.floor(rnd(i*31+r*7+Math.floor(st/5))*ch.length)].replace('<','&lt;')}</text>`}}
  return `<g class="m" font-size="28" fill="${C}">${s}</g>`}

// título: linhas [texto, cor]; tamanho automático até caber em 960
function title(t,a,lines,max=124,y0=430){const z=Math.min(max,...lines.map(l=>max*940/width(l[0],max))),lh=z*1.02;
  return lines.map((l,i)=>pop(t,a+i*.12,60,y0-(lines.length-1-i)*lh,`<text x="60" y="${y0-(lines.length-1-i)*lh}" class="h" font-size="${z}" fill="${l[1]||PAPER}">${l[0]}</text>`,.9)).join('')}
const mono=(t,a,s,y=476)=>{const n=Math.floor((t-a)*34);return n<=0?'':`<text x="62" y="${y}" class="m" font-size="36" fill="${MUTED}">${[...s].slice(0,n).join('').replace('>','&gt;')}</text>`};
const view=inner=>`<svg x="60" y="510" width="960" height="820" viewBox="0 0 960 820">${inner}</svg>`;
const FRAME=`<path d="M60 556V510H106M974 510H1020V556M1020 1284V1330H974M106 1330H60V1284" fill="none" stroke="${C}" stroke-width="7"/>`;
const txt=(x,y,s,z,f=PAPER,c='mb',a='start')=>`<text x="${x}" y="${y}" class="${c}" font-size="${z}" fill="${f}" text-anchor="${a}">${s}</text>`;
const poly=(pts,f,x='')=>`<path d="M${pts.map(q=>q.map(v=>v.toFixed(1)).join(' ')).join('L')}Z" fill="${f}" ${x}/>`;
// cartela final padrão
const endcard=(t,a,lines,cta)=>title(t,a+.05,lines,132,640)+`<g opacity="${p(t,a+.1,.15)}">${chip(60,790,250,t,a+.1)}</g>`+
  pop(t,a+.5,350,930,txt(352,916,'PIRES',132,PAPER,'h').replace('<text','<text letter-spacing="8"')+txt(358,992,'film'+(t%1<.55?'_':''),54,C).replace('<text','<text letter-spacing="19"'))+
  mono(t,a+1.1,cta,1160).replace('font-size="36"','font-size="44"').replace(MUTED,PAPER);
const show=(t,inner,dy=0)=>document.getElementById('s').innerHTML=`<rect width="1080" height="1920" fill="${INK}"/>${rain(t)}<g transform="translate(0 ${dy})">${inner}</g>`;
const shake=(t,ts)=>ts.reduce((q,x)=>{const d=t-x;return d>=0&&d<.2?q+Math.sin(d*75)*9*(1-d/.2):q},0);
const mix=(a,b,k)=>a+(b-a)*k;

// ---------- PERFIL (olhando para a direita) ----------
function head(o={}){const {hair=INK,bun=0,talk=0,blink=0}=o;return `
  ${bun?`<circle cx="262" cy="250" r="78" fill="${hair}"/>`:''}
  <path d="M390 560 L548 640 V760 H376 Z" fill="${SHADE}"/>
  <path d="M340 240 L420 150 H530 L572 240 L584 340 L576 384 L642 474 L596 494 L604 526 L588 546 L600 ${574+talk*16} L588 ${632+talk*16} L536 ${654+talk*12} L420 596 L340 480 Z" fill="${PAPER}"/>
  <path d="M340 440 L420 500 L470 590 L560 ${648+talk*12} L536 ${654+talk*12} L420 596 L340 480 Z" fill="${SHADE}"/>
  <path d="M588 ${546} H540 L548 ${552+talk*22} L596 ${556+talk*16} Z" fill="${INK}"/>
  <path d="M582 262 L560 146 L430 104 L320 150 L278 290 L296 470 L356 506 L384 400 L432 ${bun?400:372} L436 306 L520 ${bun?300:276} Z" fill="${hair}"/>
  <path d="M388 392 L424 376 L440 420 L416 470 H396 Z" fill="${SHADE}"/>
  <path d="M516 392 L560 376 L566 410 L524 416 Z" fill="#fffaf0"/><circle cx="552" cy="396" r="13" fill="${INK}"/>
  ${blink?`<path d="M508 370 H574 V414 H508Z" fill="${PAPER}"/><path d="M514 404 H566" stroke="${INK}" stroke-width="8"/>`:`<path d="M510 388 L566 372" stroke="${INK}" stroke-width="9" stroke-linecap="round"/>`}
  <path d="M506 344 L574 336" stroke="${INK}" stroke-width="14"/>`}
const bust=(o={})=>`<path d="M170 1200 L190 780 L370 690 L550 712 L660 790 L690 1200 Z" fill="${o.shirt||C}"/><path d="M170 1200 L190 780 L330 710 L380 1200 Z" fill="${INK}" opacity=".18"/>${head(o)}<path d="M366 676 L552 722 L546 758 L364 716 Z" fill="${o.collar||INK}"/>`;

// Cenas vêm da narração (voz/<reel>.js): [início, duração, início da fala, duração da fala]
const DUR=CENAS.at(-1)[0]+CENAS.at(-1)[1];
const cena=t=>{let n=CENAS.length-1;while(n&&t<CENAS[n][0]-1e-6)n--;return[n,CENAS[n][0],t-CENAS[n][0],CENAS[n][1]]};
