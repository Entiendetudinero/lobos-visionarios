const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader']});const p=await b.newPage({viewport:{width:1000,height:1600}});
p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>console.log(m.text()));
await p.goto('http://localhost:8765/sprite.html');await p.waitForFunction('window.ready',null,{timeout:300000});
console.log(JSON.stringify(await p.evaluate('box')));
const jobs=JSON.parse(process.argv[2]);
for(const [n,yaw,cy,h,camy] of jobs){const u=await p.evaluate(([a,b,c,d])=>shot(a,b,c,d),[yaw,cy,h,camy]);fs.writeFileSync(`/tmp/lobo3d/sp_${n}.png`,Buffer.from(u.split(',')[1],'base64'))}
await b.close()})();
