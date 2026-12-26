// Uso: node render.js data.json carpeta_avatar salida_mudo.mp4 [t1,t2 para fotos sueltas]
// carpeta_avatar: hablar/*.png y movil/*.png (salen de extraer-avatar.sh). 30 fps, JPEG por fotograma.
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');const {execFileSync}=require('child_process');
(async()=>{const [,,dj,avd,out,snaps]=process.argv;const D=JSON.parse(fs.readFileSync(dj));
 const ls=d=>fs.readdirSync(path.join(avd,d)).filter(f=>f.endsWith('.png')).sort().map(f=>'file://'+path.resolve(avd,d,f));
 const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
 await p.goto('file://'+__dirname+'/escena.html');await p.evaluate(([D,av])=>{setup(D,av);return document.fonts.ready},[D,{hablar:ls('hablar'),movil:ls('movil')}]);
 await p.waitForTimeout(1500);
 const shot=async(t,f)=>{await p.evaluate(t=>frame(t),t);await p.evaluate(()=>Promise.all([...document.images].filter(i=>!i.complete).map(i=>new Promise(r=>{i.onload=i.onerror=r}))));await p.screenshot({path:f,type:'jpeg',quality:88})};
 if(snaps){for(const t of snaps.split(','))await shot(+t,`${out}_${t}.jpg`);await b.close();return}
 const tmp=fs.mkdtempSync('/tmp/lqf');const F=Math.ceil(D.tot*30);
 for(let f=0;f<F;f++){await shot(f/30,`${tmp}/${String(f).padStart(5,'0')}.jpg`);if(f%150==0)console.log(f,'/',F)}
 execFileSync('ffmpeg',['-v','error','-y','-framerate','30','-i',`${tmp}/%05d.jpg`,'-c:v','libx264','-pix_fmt','yuv420p','-crf','19','-preset','medium','-movflags','+faststart',out]);
 fs.rmSync(tmp,{recursive:true});await b.close();console.log(out)})();
