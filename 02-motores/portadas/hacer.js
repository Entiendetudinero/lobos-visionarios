// node hacer.js portadas.json carpeta-fondos carpeta-salida  -> una portada JPG 1080x1920 por fila
// Fila: [id, id de Pixabay (0 = usa fondos/<id>.jpg), foco horizontal 0-1, etiqueta, "LÍNEA|LÍNEA EN DORADO"]
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
(async()=>{const [,,j,fondos,sal]=process.argv,b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920}});
for(const [id,pix,x,tag,titulo] of JSON.parse(fs.readFileSync(j))){
 const img='data:image/jpeg;base64,'+fs.readFileSync(path.join(fondos,(pix||id)+'.jpg')).toString('base64');
 await p.goto('file://'+path.join(__dirname,'portada.html'));
 await p.evaluate(d=>pon(d),{img,x,tag,titulo});
 await p.screenshot({path:path.join(sal,id+'.jpg'),type:'jpeg',quality:86});}
await b.close()})();
