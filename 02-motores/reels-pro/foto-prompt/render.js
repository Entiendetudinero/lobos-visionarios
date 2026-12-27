// Uso: node render.js data.json carpeta_web salida_frames [desde hasta] | --snap t1,t2 prefijo
const {chromium}=require('playwright');const fs=require('fs'),path=require('path');
(async()=>{const a=process.argv.slice(2);const D=JSON.parse(fs.readFileSync(a[0]));const web=path.resolve(a[1]);
 const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));
 await p.goto('file://'+web+'/escena.html');await p.evaluate(D=>{setup(D);return document.fonts.ready},D);
 await p.evaluate(()=>Promise.all([...document.images].map(i=>i.decode().catch(()=>0))));
 const shot=async(t,f)=>{await p.evaluate(t=>frame(t),t);await p.evaluate(()=>Promise.all([...document.images].map(i=>i.decode().catch(()=>0))));await p.screenshot({path:f,type:'jpeg',quality:92})};
 if(a[2]==='--snap'){for(const t of a[3].split(','))await shot(+t,`${a[4]}_${t}.jpg`);await b.close();return}
 const out=a[2];fs.mkdirSync(out,{recursive:true});const F=Math.ceil(D.tot*30),f0=+(a[3]||0),f1=Math.min(F,+(a[4]||F));
 for(let f=f0;f<f1;f++)await shot(f/30,`${out}/${String(f).padStart(5,'0')}.jpg`);await b.close()})();
