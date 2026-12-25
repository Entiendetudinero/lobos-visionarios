// Uso: node render-video.js piezas/x.json carpeta_salida [segundos] -> <id>.mp4 animado (1080x1920, 30 fps, mudo)
const {chromium}=require('playwright');const fs=require('fs');const {execFileSync}=require('child_process');
(async()=>{const [,,spec,out,seg='7']=process.argv;const S=JSON.parse(fs.readFileSync(spec));fs.mkdirSync(out,{recursive:true});
const only=process.env.SOLO;const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+__dirname+'/historia.html');await p.evaluate(()=>{document.body.classList.add('anim');return document.fonts.ready});
const F=30*+seg;
for(let i=0;i<S.length;i++){if(only&&!S[i].id.includes(only))continue;const tmp=fs.mkdtempSync('/tmp/hv');
 await p.evaluate(([S,i])=>slide(S,i),[S,i]);await p.waitForTimeout(80);
 for(let f=0;f<F;f++){await p.evaluate(t=>seek(t),f/30);await p.screenshot({path:`${tmp}/${String(f).padStart(4,'0')}.jpg`,type:'jpeg',quality:88})}
 execFileSync('ffmpeg',['-v','error','-y','-framerate','30','-i',`${tmp}/%04d.jpg`,'-c:v','libx264','-pix_fmt','yuv420p','-crf','20','-movflags','+faststart',`${out}/${S[i].id}_mudo.mp4`]);
 fs.rmSync(tmp,{recursive:true});console.log(S[i].id)}
await b.close()})();
