// node shot.js  -> regenera perfiles/youtube/
const {chromium}=require('playwright');const out=__dirname+'/../../perfiles/youtube/',u=f=>'file://'+__dirname+'/'+f;
(async()=>{const b=await chromium.launch();
const s=async(f,w,h,e,sc,o={})=>{const p=await b.newPage({viewport:{width:w,height:h},deviceScaleFactor:sc});await p.goto(u(f));await p.waitForTimeout(700);await p.screenshot({path:out+e,...o});await p.close()};
const m=(k,a,b,x='')=>'miniatura.html?'+new URLSearchParams({k,a,b})+x;
await s('portada.html',2560,1440,'portada-youtube.png',1);
await s('perfil.html',1024,1024,'perfil-youtube.png',1);
await s('perfil.html#m',1024,1024,'marca-de-agua.png',.3,{omitBackground:true});
await s(m('Paso a paso','Tu primer|producto|digital','en 2027'),1280,720,'miniatura-larga-ejemplo.jpg',1.5,{quality:92});
await s(m('Gratis','Crea tu|logo','con IA','&short=1'),1080,1920,'miniatura-short-ejemplo.jpg',1,{quality:92});
await b.close()})();
