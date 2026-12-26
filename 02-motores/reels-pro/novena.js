// Escena "novena": el lobo azul oficial (render 3D del modelo de Tripo, lobo3d-*.png) llega a una novena colombiana en Valencia.
// Modos (c.modo): puerta, sala, primo, movil, cierre. Personajes con personas.js.
(function(){
const svgN=(inner)=>`<svg class="abs" style="left:0;top:0" width="1080" height="1400" viewBox="0 0 1080 1400"><defs>
 <linearGradient id="nvW" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3b2417"/><stop offset="1" stop-color="#1b100a"/></linearGradient>
 <linearGradient id="nvF" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5a3620"/><stop offset="1" stop-color="#2a170c"/></linearGradient>
 <radialGradient id="nvG"><stop offset="0" stop-color="#ffd27a" stop-opacity=".55"/><stop offset="1" stop-color="#ffd27a" stop-opacity="0"/></radialGradient>
 <radialGradient id="nvB"><stop offset="0" stop-color="#ffcf6a"/><stop offset=".55" stop-color="#d98a2b"/><stop offset="1" stop-color="#8a4f17"/></radialGradient>
 <linearGradient id="fdN" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#04070d" stop-opacity="0"/><stop offset="1" stop-color="#04070d"/></linearGradient></defs>${inner}</svg>`;
const fadeB=`<svg class="abs" style="left:0;top:1250px" width="1080" height="152"><rect width="1080" height="152" fill="url(#fdN)"/></svg>`;
const LUZ=['#ff4d4d','#ffd24d','#4dff88','#4dc3ff','#ff7ae0'];
// lobo: v = frente|izq|der ; x = centro, y = pies, h = alto
const W={frente:372,izq:353,der:421};
function lobo(v,x,y,h,t,o={}){const w=W[v]*h/900,b=1+.006*Math.sin(t*2.1),dx=(o.dx||0),op=o.op??1;
 return `<div class="abs" style="left:${x-w/2+dx}px;top:${y-h}px;width:${w}px;height:${h}px;opacity:${op};transform-origin:50% 100%;transform:scaleY(${b}) rotate(${o.rot||0}deg);filter:drop-shadow(0 0 22px rgba(46,168,255,.35))"><img src="lobo3d-${v}.png" style="width:100%;height:100%;display:block"></div>`}
const sombra=(x,y,w)=>`<ellipse cx="${x}" cy="${y}" rx="${w}" ry="${w*.12}" fill="#000" opacity=".45"/>`;
function burbuja(txt,x,y,lt,st,o={}){if(lt<st)return '';const k=back((lt-st)/.4),op=cl((lt-st)/.15)*(o.fin?1-cl((lt-o.fin)/.3):1);
 return `<div class="abs" style="left:${x}px;top:${y}px;max-width:${o.w||560}px;padding:24px 32px;border-radius:34px;background:#fff;color:#14181f;font-size:${o.size||46}px;font-weight:900;line-height:1.12;letter-spacing:-1px;opacity:${op};transform-origin:${o.cola==='der'?'85%':'15%'} 100%;transform:scale(${.6+.4*k});box-shadow:0 20px 60px rgba(0,0,0,.5)">${txt}
  <div style="position:absolute;${o.cola==='der'?'right:60px':'left:60px'};bottom:-26px;width:0;height:0;border-left:22px solid transparent;border-right:22px solid transparent;border-top:30px solid #fff"></div></div>`}
function etiqueta(txt,x,y,lt,st,col){if(lt<st)return '';const k=back((lt-st)/.35);
 return `<div class="abs" style="left:${x}px;top:${y}px;font-size:30px;font-weight:900;letter-spacing:3px;color:#04070d;background:${col||'#ffd24d'};padding:10px 18px;border-radius:12px;transform:scale(${k}) rotate(-3deg);box-shadow:0 10px 30px rgba(0,0,0,.4)">${txt}</div>`}
function guirnalda(t,y0){let s='';const P=[];for(let i=0;i<=22;i++){const x=i*50,y=y0+34*Math.sin(Math.PI*((i%11)/11));P.push([x,y])}
 s+=`<path d="M${P.map(p=>p.join(' ')).join(' L')}" stroke="#1e3b22" stroke-width="5" fill="none"/>`;
 P.forEach((p,i)=>{const on=.55+.45*Math.sin(t*3+i*1.7),c=LUZ[i%5];s+=`<circle cx="${p[0]}" cy="${p[1]+12}" r="9" fill="${c}" opacity="${on}"/><circle cx="${p[0]}" cy="${p[1]+12}" r="26" fill="${c}" opacity="${on*.22}"/>`});return s}
function arbol(x,y,s,t){let g=`<g transform="translate(${x},${y}) scale(${s})"><rect x="-18" y="-60" width="36" height="60" fill="#4a2c18"/>`;
 [[0,-420,150],[0,-320,200],[0,-200,250]].forEach(([a,b,w])=>{g+=`<path d="M0 ${b-140} L${w} ${b+60} L${-w} ${b+60}Z" fill="#1f5a34"/><path d="M0 ${b-140} L${w*.35} ${b+60} L${-w} ${b+60}Z" fill="#17462a"/>`});
 for(let i=0;i<26;i++){const yy=-520+i*19,xx=Math.sin(i*2.4)*(60+i*8),on=.5+.5*Math.sin(t*4+i*2.1),c=LUZ[i%5];g+=`<circle cx="${xx}" cy="${yy}" r="8" fill="${c}" opacity="${on}"/><circle cx="${xx}" cy="${yy}" r="22" fill="${c}" opacity="${on*.25}"/>`}
 g+=`<path d="M0 -600 l14 30 32 4 -24 22 7 32 -29 -16 -29 16 7 -32 -24 -22 32 -4Z" fill="#ffd24d"/><circle cy="-570" r="60" fill="#ffd24d" opacity="${.18+.08*Math.sin(t*2)}"/>`;
 [[-120,-40,'#c8372d'],[90,-34,'#2EA8FF'],[0,-28,'#f2f2f2']].forEach(([a,b,c])=>{g+=`<rect x="${a-40}" y="${b-40}" width="80" height="70" rx="6" fill="${c}"/><rect x="${a-6}" y="${b-40}" width="12" height="70" fill="#ffd24d"/>`});
 return g+'</g>'}
function pesebre(x,y,t){return `<g transform="translate(${x},${y})"><rect x="-150" y="0" width="300" height="16" fill="#6b4529"/>
 <path d="M-120 0 L-120 -110 L0 -170 L120 -110 L120 0" fill="#5a3a22" stroke="#3a2414" stroke-width="6"/><path d="M-140 -105 L0 -180 L140 -105" stroke="#8a6a3a" stroke-width="14" fill="none"/>
 <circle cx="0" cy="-230" r="${16+2*Math.sin(t*3)}" fill="#ffe27a"/><circle cx="0" cy="-230" r="60" fill="#ffe27a" opacity=".2"/>
 <ellipse cx="0" cy="-22" rx="30" ry="14" fill="#e8c27a"/><circle cx="0" cy="-30" r="10" fill="#f0c9a8"/>
 <path d="M-70 0 q0 -70 20 -80 q20 10 20 80Z" fill="#2c5fa8"/><circle cx="-50" cy="-88" r="13" fill="#e0ac86"/><path d="M50 0 q0 -78 20 -88 q20 10 20 88Z" fill="#7a4f2a"/><circle cx="70" cy="-96" r="13" fill="#b9805a"/></g>`}
function mesa(x,y,t){let s=`<g transform="translate(${x},${y})"><rect x="-380" y="0" width="760" height="22" rx="8" fill="#a8261e"/><path d="M-380 18 L-400 190 L400 190 L380 18Z" fill="#c8372d"/><path d="M-400 150 L400 150" stroke="#f2f2f2" stroke-width="10" stroke-dasharray="24 16"/>`;
 // buñuelos
 s+=`<ellipse cx="-170" cy="4" rx="130" ry="26" fill="#f4f4f4"/>`;[[-230,-22],[-180,-26],[-125,-22],[-205,-58],[-150,-58],[-178,-92]].forEach(([a,b])=>{s+=`<circle cx="${a}" cy="${b}" r="30" fill="url(#nvB)"/><circle cx="${a-9}" cy="${b-10}" r="7" fill="#fff4c8" opacity=".6"/>`});
 // natilla
 s+=`<ellipse cx="140" cy="4" rx="120" ry="24" fill="#f4f4f4"/>`;[[80,-30],[140,-30],[200,-30],[110,-62],[170,-62]].forEach(([a,b])=>{s+=`<rect x="${a-28}" y="${b-16}" width="56" height="34" rx="6" fill="#b07a3e"/><rect x="${a-28}" y="${b-16}" width="56" height="10" rx="5" fill="#8a5426"/>`});
 // chocolate
 [[330,'#fff'],[-340,'#fff']].forEach(([a])=>{s+=`<rect x="${a-26}" y="-50" width="52" height="50" rx="8" fill="#f4f4f4"/><path d="M${a+26} -38 q22 4 0 26" stroke="#f4f4f4" stroke-width="8" fill="none"/>`;
  for(let i=0;i<2;i++){const k=(t*.5+i/2)%1;s+=`<path d="M${a-6+i*12} ${-60-k*80} q-12 -18 0 -36 q12 -18 0 -36" stroke="#fff" stroke-width="5" fill="none" opacity="${.35*(1-k)}"/>`}});
 return s+'</g>'}
function notas(t,x,y){let s='';for(let i=0;i<4;i++){const k=(t*.45+i/4)%1;s+=`<text x="${x+Math.sin(k*6+i)*60+i*30}" y="${y-k*260}" font-size="${44+i*4}" fill="#ffd24d" opacity="${(1-k)*.9}">${i%2?'♪':'♫'}</text>`}return s}
function sala(t,o={}){return `<rect width="1080" height="1400" fill="url(#nvW)"/>
 ${[...Array(12)].map((_,i)=>`<rect x="${i*92}" y="0" width="3" height="1080" fill="#ffffff" opacity=".03"/>`).join('')}
 <g transform="translate(700,260)"><rect width="300" height="380" rx="10" fill="#0d1f3a"/><rect x="12" y="12" width="276" height="356" fill="#14325c"/>${[...Array(14)].map((_,i)=>`<circle cx="${30+((i*67)%250)}" cy="${30+((i*41)%300)}" r="2.5" fill="#fff" opacity="${.4+.4*Math.sin(t*2+i)}"/>`).join('')}
  <rect x="0" y="0" width="12" height="380" fill="#6b4529"/><rect x="144" y="0" width="12" height="380" fill="#6b4529"/><rect x="288" y="0" width="12" height="380" fill="#6b4529"/><rect y="184" width="300" height="12" fill="#6b4529"/></g>
 ${guirnalda(t,40)}
 ${o.sofa?`<rect x="200" y="790" width="580" height="200" rx="40" fill="#8e3b3b"/><rect x="170" y="900" width="640" height="110" rx="30" fill="#a34646"/><rect x="150" y="860" width="70" height="150" rx="30" fill="#8e3b3b"/><rect x="760" y="860" width="70" height="150" rx="30" fill="#8e3b3b"/>`:''}${o.pesY?`<rect x="${o.pesX-170}" y="${o.pesY}" width="340" height="18" fill="#4a2c18"/>`:''}${pesebre(o.pesX??560,o.pesY??1000,t)}
 <rect y="1080" width="1080" height="320" fill="url(#nvF)"/>${[...Array(9)].map((_,i)=>`<rect x="${i*130}" y="1080" width="3" height="320" fill="#1a0e07"/>`).join('')}
 ${arbol(o.arbX??170,1130,.95,t)}
 <circle cx="540" cy="600" r="700" fill="url(#nvG)" opacity=".35"/>`}
const FAM={tia:{id:'t',skin:'#d9a37c',hair:'#3a2214',hairStyle:'bun',jacket:'#7a2f3a',shirt:'#f3d9c4',pants:'#2a2a33',shoes:'#2a1a10',delantal:'#f2f2f2'},
 tio:{id:'o',skin:'#b9805a',hair:'#1a120c',jacket:'#3f5f46',shirt:'#f0f0f0',pants:'#20262e',shoes:'#121418'},
 primo:{id:'p',skin:'#c58a5e',hair:'#120c08',jacket:'#f2b51d',shirt:'#1d2a3a',pants:'#1c2533',shoes:'#f2f2f2',gorra:'#c8372d'},
 abu:{id:'a',skin:'#e0ac86',hair:'#d8d8d8',hairStyle:'bun',jacket:'#5b5f75',shirt:'#f0f0f4',pants:'#1d2230',shoes:'#0b0d11'},
 nina:{id:'n',skin:'#c98d63',hair:'#2a1d14',hairStyle:'long',jacket:'#c8372d',shirt:'#fff',pants:'#1c2533',shoes:'#fff'}};
const P=(k,o)=>person({...FAM[k],...o});

T.novena=(c,lt,t)=>{const m=c.modo||'sala',z=1+(c.zoom??.05)*eio(lt/c.dur);let bg='',fr='',ov='',lb='';
 if(m==='puerta'){const op=eio((lt-.1)/.6);
  bg=`<rect width="1080" height="1400" fill="#1a1d24"/><rect width="1080" height="1400" fill="url(#nvG)" opacity=".15"/>
   ${[...Array(8)].map((_,i)=>`<rect x="0" y="${i*140}" width="1080" height="3" fill="#fff" opacity=".03"/>`).join('')}
   <rect x="90" y="330" width="470" height="800" fill="#ffcf7a"/><circle cx="325" cy="700" r="520" fill="url(#nvG)" opacity="${.9*op}"/>
   <g opacity="${op}">${guirnalda(t,360).replace(/translate/g,'translate')}</g>
   <rect x="90" y="1130" width="470" height="12" fill="#2a1a10"/>`;
  bg+=`<g transform="translate(90,330) scale(${1-.82*op},1)"><rect width="470" height="800" fill="#5a3a22"/><rect x="40" y="40" width="390" height="320" rx="8" fill="#4a2e1a"/><rect x="40" y="420" width="390" height="340" rx="8" fill="#4a2e1a"/>
   <circle cx="420" cy="420" r="14" fill="#e2c16a"/><circle cx="235" cy="200" r="78" fill="none" stroke="#1f5a34" stroke-width="30"/><circle cx="235" cy="122" r="12" fill="#c8372d"/>${[0,1,2,3,4,5].map(i=>`<circle cx="${235+78*Math.cos(i)}" cy="${200+78*Math.sin(i)}" r="8" fill="${LUZ[i%5]}"/>`).join('')}</g>
   <rect x="560" y="520" width="40" height="70" rx="6" fill="#2a2f38"/><circle cx="580" cy="555" r="10" fill="${lt<.5?'#2EA8FF':'#555'}"/>
   <rect x="140" y="1150" width="380" height="60" rx="10" fill="#6b4529"/><text x="330" y="1192" text-anchor="middle" font-family="MS" font-weight="900" font-size="30" fill="#ffd24d">BIENVENIDOS</text>
   <rect y="1140" width="1080" height="260" fill="#2b2f38"/>${sombra(800,1330,150)}`;
  fr=`<g opacity="${op}">${P('tia',{x:330,y:1180,s:1.05,accion:'idle',mood:'',t})}</g>`;
  lb=lobo('der',800,1335,880,t,{dx:(1-ease(lt/.5))*260});
  ov=burbuja('¿Y este quién<br>lo invitó? 🤨',150,250,lt,c.tb??.35,{cola:'izq'})+etiqueta('24 DIC · VALENCIA',620,250,lt,.15,'#2EA8FF')+etiqueta('HISTORIA ILUSTRATIVA',620,320,lt,.25,'#f2f2f2');
 }
 if(m==='sala'||m==='cierre'||m==='primo'){bg=sala(t,m==='sala'?{pesX:560,pesY:760,sofa:1}:{pesX:560});}
 if(m==='sala'){
  fr=P('abu',{x:330,y:1050,s:.8,accion:'sit',mood:'feliz',t})+P('tio',{x:490,y:1050,s:.85,accion:'sit',mood:'feliz',t})+P('nina',{x:650,y:1050,s:.68,accion:'sit',mood:'feliz',t})+notas(t,380,820)+mesa(470,1110,t)+sombra(900,1340,140);
  lb=lobo('frente',900,1345,820,t,{dx:(1-ease(lt/.6))*300});
  const L=c.lista||[];ov=`<div class="abs glass" style="left:60px;top:250px;padding:26px 34px;border-radius:30px;opacity:${ease(lt/.3)}">${L.map((x,i)=>{const s=(c.ts||[])[i]??(.4+i*1.4),k=ease((lt-s)/.3);return `<div style="font-size:42px;font-weight:900;margin:8px 0;opacity:${.25+.75*k}"><span style="color:#7fffb0;display:inline-block;transform:scale(${back((lt-s)/.35)})">✔</span> ${x}</div>`}).join('')}</div>`;
 }
 if(m==='primo'){
  fr=mesa(470,1110,t)+P('primo',{x:330,y:1330,s:1.15,accion:'phone',mood:'feliz',t})+sombra(840,1340,140);
  lb=lobo('der',840,1345,800,t);
  ov=burbuja('¡Este año sí vendo<br>por internet! 💸',80,250,lt,c.tb??.3,{cola:'izq',size:44});
  (c.anos||[]).forEach((a,i)=>{ov+=etiqueta(a+' ✗',90+i*230,540,lt,(c.tas||[])[i]??((c.ta??3)+i*.45),'#ff6b6b')});
  if(c.remate)ov+=burbuja(c.remate,560,620,lt,c.tr??5.2,{cola:'der',size:38,w:420});
 }
 if(m==='movil'){
  bg=sala(t,{pesX:880,arbX:950})+`<rect width="1080" height="1400" fill="#000" opacity=".25"/>`;
  fr=P('primo',{x:175,y:1330,s:1.05,accion:'idle',mood:lt>(c.m1??6)?'feliz':'',look:'down',t})+sombra(400,1340,130);
  lb=lobo('izq',400,1345,800,t)+`<div class="abs" style="left:334px;top:770px;width:44px;height:80px;border-radius:10px;background:#0b0f16;border:3px solid #33465e;transform:rotate(-12deg);box-shadow:0 0 30px #2EA8FF"><div style="position:absolute;inset:4px;border-radius:6px;background:linear-gradient(160deg,#2EA8FF,#0b3d70)"></div></div>`;
  const tp=c.tp??4,ty=c.tt??1.2,cap=Array.from(c.caption||''),n=Math.floor(cl((lt-ty)/Math.max(.5,tp-ty-.4))*cap.length),pub=lt>tp,pk=ease((lt-tp)/.3);
  const msgs=(c.mensajes||[]).map((m2,i)=>{const s=m2[1];if(lt<s)return '';const k=back((lt-s)/.4);return `<div style="margin:10px 0;padding:16px 20px;border-radius:22px;background:#1a2738;display:flex;gap:14px;align-items:center;transform:translateX(${(1-k)*80}px);opacity:${cl((lt-s)/.15)}"><div style="width:46px;height:46px;border-radius:50%;background:${LUZ[i%5]};flex:none"></div><div style="font-size:26px;font-weight:800;color:#fff">${m2[0]}</div></div>`}).join('');
  ov=`<div class="abs" style="left:560px;top:230px;width:470px;height:930px;border-radius:64px;background:#0b0f16;border:3px solid #33465e;box-shadow:0 40px 120px rgba(0,0,0,.7),0 0 0 10px #111823,0 0 60px rgba(46,168,255,.35);transform:translateY(${(1-back(lt/.5))*200}px) rotate(${2-2*ease(lt/.6)}deg);opacity:${ease(lt/.3)}">
   <div style="position:absolute;inset:18px;border-radius:48px;overflow:hidden;background:#08111d;padding:70px 22px 20px">
    <div style="font-size:24px;font-weight:900;color:#8fb2d3;letter-spacing:2px">NUEVA PUBLICACIÓN</div>
    <div style="margin-top:12px;height:220px;border-radius:24px;background:radial-gradient(circle at 50% 60%,#ffcf6a55,#2a170c);position:relative;overflow:hidden">${svgMini()}</div>
    <div style="margin-top:14px;font-size:26px;line-height:1.3;font-weight:700;color:#e3efff;min-height:110px">${cap.slice(0,n).join('')}<span style="opacity:${!pub&&Math.sin(t*12)>0?1:0}">|</span></div>
    <div style="margin-top:6px;text-align:center;background:${pub?'#7fffb0':'#2EA8FF'};color:#04070d;font-weight:900;border-radius:16px;padding:14px;font-size:28px;transform:scale(${lt>tp-.15&&lt<tp+.1?.94:1})">${pub?'✔ PUBLICADO':'PUBLICAR'}</div>
    <div style="margin-top:8px">${msgs}</div></div></div>`;
  if(pub)ov+=`<div class="abs" style="left:610px;top:${700-60*pk}px;font-size:60px;opacity:${1-cl((lt-tp-1)/.6)}">❤️</div>`;
 }
 if(m==='cierre'){
  fr=P('tia',{x:180,y:1300,s:.95,mood:'feliz',t})+P('tio',{x:330,y:1310,s:.98,mood:'feliz',t})+P('primo',{x:780,y:1310,s:.95,mood:'feliz',t})+P('nina',{x:900,y:1320,s:.75,mood:'feliz',t})+sombra(560,1330,130);
  lb=lobo('frente',560,1335,690,t);
  const k=back((lt-(c.tv??.6))/.5);
  ov=`<div class="abs" style="left:290px;top:262px;width:500px;height:290px;border-radius:30px;background:#0b0f16;border:3px solid #33465e;box-shadow:0 30px 90px rgba(0,0,0,.6),0 0 50px rgba(255,210,122,.35);transform:scale(${k});opacity:${cl((lt-(c.tv??.6))/.2)};overflow:hidden">
   <div style="position:absolute;inset:0;background:linear-gradient(180deg,#3a2a1a,#1a120c)"></div>
   <svg class="abs" style="left:0;top:0" width="540" height="380">${person({...FAM.abu,id:'ab2',x:250,y:520,s:.95,mood:'feliz',accion:'idle',t})}${person({id:'tz',skin:'#b9805a',hair:'#d0d0d0',jacket:'#4b5a6b',shirt:'#eee',pants:'#222',x:390,y:560,s:.85,mood:'feliz',t})}</svg>
   <div style="position:absolute;left:16px;top:14px;font-size:22px;font-weight:900;background:#c8372d;padding:6px 12px;border-radius:8px">● ${c.llamada||'VIDEOLLAMADA · COLOMBIA 🇨🇴'}</div></div>`;
  for(let i=0;i<6;i++){const s=(c.tv??.6)+.8+i*.5;if(lt>s){const q=(lt-s)/2.5;if(q<1)ov+=`<div class="abs" style="left:${300+((i*97)%480)}px;top:${600-q*300}px;font-size:${44+i*3}px;opacity:${1-q}">${i%2?'🧡':'💙'}</div>`}}
  if(c.frase)ov+=`<div class="abs" style="left:60px;right:60px;top:572px;text-align:center;font-size:54px;font-weight:900;letter-spacing:-1px;text-shadow:0 6px 30px #000;opacity:${ease((lt-(c.tf??3))/.5)}">${c.frase}</div>`;
 }
 if(m==='cena'){bg=sala(t,{pesX:560});
  fr=mesa(540,1110,t)+P('tio',{x:250,y:1330,s:1.12,accion:'idle',mood:'',t})+P('primo',{x:820,y:1330,s:1.08,accion:'phone',mood:lt>(c.tf??99)?'feliz':'',look:'down',t});
  ov=burbuja(c.burbuja||'¿Y tú de qué vives?',60,260,lt,c.tb??.3,{cola:'izq',size:44,w:620});
  if(c.respuesta)ov+=burbuja(c.respuesta,560,620,lt,c.tr??3,{cola:'der',size:40,w:440});
  if(c.tag)ov+=etiqueta(c.tag,640,470,lt,.15,'#f2f2f2');
 }
 if(m==='pedido'){bg=sala(t,{pesX:880,arbX:950})+`<rect width="1080" height="1400" fill="#000" opacity=".3"/>`;
  fr=P('tio',{x:200,y:1330,s:1.08,accion:'idle',mood:lt>(c.tf??99)?'feliz':'',t});
  const L=c.pedidos||[];
  ov=`<div class="abs" style="left:450px;top:240px;width:540px;height:960px;border-radius:64px;background:#0b0f16;border:3px solid #33465e;box-shadow:0 40px 120px rgba(0,0,0,.7),0 0 0 10px #111823,0 0 60px rgba(46,168,255,.35);transform:translateY(${(1-back(lt/.5))*200}px);opacity:${ease(lt/.3)}">
   <div style="position:absolute;inset:18px;border-radius:48px;overflow:hidden;background:#08111d;padding:76px 24px 20px">
   <div style="font-size:26px;font-weight:900;color:#8fb2d3;letter-spacing:2px">${c.titulo||'MIS PEDIDOS'}</div>
   ${L.map((q,i)=>{const st=q[2];if(lt<st)return '';const k=back((lt-st)/.4);return `<div style="margin-top:16px;padding:20px;border-radius:24px;background:#13243a;border:1px solid #2EA8FF55;transform:translateX(${(1-k)*90}px);opacity:${cl((lt-st)/.15)}"><div style="font-size:24px;color:#7fffb0;font-weight:900">${q[0]}</div><div style="font-size:28px;font-weight:800;color:#fff;margin-top:6px">${q[1]}</div></div>`}).join('')}
   </div></div>`;
 }
 if(m==='llamada'){
  bg=`<rect width="1080" height="1400" fill="#140d09"/><rect width="1080" height="1400" fill="url(#nvW)"/>
   <g transform="translate(120,180)"><rect width="840" height="560" rx="10" fill="#0a1830"/>${[...Array(40)].map((_,i)=>`<rect x="${(i*53)%820}" y="${300+((i*37)%240)}" width="${8+(i%4)*4}" height="${8+(i%3)*5}" fill="#ffcf7a" opacity="${.3+.4*Math.abs(Math.sin(t*.7+i))}"/>`).join('')}
   ${[...Array(20)].map((_,i)=>`<circle cx="${(i*97)%820}" cy="${(i*23)%220+20}" r="2" fill="#fff" opacity=".6"/>`).join('')}
   <rect x="0" y="0" width="14" height="560" fill="#3a2414"/><rect x="413" y="0" width="14" height="560" fill="#3a2414"/><rect x="826" y="0" width="14" height="560" fill="#3a2414"/><rect y="273" width="840" height="14" fill="#3a2414"/></g>
   ${guirnalda(t,150)}
   <rect y="1080" width="1080" height="320" fill="url(#nvF)"/>
   <rect x="80" y="900" width="560" height="22" rx="8" fill="#5a3620"/><rect x="110" y="922" width="20" height="160" fill="#3a2414"/><rect x="590" y="922" width="20" height="160" fill="#3a2414"/>
   <rect x="140" y="860" width="80" height="40" rx="6" fill="#e9e2d4"/><circle cx="460" cy="880" r="22" fill="#ffd27a" opacity="${.6+.3*Math.sin(t*3)}"/><circle cx="460" cy="880" r="60" fill="#ffd27a" opacity=".15"/>`;
  fr=P('tio',{...FAM.tio,id:'yo',jacket:'#1f4f82',x:300,y:1250,s:1.3,accion:'sitphone',mood:'',t});
  const g=c.grid||['Mamá','Papá','Primo','Abuela'],k=back((lt-.3)/.5);
  ov=`<div class="abs" style="left:520px;top:600px;width:470px;height:720px;border-radius:56px;background:#0b0f16;border:3px solid #33465e;box-shadow:0 30px 90px rgba(0,0,0,.6),0 0 50px rgba(255,210,122,.35);transform:scale(${k});opacity:${cl((lt-.3)/.2)}">
   <div style="position:absolute;inset:16px;border-radius:42px;overflow:hidden;background:#111;display:grid;grid-template-columns:1fr 1fr;gap:6px;padding:6px">
   ${g.map((n,i)=>`<div style="position:relative;border-radius:22px;overflow:hidden;background:linear-gradient(180deg,${['#3a2a1a','#2a3a2a','#2a2a3a','#3a2a33'][i%4]},#111)"><svg width="210" height="330" viewBox="0 0 210 330">${person({...Object.values(FAM)[i%5],id:'v'+i,x:105,y:560,s:1.1,mood:'feliz',t:t+i})}</svg><div style="position:absolute;left:10px;bottom:10px;font-size:20px;font-weight:900;background:#000a;padding:4px 10px;border-radius:8px">${n}</div></div>`).join('')}
   </div><div style="position:absolute;left:0;right:0;top:-50px;left:-60px;right:-60px;white-space:nowrap;text-align:center;font-size:22px;font-weight:900;color:#ffd24d">● ${c.llamada||'Feliz Navidad desde Valencia 🎄'}</div></div>`;
  (c.burbujas||[]).forEach(b=>{ov+=burbuja(b[0],b[1],b[2],lt,b[3],{cola:b[4]||'izq',size:b[5]||40,w:b[6]||480,fin:b[7]})});
 }
 if(m==='uvas'){const tu=c.tu??1.5,tg=c.tg??.42,n=Math.max(0,Math.min(12,Math.floor((lt-tu)/tg)+1));
  bg=`<rect width="1080" height="1400" fill="#0b1020"/><rect width="1080" height="1400" fill="url(#nvW)" opacity=".55"/>
   <g transform="translate(560,200)"><rect width="440" height="520" rx="10" fill="#081428"/>${[...Array(5)].map((_,i)=>{const k=((lt*.5+i*.23)%1),x=60+((i*97)%320),y=420-k*300,r=k*90;return `<g opacity="${(1-k)*.9}">${[...Array(10)].map((_,j)=>`<line x1="${x}" y1="${y}" x2="${x+r*Math.cos(j*.63)}" y2="${y+r*Math.sin(j*.63)}" stroke="${LUZ[(i+j)%5]}" stroke-width="4"/>`).join('')}</g>`}).join('')}
   <rect x="0" y="0" width="12" height="520" fill="#3a2414"/><rect x="214" y="0" width="12" height="520" fill="#3a2414"/><rect x="428" y="0" width="12" height="520" fill="#3a2414"/><rect y="254" width="440" height="12" fill="#3a2414"/></g>
   ${guirnalda(t,40)}<rect y="1080" width="1080" height="320" fill="url(#nvF)"/>
   <g transform="translate(640,1080)"><rect x="-70" y="-230" width="150" height="230" rx="18" fill="#c8372d"/><rect x="-70" y="-230" width="150" height="230" rx="18" fill="none" stroke="#8a1f18" stroke-width="6"/><rect x="-20" y="-270" width="50" height="44" rx="10" fill="none" stroke="#333" stroke-width="10"/><rect x="-70" y="-130" width="150" height="10" fill="#8a1f18"/><circle cx="-45" cy="6" r="12" fill="#222"/><circle cx="55" cy="6" r="12" fill="#222"/></g>`;
  fr=P('primo',{gorra:null,id:'yo2',x:360,y:1330,s:1.2,accion:'idle',mood:n>=12?'feliz':'',t})+`<g transform="translate(440,1060)"><ellipse rx="70" ry="26" fill="#e9e2d4"/>${[...Array(12-n)].map((_,i)=>`<circle cx="${-50+(i%6)*20}" cy="${-14-Math.floor(i/6)*16}" r="11" fill="#7a9a3a"/>`).join('')}</g>`;
  lb=lobo('der',930,1340,720,t);fr+=sombra(930,1335,120);
  const P2=c.pais2||'COLOMBIA',h1=c.hora1||'00:00',h2=c.hora2||'18:00';
  ov=`<div class="abs glass" style="left:60px;top:260px;padding:20px 30px;border-radius:26px;text-align:center"><div style="font-size:24px;font-weight:900;letter-spacing:4px;color:#ffd24d">VALENCIA 🇪🇸</div><div style="font-size:96px;font-weight:900;letter-spacing:-2px">${h1}</div></div>
   <div class="abs glass" style="left:60px;top:470px;padding:14px 26px;border-radius:22px;text-align:center;opacity:${ease((lt-(c.t2??.8))/.4)}"><div style="font-size:20px;font-weight:900;letter-spacing:4px;color:#7fd0ff">${P2} 🇨🇴</div><div style="font-size:56px;font-weight:900">${h2}</div></div>
   <div class="abs" style="left:60px;right:60px;top:1180px;display:flex;gap:10px;justify-content:center">${[...Array(12)].map((_,i)=>`<div style="width:54px;height:54px;border-radius:50%;background:${i<n?'#7a9a3a':'#ffffff18'};border:3px solid ${i<n?'#b5e06a':'#ffffff30'};transform:scale(${i===n-1?1.25:1});font-size:22px;font-weight:900;display:flex;align-items:center;justify-content:center">${i<n?i+1:''}</div>`).join('')}</div>`;
  if(c.burbuja)ov+=burbuja(c.burbuja,c.bx??480,c.by??620,lt,c.tb??.3,{cola:'izq',size:40,w:520});
 }
 if(m==='maleta'){const px=lerp(-150,1250,lt/c.dur),ph=t*6.4;
  bg=`<defs><linearGradient id="amn" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1c2a55"/><stop offset=".6" stop-color="#c86a7a"/><stop offset="1" stop-color="#f2b27a"/></linearGradient></defs><rect width="1080" height="1400" fill="url(#amn)"/>
   ${[...Array(9)].map((_,i)=>{const x=i*130-20,h=380+((i*137)%260),cs=['#f2d38a','#e8b59a','#9fc3e0','#f0e2c4','#d9a3b0'];return `<rect x="${x}" y="${1150-h}" width="124" height="${h}" fill="${cs[i%5]}" opacity=".9"/>${[...Array(Math.floor(h/90))].map((_,r)=>`<rect x="${x+18}" y="${1150-h+20+r*90}" width="34" height="46" fill="#2a3a5a" opacity=".6"/><rect x="${x+70}" y="${1150-h+20+r*90}" width="34" height="46" fill="#2a3a5a" opacity=".6"/>`).join('')}`}).join('')}
   <rect y="1150" width="1080" height="250" fill="#8d8f96"/><rect y="1240" width="1080" height="160" fill="#4a4d55"/>${guirnalda(t,180)}`;
  fr=P('primo',{gorra:null,id:'yo3',x:px,y:1260,s:1.05,accion:'walk',ph,mood:'feliz',t})+`<g transform="translate(${px-90},1262) rotate(-8)"><rect x="-40" y="-150" width="90" height="140" rx="14" fill="#c8372d"/><rect x="-4" y="-200" width="10" height="56" fill="#333"/><circle cx="-24" cy="0" r="10" fill="#222"/><circle cx="34" cy="0" r="10" fill="#222"/></g>`+sombra(900,1275,120);
  lb=lobo('der',900,1280,700,t);
  if(c.burbuja)ov=burbuja(c.burbuja,c.bx??80,c.by??300,lt,c.tb??.5,{cola:'izq',size:42,w:560});
 }
 if(m==='llamada'&&c.hora)ov+='';
 return `<div class="abs" style="left:0;top:0;width:1080px;height:1400px;overflow:hidden;transform-origin:540px 900px;transform:scale(${z})">${svgN(bg)}${lb}${svgN(fr)}</div>${fadeB}${ov}`};
function svgMini(){let s='<svg width="426" height="220" viewBox="0 30 426 260"><ellipse cx="213" cy="230" rx="170" ry="40" fill="#f4f4f4"/>';
 [[150,200],[213,195],[276,200],[180,150],[246,150],[213,105]].forEach(([a,b])=>{s+=`<circle cx="${a}" cy="${b}" r="42" fill="url(#nvB)"/><circle cx="${a-12}" cy="${b-14}" r="9" fill="#fff4c8" opacity=".6"/>`});
 return s+'<text x="20" y="40" font-family="MS" font-weight="900" font-size="26" fill="#ffd24d">🇨🇴 CASEROS</text></svg>'}
window.EXTRA_EV=Object.assign(window.EXTRA_EV||{},{
 novena(c,a,ev){const m=c.modo;
  if(m==='puerta')ev.push({t:a+.05,k:'timbre'},{t:a+(c.tb??.35)+.05,k:'pop'});
  if(m==='sala')(c.lista||[]).forEach((_,i)=>ev.push({t:a+((c.ts||[])[i]??(.4+i*1.4)),k:'ding'}));
  if(m==='primo'){ev.push({t:a+(c.tb??.3),k:'pop'});(c.anos||[]).forEach((_,i)=>ev.push({t:a+((c.tas||[])[i]??((c.ta??3)+i*.45)),k:'tick'}));if(c.remate)ev.push({t:a+(c.tr??5.2),k:'pop'})}
  if(m==='movil'){ev.push({t:a+.1,k:'whoosh'},{t:a+(c.tt??1.2),k:'teclas',d:Math.max(.5,(c.tp??4)-(c.tt??1.2)-.4)},{t:a+(c.tp??4),k:'ding'});(c.mensajes||[]).forEach(m2=>ev.push({t:a+m2[1],k:'pop'}))}
  if(m==='cierre')ev.push({t:a+(c.tv??.6),k:'ding'});
  if(m==='uvas')for(let i=0;i<12;i++)ev.push({t:a+(c.tu??1.5)+i*(c.tg??.42),k:'ding'});
 }});
})();
