// Corredor em 3D real: d = distância da câmera ao personagem, f = distância focal
const W=900,TOP=-900,BOT=1500,END=6000,CX=480,CY=412;
function world(d,f,tl,brow=0){
  const pt=(X,Y,Z)=>{const k=f/(d+Z);return[CX+X*k,CY+Y*k]},near=-d+70;let g=`<rect width="960" height="820" fill="${INK}"/>`;
  const quad=(z0,z1,fn,c,x)=>{z0=Math.max(z0,near);return z1<=z0?'':poly(fn(z0,z1),c,x)};
  for(let z=END-300;z>near-300;z-=300){const o=(Math.round(z/300)&1);
    g+=quad(z,z+300,(a,b)=>[pt(-W,BOT,a),pt(W,BOT,a),pt(W,BOT,b),pt(-W,BOT,b)],o?DEEP:'#4d3003')
      +quad(z,z+300,(a,b)=>[pt(-W,TOP,a),pt(W,TOP,a),pt(W,TOP,b),pt(-W,TOP,b)],o?'#1b1307':'#231808')
      +quad(z,z+300,(a,b)=>[pt(-W,TOP,a),pt(-W,TOP,b),pt(-W,BOT,b),pt(-W,BOT,a)],o?'#35240a':'#3f2b0c')
      +quad(z,z+300,(a,b)=>[pt(W,TOP,a),pt(W,TOP,b),pt(W,BOT,b),pt(W,BOT,a)],o?'#2a1c07':'#322209');
    if(o)g+=quad(z+60,z+240,(a,b)=>[pt(-200,TOP,a),pt(200,TOP,a),pt(200,TOP,b),pt(-200,TOP,b)],PAPER);
    if(((Math.round(z/300)%4)+4)%4===1)for(const s of[-1,1])g+=quad(z-120,z+330,(a,b)=>[pt(s*W,-350,a),pt(s*W,-350,b),pt(s*W,BOT,b),pt(s*W,BOT,a)],INK)+quad(z-70,z+280,(a,b)=>[pt(s*W,-260,a),pt(s*W,-260,b),pt(s*W,BOT,b),pt(s*W,BOT,a)],s<0?SHADE:MUTED)}
  g+=poly([pt(-W,TOP,END),pt(W,TOP,END),pt(W,BOT,END),pt(-W,BOT,END)],DEEP)+poly([pt(-400,-490,END),pt(400,-490,END),pt(400,BOT,END),pt(-400,BOT,END)],C)+poly([pt(-330,-420,END),pt(330,-420,END),pt(330,BOT,END),pt(-330,BOT,END)],'#4d3003')+poly([pt(-230,-300,END),pt(230,-300,END),pt(230,100,END),pt(-230,100,END)],INK);
  const s=f/d;return g+`<g transform="translate(${CX} ${CY}) scale(${s}) translate(-480 -412)"><path d="M230 1100H470V1912H230Z M490 1100H730V1912H490Z" fill="${INK}"/><path d="M150 829L155 814H805L810 829L770 1180H190Z" fill="${C}"/><path d="M480 830H810L770 1180H480Z" fill="${INK}" opacity=".18"/>${face(tl%3,brow)}</g>`}
const FAR=5000,NEAR=430,K=.95;
const geo=(a,b,k)=>a*Math.pow(b/a,k); // interpolação geométrica: velocidade percebida constante
function sliders(cam,zoom){ // cam 0 longe → 1 perto · zoom 0 fechado → 1 aberto
  const row=(y,n,k,a,b,on)=>txt(60,y+11,n,36,PAPER)+`<rect x="236" y="${y-5}" width="500" height="10" rx="5" fill="${LINE}"/><rect x="236" y="${y-5}" width="${500*k}" height="10" rx="5" fill="${C}"/><rect x="${222+500*k}" y="${y-24}" width="28" height="48" rx="6" fill="${C}"/>`+txt(776,y+11,k<.5?a:b,34,MUTED);
  return row(1402,'CÂMERA',cam,'longe','perto')+row(1482,'ZOOM',zoom,'fechado','aberto')}
