const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:2400,height:1600},deviceScaleFactor:1});
for(const v of (process.argv[3]?[process.argv[3]]:['verde','azul'])){await p.goto('file://'+__dirname+'/kit-'+v+'.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);
await p.locator('#sheet').screenshot({path:__dirname+'/kit-'+v+'.png'});
if(process.argv[2]=='all'){const p2=await b.newPage({viewport:{width:2400,height:1600},deviceScaleFactor:2});await p2.goto('file://'+__dirname+'/kit-'+v+'.html');await p2.evaluate(()=>document.fonts.ready);await p2.waitForTimeout(300);
for(const id of ['logo','iso','led','cf','cb','guide','box'])await p2.locator('#'+id).screenshot({path:__dirname+`/piezas-${v}/${id}.png`,omitBackground:id=='iso'});await p2.close()}}
await b.close()})();
