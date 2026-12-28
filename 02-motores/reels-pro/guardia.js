// Escenas "comprueba antes de pagar": SMS falso, chat de IA con teclado y recuadros rojos, anuncio de piso y el lobo en la calle.
// Los tiempos salen de "avisos": [{"f":0},{"f":1}…] (voz.py pone el segundo en que empieza cada frase). Todo es recreación y va marcado.
(function(){
const A=(c,i,d)=>c.avisos&&c.avisos[i]?c.avisos[i].t:d;
const REC=(x,y)=>`<div class="abs" style="left:${x}px;top:${y}px;padding:7px 16px;border-radius:9px;background:rgba(4,8,20,.78);color:#dbe9f8;font-size:23px;font-weight:800;letter-spacing:3px;z-index:20">RECREACIÓN</div>`;
const rojo=(p,w=5)=>`outline:${w}px solid rgba(229,36,59,${cl(p)});outline-offset:${lerp(26,7,ease(p))}px;border-radius:4px;`;
// cámara: [[t,zoom,origenY%],…]
const cam=(K,lt)=>{let a=K[0],b=K[0];for(const k of K)if(lt>=k[0]){a=b;b=k}const p=eio((lt-b[0])/.45);return {z:lerp(a[1],b[1],p)+.012*cl((lt-b[0])/3),y:lerp(a[2],b[2],p),x:lerp(a[3]??50,b[3]??50,p)}};
const FILAS=['qwertyuiop','asdfghjklñ','zxcvbnm'];
const teclado=(ch,vis)=>`<div class="abs" style="left:0;right:0;bottom:0;height:400px;background:#d3d8df;transform:translateY(${(1-vis)*400}px);padding-top:14px">
 ${FILAS.map((f,i)=>`<div style="display:flex;justify-content:center;gap:9px;margin-bottom:14px">${[...f].map(k=>{const on=k===ch;return `<div style="position:relative;width:${i===2?76:74}px;height:76px;border-radius:11px;background:${on?'#fff':'#fdfdfe'};box-shadow:0 2px 0 #8c929b;display:flex;align-items:center;justify-content:center;font-size:36px;font-weight:600;color:#10151d">${k}${on?`<div style="position:absolute;left:-14px;bottom:66px;width:104px;height:112px;border-radius:20px;background:#fff;box-shadow:0 8px 22px rgba(0,0,0,.28);display:flex;align-items:center;justify-content:center;font-size:58px;font-weight:700;z-index:5">${k}</div>`:''}</div>`}).join('')}</div>`).join('')}
 <div style="display:flex;gap:10px;justify-content:center"><div style="width:150px;height:72px;border-radius:11px;background:#b3bac4;display:flex;align-items:center;justify-content:center;font-size:28px;font-weight:600;color:#10151d">123</div><div style="width:480px;height:72px;border-radius:11px;background:${ch===' '?'#cfd6df':'#fff'};display:flex;align-items:center;justify-content:center;font-size:26px;font-weight:600;color:#59616d">espacio</div><div style="width:180px;height:72px;border-radius:11px;background:#1d6ff2;display:flex;align-items:center;justify-content:center;font-size:28px;font-weight:700;color:#fff">Enviar</div></div></div>`;
const plain=ch=>(ch||'').toLowerCase().normalize('NFD').replace(/[\u0300-\u0302\u0304-\u036f]/g,'').normalize('NFC');
const marco=(c,lt,k,dentro)=>{const e=c.sinEntrada?1:ease(lt/.4);return `<div class="abs" style="left:70px;top:${c.top||250}px;width:940px;height:${c.h||1150}px;border-radius:52px;overflow:hidden;background:#fbfcfd;box-shadow:0 30px 90px rgba(0,0,0,.6),0 0 0 3px rgba(255,255,255,.18);transform:translateY(${(1-e)*260}px)">
 <div class="abs" style="inset:0;transform:scale(${k.z});transform-origin:${k.x}% ${k.y}%">${dentro}</div></div>${REC(100,(c.top||250)-52)}`};
const cab=(n,s,av)=>`<div style="height:112px;display:flex;align-items:center;gap:20px;padding:0 36px;border-bottom:2px solid #e8ecf1;color:#10151d"><div style="width:66px;height:66px;border-radius:50%;background:${av[1]};display:flex;align-items:center;justify-content:center;color:#fff;font-size:32px;font-weight:800">${av[0]}</div><div style="font-size:35px;font-weight:800;line-height:1.1">${n}<div style="font-size:23px;font-weight:600;color:#76818f">${s}</div></div></div>`;
const ESC=s=>(s||'').replace(/</g,'&lt;');
// 1) SMS que entra vibrando + titular completo desde el fotograma 0
T.smsaviso=(c,lt)=>{const v=lt<.75?Math.sin(lt*85)*9*(1-lt/.75):0,s=A(c,1,1.7),q=ease((lt-s)/.25),z=lerp(1,1.05,ease((lt-.75)/2));
 return `<div class="abs" style="left:56px;right:56px;top:${c.top||770}px;transform:translateX(${v}px) scale(${z})">
  <div style="background:rgba(250,252,254,.97);border-radius:38px;padding:28px 34px 32px;color:#10151d;box-shadow:0 24px 70px rgba(0,0,0,.6)">
   <div style="display:flex;justify-content:space-between;font-size:25px;font-weight:700;color:#6c7785;margin-bottom:12px"><span>MENSAJES · Número desconocido</span><span>ahora</span></div>
   <div style="font-size:41px;font-weight:700;line-height:1.24">Su paquete está retenido. Pague una pequeña tasa: <span style="color:#1d6ff2;text-decoration:underline;${rojo((lt-.35)/.3)}">${c.enlace}</span></div></div></div>
 ${REC(70,(c.top||770)-54)}
 <div class="abs" style="left:56px;right:56px;top:${(c.top||770)+310}px;font-weight:900;letter-spacing:-3px;line-height:1;text-shadow:0 4px 30px rgba(2,6,16,.95)">
  <div style="font-size:112px">No toques<br><span style="color:#ff4a5c">ese enlace</span></div>
  <div style="font-size:58px;letter-spacing:-1px;margin-top:24px;transform:scale(${1+.06*Math.sin(q*Math.PI)});transform-origin:0 50%">Pregúntale <span style="color:#2EA8FF">esto</span> antes de pagar</div></div>`};
// 2) copiar → borrar datos → pegar en la IA → teclear la pregunta
T.chatia=(c,lt,t)=>{const a=[0,1,2,3].map((i)=>A(c,i,i*2)),Q=c.pregunta,tw=Math.max(1,(c.dur-.75-a[3]-.1)),n=Math.floor(cl((lt-a[3])/tw)*Q.length),ia=lt>=a[2];
 const nom=cl((lt-a[1]-.35)/.6),N='Marta, C/ del Río 8',nn=N.slice(0,Math.ceil((1-nom)*N.length)),sel=ease((lt-a[0]-.3)/.35)*(1-ease((lt-a[1])/.2));
 const cop=back((lt-a[0]-.6)/.3)*(1-ease((lt-a[1])/.2));
 if(!ia){const k=cam([[0,1,40],[a[0]+.25,1.12,38],[a[1],1.42,24,15]],lt);
  return marco(c,lt,k,cab('Número desconocido','Mensaje de texto',['?','#8a94a2'])+`<div style="padding:120px 40px 0"><div style="position:relative;display:inline-block;max-width:800px;background:#e8ebf0;border-radius:36px;padding:34px 40px;font-size:45px;font-weight:600;line-height:1.36;color:#10151d">
   <div class="abs" style="left:240px;top:-92px;background:#141a24;color:#fff;border-radius:18px;padding:16px 34px;font-size:34px;font-weight:700;transform:scale(${cl(cop)})">Copiar</div>
   <span style="background:rgba(29,111,242,${.26*sel})"><span style="display:inline-block;min-width:40px;min-height:56px;${rojo(cl((lt-a[1])/.25)*(1-ease((lt-a[1]-1.5)/.3)))}">${nn}${lt>a[1]&&nom<1?'<span style="color:#1d6ff2">|</span>':''}</span>${nom<1?'<br>':''} Su paquete está retenido. Pague una pequeña tasa hoy o se devolverá: <span style="color:#1d6ff2;text-decoration:underline">${c.enlace}</span></span></div></div>`)}
 const l2=lt-a[2],pg=ease((l2-.35)/.25),kv=ease((l2-.1)/.35),k=cam([[a[2],1,60],[a[2]+.55,1.1,42],[a[3],1.27,48,12],[a[3]+tw*.5,1.2,50,50],[a[3]+tw,1.06,45,50]],lt);
 const tec=lt>a[3]&&n<Q.length?plain(Q[n]):'';
 return marco({...c,sinEntrada:1},lt,k,cab('Tu IA','La que uses',['✦','#2EA8FF'])+`<div class="abs" style="left:0;right:0;top:150px;text-align:center;font-size:36px;font-weight:700;color:#9aa5b3;opacity:${1-pg}">¿En qué te ayudo?</div>
  <div class="abs" style="left:28px;right:28px;bottom:${lerp(30,424,kv)}px;background:#fff;border:3px solid #d9dfe7;border-radius:36px;padding:26px 32px 24px;color:#10151d;font-size:36px;font-weight:600;line-height:1.34;min-height:110px;box-shadow:0 8px 30px rgba(20,40,70,.12)">
   <div style="opacity:${pg};color:#5d6877;height:${pg*198}px;overflow:hidden">«Su paquete está retenido. Pague una pequeña tasa hoy o se devolverá: ${c.enlace}»</div>
   <div style="min-height:104px;margin-top:8px;font-size:43px;font-weight:800;line-height:1.22"><span style="${n>0?rojo(cl((lt-a[3])/.3)):''}">${ESC(Q.slice(0,n))}</span>${n>0&&n<Q.length||(n===0&&pg>.9&&Math.floor(t*3)%2)?'<span style="color:#1d6ff2;font-weight:500">|</span>':''}</div></div>${teclado(tec,kv)}`)};
// 3) respuesta de la IA: cada señal se escribe, se subraya y se recuadra al nombrarla
T.respuestaia=(c,lt,t)=>{const S=c.senales,m=S.map((_,i)=>A(c,i+1,1+i*1.6)),k=cam([[0,1,30],...m.map((x,i)=>[x-.08,1.17,[36,58,82][i],20]),[c.dur-1.5,1,60]],lt);
 const act=m.filter(x=>lt>=x).length-1,fin=ease((lt-(c.dur-1.6))/.3);
 return marco({...c,sinEntrada:1},lt,k,cab('Tu IA','La que uses',['✦','#2EA8FF'])+`<div style="padding:26px 36px;color:#10151d">
  <div style="margin-left:150px;background:#dceafe;border-radius:32px;padding:20px 30px;font-size:32px;font-weight:700;line-height:1.3">${ESC(c.pregunta)}</div>
  <div style="font-size:38px;font-weight:800;margin:32px 0 24px">Veo tres señales de alerta:</div>
  ${S.map((s,i)=>{const [h,d]=s.split('|'),p=ease((lt-m[i])/.22),on=i===act&&!fin;return `<div style="margin-bottom:26px;padding:20px 26px;border-radius:22px;background:${on?'#fff4c9':'#f1f4f8'};opacity:${lt<m[i]?.0:1};transform:translateX(${(1-p)*40}px);${on||fin?rojo((lt-m[i]-.08)/.25,on?7:4):''}">
   <div style="font-size:49px;font-weight:900;letter-spacing:-1px;line-height:1.1"><span style="color:#e5243b">${i+1}.</span> ${h}</div><div style="font-size:34px;font-weight:600;color:#4a5563;margin-top:8px;line-height:1.25">${d}</div></div>`}).join('')}
  <div style="font-size:33px;font-weight:700;line-height:1.32;color:#1d5fd0;opacity:${fin}">${c.cierre}</div></div>`)};
// 4) anuncio de piso → chat con prisa → misma pregunta (personas reales detrás, visibles arriba)
T.pisoanuncio=(c,lt,t)=>{const a=[0,1,2,3,4].map(i=>A(c,i,i*1.6)),f=Math.floor(cl(lt*30/ (c.fotoN||240))*0)||0,pre=ease((lt-a[2])/.25),ch=lt>=a[3],mi=lt>=a[4],top=c.top||690;
 const fi=String(1+Math.min((c.fotoN||240)-1,Math.floor(lt*30))).padStart(5,'0'),e=lt<a[0]+.1?0:back((lt-a[0]-.1)/.45);
 const card=(d,op,tr)=>`<div class="abs" style="left:64px;right:64px;top:${top}px;background:#fbfcfd;color:#10151d;border-radius:40px;overflow:hidden;box-shadow:0 26px 80px rgba(0,0,0,.6);opacity:${op};transform:${tr}">${d}</div>`;
 if(!ch)return card(`<div style="height:400px;overflow:hidden"><img src="${c.foto}/${fi}.jpg" style="width:100%;margin-top:${c.fotoY||-560}px;transform:scale(${1.02+.03*lt})"></div>
   <div style="padding:26px 36px 32px"><div style="font-size:44px;font-weight:900;letter-spacing:-1px">Piso luminoso, 2 habitaciones</div>
   <div style="display:flex;justify-content:space-between;align-items:center;margin-top:16px"><span style="font-size:60px;font-weight:900;color:#0c7a43;padding:0 8px;${rojo((lt-a[2])/.25,7)};transform:scale(${1+.1*Math.sin(pre*Math.PI)})">380 €/mes</span><span style="font-size:32px;font-weight:700;color:#6c7785">Libre hoy</span></div></div>`,cl(e*2),`translateY(${(1-e)*140}px) scale(${1+.05*pre})`)+REC(84,top-52);
 const l=lt-a[3],B=[['Me encanta. ¿Puedo verlo mañana?',1,0],['Tengo otros cinco interesados.',0,.35],['Si me envías la señal hoy, es tuyo.',0,1.15]];
 const Q=c.pregunta,n=Math.floor(cl((lt-a[4]-.05)/.95)*Q.length);
 return card(cab('Anuncio del piso','en línea',['A','#5b6bd6'])+`<div style="padding:26px 34px 30px;height:${mi?590:500}px;display:flex;flex-direction:column;gap:18px">${B.map((b,i)=>{const p=cl((l-b[2])/.12),k=back((l-b[2])/.3);return `<div style="align-self:${b[1]?'flex-end':'flex-start'};background:${b[1]?'#d5f3dc':'#e8ebf0'};border-radius:30px;padding:20px 30px;font-size:42px;font-weight:700;line-height:1.22;max-width:770px;opacity:${p};transform:scale(${.7+.3*k});transform-origin:${b[1]?100:0}% 100%;${b[1]?'':rojo((l-b[2]-.25)/.25,i===2?7:0)}">${b[0]}</div>`}).join('')}
  ${mi?`<div style="margin-top:14px;border:4px solid #2EA8FF;border-radius:28px;padding:18px 28px;font-size:38px;font-weight:800;line-height:1.2;min-height:128px"><span style="color:#2EA8FF">✦</span> ${ESC(Q.slice(0,n))}</div>`:''}</div>`,1,`scale(${lerp(1.06,1,ease(l/.3))+.012*l})`)+REC(84,top-52)};
// 5) el lobo de frente, en la calle de noche
T.lobocalle=(c,lt,t)=>{const z=lerp(1,1.09,eio(lt/c.dur)),e=ease(lt/.5),I=c.items||[];
 return `<div class="abs" style="left:0;top:0;width:1080px;height:1460px;overflow:hidden;-webkit-mask-image:linear-gradient(180deg,#000 72%,transparent 97%)"><img src="lobo3d-frente.png" class="abs" style="left:50%;top:235px;height:2150px;transform:translateX(-50%) scale(${z*(1+.004*Math.sin(t*1.5))}) rotate(${.35*Math.sin(t*.8)}deg);transform-origin:50% 14%;opacity:${e};filter:drop-shadow(0 0 40px rgba(46,168,255,.35)) brightness(1.06)"></div>
 <div class="abs" style="left:60px;right:60px;top:1130px;display:flex;flex-direction:column;gap:18px;align-items:flex-start">${I.map((x,i)=>{const s=A(c,x.f,2+i),p=ease((lt-s-(x.mas||0))/.3);return `<div style="background:${x.azul?'#2EA8FF':'rgba(6,14,30,.88)'};color:${x.azul?'#04101f':'#fff'};border:2px solid rgba(46,168,255,.7);border-radius:20px;padding:16px 28px;font-size:46px;font-weight:900;opacity:${p};transform:translateX(${(1-p)*-60}px)">${x.t}</div>`}).join('')}</div>`};
window.EXTRA_EV=Object.assign(window.EXTRA_EV||{},{
 smsaviso(c,a,ev){},
 chatia(c,a,ev){const m=i=>a+A(c,i,i*2);ev.push({t:m(0)+.6,k:'tick'},{t:m(1)+.35,k:'teclas',d:.6},{t:m(2)+.35,k:'pop'},{t:m(3),k:'teclas',d:Math.max(1,c.dur-.85-A(c,3,6))})},
 respuestaia(c,a,ev){ev.push({t:a+.1,k:'ding'});c.senales.forEach((_,i)=>ev.push({t:a+A(c,i+1,1+i*1.6),k:'boom'}))},
 pisoanuncio(c,a,ev){const m=i=>a+A(c,i,i*1.6);ev.push({t:m(2),k:'caja'},{t:m(3),k:'pop'},{t:m(3)+.35,k:'pop'},{t:m(3)+1.15,k:'pop'},{t:m(4)+.05,k:'teclas',d:.95})},
 lobocalle(c,a,ev){}
});
})();
