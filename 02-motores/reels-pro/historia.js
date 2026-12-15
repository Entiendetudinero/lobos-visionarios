// Escenas de storytelling con personajes: oficina, calle, día (móvil con ingresos), gráfica, despedida con personaje.
(function(){
const PJS={dani:{id:'d',skin:'#c58a5e',hair:'#1a120c',jacket:'#2c6fb3',shirt:'#e9eef4',pants:'#1c2533',shoes:'#0b0d11'},
 jhon:{id:'j',skin:'#a86f48',hair:'#120c08',jacket:'#4b5a6b',shirt:'#3a4450',pants:'#2f3a4a',shoes:'#3b2a1a',casco:'#f2b51d',chaleco:'#ff8a1f'},
 laura:{id:'l',skin:'#e0ac86',hair:'#7a4428',hairStyle:'bun',jacket:'#f2f2f2',shirt:'#ffffff',pants:'#15181e',shoes:'#0b0d11',delantal:'#1d2a3a'},
 kevin:{id:'k',skin:'#8a5a3c',hair:'#0f0a07',jacket:'#c8372d',shirt:'#f0f0f0',pants:'#262b33',shoes:'#121418',gorra:'#c8372d'}};
const PJ=c=>PJS[c.pj||'dani'];
const DANI=PJS.dani;
const GENTE=[{id:'g1',skin:'#e2b48f',hair:'#6b4a2b',hairStyle:'long',jacket:'#7a3b4f',shirt:'#f3d9c4',pants:'#2a2a33'},
 {id:'g2',skin:'#8d5a3b',hair:'#0f0b08',jacket:'#3f5f46',shirt:'#dfe7e0',pants:'#20262e'},
 {id:'g3',skin:'#f0c9a8',hair:'#c9a26b',hairStyle:'bun',jacket:'#5b5f75',shirt:'#f0f0f4',pants:'#1d2230'},
 {id:'g4',skin:'#b9805a',hair:'#2a1d14',jacket:'#8a6a3a',shirt:'#2a2f38',pants:'#252a33'}];
const svg=(h,inner,st='')=>`<svg class="abs" style="left:0;top:0;${st}" width="1080" height="${h}" viewBox="0 0 1080 ${h}"><defs><linearGradient id="fd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#04070d" stop-opacity="0"/><stop offset="1" stop-color="#04070d"/></linearGradient></defs>${inner}<rect y="${h-150}" width="1080" height="152" fill="url(#fd)"/></svg>`;
let sd=7;const r=()=>(sd=(sd*16807)%2147483647)/2147483647;
function edificios(off,y,h,col,win,seed,n,wmin,ph){sd=seed;let x=-((off%2400)+2400)%2400-300,o='';
 while(x<1400){const w=wmin+r()*160,hh=h*(.55+r()*.45);o+=`<rect x="${x}" y="${y-hh}" width="${w}" height="${hh+10}" fill="${col}"/>`;
  for(let wy=y-hh+24;wy<y-20;wy+=38)for(let wx=x+16;wx<x+w-20;wx+=34){const lit=r()<win;o+=`<rect x="${wx}" y="${wy}" width="16" height="22" rx="2" fill="${lit?(r()<.3?'#ffd58a':'#7fc7ff'):'#0a1526'}" opacity="${lit?.85:.6}"/>`}
  if(ph&&r()<.5)o+=`<rect x="${x+10}" y="${y-hh*.5}" width="${w-20}" height="8" fill="#0a1220"/>`;
  x+=w+6+r()*30}
 // repetir el patrón para scroll continuo
 return o}
function palmera(x,y,s){return `<g transform="translate(${x},${y}) scale(${s})"><path d="M0 0 Q-8 -160 6 -320" stroke="#0c1726" stroke-width="18" fill="none"/>
 ${[-70,-35,0,35,70,110,-110].map(a=>`<path d="M6 -320 q${60*Math.sin(R(a))} ${-40+50*Math.abs(Math.sin(R(a)))} ${140*Math.sin(R(a))} ${30+40*Math.abs(Math.cos(R(a)))}" stroke="#0c1726" stroke-width="12" fill="none" stroke-linecap="round"/>`).join('')}</g>`}
const R=a=>a*Math.PI/180;
function farola(x,y){return `<g transform="translate(${x},${y})"><rect x="-5" y="-330" width="10" height="330" fill="#101b2b"/><path d="M0 -330 q30 -10 50 0" stroke="#101b2b" stroke-width="8" fill="none"/>
 <circle cx="50" cy="-322" r="10" fill="#ffe3a8"/><circle cx="50" cy="-322" r="70" fill="#ffd58a" opacity=".12"/><path d="M40 -318 L-40 0 L140 0 L60 -318Z" fill="#ffd58a" opacity=".05"/></g>`}
function notif(txt,sub,lt,st,y){if(lt<st)return '';const k=back((lt-st)/.45),o=cl((lt-st)/.2)*(1-cl((lt-st-2.2)/.4));
 return `<div class="abs glass" style="left:300px;top:${y}px;padding:18px 26px;border-radius:26px;display:flex;gap:16px;align-items:center;opacity:${o};transform:translateY(${(1-k)*40}px) scale(${.85+.15*k})">
  <div style="width:58px;height:58px;border-radius:16px;background:#071426 url(lobo-real.png) center/118%;border:2px solid #2EA8FF"></div>
  <div><div style="font-size:30px;font-weight:900;color:#7fffb0">${txt}</div><div style="font-size:22px;color:#9fb3c8;font-weight:700">${sub}</div></div></div>`}
T.oficina=(c,lt,t)=>{const hr=(c.h0||8)+lt*(c.hv||2.2),ang=hr*30,mang=(hr%1)*360;
 const walkers=GENTE.slice(0,2).map((g,i)=>person({...g,x:((lt*120*(i?-1:1)+(i?1300:-200))),y:1010,s:.62,walk:1,ph:t*6+i,flip:i,blur:2.5,op:.8,t}));
 return svg(1400,`<defs><linearGradient id="ofw" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0d2038"/><stop offset="1" stop-color="#081322"/></linearGradient>
  <linearGradient id="skyo" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7fb6e8"/><stop offset="1" stop-color="#d9ecff"/></linearGradient></defs>
  <rect width="1080" height="1400" fill="url(#ofw)"/>
  <g><rect x="560" y="250" width="440" height="420" rx="10" fill="url(#skyo)" opacity="${c.noche?0.15:.55}"/>${c.noche?'':''}
   <g opacity=".7">${edificios(lt*4,670,300,'#25486e',.0,3,0,70)}</g><rect x="560" y="250" width="440" height="420" rx="10" fill="none" stroke="#1c324d" stroke-width="18"/><rect x="772" y="250" width="16" height="420" fill="#1c324d"/></g>
  <g transform="translate(330,420)"><circle r="78" fill="#0a1526" stroke="#2EA8FF" stroke-width="6"/>${[...Array(12)].map((_,i)=>`<rect x="-3" y="-70" width="6" height="14" fill="#7fb6e8" transform="rotate(${i*30})"/>`).join('')}
   <rect x="-5" y="-44" width="10" height="48" rx="5" fill="#fff" transform="rotate(${ang})"/><rect x="-3" y="-62" width="6" height="66" rx="3" fill="#2EA8FF" transform="rotate(${mang})"/></g>
  <text x="330" y="550" text-anchor="middle" font-family="MS" font-weight="900" font-size="40" fill="#cfe6ff">${String(Math.floor(hr)).padStart(2,'0')}:${String(Math.floor((hr%1)*60)).padStart(2,'0')}</text>
  ${walkers.join('')}
  <rect x="0" y="1010" width="1080" height="390" fill="#0a1729"/><rect x="0" y="1010" width="1080" height="6" fill="#16304d"/>
  <g>${person({...PJ(c),x:400,y:1080,sit:1,typing:!c.mira,phone:c.mira,look:c.mira?'down':'',t})}</g>
  <rect x="300" y="900" width="170" height="18" rx="6" fill="#1c2c42"/><rect x="300" y="760" width="18" height="150" rx="6" fill="#1c2c42"/><rect x="370" y="918" width="18" height="92" fill="#14233a"/>
  <rect x="520" y="850" width="440" height="22" rx="6" fill="#20354f"/><rect x="560" y="872" width="20" height="138" fill="#172a42"/><rect x="900" y="872" width="20" height="138" fill="#172a42"/>
  <g transform="translate(650,626)"><rect width="250" height="170" rx="12" fill="#0b1626" stroke="#2c435f" stroke-width="8"/><rect x="14" y="14" width="222" height="142" rx="6" fill="#123a63"/>
   ${[0,1,2,3,4].map(i=>`<rect x="30" y="${30+i*24}" width="${80+((i*53+Math.floor(t*4))%110)}" height="10" rx="5" fill="#7fc7ff" opacity=".6"/>`).join('')}<rect x="110" y="170" width="30" height="50" fill="#1c2c42"/><rect x="80" y="214" width="90" height="10" rx="4" fill="#1c2c42"/></g>
  <rect x="590" y="834" width="110" height="16" rx="4" fill="#253b57"/>
  <g transform="translate(900,770)"><rect x="0" y="40" width="44" height="40" rx="6" fill="#e8eef5"/><path d="M8 40 q14 -40 28 0" stroke="#5ab88a" stroke-width="6" fill="none"/></g>`)
 +(c.notifs||[]).map(n=>notif(n[0],n[1],lt,n[2],250)).join('')};
T.calle=(c,lt,t)=>{const v=c.vel||170,off=t*v;const ph=t*6.4;
 const ped=GENTE.map((g,i)=>{const dir=i%2?-1:1,sp=(110+i*25)*dir;let x=((i*420+lt*sp-off*0.0)%1500+1500)%1500-200;return person({...g,x:x-(off*1)%1500*0+0,y:1265-(i%2)*20,s:.78-(i%2)*.1,walk:1,ph:t*6.5+i*1.7,flip:dir<0,blur:i%2?1.6:0,op:i%2?.75:.95,t})});
 return svg(1400,`<defs><linearGradient id="skyc" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${c.atardecer?'#0b1b38':'#07101f'}"/><stop offset=".6" stop-color="${c.atardecer?'#2b5c94':'#0e2747'}"/><stop offset="1" stop-color="${c.atardecer?'#f0a868':'#2EA8FF'}" stop-opacity="${c.atardecer?.9:.4}"/></linearGradient></defs>
  <rect width="1080" height="1400" fill="url(#skyc)"/>
  <circle cx="780" cy="${c.atardecer?760:300}" r="${c.atardecer?110:40}" fill="${c.atardecer?'#ffc58a':'#e8f3ff'}" opacity="${c.atardecer?.8:.7}"/>
  <g opacity=".55">${edificios(off*.15,1000,560,'#0f2340',.25,11,0,90)}</g>
  <g>${edificios(off*.45,1110,520,'#0b1a30',.35,5,0,110,1)}</g>
  ${[0,1,2,3].map(i=>palmera(((i*520-off*.8)%2080+2080)%2080-300,1180,.9)).join('')}
  <rect x="0" y="1150" width="1080" height="250" fill="#0a1424"/>
  ${[...Array(14)].map((_,i)=>`<rect x="${((i*120-off)%1680+1680)%1680-300}" y="1150" width="4" height="250" fill="#13243c"/>`).join('')}
  ${[0,1,2].map(i=>farola(((i*720-off)%2160+2160)%2160-300,1160)).join('')}
  ${ped.join('')}
  ${person({...PJ(c),x:470,y:1305,s:1.12,walk:1,ph,mood:c.mood,phone:c.movil,look:c.movil?'down':'',glow:'#5fd0ff',t})}
  <rect x="0" y="1280" width="1080" height="120" fill="#081120" opacity=".6"/>`)
 +(c.notifs||[]).map(n=>notif(n[0],n[1],lt,n[2],560)).join('')};
T.dia=(c,lt,t)=>{const e=ease(lt/.5),val=Math.round(lerp(c.desde||0,c.valor||0,eio((lt-(c.cuenta||1.2))/1.2)));
 const barras=c.barras||[];const mx=Math.max(1,...barras);
 return `<div class="abs" style="left:80px;top:300px;opacity:${e}"><div class="tag">DÍA ${c.dia}</div></div>
  <div class="abs big" style="left:70px;top:350px;font-size:300px;letter-spacing:-12px;opacity:${e};transform:translateX(${(1-e)*-200}px)">${c.dia}</div>
  <div class="abs" style="left:520px;top:${300+(1-e)*400}px;perspective:1400px"><div class="phone" style="position:relative;width:470px;height:900px;border-radius:66px;transform:rotateY(-14deg) rotateX(4deg)">
   <div class="scr" style="inset:20px;border-radius:48px;padding:90px 30px 30px">
    <div style="font-size:22px;color:#8fb2d3;font-weight:800;letter-spacing:3px">${c.app||'TU NEGOCIO'}</div>
    <div style="font-size:30px;font-weight:800;margin-top:12px">${c.etq||'Ventas de hoy'}</div>
    <div style="font-size:96px;font-weight:900;color:${val>0?'#7fffb0':'#fff'};margin-top:6px;text-shadow:0 0 30px ${val>0?'#3fdc8a88':'transparent'}">${val} €</div>
    <div style="display:flex;align-items:flex-end;gap:8px;height:220px;margin-top:30px;border-bottom:2px solid #ffffff22">
     ${barras.map((b,i)=>{const k=ease((lt-.6-i*.05)/.4);return `<div style="flex:1;height:${Math.max(4,b/mx*200*k)}px;border-radius:6px 6px 0 0;background:${i===barras.length-1?'#2EA8FF':'#2EA8FF55'}"></div>`}).join('')}</div>
    <div style="font-size:20px;color:#8fb2d3;margin-top:10px;font-weight:700">Días 1 → ${c.dia}</div>
    ${(c.tareas||[]).map((q,i)=>{const k=ease((lt-1-i*.5)/.35);return `<div style="display:flex;gap:14px;align-items:center;margin-top:${i?14:30}px;opacity:${k};transform:translateX(${(1-k)*60}px);font-size:25px;font-weight:700"><span style="width:38px;height:38px;border-radius:10px;background:#2EA8FF;color:#04070d;display:flex;align-items:center;justify-content:center;font-weight:900">✓</span>${q}</div>`}).join('')}
   </div></div><div class="isl" style="top:18px"></div></div>
  ${svg(1400,person({...PJ(c),x:250,y:1340,s:1.25,phone:1,mood:c.mood,t}),'pointer-events:none')}`};
T.grafica=(c,lt,t)=>{const pts=c.puntos||[],n=pts.length,mx=Math.max(...pts),W=860,H=520,X0=110,Y0=880;const p=eio((lt-.3)/2.2);
 const xy=pts.map((v,i)=>[X0+i/(n-1)*W,Y0-v/mx*H]);const k=Math.max(1,Math.floor(p*(n-1))+1);const fr=p*(n-1)-(k-1);
 let d=xy.slice(0,k).map((q,i)=>(i?'L':'M')+q[0]+' '+q[1]).join(' ');if(k<n){const a=xy[k-1],b=xy[k];d+=` L${lerp(a[0],b[0],fr)} ${lerp(a[1],b[1],fr)}`}
 const tip=k<n?[lerp(xy[k-1][0],xy[k][0],fr),lerp(xy[k-1][1],xy[k][1],fr)]:xy[n-1];
 return svg(1400,`<defs><linearGradient id="ar" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2EA8FF" stop-opacity=".45"/><stop offset="1" stop-color="#2EA8FF" stop-opacity="0"/></linearGradient></defs>
  <rect x="60" y="260" width="960" height="760" rx="40" fill="rgba(10,22,38,.7)" stroke="rgba(46,168,255,.35)" stroke-width="2"/>
  <text x="110" y="330" font-family="MS" font-weight="800" font-size="30" fill="#2EA8FF" letter-spacing="5">${c.h||'TUS INGRESOS, DÍA A DÍA'}</text>
  ${[0,1,2,3].map(i=>`<line x1="${X0}" x2="${X0+W}" y1="${Y0-i*H/3}" y2="${Y0-i*H/3}" stroke="#ffffff14"/>`).join('')}
  <path d="${d} L${tip[0]} ${Y0} L${X0} ${Y0}Z" fill="url(#ar)"/>
  <path d="${d}" fill="none" stroke="#2EA8FF" stroke-width="8" stroke-linejoin="round" stroke-linecap="round" style="filter:drop-shadow(0 0 12px #2EA8FF)"/>
  <circle cx="${tip[0]}" cy="${tip[1]}" r="14" fill="#fff" style="filter:drop-shadow(0 0 16px #2EA8FF)"/>
  ${(c.hitos||[]).map(h=>{const i=h[0],q=xy[i],vis=p*(n-1)>=i;const kk=back((lt-.3-2.2*i/(n-1))/.4);return vis?`<g transform="translate(${q[0]},${q[1]-70}) scale(${kk})"><rect x="-80" y="-34" width="160" height="56" rx="16" fill="#0b1626" stroke="#2EA8FF" stroke-width="2"/><text y="4" text-anchor="middle" font-family="MS,Noto Color Emoji" font-weight="800" font-size="24" fill="#fff">${h[1]}</text><line y1="22" y2="58" stroke="#2EA8FF" stroke-width="2"/></g>`:''}).join('')}
  <text x="${X0}" y="${Y0+50}" font-family="MS" font-weight="700" font-size="24" fill="#8fb2d3">Día 1</text><text x="${X0+W}" y="${Y0+50}" text-anchor="end" font-family="MS" font-weight="700" font-size="24" fill="#8fb2d3">Día ${n}</text>
  <text x="540" y="990" text-anchor="middle" font-family="MS" font-weight="600" font-size="22" fill="#6f88a3">Historia ilustrativa · los resultados dependen de cada persona</text>`)};

// Cámara lenta hacia dentro en escenas de historia
const cam=(lt,dur,inner,ox=540,oy=900,z=.05)=>`<g transform="translate(${ox},${oy}) scale(${1+z*eio(lt/dur)}) translate(${-ox},${-oy})">${inner}</g>`;
function grua(x,y,t){const sw=Math.sin(t*.8)*6;return `<g transform="translate(${x},${y})" opacity=".8"><rect x="-8" y="-700" width="16" height="700" fill="#1a2c44"/>
 ${[...Array(14)].map((_,i)=>`<path d="M-8 ${-i*50} L8 ${-i*50-50} M8 ${-i*50} L-8 ${-i*50-50}" stroke="#1a2c44" stroke-width="3"/>`).join('')}
 <rect x="-300" y="-712" width="760" height="18" fill="#1a2c44"/><rect x="-300" y="-736" width="90" height="40" fill="#1a2c44"/>
 <g transform="translate(330,-694) rotate(${sw})"><line y2="260" stroke="#1a2c44" stroke-width="3"/><path d="M-10 260 h20 v14 a10 10 0 0 1 -20 0Z" fill="#f2b51d"/></g>
 <circle cx="460" cy="-712" r="6" fill="#ff4a4a" opacity="${.4+.6*(Math.sin(t*4)>0)}"/></g>`}
function hormigonera(x,y,t){return `<g transform="translate(${x},${y})"><circle cx="-40" cy="-10" r="22" fill="#111"/><circle cx="50" cy="-10" r="22" fill="#111"/>
 <rect x="-70" y="-60" width="150" height="30" rx="6" fill="#2b3a4c"/><g transform="translate(10,-120) rotate(-20)"><ellipse rx="80" ry="58" fill="#e8a33a"/>
 ${[0,1,2].map(i=>`<path d="M${-70+((t*60+i*50)%140)} -50 q20 50 0 100" stroke="#c67f22" stroke-width="10" fill="none"/>`).join('')}</g></g>`}
T.obra=(c,lt,t)=>{const P=PJ(c),desc=c.modo==='descanso';const px=desc?380:lerp(-120,1180,lt/c.dur);
 sd=21;const polvo=[...Array(30)].map((_,i)=>{const x=(i*137+t*20)%1080,y=900+((i*71+t*15)%400);return `<circle cx="${x}" cy="${y}" r="${2+i%3}" fill="#f6d9a8" opacity=".18"/>`}).join('');
 return svg(1400,cam(lt,c.dur,`<defs><linearGradient id="sko" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4b8ccc"/><stop offset=".7" stop-color="#f4c48a"/><stop offset="1" stop-color="#ffdca8"/></linearGradient></defs>
  <rect width="1080" height="1400" fill="url(#sko)"/><circle cx="820" cy="380" r="90" fill="#fff3d6" opacity=".9"/>
  <g opacity=".5">${edificios(0,1000,380,'#6d87a6',.0,4,0,90)}</g>
  ${grua(820,1040,t)}
  <g transform="translate(120,1040)">${[0,1,2,3].map(f=>`<rect x="0" y="${-f*150-150}" width="520" height="14" fill="#8e98a5"/>${[0,1,2,3].map(k=>`<rect x="${k*168}" y="${-f*150-150}" width="20" height="150" fill="#9aa3ae"/>`).join('')}`).join('')}
   ${[...Array(9)].map((_,i)=>`<line x1="${-30+i*70}" y1="0" x2="${-30+i*70}" y2="-620" stroke="#5f6b7a" stroke-width="5"/>`).join('')}${[...Array(9)].map((_,i)=>`<line x1="-30" x2="560" y1="${-i*75}" y2="${-i*75}" stroke="#5f6b7a" stroke-width="4"/>`).join('')}</g>
  <rect y="1040" width="1080" height="360" fill="#b98f5e"/><rect y="1040" width="1080" height="8" fill="#a37a4a"/>
  <path d="M640 1060 q80 -110 170 0Z" fill="#d6b07a"/>
  <g transform="translate(300,1120)">${[0,1,2].map(r=>[0,1,2,3].map(k=>`<rect x="${k*44+r*22}" y="${-r*24}" width="42" height="22" fill="#b4523a" stroke="#8a3c2a"/>`).join('')).join('')}</g>
  ${hormigonera(960,1170,t)}
  ${person({id:'n1',skin:'#d9a37c',hair:'#2a1a10',jacket:'#5a4a3a',pants:'#2f3a4a',casco:'#f2f2f2',chaleco:'#ff8a1f',x:lerp(1200,-150,(lt+1)/(c.dur+3)),y:1230,s:.72,accion:'shoulder',flip:1,t,blur:1})}
  ${person({...P,x:px,y:desc?1180:1290,s:1.05,accion:desc?'sitphone':(c.accion||'carry'),mood:c.mood,t})}
  ${desc?`<g transform="translate(300,1180)">${[0,1].map(r=>[0,1,2].map(k=>`<rect x="${k*60+40}" y="${-r*28-28}" width="58" height="26" fill="#b4523a" stroke="#8a3c2a"/>`).join('')).join('')}</g>`:''}
  ${polvo}`))+(c.notifs||[]).map(n=>notif(n[0],n[1],lt,n[2],480)).join('')};
T.bar=(c,lt,t)=>{const P=PJ(c),desc=c.modo==='descanso';const px=desc?640:lerp(-120,1180,lt/c.dur);
 const lamp=x=>`<g transform="translate(${x},0)"><line x1="0" y1="0" x2="0" y2="300" stroke="#222" stroke-width="3"/><path d="M-40 300 L40 300 L24 270 L-24 270Z" fill="#2a2016"/><circle cy="306" r="12" fill="#ffd27a"/><circle cy="330" r="140" fill="#ffc46b" opacity="${.12+.02*Math.sin(t*3+x)}"/></g>`;
 const vapor=[0,1,2].map(i=>{const k=((t*.6+i/3)%1);return `<path d="M${780+i*14} ${760-k*120} q-14 -20 0 -40 q14 -20 0 -40" stroke="#fff" stroke-width="6" fill="none" opacity="${.35*(1-k)}"/>`}).join('');
 const botellas=[...Array(18)].map((_,i)=>{const cs=['#2f7d4a','#7a2f2f','#c9a34a','#3a5f8a','#d8d8d8','#6a3f8a'];const x=150+i*45,h=70+(i*37%40);return `<rect x="${x}" y="${560-h}" width="26" height="${h}" rx="8" fill="${cs[i%6]}" opacity=".9"/><rect x="${x+9}" y="${540-h}" width="8" height="24" fill="${cs[i%6]}"/><rect x="${x+4}" y="${570-h}" width="5" height="${h*.6}" fill="#fff" opacity=".25"/>`}).join('');
 const mesa=(x,id,cl)=>`<g><rect x="${x-70}" y="1060" width="140" height="12" rx="4" fill="#5a3b24"/><rect x="${x-6}" y="1072" width="12" height="160" fill="#3e2918"/><rect x="${x-20}" y="1030" width="22" height="30" rx="4" fill="#fff" opacity=".9"/><rect x="${x-185}" y="1036" width="80" height="12" rx="5" fill="#4a3020"/><rect x="${x-150}" y="1048" width="10" height="182" fill="#33210f"/></g>${person({id,...cl,x:x-140,y:1180,s:.78,accion:'sit',t})}`;
 return svg(1400,cam(lt,c.dur,`<defs><linearGradient id="bw" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a1b12"/><stop offset="1" stop-color="#140d09"/></linearGradient></defs>
  <rect width="1080" height="1400" fill="url(#bw)"/>
  <rect x="120" y="420" width="840" height="14" fill="#5a3b24"/><rect x="120" y="560" width="840" height="14" fill="#5a3b24"/>${botellas}
  ${[200,540,880].map(lamp).join('')}
  <rect x="0" y="820" width="1080" height="40" fill="#6b4529"/><rect x="0" y="860" width="1080" height="200" fill="#3a2518"/>
  <g transform="translate(720,700)"><rect width="140" height="120" rx="10" fill="#b8c2cc"/><rect x="20" y="20" width="100" height="40" rx="6" fill="#2a3440"/><rect x="40" y="80" width="20" height="40" fill="#333"/><rect x="80" y="80" width="20" height="40" fill="#333"/></g>${vapor}
  <rect y="1230" width="1080" height="170" fill="#22160f"/>${[...Array(10)].map((_,i)=>`<rect x="${i*120}" y="1230" width="3" height="170" fill="#2d1e14"/>`).join('')}
  ${mesa(330,'c1',{skin:'#e8c09c',hair:'#8a5a2b',hairStyle:'long',jacket:'#2f5d7a',pants:'#222'})}${mesa(900,'c2',{skin:'#9a6a48',hair:'#111',jacket:'#6a7a3a',pants:'#2a2a2a'})}
  ${person({...P,x:px,y:1300,s:1.05,accion:desc?'phone':(c.accion||'tray'),mood:c.mood,t})}`))+(c.notifs||[]).map(n=>notif(n[0],n[1],lt,n[2],480)).join('')};
T.reparto=(c,lt,t)=>{const P=PJ(c),v=c.vel||150,off=t*v;
 const casa=(x,i)=>{const cs=['#e7d9c4','#d9b98f','#c9d6e3','#e2c1b4'];return `<g transform="translate(${x},1150)"><rect x="0" y="-520" width="380" height="520" fill="${cs[i%4]}"/><rect x="0" y="-540" width="380" height="24" fill="#8a6a4a"/>
  ${[0,1].map(r=>[0,1,2].map(k=>`<rect x="${30+k*120}" y="${-480+r*150}" width="70" height="100" fill="#3a5a7a"/><rect x="${24+k*120}" y="${-386+r*150}" width="82" height="10" fill="#6a4a2a"/>`).join('')).join('')}
  <rect x="150" y="-170" width="90" height="170" rx="4" fill="#5a3a22"/><circle cx="226" cy="-86" r="5" fill="#e2c16a"/><rect x="252" y="-120" width="18" height="30" rx="3" fill="#333"/></g>`};
 const furgo=x=>`<g transform="translate(${x},1240)"><rect x="0" y="-210" width="360" height="180" rx="16" fill="#f3f5f7"/><path d="M360 -170 L430 -170 Q470 -150 480 -90 L480 -30 L360 -30Z" fill="#e6eaee"/><path d="M372 -160 L428 -160 Q456 -144 462 -100 L372 -100Z" fill="#7fb6e8"/>
  <rect x="20" y="-170" width="160" height="50" rx="8" fill="#2EA8FF" opacity=".85"/><text x="100" y="-136" text-anchor="middle" font-family="MS" font-weight="900" font-size="26" fill="#fff">EXPRESS</text>
  <circle cx="90" cy="-24" r="34" fill="#111"/><circle cx="90" cy="-24" r="14" fill="#888"/><circle cx="400" cy="-24" r="34" fill="#111"/><circle cx="400" cy="-24" r="14" fill="#888"/></g>`;
 const W=1600,cx=k=>((k-off)%W+W)%W-300;
 return svg(1400,cam(lt,c.dur,`<defs><linearGradient id="skr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6fa8dc"/><stop offset="1" stop-color="#d7ecff"/></linearGradient></defs>
  <rect width="1080" height="1400" fill="url(#skr)"/>
  <g opacity=".45">${edificios(off*.2,900,400,'#7d97b5',0,8,0,100)}</g>
  ${[0,1,2,3].map(i=>casa(cx(i*400),i)).join('')}
  <rect y="1150" width="1080" height="250" fill="#9aa4ae"/><rect y="1240" width="1080" height="160" fill="#3a434d"/>${[...Array(8)].map((_,i)=>`<rect x="${cx(i*200)}" y="1316" width="90" height="8" fill="#e8e8e8"/>`).join('')}
  ${furgo(cx(900))}
  ${person({...P,x:470,y:1240,s:1.05,ph:t*6.6,accion:c.accion||'carry',mood:c.mood,t})}`))+(c.notifs||[]).map(n=>notif(n[0],n[1],lt,n[2],480)).join('')};
})();
