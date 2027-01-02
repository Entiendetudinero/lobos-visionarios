#!/usr/bin/env python3
"""Escribe index.html de «Lo vende todo y no le queda nada». Uso: hacer.py carpeta-de-trabajo"""
import sys; from pathlib import Path
FIN=40.17
# clip, inicio, fin, zoom inicial, zoom final
V=[("p1",0,2.5,1,1.06),("p2",2.5,4.95,1.1,1.02),("p3",4.95,6.5,1.0,1.05),("p4",6.5,8.25,1.0,1.04),("p5",8.25,11.35,1.0,1.14),
("p6",11.35,12.95,1,1.04),("p7",12.95,14.85,1.06,1.0),("p8",14.85,22.55,1.0,1.1),("p9",22.55,26.15,1.0,1.08),("p10",26.15,31.2,1.05,1.1),("p11",31.2,33.8,1.0,1.03),("p12",33.8,36.55,1.0,1.06),("p13",36.55,40.17,1.03,1.08)]
# subtítulos: inicio, fin, texto (*color*), quién habla ("" narrador en blanco y azul, "ella" en amarillo)
S=[(.15,2.45,"Cada semana vende<br>*todas sus tartas.*",""),(2.6,4.6,"Y cada mes termina<br>*sin nada.*",""),(5.05,6.45,"¿A cuánto las vendes?",""),(6.65,8.2,"A veinte dólares.","ella"),(8.38,10.1,"¿Y cuánto te cuesta<br>*hacerlas?*",""),
(33.9,36.5,"¿Conoces a alguien que<br>*trabaja mucho*<br>*y cobra poco?*","")]
# titulares: inicio, fin, estilo, tamaño, líneas
T=[(22.7,24.25,"top:360px",104,["No le faltaban","clientes."],"c"),(24.35,26.1,"top:360px",112,["Le faltaba","*esta cuenta.*"],"c"),
(26.4,28.55,"top:360px",72,["Dile a la IA","*tus gastos*","*y tus horas.*"],"c"),(28.65,31.15,"top:360px",84,["La cuenta,","*paso a paso.*"],"c")]
import re
az=lambda s:re.sub(r"\*(.+?)\*",r'<em>\1</em>',s)
pal=lambda l:" ".join(f'<span class="w">{az("*"+p.strip("*")+"*") if a else p}</span>' for trozo in re.split(r"(\*.+?\*)",l) if trozo.strip() for a in [trozo[0]=="*"] for p in trozo.strip("*").split())
H=[];J=[]
for i,(n,a,b,z0,z1) in enumerate(V):
    H.append(f'<div id="w{n}" class="full {"med" if n in ("p6","p7","p8") else ""}" style="z-index:{i+1}"><video id="v{n}" class="vid clip" muted playsinline src="assets/{n}.mp4" data-start="{a}" data-duration="{round(b-a,3)}" data-track-index="{1+i%2}"></video></div>')
    J.append(f'tl.fromTo("#w{n}",{{scale:{z0}}},{{scale:{z1},duration:{round(b-a,3)},ease:"none"}},{a});')
for i,(a,b,t,q) in enumerate(S):
    H.append(f'<div id="s{i}" class="clip sub {q}" data-start="{a}" data-duration="{round(b-a,3)}" data-track-index="10"><div id="s{i}i">{az(t)}</div></div>')
    J.append(f'tl.fromTo("#s{i}i",{{opacity:0,y:22,filter:"blur(8px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:.24,ease:"power3.out"}},{a});')
for i,(a,b,e,tam,L,k) in enumerate(T):
    dentro="<br>".join(pal(l) for l in L)
    J.append(f'tl.fromTo("#t{i} .w",{{scale:1.7,opacity:0,filter:"blur(10px)"}},{{scale:1,opacity:1,filter:"blur(0px)",duration:.2,ease:"power4.out"}},{a});' if k=="g" else f'pal("#t{i} .w",{a});')
    H.append(f'<div id="t{i}" class="clip t {"cal" if k=="c" else ""}" style="{e};font-size:{tam}px" data-start="{a}" data-duration="{round(b-a,3)}" data-track-index="11">{dentro}</div>')
html=(Path(__file__).parent/"base.html").read_text(encoding="utf-8").replace("<!--PLANOS-->","\n".join(H)).replace("/*MOV*/","\n".join(J)).replace("FIN_",str(FIN))
Path(sys.argv[1],"index.html").write_text(html,encoding="utf-8")
