const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader']});const p=await b.newPage({viewport:{width:1080,height:1920}});
p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('http://localhost:8765/pres3d.html');await p.waitForFunction('window.ready',null,{timeout:300000});
const [a,bb]=process.argv.slice(2).map(Number);fs.mkdirSync('/tmp/lobo3d/fr',{recursive:true});
for(let f=a;f<bb;f++){await p.evaluate(t=>frame(t),f/30);await p.screenshot({path:`/tmp/lobo3d/fr/${String(f).padStart(5,'0')}.jpg`,type:'jpeg',quality:88});if(f%60==0)console.log(f)}
await b.close()})();
