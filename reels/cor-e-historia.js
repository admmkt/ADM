// Um desenho só. Cada "filme" é uma troca de paleta, cor por cor, sem tocar no traço.
const WIN='#7d705b',WALL2='#2a1c07',EYE='#fffaf0';
const KEYS=[INK,STAGE,DEEP,C,PAPER,SHADE,MUTED,WIN,WALL2,EYE];
const P={ambar:KEYS,
 romance:['#4a1530','#f0a183','#c4574f','#ffd98a','#ffe9d6','#f5b595','#e58f86','#ffc9a0','#dd8570','#ffffff'],
 terror: ['#020604','#13211a','#0b1510','#6f8f2f','#a9bf9c','#47614e','#2c4337','#3f5a2a','#0d1812','#d9e6cf'],
 scifi:  ['#070a26','#1d2168','#43187a','#ff46b8','#c4f5ff','#5f82ea','#7159d0','#16d9f5','#15184d','#ffffff'],
 matrix: ['#010a04','#0d2a18','#0a3d1f','#7dff9a','#c6f2c9','#4f9463','#3b7a50','#1f6b38','#0a2012','#eafff0']};
const hexmix=(a,b,k)=>'#'+[1,3,5].map(i=>Math.round(mix(parseInt(a.slice(i,i+2),16),parseInt(b.slice(i,i+2),16),k)).toString(16).padStart(2,'0')).join('');
const blend=(a,b,k)=>a.map((c,i)=>hexmix(c,b[i],k));
const paint=(s,pal)=>s.replace(/#[0-9a-f]{6}/gi,h=>{const i=KEYS.indexOf(h.toLowerCase());return i<0?h:pal[i]});
function room(tl){const fl=Math.sin(tl*11)*5+Math.sin(tl*17)*3,sw=Math.sin(tl*1.5)*1.2;
  return `<rect width="960" height="820" fill="${STAGE}"/><path d="M0 0H330V640H0Z" fill="${WALL2}"/><rect y="640" width="960" height="180" fill="${DEEP}"/>
  <path d="M650 640H860L960 760V820H560Z" fill="${C}" opacity=".35"/>
  <rect x="622" y="140" width="266" height="506" fill="${INK}"/><rect x="646" y="164" width="218" height="482" fill="${C}"/>
  <g transform="translate(0 ${Math.sin(tl*1.7)*1.5})"><circle cx="755" cy="284" r="45" fill="${INK}"/><path d="M738 318H772V350L828 374L842 520L816 526L806 470V646H764V540H746V646H704V470L694 526L668 520L682 374L738 350Z" fill="${INK}"/></g>
  <path d="M622 140L560 112V690L622 646Z" fill="${SHADE}"/><circle cx="576" cy="420" r="9" fill="${INK}"/>
  <rect x="330" y="130" width="190" height="230" fill="${INK}"/><rect x="344" y="144" width="162" height="202" fill="${WIN}"/><circle cx="452" cy="196" r="30" fill="${PAPER}"/><path d="M344 346V292L380 256L420 300L456 270L506 318V346Z" fill="${WALL2}"/><path d="M425 144V346M344 245H506" stroke="${INK}" stroke-width="9"/>
  <g transform="rotate(${sw} 200 0)"><path d="M200 0V70" stroke="${INK}" stroke-width="8"/><path d="M136 130L168 66H232L264 130Z" fill="${C}"/></g>
  <g transform="translate(-70 232) scale(.68)">${bust({shirt:PAPER,hair:DEEP,bun:1,collar:C,blink:tl%2.7>2.55})}</g>
  <path d="M120 690H600L640 750H80Z" fill="${SHADE}"/><path d="M80 750H640V776H80Z" fill="${INK}"/><path d="M120 776V820M600 776V820" stroke="${INK}" stroke-width="24"/>
  <rect x="452" y="610" width="26" height="94" fill="${PAPER}"/><path d="M465 ${556-fl}L482 590L474 608H456L448 590Z" fill="${C}"/>
  <path d="M520 620H568L560 668H528Z M541 668H547V704H541Z M524 704H564V711H524Z" fill="${PAPER}"/><path d="M523 636H565L560 668H528Z" fill="${C}"/>`}
const swatch=(pal,k=1)=>[1,2,3,4,0].map((q,i)=>{const z=back(cl(k*5-i*.6));return z<=0?'':`<rect x="${60+i*178}" y="${1392+42*(1-z)}" width="166" height="${84*z}" rx="10" fill="${pal[q]}" stroke="${LINE}" stroke-width="3"/>`}).join('');
const fader=(y,n,k,a,b)=>txt(60,y+11,n,34,PAPER)+`<rect x="250" y="${y-5}" width="486" height="10" rx="5" fill="${LINE}"/><rect x="${236+486*k}" y="${y-24}" width="28" height="48" rx="6" fill="${C}"/>`+txt(776,y+11,k<.5?a:b,34,MUTED);
function draw(t){const [n,a,tl]=cena(t);let v='',h='',b='';const F=['romance','terror','scifi'];
  const film=(k,l)=>{v=paint(room(tl),P[k]);b=swatch(P[k],cl(tl/.5));h=title(t,a+.05,l)};
  if(n===0){const k=F[Math.floor(tl/.64)%3];v=paint(room(t),P[k]);b=swatch(P[k]);h=title(t,-1,[['Mesma cena.'],['Três filmes.',C]],150)}
  if(n===1)film('romance',[['Quente e clara:'],['romance.',C]]);
  if(n===2)film('terror',[['Verde e escura:'],['terror.',C]]);
  if(n===3)film('scifi',[['Azul com rosa:'],['ficção científica.',C]]);
  if(n===4){const s=room(tl),w=Math.sin(Math.max(0,tl-1.2)*1.7)*110,e=out(p(tl,.05,.45)),x1=320*e+w*e,x2=960-(320*e)+w*e*.8;
    v=paint(s,P.terror)+`<svg width="${x1}" height="820" viewBox="0 0 ${x1} 820">${paint(s,P.romance)}</svg><svg x="${x2}" width="${960-x2}" height="820" viewBox="${x2} 0 ${960-x2} 820">${paint(s,P.scifi)}</svg><path d="M${x1} 0V820M${x2} 0V820" stroke="${PAPER}" stroke-width="7"/>`;
    b=['romance','terror','ficção'].map((q,i)=>`<rect x="${60+i*300}" y="1392" width="280" height="84" rx="10" fill="${P[F[i]][[1,3,2][i]]}"/>${txt(200+i*300,1447,q,38,i<2?INK:'#ffffff','mb','middle')}`).join('');h=title(t,a+.05,[['O desenho é'],['o mesmo.',C]],150)}
  if(n===5){const vo=CENAS[5][2]-a,c=io(p(tl,vo+.75,.8)),l=io(p(tl,vo+1.75,.8)); // primeiro esfria, depois escurece
    const cold=P.romance.map((x,i)=>hexmix(x,['#1d3a3a','#7fa79a','#4f7a72','#c9dd8a','#e3efdf','#9dbdaa','#7f9f93','#a9c9a0','#6a9186','#ffffff'][i],c));
    v=paint(room(tl),blend(cold,P.terror,l));b=fader(1402,'COR',c,'quente','fria')+fader(1482,'LUZ',l,'clara','escura');h=title(t,a+.05,[['Esfria. Escurece.'],['Mudou o clima.',C]])}
  if(n===6){const k=io(p(tl,.5,.9));v=paint(room(tl),blend(P.ambar,P.matrix,k));b=swatch(blend(P.ambar,P.matrix,k));h=title(t,a+.05,[['Color grading',C]],150,404)+mono(t,a+.4,'> Matrix (1999): verde na simulação')}
  show(t,n===7?endcard(t,a,[['Escolhe a cor'],['antes da cena.',C]],'> comenta: qual filme você veria?'):h+view(v)+FRAME+b)}
