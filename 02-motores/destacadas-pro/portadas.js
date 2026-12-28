// node portadas.js salida/ : las 5 portadas (1080x1920; Instagram recorta el círculo del centro)
const {chromium}=require('playwright'),fs=require('fs');const out=process.argv[2];fs.mkdirSync(out,{recursive:true});
const S='fill="none" stroke="#fff" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"';
const P=[['1-quienes-somos','lobo'],
['2-por-que-la-ia',`<path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-3.6 10.8c.7.6 1.1 1.3 1.1 2.2h5c0-.9.4-1.6 1.1-2.2A6 6 0 0 0 12 3z"/><path d="M12.6 7l-1.9 3h2.6l-1.9 3"/>`],
['3-herramientas',`<path d="M14.7 6.3a4 4 0 0 0-5.3 5L3.6 17a1.9 1.9 0 0 0 0 2.7l.7.7a1.9 1.9 0 0 0 2.7 0l5.700-5.800a4 4 0 0 0 5-5.300l-2.500 2.500-2.400-.6-.6-2.400z"/>`],
['4-logros',`<path d="M8 4h8v5a4 4 0 0 1-8 0zM8 5.500H4.500c0 3 1.300 4.500 3.700 4.700M16 5.500h3.500c0 3-1.300 4.500-3.700 4.700M12 13v4M8.500 20h7M10 17h4v3h-4z"/>`],
['5-unete',"huella"]];
const huella='<g fill="#fff" stroke="none"><ellipse cx="6" cy="11" rx="1.900" ry="2.500" transform="rotate(-18 6 11)"/><ellipse cx="9.800" cy="6.700" rx="1.900" ry="2.700"/><ellipse cx="14.200" cy="6.700" rx="1.900" ry="2.700"/><ellipse cx="18" cy="11" rx="1.900" ry="2.500" transform="rotate(18 18 11)"/><path d="M12 11.300c-2.600 0-5 3.300-5 5.500 0 1.700 1.300 2.500 2.700 2.200.9-.2 1.500-.4 2.300-.4s1.400.2 2.300.4c1.400.3 2.700-.5 2.700-2.200 0-2.200-2.400-5.500-5-5.500z"/></g>';
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920}});await p.goto('file://'+__dirname+'/historia.html');
for(const[n,d]of P){await p.evaluate(([d,h,S,n])=>{document.body.style.background='#050d1a';document.body.innerHTML=`<div style="position:absolute;inset:0;background:radial-gradient(620px 620px at 50% 47%,#1c78c4,#0b3a6b 55%,#061427 100%)"></div>`+(d=='lobo'?`<img src="lobo-real.png" style="position:absolute;width:640px;left:220px;top:630px;filter:drop-shadow(0 16px 40px #0008)">`:`<svg viewBox="0 0 24 24" ${S} style="position:absolute;width:560px;left:260px;top:680px;filter:drop-shadow(0 14px 30px #0007)">${d=="huella"?h:d}</svg>`)},[d,huella,S,n]);
await p.evaluate(()=>Promise.all([...document.images].map(i=>i.decode())));await p.screenshot({path:`${out}/${n}.jpg`,type:'jpeg',quality:93})}await b.close()})();
