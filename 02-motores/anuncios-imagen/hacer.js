// Anuncios de imagen para Meta en 4:5, 1:1 y 9:16. Uso: node hacer.js carpeta_salida
// En 9:16 lo importante va entre y=270 y y=1250: por encima y por debajo Instagram y Facebook ponen sus botones.
const {chromium}=require('playwright');const path=require('path');const out=process.argv[2]||'.';const D=__dirname,R=D+'/../reels-pro';
const T={ '4x5':[1080,1350],'1x1':[1080,1080],'9x16':[1080,1920] };
const base=`@font-face{font-family:M;src:url(file://${R}/Montserrat.woff2);font-weight:100 900}@font-face{font-family:C;src:url(file://${D}/Caveat.woff2)}
*{margin:0;box-sizing:border-box}body{font-family:M,"Noto Color Emoji";position:relative;overflow:hidden}.a{position:absolute}`;
const logo=(c)=>`<div style="display:flex;align-items:center;gap:14px;font-weight:800;font-size:26px;letter-spacing:.06em;color:${c}"><img src="file://${R}/lobo-real.png" style="width:62px;height:62px;border-radius:50%;background:#04101f">LOBOS VISIONARIOS <span style="color:#1583e0;margin-left:-6px">IA</span></div>`;
const tel=(w,x,y,rot)=>`<div class="a" style="left:${x}px;top:${y}px;width:${w}px;height:${w*2.05}px;background:#0a0f18;border-radius:${w*.14}px;padding:${w*.035}px;transform:rotate(${rot}deg);box-shadow:0 40px 80px rgba(6,30,70,.45),0 0 0 3px #26344a"><div style="width:100%;height:100%;border-radius:${w*.11}px;overflow:hidden;background:url(file://${R}/capturas/curso-d6.jpg) top/cover"></div></div>`;
const pie=(s,abajo)=>`<div class="a" style="left:0;right:0;${abajo};background:#0b1a30;color:#fff;padding:${s?28:36}px 60px;display:flex;align-items:center;justify-content:space-between">
 <div style="font-weight:900;font-size:${s?92:104}px;line-height:1;letter-spacing:-.03em">14,99 <span style="font-size:.5em;color:#5cb6ff">USD</span></div>
 <div style="font-weight:700;font-size:${s?31:34}px;line-height:1.38">${['Pago único','7 días de garantía','Una misión cada día'].map(t=>`<span style="color:#5cb6ff;font-family:'DejaVu Sans'">✔</span> ${t}`).join('<br>')}</div></div>`;
const oferta=(k,W,H)=>{const v=k=='9x16',s=k=='1x1';const top=v?270:s?46:60;const fw=v?1900:s?1330:1700;const fy=v?790:s?238:270;
 return `<style>body{background:#f0f1f5}</style>
 <img class="a" src="file://${D}/fotos/feliz.jpg" style="width:${fw}px;left:${v?-560:s?-250:-440}px;top:${fy}px;-webkit-mask-image:linear-gradient(180deg,transparent 0,#000 7%)">
 ${v?tel(350,690,860,6):s?tel(290,745,350,6):tel(340,690,520,6)}
 <div class="a" style="left:60px;top:${top}px;right:50px">${logo('#0b1a30')}
 <div style="font-weight:900;font-size:${s?74:88}px;line-height:1.02;letter-spacing:-.03em;color:#0b1a30;margin-top:${s?20:28}px">Tu primer negocio digital, <span style="color:#0c74d4">paso a paso</span></div></div>
 ${v?pie(s,'top:575px'):pie(s,'bottom:0')}`};
// La hoja de la foto ocupa de x=0,20 a 0,636 del ancho.
const nota=(k,W,H)=>{const v=k=='9x16',s=k=='1x1';const w=Math.ceil(H*1280/854)+4,mi=v?30:s?70:60,x=mi-w*.2,f=v?1.45:s?1.12:1.36;
 const L=(t,m)=>`<div style="display:flex;align-items:center;gap:${20*f}px;font-size:${70*f}px;line-height:1.12"><span style="color:${m=='✗'?'#c62828':'#1b7f3b'};font-family:'DejaVu Sans',sans-serif;font-size:.8em">${m}</span><span style="${m=='✗'?`text-decoration:line-through;text-decoration-color:#c62828;text-decoration-thickness:${5*f}px;color:#5a6070`:''}">${t}</span></div>`;
 return `<img class="a" src="file://${D}/fotos/libreta.jpg" style="width:${w}px;left:${x}px;top:-1px">
 <div class="a" style="left:${mi+(v?70:s?62:75)}px;top:${v?275:s?92:120}px;font-family:C;color:#16305e;white-space:nowrap">
 <div style="font-size:${84*f}px;line-height:.95;margin-bottom:${20*f}px">Para empezar<br>un negocio digital:</div>
 ${L('Salir en cámara','✗')}${L('Un equipo caro','✗')}${L('10 horas de curso','✗')}<div style="height:${12*f}px"></div>${L('Tu teléfono','✓')}${L('Un ratito al día','✓')}</div>
 <div class="a" style="left:${v?560:s?600:560}px;top:${v?1135:s?715:940}px;width:${s?400:440}px;padding:${s?26:30}px 34px;background:linear-gradient(160deg,#ffe876,#ffd84a);transform:rotate(-4deg);box-shadow:0 22px 34px rgba(40,25,5,.4);color:#0b1a30">
 <div style="font-weight:800;font-size:${s?25:28}px">Domina la IA PRO 🐺</div><div style="font-weight:900;font-size:${s?70:78}px;letter-spacing:-.03em;line-height:1.1">14,99 <span style="font-size:.5em">USD</span></div><div style="font-weight:600;font-size:${s?25:28}px;line-height:1.3">Pago único<br>7 días de garantía</div></div>`};
(async()=>{const b=await chromium.launch();await Promise.all([['oferta',oferta],['nota',nota]].flatMap(([n,f])=>Object.entries(T).map(async([k,[W,H]])=>{
 const p=await b.newPage({viewport:{width:W,height:H},deviceScaleFactor:4/3});await p.goto('file://'+D+'/hacer.js');const h=require('os').tmpdir()+`/an-${n}-${k}.html`;
 require('fs').writeFileSync(h,`<meta charset=utf8><style>${base}</style><body style="width:${W}px;height:${H}px">${f(k,W,H)}`);await p.goto('file://'+h);await p.evaluate(()=>document.fonts.ready);
 await p.screenshot({path:path.join(out,`imagen-${n}-${k}.jpg`),type:'jpeg',quality:93})})));await b.close()})();
