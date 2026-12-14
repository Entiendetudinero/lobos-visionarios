const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();
const p=await b.newPage({viewport:{width:1640,height:924}});await p.goto('file://'+__dirname+'/portada.html');await p.waitForTimeout(600);
await p.screenshot({path:process.argv[2]||'../../perfiles/portada-facebook.png'});await b.close()})();
