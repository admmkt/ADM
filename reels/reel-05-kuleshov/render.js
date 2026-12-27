// node render.js quadros <pasta>      -> todos os quadros (30 fps)
// node render.js teste <pasta> 1 5.2  -> só os instantes pedidos
const {chromium}=require('playwright'),path=require('path'),fs=require('fs');
(async()=>{const [mode,dir,...ts]=process.argv.slice(2),FPS=30;fs.mkdirSync(dir,{recursive:true});
const b=await chromium.launch({args:['--allow-file-access-from-files']});
const open=async()=>{const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>{console.error(e);process.exit(1)});await p.goto('file://'+path.join(__dirname,'index.html')+'?render');await p.evaluate(()=>window.ready);return p};
const dur=await(await open()).evaluate(()=>window.DUR);
const jobs=mode==='teste'?ts.map(t=>[+t,`t${t}.png`]):[...Array(Math.round(dur*FPS))].map((_,i)=>[i/FPS,String(i).padStart(5,'0')+'.jpg']);let n=0;
await Promise.all([...Array(4)].map(async()=>{const p=await open();while(n<jobs.length){const [t,f]=jobs[n++];await p.evaluate(t=>window.draw(t),t);await p.screenshot({path:path.join(dir,f),...(f.endsWith('jpg')?{type:'jpeg',quality:96}:{})})}}));
await b.close();console.log(jobs.length,'quadros')})();
