// Personajes animados (vista lateral, mirando a la derecha) para las escenas de historia de reels-pro.
// person({id,x,y,s,ph,walk,sit,typing,phone,look,skin,hair,hairStyle,shirt,jacket,pants,shoes,flip,blur,op,glow,t})
// Ángulos en grados: positivo = hacia delante. Estilo ilustración: miembros afinados, chaqueta, luz de borde.
(function(){
function shade(hex,p){const n=parseInt(hex.slice(1),16);const f=v=>Math.max(0,Math.min(255,Math.round(v+(p/100)*255)));return '#'+((1<<24)+(f(n>>16)<<16)+(f(n>>8&255)<<8)+f(n&255)).toString(16).slice(1)}
window.shade=shade;
// miembro afinado: ancho w1 arriba, w2 abajo, largo len
function seg(len,w1,w2,col,a,child,rim){const p=`M${-w1/2} 0 Q${-w1/2-2} ${len*.45} ${-w2/2} ${len} L${w2/2} ${len} Q${w1/2+3} ${len*.4} ${w1/2} 0Z`;
 return `<g transform="rotate(${-a})"><path d="${p}" fill="${col}"/><circle r="${w1/2}" fill="${col}"/>${rim?`<path d="M${w1/2} 0 Q${w1/2+3} ${len*.4} ${w2/2} ${len}" stroke="${rim}" stroke-width="3" fill="none" opacity=".55"/>`:''}
  ${child?`<g transform="translate(0,${len})">${child}</g>`:`<circle cy="${len}" r="${w2/2}" fill="${col}"/>`}</g>`}
function pose(o){const ph=o.ph||0,t=o.t||0;
 if(o.sit) return {bob:0,L:[86,-84],R:[80,-78],
   A1:o.phone?[40,105]:[48+(o.typing?5*Math.sin(t*14):0),58+(o.typing?9*Math.sin(t*17):0)],
   A2:o.phone?[30,115]:[44+(o.typing?5*Math.sin(t*13+1):0),62+(o.typing?9*Math.sin(t*15+2):0)]};
 if(o.walk){const s=Math.sin(ph);const leg=p=>[30*Math.sin(p),-Math.max(0,42*Math.sin(p-1.3))-5];
   return {bob:-Math.abs(Math.cos(ph))*6+3,L:leg(ph),R:leg(ph+Math.PI),
    A1:o.phone?[58,100]:[-26*s,16+10*Math.max(0,-s)],A2:o.phone?[44,112]:[26*s,16+10*Math.max(0,s)]}}
 return {bob:Math.sin(t*2)*1.5,L:[3,-2],R:[-3,-2],A1:o.phone?[58,100]:[6,12],A2:o.phone?[44,112]:[-4,10]};}
window.person=function(o){
 const P=pose(o),sk=o.skin||'#c98d63',sh=o.shirt||'#e9eef4',ja=o.jacket||'#1f4f82',pa=o.pants||'#1b2430',hr=o.hair||'#1c140f',so=o.shoes||'#0d0f13';
 const gl=o.glow||'#5fd0ff',rim=o.phone?gl:'#9fd6ff';
 const shoe=a=>`<g transform="rotate(${a})"><path d="M-12 -8 L18 -8 Q38 -6 40 6 L40 10 L-14 10 Z" fill="${so}"/><rect x="-14" y="8" width="54" height="5" rx="2" fill="${shade(so,25)}"/></g>`;
 const leg=(a,col,back)=>seg(100,34,24,col,a[0],seg(96,24,18,col,a[1],shoe(a[1]+a[0])),back?null:rim);
 const phoneEl=`<g transform="rotate(${-(P.A1[1])}) translate(4,-6)"><rect x="-6" y="-26" width="16" height="46" rx="5" fill="#0b0f16" stroke="#5a7494" stroke-width="2"/><rect x="-3" y="-22" width="10" height="38" rx="2" fill="${gl}"/></g>`;
 const hand=(extra)=>`<ellipse rx="11" ry="12" fill="${sk}"/>${extra||''}`;
 const arm=(a,front)=>seg(78,28,22,front?ja:shade(ja,-16),a[0],seg(72,21,17,front?ja:shade(ja,-16),a[1],hand(front&&o.phone?phoneEl:'')),front?rim:null);
 const look=o.look==='down'?20:0;
 const hairs={short:`<path d="M-34 6 Q-42 -40 -4 -48 Q30 -52 40 -24 Q30 -30 18 -26 Q10 -36 -4 -30 Q-18 -26 -22 -6 Q-28 2 -34 6Z" fill="${hr}"/><path d="M-20 -40 Q4 -50 26 -38" stroke="${shade(hr,18)}" stroke-width="4" fill="none" opacity=".7"/>`,
  long:`<path d="M-36 40 Q-48 -30 -6 -48 Q32 -54 40 -20 Q24 -30 6 -28 Q-14 -24 -18 4 L-14 52 Q-30 56 -36 40Z" fill="${hr}"/><path d="M-22 -38 Q2 -50 26 -36" stroke="${shade(hr,20)}" stroke-width="4" fill="none" opacity=".7"/>`,
  bun:`<circle cx="-30" cy="-36" r="16" fill="${hr}"/><path d="M-34 10 Q-40 -42 -2 -48 Q32 -50 40 -20 Q18 -32 -4 -28 Q-22 -20 -24 6Z" fill="${hr}"/>`};
 const head=`<g transform="translate(10,-342) rotate(${look})">
   <path d="M-10 30 L12 30 L10 52 L-12 52Z" fill="${shade(sk,-14)}"/>
   <path d="M-32 -4 Q-34 -42 2 -44 Q34 -44 36 -10 Q38 4 44 12 Q42 18 36 18 L34 30 Q30 40 14 42 Q-8 44 -22 34 Q-34 22 -32 -4Z" fill="${sk}"/>
   <path d="M36 -10 Q38 4 44 12 Q42 18 36 18" stroke="${rim}" stroke-width="3" fill="none" opacity=".5"/>
   <ellipse cx="-8" cy="4" rx="8" ry="11" fill="${shade(sk,-12)}"/>
   <path d="M18 -2 Q24 -6 30 -2 Q24 2 18 -2Z" fill="#141a20"/><path d="M14 -14 Q22 -18 32 -14" stroke="${shade(hr,-5)}" stroke-width="4" fill="none" stroke-linecap="round"/>
   <path d="M24 28 Q30 30 34 27" stroke="${shade(sk,-35)}" stroke-width="2.5" fill="none" stroke-linecap="round"/>
   ${hairs[o.hairStyle||'short']}</g>`;
 const torso=`<path d="M-30 -326 Q-42 -250 -32 -180 L34 -180 Q42 -250 30 -326 Q0 -340 -30 -326Z" fill="url(#ja${o.id})"/>
   <path d="M14 -324 Q26 -260 22 -182 L34 -182 Q40 -250 30 -324Z" fill="${sh}"/>
   <path d="M30 -326 Q42 -250 34 -180" stroke="${rim}" stroke-width="3.5" fill="none" opacity=".6"/>
   <path d="M2 -332 L16 -304 L24 -330Z" fill="${shade(ja,-12)}"/>
   <rect x="-34" y="-190" width="70" height="12" rx="4" fill="${shade(pa,-10)}"/>`;
 const fx=o.flip?-1:1,S=o.s||1;
 return `<g transform="translate(${o.x},${o.y}) scale(${S*fx},${S})" style="${o.blur?`filter:blur(${o.blur}px)`:''}" opacity="${o.op??1}">
  <defs><linearGradient id="ja${o.id}" x1="0" x2="1"><stop offset="0" stop-color="${shade(ja,-20)}"/><stop offset=".6" stop-color="${ja}"/><stop offset="1" stop-color="${shade(ja,12)}"/></linearGradient></defs>
  ${o.sit?"":`<ellipse cx="6" cy="10" rx="74" ry="12" fill="#000" opacity=".4"/>`}
  <g transform="translate(0,${P.bob})">
   <g transform="translate(-6,-312)">${arm(P.A2,false)}</g>
   <g transform="translate(-6,-186)">${leg(P.R,shade(pa,-22),1)}</g>
   <g transform="translate(6,-186)">${leg(P.L,pa)}</g>
   ${torso}${head}
   <g transform="translate(8,-310)">${arm(P.A1,true)}</g>
   ${o.phone?`<ellipse cx="50" cy="-330" rx="70" ry="60" fill="${gl}" opacity=".10"/>`:''}
  </g></g>`};
})();
