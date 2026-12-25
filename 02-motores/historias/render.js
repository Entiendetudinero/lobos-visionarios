// Uso: node render.js piezas/x.json carpeta_salida -> <id>.jpg (1080x1920, historias de Instagram)
const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const [,,spec,out]=process.argv;const S=JSON.parse(fs.readFileSync(spec));fs.mkdirSync(out,{recursive:true});
const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});
await p.goto('file://'+__dirname+'/historia.html');await p.evaluate(()=>document.fonts.ready);
for(let i=0;i<S.length;i++){await p.evaluate(([S,i])=>slide(S,i),[S,i]);await p.waitForTimeout(120);await p.screenshot({path:`${out}/${S[i].id}.jpg`,type:'jpeg',quality:90})}
await b.close();console.log(out,S.length,'historias')})();
