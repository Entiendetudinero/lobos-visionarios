// node capas.js trabajo.json  -> imágenes JPG finales y capas PNG transparentes (solo mientras hay animación) para los vídeos
const {chromium}=require('playwright'),fs=require('fs');
(async()=>{const J=JSON.parse(fs.readFileSync(process.argv[2]));const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+__dirname+'/historia.html');await p.evaluate(()=>document.fonts.ready);
for(const{s,F,out,env,solo}of J){const r=await p.evaluate(([s,F])=>pinta(s,F),[s,F]);
 await p.evaluate(()=>Promise.all([...document.images].filter(i=>i.src&&i.offsetParent!==null).map(i=>i.decode().catch(()=>console.log(i.src)))));
 if(s.tipo=='i'){await p.evaluate(()=>seek(99));await p.screenshot({path:out,type:'jpeg',quality:92});console.log(s.id,'alto',Math.round(r.alto));continue}
 fs.mkdirSync(out,{recursive:true});const n=solo?1:Math.ceil(30*Math.max(r.fin,env?env.length/30:0))+1;
 for(let f=0;f<n;f++){await p.evaluate(([t,e])=>seek(t,e),[solo?99:f/30,env?env[Math.min(f,env.length-1)]:0]);await p.screenshot({path:`${out}/${String(f).padStart(4,'0')}.png`,type:'png',omitBackground:true})}
 fs.writeFileSync(out+'/fin.json',JSON.stringify({fin:r.fin,n}));console.log(s.id,'alto',Math.round(r.alto),'fin',r.fin.toFixed(1))}
await b.close()})();
