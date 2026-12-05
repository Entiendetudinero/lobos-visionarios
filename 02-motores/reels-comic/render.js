const {chromium}=require('playwright');const fs=require('fs');const {execSync}=require('child_process');
(async()=>{const [,,out]=process.argv;const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+__dirname+'/engine.html');const tot=await p.evaluate(()=>setup());
const dir='/tmp/cmf';fs.rmSync(dir,{recursive:true,force:true});fs.mkdirSync(dir);const fps=30,n=Math.round(tot*fps);
for(let i=0;i<n;i++){await p.evaluate(t=>render(t),i/fps);await p.screenshot({path:`${dir}/${String(i).padStart(5,'0')}.jpg`,type:'jpeg',quality:92})}
await b.close();execSync(`ffmpeg -y -loglevel error -framerate ${fps} -i ${dir}/%05d.jpg -f lavfi -i anullsrc=r=44100:cl=stereo -shortest -c:v libx264 -pix_fmt yuv420p -crf 18 -movflags +faststart -c:a aac ${out}`);console.log(out,tot)})();
