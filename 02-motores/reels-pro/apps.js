// Escenas "de verdad": app recreada (entrar a ChatGPT/Gemini, escribir, enviar, ver la respuesta),
// titular de noticia, referente del nicho y pantalla (captura con zoom y foco).
(function(){
const esc=s=>(s||'').replace(/&/g,'&amp;').replace(/</g,'&lt;');
const md=s=>esc(s).replace(/\*\*(.+?)\*\*/g,'<b>$1</b>').replace(/\*\*/g,'').replace(/\n/g,'<br>');
const APPS={
 chatgpt:{n:'ChatGPT',bg:'#212121',fg:'#ececec',ic:'#0f0f0f',icf:'#fff',glyph:'✺',inp:'Pregunta lo que quieras',hola:'¿En qué puedo ayudarte?',bub:'#303030',acc:'#fff'},
 gemini:{n:'Gemini',bg:'#131314',fg:'#e3e3e3',ic:'linear-gradient(135deg,#4f8cff,#a46bff 60%,#ff7aa8)',icf:'#fff',glyph:'✦',inp:'Pregúntale a Gemini',hola:'Hola, ¿qué hacemos hoy?',bub:'#2a2b2e',acc:'#8ab4ff'},
 claude:{n:'Claude',bg:'#262624',fg:'#f0eee6',ic:'#d97757',icf:'#fff',glyph:'✳',inp:'¿Cómo puedo ayudarte hoy?',hola:'Buenas tardes',bub:'#141413',acc:'#d97757'}
};
const HOME=[['ChatGPT','#0f0f0f','✺'],['Gemini','linear-gradient(135deg,#4f8cff,#a46bff 60%,#ff7aa8)','✦'],['Canva','linear-gradient(135deg,#00c4cc,#7d2ae8)','C'],['Instagram','linear-gradient(45deg,#feda75,#d62976 50%,#4f5bd5)','◎'],
 ['WhatsApp','#25d366','✆'],['CapCut','#111','✂'],['Claude','#d97757','✳'],['Hotmart','#f04e23','H'],['Notas','#f7c948','✎'],['Calendario','#fff','17'],['Cámara','#2b2b2b','●'],['Ajustes','#8e8e93','⚙']];
// tiempos de la escena (s desde su inicio)
function TL(c){const home=c.home!==false,o=home?1.6:0.2,cps=c.cps||20,wps=c.wps||8;
 const p=c.prompt||'',tt=o+0.6,td=Math.max(1,p.length/cps),send=tt+td+0.35,r0=send+(c.piensa??1.0),rw=(c.respuesta||'').split(/(\s+)/),rd=rw.filter(w=>w.trim()).length/wps;
 return {home,o,tt,td,send,r0,rd,rw,end:r0+rd}}
window.EXTRA_EV=Object.assign(window.EXTRA_EV||{},{
 app(c,a,ev){const L=TL(c);if(L.home)ev.push({t:a+1.0,k:'tick'});ev.push({t:a+L.tt-.3,k:'tick'},{t:a+L.tt,k:'teclas',d:L.td},{t:a+L.send,k:'pop'},{t:a+L.r0,k:'ding'})},
 ultimahora(c,a,ev){ev.push({t:a+.05,k:'bomba'},{t:a+.9,k:'noticiero'},{t:a+1.6,k:'glitch'})},
 intriga(c,a,ev){ev.push({t:a+.3,k:'reloj',d:Math.max(1,(c.rev??c.dur-1.6)-.3)});if(c.oculto)ev.push({t:a+(c.rev??c.dur-1.6),k:'glitch'},{t:a+(c.rev??c.dur-1.6)+.05,k:'boom'})},
 noticia(c,a,ev){ev.push({t:a+.2,k:'boom'},{t:a+.5,k:'ding'})},
 referente(c,a,ev){ev.push({t:a+.3,k:'pop'},{t:a+1.2,k:'tick'})},
 pantalla(c,a,ev){(c.focos||[]).forEach(f=>ev.push({t:a+f.t,k:'tick'}))}
});
const finger=(x,y,press,op)=>`<div class="abs" style="left:${x-45}px;top:${y-45}px;width:90px;height:90px;border-radius:50%;background:rgba(255,255,255,${.28+.25*press});border:3px solid rgba(255,255,255,.85);box-shadow:0 10px 30px rgba(0,0,0,.5);transform:scale(${1-.18*press});opacity:${op};z-index:9"></div>
 ${press>0?`<div class="abs" style="left:${x-70}px;top:${y-70}px;width:140px;height:140px;border-radius:50%;border:4px solid rgba(255,255,255,${.6*(1-press)});transform:scale(${.6+press*.8});z-index:9"></div>`:''}`;
T.app=(c,lt,t)=>{const A=APPS[c.app||'chatgpt'],L=TL(c),W=c.w||680,H=c.h||1250,SW=W-44,SH=H-44;
 const e=ease(lt/.5);
 // pantalla de inicio -> abrir app
 let scr='';const open=L.home?ease((lt-1.05)/.45):1;
 const idx=Math.max(0,HOME.findIndex(h=>h[0]===A.n)),col=idx%4,row=Math.floor(idx/4),ix=48+col*160+50,iy=210+row*190+50;
 if(L.home&&open<1){scr+=`<div class="abs" style="inset:0;background:radial-gradient(circle at 30% 20%,#27406b,#0d1628 70%);opacity:${1-open}">
   ${HOME.map((h,j)=>`<div class="abs" style="left:${48+(j%4)*160}px;top:${210+Math.floor(j/4)*190}px;width:100px;text-align:center">
    <div style="width:100px;height:100px;border-radius:26px;background:${h[1]};display:flex;align-items:center;justify-content:center;font-size:46px;font-weight:900;color:${h[0]==='Calendario'?'#e33':'#fff'};box-shadow:0 6px 16px rgba(0,0,0,.4);transform:scale(${j===idx&&lt>.95&&lt<1.15?.88:1})">${h[2]}</div>
    <div style="font-size:20px;margin-top:10px;font-weight:600;color:#fff">${h[0]}</div></div>`).join('')}</div>`}
 // app abierta
 const typed=(c.prompt||'').slice(0,Math.floor(Math.max(0,Math.min(1,(lt-L.tt)/L.td))*(c.prompt||'').length));
 const sent=lt>=L.send,nW=L.rw.filter(w=>w.trim()).length,shownW=Math.floor(Math.max(0,Math.min(1,(lt-L.r0)/L.rd))*nW);
 let k=0,resp='';for(const w of L.rw){if(w.trim()){if(k>=shownW)break;k++}resp+=w}
 const thinking=sent&&lt<L.r0;
 const body=!sent?`<div style="position:absolute;left:0;right:0;top:42%;text-align:center;font-size:40px;font-weight:600;color:${A.fg};opacity:.9">${A.hola}</div>`:
  `<div style="position:absolute;left:30px;right:30px;bottom:150px;display:flex;flex-direction:column;gap:26px">
    <div style="align-self:flex-end;max-width:80%;background:${A.bub};color:${A.fg};font-size:28px;line-height:1.35;padding:22px 28px;border-radius:30px">${md(c.prompt)}</div>
    ${thinking?`<div style="font-size:46px;color:${A.acc};opacity:${.4+.6*Math.abs(Math.sin(t*5))}">●</div>`:`<div style="color:${A.fg};font-size:29px;line-height:1.45;font-weight:500">${md(resp)}${shownW<nW?`<span style="opacity:${Math.floor(t*4)%2}">▍</span>`:''}</div>`}
   </div>`;
 const appScr=`<div class="abs" style="inset:0;background:${A.bg};opacity:${open};transform:scale(${L.home?lerp(.2,1,open):1});transform-origin:${ix}px ${iy}px">
   <div class="abs" style="left:0;right:0;top:0;height:160px;padding-top:70px;z-index:3;background:${A.bg};display:flex;align-items:center;justify-content:space-between;padding:0 34px;color:${A.fg};font-size:34px;font-weight:700"><span style="font-size:38px">☰</span><span>${A.n} <span style="opacity:.5;font-size:26px">▾</span></span><span style="font-size:34px">✎</span></div>
   ${body}
   <div class="abs" style="left:24px;right:24px;bottom:34px;min-height:96px;border-radius:48px;background:${A.bub};border:1px solid #ffffff22;display:flex;align-items:center;padding:16px 20px 16px 34px;gap:16px">
    <div style="flex:1;font-size:27px;line-height:1.3;color:${typed&&!sent?A.fg:'#9a9a9a'}">${sent?A.inp:(typed?md(typed)+`<span style="opacity:${Math.floor(t*3)%2}">|</span>`:A.inp)}</div>
    <div style="flex:none;width:64px;height:64px;border-radius:50%;background:${typed&&!sent?A.acc:'#ffffff22'};color:${A.bg};display:flex;align-items:center;justify-content:center;font-size:34px;font-weight:900;transform:scale(${lt>L.send-.15&&lt<L.send+.1?.85:1})">↑</div></div>
  </div>`;
 scr+=appScr;
 // dedo
 let fx=-200,fy=0,pr=0,fo=0;
 const inpY=SH-80,sendX=SW-60;
 if(L.home&&lt<1.4){fx=lerp(SW*0.6,ix,ease((lt-.2)/.7));fy=lerp(SH*0.8,iy,ease((lt-.2)/.7));pr=lt>.95&&lt<1.15?1-Math.abs(lt-1.05)/.1:0;fo=ease((lt-.1)/.3)*(1-ease((lt-1.2)/.2))}
 else if(lt<L.tt+.1){fx=lerp(SW*.6,SW*.4,ease((lt-L.o)/.4));fy=inpY;pr=lt>L.tt-.35&&lt<L.tt-.15?1:0;fo=ease((lt-L.o)/.2)*(1-ease((lt-L.tt)/.15))}
 else if(lt>L.send-.6&&lt<L.send+.4){fx=lerp(SW*.5,sendX,ease((lt-L.send+.6)/.4));fy=inpY;pr=lt>L.send-.12&&lt<L.send+.08?1:0;fo=ease((lt-L.send+.6)/.15)*(1-ease((lt-L.send-.2)/.2))}
 // cámara: acerca al teclear y al leer la respuesta
 const zIn=ease((lt-L.tt+.2)/.5)*(1-ease((lt-L.send)/.5)),zR=ease((lt-L.r0-.4)/.8);
 const sc=1+.08*zIn+.05*zR,oy=zIn>0.01?'92%':'70%';
 const lab=c.paso?`<div class="abs glass" style="right:60px;top:200px;z-index:12;padding:14px 24px;font-size:30px;font-weight:900;transform:rotate(-3deg) scale(${back((lt-.3)/.5)});opacity:${ease((lt-.3)/.3)}"><span style="color:#2EA8FF">${c.paso}</span>${c.pasoTxt?` · ${c.pasoTxt}`:''}</div>`:'';
 return `${lab}<div class="abs" style="left:${(1080-W)/2}px;top:${c.top||310}px;width:${W}px;height:${H}px;transform:translateY(${(1-e)*400}px) scale(${sc});transform-origin:50% ${oy}">
  <div class="phone" style="width:${W}px;height:${H}px;position:relative"><div class="scr" style="inset:22px;border-radius:64px;background:#000">${scr}
   <div class="abs" style="left:40px;top:22px;font-size:24px;font-weight:700;color:#fff;z-index:6">9:41</div>${finger(fx,fy,pr,fo)}</div><div class="isl"></div></div></div>`};

// ÚLTIMA HORA: entrada de informativo (destello, rótulo que golpea, EN DIRECTO, reloj, titular y faldón)
T.ultimahora=(c,lt,t)=>{const fl=lt<.5?(Math.floor(lt*16)%2?'#e5243b':'#1a5cff'):'transparent',slam=back((lt-.35)/.45),sh=lt>.35&&lt<.75?Math.sin(lt*90)*14*(1-(lt-.35)/.4):0;
 const tk=(lt*180)%1600,blink=Math.floor(t*2.2)%2,hora=c.hora||'',words=(c.titular||'').split(' ');let g=0;
 const tit=words.map(w=>{const i=g++,p=ease((lt-1.1-i*.09)/.25);const m=w.match(/^\*(.+)\*([.,:;!?]*)$/);const ww=m?`<span style="color:#ff3b4f">${m[1]}</span>${m[2]}`:w.replace(/\*/g,'');
  return `<span style="display:inline-block;margin-right:.24em;opacity:${p};transform:translateY(${(1-p)*40}px)">${ww}</span>`}).join('');
 return `<div class="abs" style="inset:0;background:${fl};opacity:.55"></div>
 <div class="abs" style="inset:0;background:repeating-linear-gradient(0deg,rgba(255,255,255,.035) 0 2px,transparent 2px 6px);pointer-events:none"></div>
 <div class="abs" style="left:60px;top:300px;display:flex;gap:18px;align-items:center;opacity:${ease((lt-.6)/.3)}">
  <div style="background:#e5243b;padding:10px 22px;border-radius:10px;font-size:30px;font-weight:900;letter-spacing:3px"><span style="opacity:${blink?1:.25}">●</span> EN DIRECTO</div>
  ${hora?`<div style="font-size:32px;font-weight:800;color:#cfe6ff;font-family:monospace">${hora}</div>`:''}</div>
 <div class="abs" style="left:40px;right:40px;top:420px;transform:translateX(${sh}px) scale(${lerp(1.7,1,slam)}) rotate(${(1-slam)*-6}deg);opacity:${cl((lt-.35)/.12)}">
  <div style="background:linear-gradient(90deg,#e5243b,#b3122a);padding:26px 34px;font-size:${c.bigSize||118}px;font-weight:900;letter-spacing:-2px;line-height:1;box-shadow:0 20px 60px rgba(229,36,59,.45);transform:skewX(-6deg)">${c.big||'ÚLTIMA HORA'}</div></div>
 <div class="abs" style="left:60px;right:60px;top:${c.titTop||640}px;font-size:${c.size||80}px;font-weight:900;line-height:1.1">${tit}</div>
 <div class="abs" style="left:0;right:0;top:${c.faldonTop||1090}px;opacity:${ease((lt-1.6)/.35)};transform:translateX(${(1-ease((lt-1.6)/.45))*-1080}px)">
  <div style="display:flex;align-items:stretch;height:96px"><div style="background:#2EA8FF;color:#04101f;font-weight:900;font-size:32px;padding:0 26px;display:flex;align-items:center;letter-spacing:2px">LOBOS NOTICIAS IA</div>
  <div style="flex:1;background:rgba(8,16,32,.92);font-size:32px;font-weight:700;display:flex;align-items:center;padding:0 26px;color:#e9f3ff;line-height:1.15"><span>${hl(c.faldon||'')}</span></div></div></div>
 <div class="abs" style="left:0;right:0;top:${(c.faldonTop||1090)+96}px;height:62px;background:#0a0f1c;overflow:hidden;opacity:${ease((lt-1.8)/.3)}"><div style="white-space:nowrap;font-size:30px;font-weight:800;letter-spacing:3px;line-height:62px;color:#ff6b7c;transform:translateX(${-tk}px)">${('◆ '+(c.ticker||'ÚLTIMA HORA')+'   ').repeat(10)}</div></div>`};
// INTRIGA: arranque en frío. Pregunta tecleada y una frase con palabras tachadas en negro que se revelan.
T.intriga=(c,lt,t)=>{const rev=c.rev??(c.dur-1.6),q=c.pregunta||'',n=Math.floor(cl((lt-.3)/Math.max(.6,q.length/26))*q.length),cur=Math.floor(t*3)%2&&n<q.length?'▌':'';
 const r=ease((lt-rev)/.35),gl=lt>rev&&lt<rev+.25?Math.sin(lt*120)*10:0,pulse=.5+.5*Math.sin(t*6);
 const ocu=(c.oculto||'').split(' ').map(w=>{const m=w.match(/^\*(.+)\*([.,:;!?]*)$/);if(!m)return `<span style="margin-right:.24em">${w}</span>`;
  return `<span style="position:relative;display:inline-block;margin-right:.24em"><span style="color:#2EA8FF;opacity:${r}">${m[1]}</span>${m[2]}<span style="position:absolute;left:-6px;right:-6px;top:8%;bottom:8%;background:#000;transform:scaleX(${1-r});transform-origin:right;box-shadow:0 0 0 2px rgba(255,255,255,.08)"></span></span>`}).join('');
 return `<div class="abs" style="inset:0;background:radial-gradient(circle at 50% 45%,rgba(0,0,0,.25),rgba(0,0,0,.85) 75%)"></div>
 ${c.tag?`<div class="abs tag" style="left:70px;top:330px;background:#e5243b;opacity:${ease(lt/.3)*(.6+.4*pulse)}">${c.tag}</div>`:''}
 <div class="abs" style="left:70px;right:70px;top:${c.top||470}px;font-size:${c.size||84}px;font-weight:900;line-height:1.12;font-family:inherit">${hl(q.slice(0,n))}${cur}</div>
 ${c.oculto?`<div class="abs glass" style="left:60px;right:60px;top:${c.ocTop||830}px;padding:40px 44px;font-size:${c.ocSize||58}px;font-weight:800;line-height:1.25;transform:translateX(${gl}px);opacity:${ease((lt-(c.oc0??1.4))/.4)}">
  <div style="font-size:26px;letter-spacing:4px;color:#ff6b7c;margin-bottom:16px;font-weight:900">${r>.5?'DESCLASIFICADO':'CLASIFICADO'}</div>${ocu}</div>`:''}`};

// PRESENTADOR: el lobo del logo como presentador holográfico en un plató (boca con la voz, parpadeo, cabeceo)
T.presentador=(c,lt,t)=>{const E=c.env||[],fi=Math.floor((lt-(c.v0||0))*30),en=fi>=0&&fi<E.length?((E[fi]||0)+(E[fi+1]||0)+(E[fi-1]||0))/3:0;
 const jaw=en<.1?0:Math.min(1,Math.pow(en,.7)*1.1),S=c.esc||.86,HW=865*S,HX=540-HW/2,HY=c.hy||330,on=ease(lt/.6);
 const bl=((t+.7)%3.6)<.14?Math.sin(((t+.7)%3.6)/.14*Math.PI):0,bob=Math.sin(t*1.7)*6+en*10,tilt=Math.sin(t*.9)*2.2+Math.sin(t*2.3)*en*1.5;
 const fl=.88+.12*Math.sin(t*37)*Math.sin(t*11),gy=((t*0.6)%1)*900,gl=(Math.floor(t*5)%11===0)?Math.sin(t*90)*14:0;
 const P=(x,y)=>`${x/865*100}% ${y/894*100}%`,jp=[[322,686],[375,697],[420,700],[470,696],[515,686],[528,722],[495,772],[420,790],[348,772],[312,722]],
  up=[[0,0],[865,0],[865,894],[528,894],[528,722],[515,686],[470,696],[420,700],[375,697],[322,686],[312,722],[312,894],[0,894]];
 const head=`<div class="abs" style="left:${HX}px;top:${HY}px;width:${HW}px;height:${894*S}px;transform:translateY(${bob+(1-on)*80}px) rotate(${tilt}deg);transform-origin:50% 80%;opacity:${on*fl}">
   <div class="abs" style="left:${335*S}px;top:${688*S}px;width:${175*S}px;height:${(14+jaw*34)*S}px;border-radius:30% 30% 50% 50%;background:radial-gradient(ellipse at 50% 35%,#2a0c10,#050307 65%);"></div>
   <img src="lobo-real.png" class="abs" style="left:0;top:0;width:100%;height:100%;clip-path:polygon(${jp.map(p=>P(...p)).join(',')});transform:translateY(${jaw*28*S}px);transform-origin:${P(420,670)}">
   <img src="lobo-real.png" class="abs" style="left:0;top:0;width:100%;height:100%;clip-path:polygon(${up.map(p=>P(...p)).join(',')})">
   ${[[300,412,'#39434f'],[522,405,'#0c2a44']].map(([x,y,col])=>`<div class="abs" style="left:${(x-38)*S}px;top:${(y-26)*S}px;width:${76*S}px;height:${52*S}px;border-radius:50%;background:${col};transform:scaleY(${bl});transform-origin:50% 0"></div>`).join('')}
   <div class="abs" style="inset:0;-webkit-mask-image:url(lobo-real.png);-webkit-mask-size:100% 100%;mask-image:url(lobo-real.png);mask-size:100% 100%;background:repeating-linear-gradient(0deg,rgba(46,168,255,.16) 0 2px,transparent 2px 5px),linear-gradient(180deg,transparent ${gy-60}px,rgba(140,220,255,.35) ${gy}px,transparent ${gy+40}px);mix-blend-mode:screen"></div>
   <div class="abs" style="left:0;right:0;top:${(gy/900)*894*S}px;height:14px;background:rgba(0,0,0,0);backdrop-filter:none;transform:translateX(${gl}px)"></div></div>`;
 const cone=`<div class="abs" style="left:140px;right:140px;top:${HY+300}px;height:${1290-HY-300}px;background:linear-gradient(0deg,rgba(46,168,255,.35),rgba(46,168,255,0));clip-path:polygon(0 0,100% 0,62% 100%,38% 100%);opacity:${on*(.55+.1*Math.sin(t*3))};filter:blur(6px)"></div>`;
 const wall=`<div class="abs" style="left:-60px;right:-60px;top:250px;height:1100px;border-radius:50% 50% 0 0/12% 12% 0 0;background:linear-gradient(180deg,#0a1a33,#06101f 70%);box-shadow:inset 0 0 120px rgba(46,168,255,.25);overflow:hidden">
   ${Array.from({length:12},(_,i)=>`<div class="abs" style="left:${i*100}px;top:0;bottom:0;width:2px;background:rgba(46,168,255,${.08+.06*Math.sin(t*2+i)})"></div>`).join('')}
   <div class="abs" style="left:0;right:0;top:${120+Math.sin(t*.5)*10}px;text-align:center;font-size:150px;font-weight:900;letter-spacing:20px;color:rgba(46,168,255,.07)">NOTICIAS</div></div>`;
 const desk=`<div class="abs" style="left:40px;right:40px;top:1290px;height:30px;border-radius:14px;background:linear-gradient(90deg,#123a66,#2EA8FF,#123a66);box-shadow:0 0 50px rgba(46,168,255,.7)"></div>
  <div class="abs" style="left:70px;right:70px;top:1318px;height:200px;background:linear-gradient(180deg,#0d1a2e,#060c18);border-radius:0 0 30px 30px;display:flex;align-items:center;justify-content:center;gap:22px">
   <img src="lobo-real.png" style="width:110px;height:110px;object-fit:contain;filter:drop-shadow(0 0 16px rgba(46,168,255,.7))"><div style="font-size:52px;font-weight:900;letter-spacing:4px">LOBOS NOTICIAS <span style="color:#2EA8FF">IA</span></div></div>`;
 const lower=c.titular?`<div class="abs" style="left:0;right:0;top:1530px;opacity:${ease((lt-.8)/.4)};transform:translateX(${(1-ease((lt-.8)/.5))*-1080}px)">
   <div style="display:flex;height:90px"><div style="background:#e5243b;font-weight:900;font-size:30px;padding:0 22px;display:flex;align-items:center;letter-spacing:2px">${c.etiqueta||'AHORA'}</div>
   <div style="flex:1;background:rgba(8,16,32,.94);font-size:36px;font-weight:800;display:flex;align-items:center;padding:0 24px"><span>${hl(c.titular)}</span></div></div></div>`:'';
 return `${wall}${cone}${head}${desk}${lower}`};
// Titular de noticia
T.noticia=(c,lt,t)=>{const e=ease(lt/.4),k=back((lt-.2)/.6),tk=((lt*160)%1400);
 return `<div class="abs" style="left:0;right:0;top:300px;height:80px;background:#e5243b;overflow:hidden;opacity:${e}"><div style="white-space:nowrap;font-size:38px;font-weight:900;letter-spacing:4px;line-height:80px;transform:translateX(${-tk}px)">${('● '+(c.ticker||'ÚLTIMA HORA IA')+'  ').repeat(8)}</div></div>
 <div class="abs glass" style="left:60px;right:60px;top:430px;padding:46px;transform:scale(${lerp(.85,1,k)});opacity:${e}">
  <div style="display:flex;justify-content:space-between;font-size:28px;font-weight:800;color:#8fb2d3;letter-spacing:2px"><span>${c.fuente||''}</span><span>${c.fecha||''}</span></div>
  <div style="font-size:${c.size||62}px;font-weight:900;line-height:1.1;margin-top:26px">${hl(c.titular)}</div>
  ${c.dato?`<div style="margin-top:30px;font-size:40px;font-weight:700;color:#cfe6ff;opacity:${ease((lt-1)/.4)}">${hl(c.dato)}</div>`:''}</div>
 ${c.que?`<div class="abs" style="left:60px;right:60px;top:${c.queTop||1080}px;opacity:${ease((lt-1.6)/.4)};transform:translateY(${(1-ease((lt-1.6)/.4))*40}px)"><div class="tag">${c.queTag||'QUÉ SIGNIFICA PARA TI'}</div><div style="font-size:46px;font-weight:800;margin-top:20px;line-height:1.2">${hl(c.que)}</div></div>`:''}`};
// Referente del nicho (sin foto: iniciales + dato verificable + fuente)
T.referente=(c,lt,t)=>{const e=ease(lt/.4),k=back((lt-.15)/.6),ini=(c.nombre||'').split(' ').map(w=>w[0]).slice(0,2).join('');
 return `<div class="abs" style="left:70px;right:70px;top:330px;text-align:center;opacity:${e}">
  <div style="margin:0 auto;width:220px;height:220px;border-radius:50%;background:linear-gradient(150deg,#2EA8FF,#6b3cff);display:flex;align-items:center;justify-content:center;font-size:96px;font-weight:900;box-shadow:0 0 60px #2EA8FF88;transform:scale(${k})">${ini}</div>
  <div style="font-size:64px;font-weight:900;margin-top:34px">${c.nombre||''}</div>
  <div style="font-size:32px;font-weight:700;color:#8fb2d3;margin-top:8px">${c.quien||''}</div></div>
 <div class="abs glass" style="left:70px;right:70px;top:900px;padding:40px 44px;opacity:${ease((lt-1)/.4)};transform:translateY(${(1-ease((lt-1)/.4))*60}px)">
  <div style="font-size:46px;font-weight:800;line-height:1.25">${hl(c.dato)}</div>
  ${c.fuente?`<div style="font-size:24px;color:#7f9bb8;margin-top:22px;font-weight:600">Fuente: ${c.fuente}</div>`:''}</div>`};
// Pantalla: captura real con zoom/pan y foco circular
T.pantalla=(c,lt,t)=>{const fs=c.focos||[];let cur=null;for(const f of fs)if(lt>=f.t)cur=f;const e=ease(lt/.5);
 const z=cur?lerp(1,cur.z||1.6,ease((lt-cur.t)/.6)):1,ox=cur?cur.x:50,oy=cur?cur.y:40;
 return `<div class="abs" style="left:200px;top:${c.top||310}px;width:680px;height:1250px;transform:translateY(${(1-e)*400}px)"><div class="phone" style="width:680px;height:1250px;position:relative"><div class="scr" style="inset:22px;border-radius:64px;background:#000">
  <img src="${c.img}" style="position:absolute;left:0;top:${-(c.scroll||0)*ease((lt-(c.s0||0))/(c.sd||2))}px;width:100%;transform:scale(${z});transform-origin:${ox}% ${oy}%">
  ${cur&&cur.r?`<div class="abs" style="left:${cur.x}%;top:${cur.y}%;width:${cur.r*2}px;height:${cur.r*2}px;margin:-${cur.r}px 0 0 -${cur.r}px;border-radius:50%;box-shadow:0 0 0 3000px rgba(0,0,0,${.55*ease((lt-cur.t)/.4)}),0 0 0 6px #2EA8FF"></div>`:''}
 </div><div class="isl"></div></div></div>
 ${cur&&cur.txt?`<div class="abs glass" style="left:60px;right:60px;top:${cur.ty||1190}px;padding:22px 30px;font-size:38px;font-weight:800;z-index:12;opacity:${ease((lt-cur.t-.2)/.3)}">${hl(cur.txt)}</div>`:''}`};
// AVISOS: pantalla de bloqueo con notificaciones que caen una a una (c.avisos=[{t,h,b}], c.reloj, c.recreacion=texto pequeño; c.sinMovil=true pone los avisos sobre el vídeo de fondo). Siempre rotulado si no es una captura real.
T.avisos=(c,lt,t)=>{const A=c.avisos||[],e=ease(lt/.5);
 if(c.sinMovil){const v=A.filter(a=>lt>=a.t);return `<div class="abs" style="left:70px;top:${(c.top||900)-62}px;font-size:26px;font-weight:800;letter-spacing:4px;color:#dcebff;text-shadow:0 2px 12px #000;opacity:${v.length?1:0}">${c.recreacion||''}</div>`+v.map((a,i)=>{const p=back((lt-a.t)/.45),y=v.slice(i+1).reduce((s,b)=>s+172*ease((lt-b.t)/.35),0),tb=lt<a.t+.6?Math.sin(lt*110)*8*(1-(lt-a.t)/.6):0;
  return `<div class="abs" style="left:60px;right:60px;top:${(c.top||900)+y}px;height:152px;border-radius:38px;background:rgba(240,246,255,.95);color:#0a1424;padding:22px 30px;display:flex;gap:26px;align-items:center;transform:translateX(${tb}px) scale(${lerp(.6,1,p)});opacity:${cl((lt-a.t)/.12)};box-shadow:0 18px 50px rgba(0,0,0,.5)"><div style="flex:none;width:100px;height:100px;border-radius:26px;background:linear-gradient(140deg,#2EA8FF,#1356c9);display:flex;align-items:center;justify-content:center;font-size:56px">${a.i||'🔔'}</div><div style="flex:1"><div style="font-size:42px;font-weight:900">${a.h}</div><div style="font-size:33px;font-weight:600;color:#33455e;margin-top:4px">${a.b||''}</div></div><div style="font-size:28px;font-weight:600;color:#6b7c93;align-self:flex-start">ahora</div></div>`}).join('')}
 let sh=0;for(const a of A)if(lt>a.t&&lt<a.t+.7)sh=Math.sin(lt*110)*9*(1-(lt-a.t)/.7);
 const vis=A.filter(a=>lt>=a.t),bloque=vis.map((a,i)=>{const p=back((lt-a.t)/.45),y=(vis.length-1-i)*190,up=vis.slice(i+1).reduce((s,b)=>s+190*(ease((lt-b.t)/.35)-1),0);
  return `<div class="abs" style="left:26px;right:26px;top:${430+y+up}px;height:170px;border-radius:36px;background:rgba(235,243,255,.93);color:#0a1424;padding:24px 28px;display:flex;gap:22px;align-items:center;transform:scale(${lerp(.6,1,p)});opacity:${cl((lt-a.t)/.12)};box-shadow:0 14px 40px rgba(0,0,0,.45)">
   <div style="flex:none;width:92px;height:92px;border-radius:24px;background:linear-gradient(140deg,#2EA8FF,#1356c9);display:flex;align-items:center;justify-content:center;font-size:52px">${a.i||'🔔'}</div>
   <div style="flex:1"><div style="font-size:32px;font-weight:900">${a.h}</div><div style="font-size:27px;font-weight:600;color:#33455e;margin-top:6px">${a.b||''}</div></div></div>`}).join('');
 return `<div class="abs" style="left:190px;top:${c.top||270}px;width:700px;height:1130px;transform:translate(${sh}px,${(1-e)*500}px) rotate(${sh*.12}deg)"><div class="phone" style="width:700px;height:1130px;position:relative"><div class="scr" style="inset:20px;border-radius:66px;background:linear-gradient(170deg,#0b2347,#050a14 65%)">
  <div class="abs" style="left:0;right:0;top:110px;text-align:center;font-size:34px;font-weight:700;color:#cfe6ff">${c.dia||''}</div><div class="abs" style="left:0;right:0;top:150px;text-align:center;font-size:180px;font-weight:800;letter-spacing:-4px;color:#fff">${c.reloj||'21:47'}</div>${bloque}
  <div class="abs" style="left:0;right:0;bottom:34px;text-align:center;font-size:24px;font-weight:700;letter-spacing:3px;color:#8fb2d3">${c.recreacion||''}</div></div><div class="isl"></div></div></div>`};
window.EXTRA_EV.avisos=(c,a,ev)=>(c.avisos||[]).forEach(x=>ev.push({t:a+x.t,k:'vibra'},{t:a+x.t+.05,k:'ding'}));
// Comparación en pantalla partida: mismo prompt, dos IAs (arriba vs abajo). Cada lado: {n, icono, img | clip+clipN | txt}
const vsPanel=(d,top,h,lt,t0,lado,gana,tg)=>{const e=ease((lt-t0)/.45),win=gana&&lt>=tg,lose=win&&gana!==lado,isW=win&&gana===lado;
 let body='';if(d.clip){const n=d.clipN||150,f=Math.floor(Math.max(0,lt-t0)*30)%n;body=`<img src="${d.clip}/${String(f+1).padStart(5,'0')}.jpg" style="width:100%;height:100%;object-fit:cover">`}
 else if(d.img)body=`<img src="${d.img}" style="width:100%;height:100%;object-fit:cover;transform:scale(${1.02+.05*cl((lt-t0)/6)})">`;
 else body=`<div style="padding:96px 50px 40px;font-size:${d.fs||40}px;font-weight:600;line-height:1.3;white-space:pre-line;color:#e8f1fb">${hl(d.txt||'')}</div>`;
 return `<div class="abs" style="left:40px;right:40px;top:${top}px;height:${h}px;border-radius:34px;overflow:hidden;background:#0b1426;border:3px solid ${isW?'#2EA8FF':'rgba(255,255,255,.12)'};box-shadow:${isW?'0 0 60px #2EA8FFaa':'0 20px 50px rgba(0,0,0,.5)'};opacity:${e*(lose?.45:1)};transform:translateX(${(1-e)*(lado==='a'?-120:120)}px) scale(${isW?1+.02*ease((lt-tg)/.4):1})">${body}
 <div class="abs" style="left:0;right:0;top:0;padding:18px 28px;background:linear-gradient(180deg,rgba(0,0,0,.75),transparent);font-size:40px;font-weight:900;color:#fff">${d.icono||''} ${d.n}</div>
 ${isW?`<div class="abs" style="right:24px;top:16px;background:#2EA8FF;color:#04070d;font-weight:900;font-size:34px;padding:8px 22px;border-radius:999px;transform:scale(${back((lt-tg)/.5)})">🏆 GANA</div>`:''}</div>`};
T.versus=(c,lt,t)=>{const tb=c.tb??1.3,tg=c.tg??(c.dur-1.6),H=580,T0=c.prompt?385:290;
 return `${c.prompt?`<div class="abs glass" style="left:60px;right:60px;top:272px;padding:14px 26px;font-size:30px;font-weight:700;opacity:${ease(lt/.4)};z-index:3"><span style="color:#2EA8FF">MISMO PROMPT ·</span> ${c.prompt}</div>`:''}
 ${vsPanel(c.a,T0,H,lt,.2,'a',c.gana,tg)}${vsPanel(c.b,T0+H+40,H,lt,tb,'b',c.gana,tg)}
 <div class="abs" style="left:50%;top:${T0+H+20}px;width:120px;height:120px;margin:-60px 0 0 -60px;border-radius:50%;background:#04070d;border:4px solid #2EA8FF;display:flex;align-items:center;justify-content:center;font-size:46px;font-weight:900;color:#2EA8FF;z-index:5;transform:scale(${back((lt-tb)/.5)})">VS</div>`};
window.EXTRA_EV.versus=(c,a,ev)=>{ev.push({t:a+.2,k:'whoosh'},{t:a+(c.tb??1.3),k:'boom'});if(c.gana)ev.push({t:a+(c.tg??(c.dur-1.6)),k:'ding'})};
})();
