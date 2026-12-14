const {chromium}=require('playwright');const fs=require('fs');const {execSync}=require('child_process');
(async()=>{const [,,spec,out]=process.argv;const scenes=JSON.parse(fs.readFileSync(spec));
const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});
await p.goto('file://'+__dirname+'/engine.html');const tot=await p.evaluate(s=>setup(s),scenes);
const dir=out+'_frames';fs.rmSync(dir,{recursive:true,force:true});fs.mkdirSync(dir);const fps=30,n=Math.round(tot*fps);
for(let i=0;i<n;i++){await p.evaluate(t=>render(t),i/fps);await p.screenshot({path:`${dir}/${String(i).padStart(5,'0')}.jpg`,type:'jpeg',quality:92})}
await b.close();
execSync(`ffmpeg -y -loglevel error -framerate ${fps} -i ${dir}/%05d.jpg -f lavfi -i anullsrc=r=44100:cl=stereo -shortest -c:v libx264 -pix_fmt yuv420p -crf 20 -movflags +faststart -c:a aac ${out}`);
fs.rmSync(dir,{recursive:true,force:true});console.log(out,tot+'s');})();
