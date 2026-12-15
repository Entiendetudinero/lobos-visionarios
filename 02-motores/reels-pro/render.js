// Uso: node render.js escenas.json salida.mp4 [meta.json]  -> vídeo mudo + salida.eventos.json (momentos para SFX)
// MB=1 (por defecto) renderiza a 60 fps y mezcla cada 2 fotogramas -> 30 fps con desenfoque de movimiento natural.
// HILOS=3 páginas de Chromium en paralelo.
const {chromium}=require('playwright');const fs=require('fs');const {execSync}=require('child_process');
(async()=>{const [,,spec,out,metaF]=process.argv;const scenes=JSON.parse(fs.readFileSync(spec));const meta=metaF?JSON.parse(fs.readFileSync(metaF)):{};
const MB=process.env.MB!=='0',H=+(process.env.HILOS||3),fps=MB?60:30;
const b=await chromium.launch();const pages=[];let tot,ev;
for(let k=0;k<H;k++){const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});await p.goto('file://'+__dirname+'/engine.html');await p.evaluate(()=>document.fonts.ready);
 const r=await p.evaluate(([s,m])=>setup(s,m),[JSON.parse(JSON.stringify(scenes)),meta]);tot=r.tot;ev=r.ev;pages.push(p)}
fs.writeFileSync(out.replace(/\.mp4$/,'')+'.eventos.json',JSON.stringify({tot,ev}));
const dir=out+'_frames';fs.rmSync(dir,{recursive:true,force:true});fs.mkdirSync(dir);const n=Math.round(tot*fps);
await Promise.all(pages.map(async(p,k)=>{for(let i=k;i<n;i+=H){await p.evaluate(t=>render(t),i/fps);await p.screenshot({path:`${dir}/${String(i).padStart(5,'0')}.jpg`,type:'jpeg',quality:92})}}));
await b.close();
const vf=MB?'-vf "tmix=frames=2:weights=1 1,fps=30"':'';
execSync(`ffmpeg -y -loglevel error -framerate ${fps} -i ${dir}/%05d.jpg ${vf} -c:v libx264 -preset slow -pix_fmt yuv420p -crf 18 -movflags +faststart ${out}`);
fs.rmSync(dir,{recursive:true,force:true});console.log(out,tot.toFixed(1)+'s');})();