function topView(k){const cx=mix(70,330,k),X=520,B=880,h=66,y=360,s=(B-cx)/(X-cx)*h;let g=`<rect width="960" height="820" fill="${CARD}"/>`;
  g+=`<path d="M50 ${y}H400" stroke="${LINE}" stroke-width="12" stroke-dasharray="4 16"/>`;
  g+=poly([[cx,y],[B,y-s],[B,y+s]],PAPER,'opacity=".16"')+`<path d="M${B} ${y-s}L${cx} ${y}L${B} ${y+s}" fill="none" stroke="${PAPER}" stroke-width="5"/>`;
  for(let i=-5;i<=5;i++){const yy=y+i*62,on=Math.abs(i*62)<s-14;g+=`<rect x="${B}" y="${yy-27}" width="40" height="54" rx="6" fill="${on?C:LINE}"/>`}
  g+=`<rect x="${X-34}" y="${y-66}" width="68" height="132" rx="30" fill="${C}"/><circle cx="${X}" cy="${y}" r="40" fill="${INK}"/><path d="M${X-52} ${y}l18 -14v28z" fill="${PAPER}"/>`;
  g+=`<rect x="${cx-50}" y="${y-34}" width="62" height="68" rx="8" fill="${PAPER}"/><path d="M${cx+8} ${y}l30 -26v52z" fill="${PAPER}"/>`;
  return g+txt(40,776,'câmera',34,PAPER)+txt(X,776,'ele',34,C,'mb','middle')+txt(924,776,'fundo',34,C,'mb','end')}
function draw(t){const [n,a,tl]=cena(t);let v='',h='',b='';
  const dz=(k,br)=>{const d=geo(FAR,NEAR,k);v=world(d,K*d,t,br);b=sliders(k,k)};
  if(n===0){dz(io(p(tl,.25,2.7)),22*p(tl,1,.6));h=title(t,-1,[['Ele não se mexeu.'],['O mundo sim.',C]])}
  if(n===1){dz(1-io(p(tl,.3,2.7)),0);const o=cl(tl*5);v+=`<g opacity="${o}" stroke="${PAPER}" stroke-width="5" stroke-dasharray="16 12"><path d="M0 148H960M0 621H960"/></g>`;h=title(t,a+.05,[['Olha o rosto:'],['mesmo tamanho.',C]])}
  if(n===2){const k=io(p(tl,.7,2)),d=geo(2300,800,k);v=world(d,.55*2300,t);b=sliders(k,0);h=title(t,a+.05,[['Câmera perto:'],['ele cresce.',C]])}
  if(n===3){const k=io(p(tl,.6,1.9)),f=geo(.55*2300,.55*800,k);v=world(800,f,t);b=sliders(1,k);h=title(t,a+.05,[['Zoom abre:'],['ele diminui.',C]])}
  if(n===4){dz(tl<2.2?io(p(tl,.35,1.75)):1-io(p(tl,2.3,1.5)),0);h=title(t,a+.05,[['Os dois juntos:'],['só o fundo muda.',C]])}
  if(n===5){const k=io(p(tl,.7,2.3));v=topView(k);b=sliders(k,k);h=title(t,a+.05,[['Lente aberta'],['mostra mais fundo.',C]])}
  if(n===6){dz(io(p(tl,.4,3)),18*p(tl,1.4,.6));h=title(t,a+.05,[['Dolly zoom',C]],170,404)+mono(t,a+.4,'> Um Corpo que Cai (1958) · Tubarão (1975)')}
  show(t,n===7?endcard(t,a,[['Vai andando'],['e abrindo'],['o zoom.',C]],'> salva pra testar no celular'):h+view(v)+FRAME+b,shake(t,[2.98]))}
