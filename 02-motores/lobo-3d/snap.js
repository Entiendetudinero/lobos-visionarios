const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader']});const p=await b.newPage({viewport:{width:1080,height:1920}});
p.on('console',m=>console.log(m.text()));p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('http://localhost:8765/view.html');await p.waitForFunction('window.ready',null,{timeout:300000});
const shots=JSON.parse(process.argv[2]);for(const [i,a] of shots.entries()){const d=await p.evaluate(a=>show(...a),a);fs.writeFileSync('/tmp/lobo3d/v'+i+'.jpg',Buffer.from(d.split(',')[1],'base64'))}
await b.close()})();
