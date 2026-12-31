#!/usr/bin/env python3
"""Escribe index.html de «Todavía despierto». Uso: hacer.py carpeta-de-trabajo"""
import sys; from pathlib import Path
FIN=56.7
# clip, inicio, fin, zoom inicial, zoom final
V=[("s1",0,4.35,1,1.06),("s2a",4.35,8.95,1.1,1.0),("s2b",8.85,12.1,1.12,1.02),("s3",12.1,17.0,1.0,1.08),("s4a",17.0,18.6,1.08,1.02),("s4b",18.55,22.8,1.02,1.12),
("s5a",22.8,25.1,1.0,1.06),("s5b",25.1,25.92,1.12,1.04),("s5c",25.92,26.62,1.14,1.06),("s5d",26.62,27.5,1.12,1.04),("s5e",27.5,29.7,1.0,1.15),("s6",29.7,37.2,1.15,1.05),
("s7a",37.2,41.5,1.12,1.04),("s7b",41.5,45.0,1.0,1.06),("s8a",45.0,47.6,1,1.02),("s8b",47.5,48.75,1.25,1.12),("s8c",48.7,49.75,1.0,1.08)]
# subtítulos: inicio, fin, texto (*azul*)
S=[(4.45,6.8,"Cuando entras en casa,<br>*ya está dormido.*"),(6.9,8.6,"Le das un beso bajito,<br>y piensas:"),(10.2,12.0,"El domingo juego con él."),
(12.55,14.25,"Pero el domingo<br>estás *tan cansado*…"),(14.35,16.15,"…que el que se queda<br>dormido *eres tú.*"),
(18.6,20.2,"Estás pagando las facturas"),(20.25,21.15,"con lo único que no vuelve:"),
(22.95,25.0,"Lo sé, porque he trabajado<br>*a turnos.*"),(27.5,29.4,"Y he llegado a casa<br>*sin nada que dar.*"),
(37.6,39.75,"No te voy a prometer que<br>mañana dejas tu trabajo."),(40.0,41.45,"Te enseño a<br>*empezar pequeño:*"),(45.2,47.3,"Para que un día<br>*abras la puerta…*")]
# titulares: inicio, fin, estilo, tamaño, líneas
T=[(8.98,10.1,"top:290px;text-align:center",88,["*El domingo sí.*"],"c"),(17.1,18.45,"top:820px",112,["No eres","mal padre."],""),(21.2,22.7,"top:300px",170,["*Tu*","*tiempo.*"],""),
(25.1,25.9,"top:1040px;text-align:center",150,["Cocina."],"g"),(25.92,26.6,"top:1040px;text-align:center",150,["Reparto."],"g"),(26.62,27.45,"top:1040px;text-align:center",150,["Obra."],"g"),
(30.45,31.88,"top:290px;text-align:center",76,["Ahora tengo","una máquina que…"],""),(31.92,33.95,"top:290px;text-align:center",76,[],"tres"),
(34.05,35.0,"top:320px;text-align:center",88,["No hace magia."],""),(35.04,37.05,"top:290px;text-align:center",100,["Me devuelve","*horas.*"],""),
(41.6,43.1,"top:790px;text-align:center",120,["Media hora."],""),(43.2,44.9,"top:790px;text-align:center",92,["Y el móvil","*que ya tienes.*"],""),(47.72,48.7,"top:290px;text-align:center",86,["Y *siga despierto.*"],"c")]
import re
az=lambda s:re.sub(r"\*(.+?)\*",r'<em>\1</em>',s)
pal=lambda l:" ".join(f'<span class="w">{az("*"+p.strip("*")+"*") if a else p}</span>' for trozo in re.split(r"(\*.+?\*)",l) if trozo.strip() for a in [trozo[0]=="*"] for p in trozo.strip("*").split())
H=[];J=[]
for i,(n,a,b,z0,z1) in enumerate(V):
    H.append(f'<div id="w{n}" class="full" style="z-index:{i+1}"><video id="v{n}" class="vid clip" muted playsinline src="assets/{n}.mp4" data-start="{a}" data-duration="{round(b-a,3)}" data-track-index="{1+i%2}"></video></div>')
    J.append(f'tl.fromTo("#w{n}",{{scale:{z0}}},{{scale:{z1},duration:{round(b-a,3)},ease:"none"}},{a});')
for i,(a,b,t) in enumerate(S):
    H.append(f'<div id="s{i}" class="clip sub" data-start="{a}" data-duration="{round(b-a,3)}" data-track-index="10"><div id="s{i}i">{az(t)}</div></div>')
    J.append(f'tl.fromTo("#s{i}i",{{opacity:0,y:22,filter:"blur(8px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:.24,ease:"power3.out"}},{a});')
for i,(a,b,e,tam,L,k) in enumerate(T):
    if k=="tres":
        L=["Escribe.","Responde.","*Publica conmigo.*"]
        dentro="<br>".join(f'<span class="w" id="tr{j}">{az(l)}</span>' for j,l in enumerate(L))
        for j,t in enumerate((31.92,32.3,33.1)): J.append(f'tl.fromTo("#tr{j}",{{opacity:0,x:-70,filter:"blur(12px)"}},{{opacity:1,x:0,filter:"blur(0px)",duration:.28,ease:"expo.out"}},{t});')
    else:
        dentro="<br>".join(pal(l) for l in L)
        J.append(f'tl.fromTo("#t{i} .w",{{scale:1.7,opacity:0,filter:"blur(10px)"}},{{scale:1,opacity:1,filter:"blur(0px)",duration:.2,ease:"power4.out"}},{a});' if k=="g" else f'pal("#t{i} .w",{a});')
    H.append(f'<div id="t{i}" class="clip t {"cal" if k=="c" else ""}" style="{e};font-size:{tam}px" data-start="{a}" data-duration="{round(b-a,3)}" data-track-index="11">{dentro}</div>')
html=(Path(__file__).parent/"base.html").read_text(encoding="utf-8").replace("<!--PLANOS-->","\n".join(H)).replace("/*MOV*/","\n".join(J)).replace("FIN_",str(FIN))
Path(sys.argv[1],"index.html").write_text(html,encoding="utf-8")
