// Recria as telas do app (medidas, cores e textos do aplicativo publicado). uso: node gera.js pasta_das_fontes logo.svg
const {chromium}=require('playwright'),fs=require('fs'),[,,F,L]=process.argv;(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:400,height:900},deviceScaleFactor:3});
const h=fs.readFileSync(__dirname+'/telas.html','utf8').replaceAll('url(F/','url(file://'+F+'/').replace('LOGO','data:image/svg+xml;base64,'+fs.readFileSync(L).toString('base64'));const f=F+'/../telas-tmp.html';fs.writeFileSync(f,h);await p.goto('file://'+f);await p.waitForTimeout(500);
for(const k of['botao','alarme','mapa','contatos'])await p.locator('#'+k).screenshot({path:__dirname+'/'+k+'.png'});await b.close()})();
