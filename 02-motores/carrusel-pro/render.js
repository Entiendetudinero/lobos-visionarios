// Uso: node render.js piezas/x.json carpeta_salida  -> 01.jpg, 02.jpg ... (1080x1350, JPEG para la API de Instagram)
const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const [,,spec,out]=process.argv;const S=JSON.parse(fs.readFileSync(spec));fs.mkdirSync(out,{recursive:true});
const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:1});
await p.goto('file://'+__dirname+'/carrusel.html');await p.evaluate(()=>document.fonts.ready);
for(let i=0;i<S.length;i++){await p.evaluate(([S,i])=>slide(S,i),[S,i]);await p.waitForTimeout(120);await p.screenshot({path:`${out}/${String(i+1).padStart(2,'0')}.jpg`,type:'jpeg',quality:90})}
await b.close();console.log(out,S.length,'láminas')})();
