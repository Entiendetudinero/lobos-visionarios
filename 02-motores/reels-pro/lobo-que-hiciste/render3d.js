// Uso: node render3d.js data.json vis.json salida_dir [desde hasta] | --snap t1,t2 prefijo
// Sirve antes la carpeta web (escena3d.html, mundo3d.js, node_modules/three, anderson-captura.glb, lobo-rig.glb) en http://localhost:8766
const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const a=process.argv.slice(2);const D=JSON.parse(fs.readFileSync(a[0])),V=JSON.parse(fs.readFileSync(a[1]));
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});const p=await b.newPage({viewport:{width:1080,height:1920}});
 p.on('pageerror',e=>console.log('ERR',e.message));
 await p.goto('http://localhost:8766/escena3d.html');await p.waitForFunction('window.R3READY',null,{timeout:600000});
 await p.evaluate(([D,V])=>{setup(D);setVis(V);return document.fonts.ready},[D,V]);
 const shot=async(t,f)=>{await p.evaluate(t=>frame(t),t);await p.screenshot({path:f,type:'jpeg',quality:90})};
 if(a[2]==='--snap'){for(const t of a[3].split(','))await shot(+t,`${a[4]}_${t}.jpg`);await b.close();return}
 const out=a[2];fs.mkdirSync(out,{recursive:true});const F=Math.ceil(D.tot*30),f0=+(a[3]||0),f1=Math.min(F,+(a[4]||F));
 for(let f=f0;f<f1;f++){await shot(f/30,`${out}/${String(f).padStart(5,'0')}.jpg`);if(f%100==0)console.log(f,'/',f1)}
 await b.close()})();
