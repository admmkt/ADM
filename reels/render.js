// node render.js <reel> <pasta>          -> todos os quadros (30 fps)
// node render.js <reel> <pasta> 1 5.2    -> só os instantes pedidos (PNG)
const {chromium}=require('playwright'),path=require('path'),fs=require('fs');
(async()=>{const [reel,dir,...ts]=process.argv.slice(2),FPS=30;fs.mkdirSync(dir,{recursive:true});
const b=await chromium.launch({args:['--allow-file-access-from-files']});
const open=async()=>{const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>{console.error(e);process.exit(1)});await p.goto('file://'+path.join(__dirname,'index.html')+'?render&reel='+reel);await p.evaluate(()=>window.ready);return p};
const dur=await(await open()).evaluate(()=>DUR);
const jobs=ts.length?ts.map((t,i)=>[+t,String(i).padStart(2,'0')+'.png']):[...Array(Math.round(dur*FPS))].map((_,i)=>[i/FPS,String(i).padStart(5,'0')+'.jpg']);let n=0;
await Promise.all([...Array(3)].map(async()=>{const p=await open();while(n<jobs.length){const [t,f]=jobs[n++];await p.evaluate(t=>draw(t),t);await p.screenshot({path:path.join(dir,f),...(f.endsWith('jpg')?{type:'jpeg',quality:96}:{})})}}));
await b.close();console.log(reel,jobs.length,'quadros')})();
