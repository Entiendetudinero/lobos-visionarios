// Uso: node render.js escenas.json salida.mp4 [meta.json]  -> vídeo mudo + salida.eventos.json (momentos para SFX)
const {chromium}=require('playwright');const fs=require('fs');const {execSync}=require('child_process');
(async()=>{const [,,spec,out,metaF]=process.argv;const scenes=JSON.parse(fs.readFileSync(spec));const meta=metaF?JSON.parse(fs.readFileSync(metaF)):{};
const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});
await p.goto('file://'+__dirname+'/engine.html');await p.evaluate(()=>document.fonts.ready);
const {tot,ev}=await p.evaluate(([s,m])=>setup(s,m),[scenes,meta]);fs.writeFileSync(out.replace(/\.mp4$/,'')+'.eventos.json',JSON.stringify({tot,ev}));
const dir=out+'_frames';fs.rmSync(dir,{recursive:true,force:true});fs.mkdirSync(dir);const fps=30,n=Math.round(tot*fps);
for(let i=0;i<n;i++){await p.evaluate(t=>render(t),i/fps);await p.screenshot({path:`${dir}/${String(i).padStart(5,'0')}.jpg`,type:'jpeg',quality:92})}
await b.close();
execSync(`ffmpeg -y -loglevel error -framerate ${fps} -i ${dir}/%05d.jpg -c:v libx264 -preset slow -pix_fmt yuv420p -crf 18 -movflags +faststart ${out}`);
fs.rmSync(dir,{recursive:true,force:true});console.log(out,tot.toFixed(1)+'s');})();
