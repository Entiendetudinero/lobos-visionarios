// Personajes animados v2 (vista lateral, mirando a la derecha) para las escenas de historia de reels-pro.
// person({id,x,y,s,t,ph,accion,look,mood,skin,hair,hairStyle,shirt,jacket,pants,shoes,casco,gorra,delantal,chaleco,flip,blur,op,glow})
// accion: 'walk' | 'idle' | 'sit' | 'typing' | 'phone' | 'walkphone' | 'carry' (caja) | 'tray' (bandeja) | 'shoulder' (saco al hombro) | 'sitphone'
// Movimiento: cadera que sube y baja dos veces por paso, torso inclinado y con balanceo, brazos con retraso (inercia),
// rodilla que se dobla en el vuelo, pie que rueda talón-punta, respiración, parpadeo y pelo con rebote.
(function(){
function shade(hex,p){const n=parseInt(hex.slice(1),16);const f=v=>Math.max(0,Math.min(255,Math.round(v+(p/100)*255)));return '#'+((1<<24)+(f(n>>16)<<16)+(f(n>>8&255)<<8)+f(n&255)).toString(16).slice(1)}
window.shade=shade;
const sm=x=>x*x*(3-2*x),pos=x=>Math.max(0,x);
function seg(len,w1,w2,col,a,child,rim){const p=`M${-w1/2} 0 Q${-w1/2-2} ${len*.45} ${-w2/2} ${len} L${w2/2} ${len} Q${w1/2+3} ${len*.4} ${w1/2} 0Z`;
 return `<g transform="rotate(${-a})"><path d="${p}" fill="${col}"/><circle r="${w1/2}" fill="${col}"/>${rim?`<path d="M${w1/2} 0 Q${w1/2+3} ${len*.4} ${w2/2} ${len}" stroke="${rim}" stroke-width="3" fill="none" opacity=".5"/>`:''}
  ${child?`<g transform="translate(0,${len})">${child}</g>`:`<circle cy="${len}" r="${w2/2}" fill="${col}"/>`}</g>`}
// ruido suave determinista para micro-movimientos
const nz=(t,s)=>Math.sin(t*1.3+s)*.5+Math.sin(t*2.7+s*1.7)*.3+Math.sin(t*4.1+s*2.3)*.2;
function pose(o){const t=o.t||0,ph=o.ph??t*6.4,a=o.accion||'idle',sd=(o.id||'x').charCodeAt(0);
 const breath=Math.sin(t*2.1+sd);
 const P={bob:0,lean:0,head:0,breath,L:[2,-2,0],R:[-2,-2,0],A1:[6,14],A2:[-4,12],hair:0};
 const walking=['walk','walkphone','carry','tray','shoulder'].includes(a);
 if(walking){
  const leg=p=>{const th=26*Math.sin(p)+4,sw=pos(Math.sin(p+1.9)),kn=-(6+48*sm(Math.min(1,sw))),ft=-th-kn*0.25+(Math.sin(p)>0?-8*Math.sin(p):10*pos(-Math.sin(p)));return [th,kn,ft]};
  P.L=leg(ph);P.R=leg(ph+Math.PI);
  P.bob=-5*Math.cos(2*ph)-1;P.lean=4+1.5*Math.sin(2*ph+.6);P.head=-1.5*Math.sin(2*ph+1.1);P.hair=3*Math.sin(2*ph+1.6);
  const s=Math.sin(ph-.35);
  P.A1=[-24*s,14+16*pos(-Math.sin(ph-.2))];P.A2=[24*s,14+16*pos(Math.sin(ph-.2))];
  if(a==='walkphone'){P.A1=[54+2*Math.sin(2*ph),98];P.A2=[24*s*.6,14];P.lean=6}
  if(a==='carry'){P.A1=[62+1.5*Math.sin(2*ph),62];P.A2=[56+1.5*Math.sin(2*ph),66];P.lean=7}
  if(a==='tray'){P.A1=[38+1.2*Math.sin(2*ph+.4),100];P.A2=[24*s*.7,16];P.lean=2}
  if(a==='shoulder'){P.A1=[150,-80];P.A2=[24*s*.8,14+10*pos(Math.sin(ph))];P.lean=9}
 } else if(a==='sit'||a==='typing'||a==='sitphone'){
  P.L=[86,-84,-2];P.R=[80,-78,-2];P.lean=6;
  if(a==='typing'){P.A1=[48+3*nz(t*5,1),58+6*Math.abs(Math.sin(t*11))];P.A2=[44+3*nz(t*5,2),62+6*Math.abs(Math.sin(t*9.5+1))];P.head=2+2*nz(t,3)}
  else if(a==='sitphone'){P.A1=[40,105+3*Math.sin(t*6)];P.A2=[30,115];P.head=16+2*nz(t,4)}
  else {P.A1=[30,40];P.A2=[26,44]}
 } else if(a==='phone'){P.A1=[54,98+2*Math.sin(t*5)];P.A2=[40,112];P.head=14+2*nz(t,5);P.lean=3}
 else {P.A1=[6+2*nz(t,6),12];P.A2=[-4+2*nz(t,7),12];P.head=2*nz(t*.7,8)}
 if(o.look==='down'&&!['phone','walkphone','sitphone'].includes(a))P.head+=16;
 return P}
window.person=function(o){
 if(!o.accion)o.accion=o.walk?(o.phone?'walkphone':'walk'):o.sit?(o.phone?'sitphone':o.typing?'typing':'sit'):o.phone?'phone':'idle';
 const P=pose(o),t=o.t||0,a=o.accion||'idle',sk=o.skin||'#c98d63',sh=o.shirt||'#e9eef4',ja=o.jacket||'#1f4f82',pa=o.pants||'#1b2430',hr=o.hair||'#1c140f',so=o.shoes||'#0d0f13';
 const gl=o.glow||'#5fd0ff',phoneOn=['phone','walkphone','sitphone'].includes(a),rim=phoneOn?gl:'#9fd6ff';
 const shoe=f=>`<g transform="rotate(${f})"><path d="M-12 -8 L18 -8 Q38 -6 40 6 L40 10 L-14 10 Z" fill="${so}"/><rect x="-14" y="8" width="54" height="5" rx="2" fill="${shade(so,25)}"/></g>`;
 const leg=(L,col,back)=>seg(100,34,24,col,L[0],seg(96,24,18,col,L[1],shoe(L[2]||0)),back?null:rim);
 const phoneEl=`<g transform="rotate(${-(P.A1[1])}) translate(4,-6)"><rect x="-6" y="-26" width="16" height="46" rx="5" fill="#0b0f16" stroke="#5a7494" stroke-width="2"/><rect x="-3" y="-22" width="10" height="38" rx="2" fill="${gl}"/></g>`;
 const box=`<g transform="rotate(${P.A1[0]+P.A1[1]}) translate(-40,-70)"><rect width="90" height="72" rx="6" fill="#c89a5b"/><rect width="90" height="10" fill="#b0844a"/><rect x="38" width="14" height="72" fill="#e7d3a6" opacity=".7"/><rect x="10" y="40" width="30" height="18" fill="#fff" opacity=".85"/></g>`;
 const tray=`<g transform="rotate(${P.A1[0]+P.A1[1]}) translate(-50,-14)"><ellipse cx="50" cy="10" rx="62" ry="8" fill="#c9d3de"/><rect x="18" y="-34" width="20" height="38" rx="4" fill="#f4d38a" opacity=".9"/><rect x="56" y="-26" width="26" height="30" rx="5" fill="#fff"/><rect x="60" y="-22" width="18" height="10" fill="#6b3f22"/></g>`;
 const sack=`<g transform="rotate(${P.A1[0]+P.A1[1]}) translate(-30,-60)"><path d="M0 20 Q40 -10 80 20 Q90 60 70 70 Q40 80 10 70 Q-10 60 0 20Z" fill="#d9d1c2"/><path d="M20 30 Q40 22 60 30" stroke="#b9ae99" stroke-width="4" fill="none"/></g>`;
 const extra=a==='carry'?box:a==='tray'?tray:a==='shoulder'?sack:phoneOn?phoneEl:'';
 const hand=e=>`<ellipse rx="11" ry="12" fill="${sk}"/>${e||''}`;
 const arm=(A,front)=>seg(78,28,22,front?ja:shade(ja,-16),A[0],seg(72,21,17,front?ja:shade(ja,-16),A[1],hand(front?extra:'')),front?rim:null);
 const bl=((t+((o.id||'x').charCodeAt(0)%7)*.37)%3.1)<.12?.12:1;
 const smile=o.mood==='feliz'?`<path d="M20 24 Q28 32 36 24" stroke="${shade(sk,-38)}" stroke-width="3" fill="none" stroke-linecap="round"/>`:`<path d="M24 28 Q30 30 34 27" stroke="${shade(sk,-35)}" stroke-width="2.5" fill="none" stroke-linecap="round"/>`;
 const hairs={short:`<g transform="translate(0,${P.hair*.3})"><path d="M-34 6 Q-42 -40 -4 -48 Q30 -52 40 -24 Q30 -30 18 -26 Q10 -36 -4 -30 Q-18 -26 -22 -6 Q-28 2 -34 6Z" fill="${hr}"/><path d="M-20 -40 Q4 -50 26 -38" stroke="${shade(hr,18)}" stroke-width="4" fill="none" opacity=".7"/></g>`,
  long:`<path d="M-36 40 Q${-50+P.hair} -30 -6 -48 Q32 -54 40 -20 Q24 -30 6 -28 Q-14 -24 -18 4 L${-14+P.hair} 52 Q-30 ${56+P.hair} -36 40Z" fill="${hr}"/><path d="M-22 -38 Q2 -50 26 -36" stroke="${shade(hr,20)}" stroke-width="4" fill="none" opacity=".7"/>`,
  bun:`<circle cx="${-30+P.hair*.5}" cy="${-36+P.hair*.4}" r="16" fill="${hr}"/><path d="M-34 10 Q-40 -42 -2 -48 Q32 -50 40 -20 Q18 -32 -4 -28 Q-22 -20 -24 6Z" fill="${hr}"/>`,
  rapado:`<path d="M-33 0 Q-38 -40 -2 -46 Q30 -48 38 -24 Q14 -36 -6 -32 Q-22 -26 -26 -4Z" fill="${hr}" opacity=".85"/>`};
 const casco=o.casco?`<path d="M-40 -14 Q-40 -60 2 -62 Q44 -60 44 -18 L54 -14 L54 -8 L-42 -8Z" fill="${o.casco}"/><path d="M-10 -60 Q2 -64 14 -60 L12 -16 L-8 -16Z" fill="${shade(o.casco,12)}"/>`:'';
 const gorra=o.gorra?`<path d="M-36 -10 Q-38 -54 2 -54 Q38 -54 40 -18 L74 -14 Q72 -6 40 -8 L-36 -4Z" fill="${o.gorra}"/>`:'';
 const head=`<g transform="translate(10,-342) rotate(${P.head})">
   <path d="M-10 30 L12 30 L10 52 L-12 52Z" fill="${shade(sk,-14)}"/>
   <path d="M-32 -4 Q-34 -42 2 -44 Q34 -44 36 -10 Q38 4 44 12 Q42 18 36 18 L34 30 Q30 40 14 42 Q-8 44 -22 34 Q-34 22 -32 -4Z" fill="${sk}"/>
   <path d="M36 -10 Q38 4 44 12 Q42 18 36 18" stroke="${rim}" stroke-width="3" fill="none" opacity=".5"/>
   <ellipse cx="-8" cy="4" rx="8" ry="11" fill="${shade(sk,-12)}"/>
   <g transform="translate(24,-2) scale(1,${bl})"><path d="M-6 0 Q0 -5 7 0 Q0 4 -6 0Z" fill="#141a20"/><circle cx="2" cy="-1" r="1.4" fill="#fff" opacity=".8"/></g>
   <path d="M14 -14 Q22 -18 32 -14" stroke="${shade(hr,-5)}" stroke-width="4" fill="none" stroke-linecap="round"/>
   ${smile}${o.casco||o.gorra?hairs.rapado:hairs[o.hairStyle||'short']}${casco}${gorra}</g>`;
 const vest=o.chaleco?`<path d="M-31 -320 Q-40 -250 -32 -196 L34 -196 Q41 -250 30 -320 Z" fill="${o.chaleco}" opacity=".95"/><rect x="-36" y="-262" width="74" height="9" fill="#e6eef5" opacity=".9"/><rect x="-36" y="-228" width="74" height="9" fill="#e6eef5" opacity=".9"/>`:'';
 const apron=o.delantal?`<path d="M-26 -246 L34 -246 Q38 -160 40 -118 L-28 -118 Q-30 -170 -26 -246Z" fill="${o.delantal}"/><path d="M-26 -246 L34 -246" stroke="${shade(o.delantal,-15)}" stroke-width="5"/>`:'';
 const sc=1+P.breath*.006;
 const torso=`<g transform="translate(0,-180) scale(1,${sc}) translate(0,180)"><path d="M-30 -326 Q-42 -250 -32 -180 L34 -180 Q42 -250 30 -326 Q0 -340 -30 -326Z" fill="url(#ja${o.id})"/>
   <path d="M14 -324 Q26 -260 22 -182 L34 -182 Q40 -250 30 -324Z" fill="${sh}"/>${vest}
   <path d="M30 -326 Q42 -250 34 -180" stroke="${rim}" stroke-width="3.5" fill="none" opacity=".6"/>
   <path d="M2 -332 L16 -304 L24 -330Z" fill="${shade(ja,-12)}"/>
   <path d="M-34 -184 Q-36 ${-172+P.hair} -30 -168 L36 -168 Q38 ${-174+P.hair} 34 -184Z" fill="${shade(ja,-6)}"/>
   <rect x="-34" y="-190" width="70" height="12" rx="4" fill="${shade(pa,-10)}"/></g>`;
 const fx=o.flip?-1:1,S=o.s||1,sit=['sit','typing','sitphone'].includes(a);
 return `<g transform="translate(${o.x},${o.y}) scale(${S*fx},${S})" style="${o.blur?`filter:blur(${o.blur}px)`:''}" opacity="${o.op??1}">
  <defs><linearGradient id="ja${o.id}" x1="0" x2="1"><stop offset="0" stop-color="${shade(ja,-20)}"/><stop offset=".6" stop-color="${ja}"/><stop offset="1" stop-color="${shade(ja,12)}"/></linearGradient></defs>
  ${sit?'':`<ellipse cx="6" cy="10" rx="${70-P.bob*2}" ry="12" fill="#000" opacity=".4"/>`}
  <g transform="translate(0,${P.bob})">
   <g transform="translate(0,-186) rotate(${P.lean}) translate(0,186)"><g transform="translate(-6,-312)">${arm(P.A2,false)}</g></g>
   <g transform="translate(-6,-186)">${leg(P.R,shade(pa,-22),1)}</g>
   <g transform="translate(6,-186)">${leg(P.L,pa)}</g>
   <g transform="translate(0,-186) rotate(${P.lean}) translate(0,186)">${torso}${apron}${head}
    <g transform="translate(8,-310)">${arm(P.A1,true)}</g></g>
   ${phoneOn?`<ellipse cx="50" cy="-330" rx="70" ry="60" fill="${gl}" opacity=".10"/>`:''}
  </g></g>`};
})();
