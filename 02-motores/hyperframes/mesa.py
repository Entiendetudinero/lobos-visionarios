#!/usr/bin/env python3
"""Escenas «sobre la mesa de la cocina» para vídeos largos (1920x1080) con HyperFrames: calendario, chat, cuaderno, oferta, currículum, mensaje y ticket.
Uso: mesa.py tiempos.json carpeta-hf /tmp/hf [solo n]   -> carpeta-hf/<clip>.mp4, una por escena con "hf", con la duración y los tiempos de la voz.
Fondo: carpeta-hf/fondo-mesa.jpg y fondo-madera.jpg (fotos de Pixabay, van en los créditos)."""
import html, json, os, re, shutil, subprocess, sys
from pathlib import Path
M = Path(__file__).resolve().parent.parent
CSS = """@font-face{font-family:Mont;src:url(assets/Montserrat.woff2);font-weight:100 900}@font-face{font-family:Mano;src:url(assets/Caveat.ttf);font-weight:400 700}
*{margin:0;padding:0;box-sizing:border-box}body{background:#05080f;overflow:hidden}#root{position:relative;width:1920px;height:1080px;overflow:hidden;font-family:Mont;color:#fff;background:#05080f}
.full{position:absolute;inset:0}#fondo{background-size:cover;background-position:center;inset:-60px}#esc{perspective:2200px}.obj{position:absolute;transform-style:preserve-3d}
.papel{background:#fbf7ec;color:#1a2437;box-shadow:0 50px 110px rgba(0,0,0,.6),0 6px 18px rgba(0,0,0,.35)}
.w{display:inline-block;white-space:pre}.mano{font-family:Mano;font-weight:700}svg{position:absolute;overflow:visible}path{fill:none;stroke-linecap:round;stroke-linejoin:round}"""
UNA = '<div style="padding:110px 30px;font-size:72px;font-weight:900;text-align:center;line-height:1.15">UNA<br>HORA<br>AL DÍA</div>'
def hacer(e, dst, hf):
    H, J = [], []; D = round(e["t1"] - e["t0"], 3); F = [(f["t"] - e["t0"], f["d"]) for f in e["frases"]]; q = e["hf"]; T = q["t"]; es = html.escape
    en = [F[i][0] for i in q.get("en", [])]
    for i in range(1, len(en)):  # varias cosas en la misma frase: una detrás de otra
        if en[i] <= en[i - 1] + .05: en[i] = en[i - 1] + .75
    fondo = "fondo-madera.jpg" if T in ("lista", "oferta", "compara", "cuenta") else "fondo-mesa.jpg"
    frio = q.get("mal") == 1 or q.get("malo")
    H.append(f'<div id="fondo" class="full" style="background-image:url(assets/{"frio-" if frio else ""}{fondo})"></div><div class="full" style="background:radial-gradient(1300px 900px at 38% 34%,{"rgba(120,170,230,.10)" if frio else "rgba(255,214,150,.22)"},rgba(5,10,22,.66) 78%)"></div><div id="esc" class="full">')
    J.append(f'tl.fromTo("#fondo",{{scale:1.02,x:0}},{{scale:1.1,x:-24,duration:{D},ease:"none"}},0);')
    pal = lambda t, c="w": " ".join(f'<span class="{c}">{es(p)}</span>' for p in t.split())
    def trazo(d, t, col, w=9, dur=.35, st=""):
        n = f"tr{len(J)}"; J.append(f'tl.fromTo("#{n}",{{strokeDashoffset:1,opacity:0}},{{strokeDashoffset:0,opacity:1,duration:{dur},ease:"power2.out"}},{t:.2f});')
        return f'<svg style="{st}"><path id="{n}" pathLength="1" stroke-dasharray="1" d="{d}" stroke="{col}" stroke-width="{w}"/></svg>'
    if T == "dia":
        n = q["n"]; hoja = lambda k: f'<div style="height:112px;background:#1d6fc4;color:#fff;font-weight:900;font-size:58px;letter-spacing:14px;text-align:center;line-height:112px;text-indent:14px">{q.get("rot","DÍA")}</div><div style="font-weight:900;font-size:390px;line-height:420px;text-align:center;letter-spacing:-14px;color:#16233b">{k}</div>'
        H.append(f'<div class="obj" id="cal" style="left:210px;top:250px;width:470px;height:560px"><div class="papel full" style="border-radius:10px;transform:rotate(1.6deg) translate(8px,10px)"></div><div class="papel full" style="border-radius:10px;overflow:hidden">{hoja(n)}</div><div id="vieja" class="papel full" style="border-radius:10px;overflow:hidden;transform-origin:50% 0">{hoja(n-1) if n>1 and not q.get("previa") else UNA.replace("UNA<br>HORA<br>AL DÍA",q.get("previa","UNA<br>HORA<br>AL DÍA"))}</div>')
        H.append("".join(f'<div style="position:absolute;top:-22px;left:{x}px;width:18px;height:58px;border-radius:9px;background:linear-gradient(90deg,#6b7687,#e8edf4,#6b7687)"></div>' for x in (90, 362)) + "</div>")
        H.append(f'<div style="position:absolute;left:800px;top:0;width:960px;height:1080px;display:flex;align-items:center"><div id="tit" style="font-weight:900;font-size:118px;line-height:1.06;letter-spacing:-3px;text-shadow:0 8px 50px rgba(0,0,0,.6)">{pal(q["titulo"])}</div></div>')
        J.append('tl.fromTo("#cal",{rotationY:16,rotationX:5,y:14},{rotationY:7,rotationX:2,y:0,duration:%s,ease:"power1.out"},0);' % D)
        J.append('tl.fromTo("#vieja",{rotationX:0,y:0,opacity:1},{rotationX:-74,duration:.42,ease:"power2.in"},.28);tl.to("#vieja",{y:900,x:120,rotationZ:22,opacity:0,duration:.5,ease:"power2.in"},.62);')
        J.append(f'tl.fromTo("#tit .w",{{opacity:0,y:46,filter:"blur(14px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:.5,stagger:.12,ease:"power3.out"}},{max(.7,F[0][0]+F[0][1]*.45):.2f});')
    if T == "chat":
        d = q.get("desde", 0); p, r = q["p"], q.get("r")
        H.append('<div class="obj" id="tab" style="left:230px;top:130px;width:1460px;height:%dpx;border-radius:44px;background:#0c1119;border:3px solid #3b4d6b;box-shadow:0 70px 150px rgba(0,0,0,.7),0 0 0 14px #05080d;padding:44px 64px">' % (780 if not r else 800))
        H.append('<div style="display:flex;align-items:center;gap:18px;font-weight:700;font-size:32px;color:#93a6c4;border-bottom:2px solid #1d2838;padding-bottom:26px"><span style="width:18px;height:18px;border-radius:9px;background:#3fd18a"></span>Conversación nueva</div>')
        tam = 58 if len(p) < 150 else 52
        if not r:
            H.append(f'<div id="cp" style="margin-top:52px;font-weight:600;font-size:{tam}px;line-height:1.38;color:#f2f6fd">')
            trozos = re.findall(r"[^.]+\.", p); k = d  # cada frase del encargo se escribe mientras se dice
            grupos = [[]]; dicho = [f["txt"] for f in e["frases"]]
            i = 0
            for z in trozos:
                w = z.strip().split(); J_i = i
                j = next((n for n in range(k, len(dicho)) if re.sub(r"\W", "", z.lower())[:16] in re.sub(r"\W", "", dicho[n].lower())), k); k = j
                pos = re.sub(r"\W", "", dicho[j].lower()).find(re.sub(r"\W", "", z.lower())[:16]) / max(1, len(re.sub(r"\W", "", dicho[j]))); pos = max(0, pos)
                t0 = F[j][0] + F[j][1] * pos; dur = F[j][1] * min(1 - pos, len(z) / max(1, len(dicho[j]))) * .92
                H.append(f'<span id="z{i}">{pal(z)}</span> '); J.append(f'tl.fromTo("#z{i} .w",{{opacity:0}},{{opacity:1,duration:.06,stagger:{dur/len(w):.3f},ease:"none"}},{t0:.2f});'); i += 1; fin = t0 + dur
            if 'marca' in q: J.append(f'tl.to("#z{i-1} .w",{{color:"#ffc766",duration:.3}},{F[q["marca"]][0]:.2f});')
            H.append('</div><div id="env" style="position:absolute;right:56px;bottom:48px;width:104px;height:104px;border-radius:52px;background:#2f9bff;display:flex;align-items:center;justify-content:center"><svg width="52" height="52" style="position:static"><path d="M26 46V8M9 24L26 7L43 24" stroke="#fff" stroke-width="7"/></svg></div>')
            J.append(f'tl.fromTo("#env",{{scale:.8,opacity:.35}},{{scale:1.12,opacity:1,duration:.16}},{fin+.12:.2f});tl.to("#env",{{scale:1,duration:.3}},{fin+.3:.2f});')
        else:
            H.append(f'<div style="margin:40px 0 0 auto;width:max-content;max-width:1100px;background:#1b3f6b;border-radius:30px 30px 8px 30px;padding:26px 38px;font-weight:600;font-size:38px;color:#dbe9fb">{es(p)}</div><div style="margin-top:44px;display:flex;gap:30px"><div style="flex:none;width:12px;border-radius:6px;background:#ffb867" id="bar"></div><div id="rp" style="font-weight:700;font-size:60px;line-height:1.32;color:#fff">{pal(r)}</div></div>')
            k = q.get("rdesde", 1); t0 = F[k][0]; dur = F[-1][0] + F[-1][1] - t0; J.append(f'tl.fromTo("#bar",{{scaleY:0}},{{scaleY:1,transformOrigin:"50% 0",duration:{dur:.2f},ease:"none"}},{t0-.4:.2f});tl.fromTo("#rp .w",{{opacity:0,y:8}},{{opacity:1,y:0,duration:.14,stagger:{dur*.93/len(r.split()):.3f},ease:"none"}},{max(.1,t0-.4):.2f});')
        H.append("</div>"); J.append(f'tl.fromTo("#tab",{{rotationX:14,rotationY:-9,y:70,scale:.95}},{{rotationX:3,rotationY:-3,y:0,scale:1,duration:1.3,ease:"power3.out"}},0);tl.to("#tab",{{rotationY:3,rotationX:1,duration:{max(1,D-1.4):.2f},ease:"sine.inOut"}},1.3);')
    if T == "lista":
        I = q["items"]; tam = 84 if len(I) < 5 else 76; paso = 122 if len(I) < 5 else 104; ini = 250; tam = min(tam, int(1120 / (max(map(len, I)) * .37)))
        H.append('<div class="obj papel" id="cua" style="left:300px;top:90px;width:1320px;height:860px;border-radius:14px;background:repeating-linear-gradient(#fbf7ec 0 %dpx,#c9d8ea %dpx %dpx)">' % (paso - 3, paso - 3, paso))
        H.append('<div style="position:absolute;left:118px;top:0;width:4px;height:860px;background:#e9a5a0"></div>' + "".join(f'<div style="position:absolute;left:-26px;top:{y}px;width:74px;height:20px;border-radius:10px;background:linear-gradient(#5f6b7d,#e6ebf2,#5f6b7d)"></div>' for y in range(60, 830, 74)))
        H.append(f'<div class="mano" style="position:absolute;left:165px;top:{ini-150}px;font-size:104px;color:#1d5fae;line-height:1">{es(q["titulo"])}</div>')
        for i, x in enumerate(I):
            y = ini + i * paso; mal = q.get("mal") or i in q.get("malos", []); col = "#c2392f" if mal else "#1f8a4d"
            H.append(f'<div id="it{i}" class="mano" style="position:absolute;left:165px;top:{y}px;white-space:pre;font-size:{tam}px;line-height:{paso}px;color:#1b2740">{es(x)}</div>')
            J.append(f'tl.fromTo("#it{i}",{{clipPath:"inset(-20% 100% -20% 0%)"}},{{clipPath:"inset(-20% -3% -20% 0%)",duration:{min(1.3,.35+len(x)*.028):.2f},ease:"none"}},{en[i]:.2f});')
            H.append(trazo("M8 8L52 52M52 8L8 52" if mal else "M4 32L24 54L62 6", en[i] + min(1.3, .35 + len(x) * .028), col, 10, .3, f"left:{48 if mal else 44}px;top:{y+paso/2-30}px"))
        H.append("</div>"); J.append(f'tl.fromTo("#cua",{{rotationX:26,rotationZ:-3.5,y:120,scale:.94}},{{rotationX:7,rotationZ:-1.2,y:0,scale:1,duration:1.2,ease:"power3.out"}},0);tl.to("#cua",{{rotationZ:.6,scale:1.03,duration:{max(1,D-1.2):.2f},ease:"sine.inOut"}},1.2);')
    if T == "oferta":
        H.append(f'<div class="obj papel" id="of" style="left:330px;top:70px;width:1260px;height:900px;border-radius:6px;padding:70px 90px"><div style="font-weight:800;font-size:30px;letter-spacing:6px;color:#1d6fc4">OFERTA DE EJEMPLO</div><div style="font-weight:900;font-size:72px;letter-spacing:-2px;margin-top:14px">{es(q["titulo"])}</div><div style="height:4px;background:#16233b;margin:34px 0 26px"></div><div style="font-weight:700;font-size:34px;color:#5a6880">Pedimos</div>')
        for i, x in enumerate(q["items"]):
            y = 385 + i * 112; mal = i == q["mal"]; H.append(f'<div style="position:absolute;left:90px;top:{y}px;font-weight:700;font-size:54px;white-space:pre">{es(x)}</div>'); w = int(len(x) * 29.5)
            H.append(trazo(f"M-24 40C-40 -22 {w*.4} -34 {w+20} -8C{w+70} 60 {w*.6} 92 20 84C-50 74 -40 20 40 -6", en[i], "#c2392f", 8, .7, f"left:90px;top:{y+4}px") if mal else trazo("M4 30L22 50L58 4", en[i], "#1f8a4d", 11, .3, f"left:{90+w+40}px;top:{y+6}px"))
        H.append("</div>"); J.append(f'tl.fromTo("#of",{{rotationX:24,rotationZ:4,y:140,scale:.94}},{{rotationX:6,rotationZ:1.2,y:0,scale:1,duration:1.2,ease:"power3.out"}},0);tl.to("#of",{{rotationZ:-.6,scale:1.03,duration:{max(1,D-1.2):.2f},ease:"sine.inOut"}},1.2);')
    if T == "compara":
        for k, (n, x) in enumerate((("a", q["a"]), ("b", q["b"]))):
            H.append(f'<div class="obj papel" id="{n}" style="left:360px;top:80px;width:1200px;height:870px;border-radius:6px;padding:74px 90px"><div style="display:flex;justify-content:space-between;align-items:flex-end"><div style="font-weight:900;font-size:80px;letter-spacing:-2px">{es(q.get("quien","Gloria"))}</div><div style="font-weight:900;font-size:36px;letter-spacing:6px;color:{"#8a93a3" if not k else "#1f8a4d"}">{x[0]}</div></div><div style="height:5px;background:{"#c4cad4" if not k else "#1d6fc4"};margin:26px 0 54px"></div>')
            for i, l in enumerate(x[1:]):
                H.append(f'<div style="font-weight:{600 if not k else 800};font-size:{58 if not k else 64}px;line-height:1.22;margin-bottom:40px;color:{"#8a93a3" if not k else "#16233b"}"><span class="m{k}{i}" style="{"" if not k else "background:linear-gradient(#ffe27a,#ffe27a) 0 70%/0% 46% no-repeat"}">{es(l)}</span></div>')
            H.append(("" if k else "") + "".join(f'<div style="height:16px;width:{w}%;background:{"#e3e5ea" if not k else "#d5dfec"};border-radius:8px;margin-top:22px"></div>' for w in ((52, 40) if not k else (92, 84, 66))) + "</div>")
        t = en[1]; J.append(f'tl.fromTo("#a",{{rotationX:20,rotationZ:-3,y:120}},{{rotationX:5,rotationZ:-1,y:0,duration:1,ease:"power3.out"}},0);tl.to("#a",{{x:-1900,rotationZ:-26,opacity:0,filter:"blur(8px)",duration:.5,ease:"power2.in"}},{t-.35:.2f});tl.set("#b",{{opacity:0}},0);tl.fromTo("#b",{{y:900,rotationZ:9,rotationX:20,opacity:0}},{{y:0,rotationZ:.8,rotationX:4,opacity:1,duration:.75,ease:"power3.out"}},{t-.12:.2f});tl.to("#b",{{scale:1.04,rotationZ:-.4,duration:{max(1,D-t-.7):.2f},ease:"sine.inOut"}},{t+.65:.2f});')
        for i in range(len(q["b"]) - 1): J.append(f'tl.to(".m1{i}",{{backgroundSize:"100% 46%",duration:1.1,ease:"power1.inOut"}},{t+F[1][1]*(.18+.36*i):.2f});')
    if T == "mensaje":
        H.append('<div class="obj" id="tel" style="left:430px;top:60px;width:1060px;height:930px;border-radius:56px;background:#0b1420;border:3px solid #3b4d6b;box-shadow:0 70px 150px rgba(0,0,0,.7),0 0 0 14px #05080d;padding:42px 54px;overflow:hidden"><div style="display:flex;align-items:center;gap:22px;font-weight:800;font-size:36px;border-bottom:2px solid #1d2838;padding-bottom:26px;margin-bottom:34px"><span style="width:64px;height:64px;border-radius:32px;background:linear-gradient(140deg,#ffcf8f,#d9793f)"></span>%s</div>' % es(q.get("para", "Clínica del barrio")))
        for i, l in enumerate(q["lineas"]):
            H.append(f'<div id="b{i}" style="margin:0 0 18px auto;width:max-content;max-width:900px;background:#17588f;border-radius:32px 32px 8px 32px;padding:22px 34px;font-weight:600;font-size:39px;line-height:1.25">{es(l)}</div>'); J.append(f'tl.fromTo("#b{i}",{{opacity:0,y:60,scale:.86,transformOrigin:"100% 100%"}},{{opacity:1,y:0,scale:1,duration:.38,ease:"back.out(1.3)"}},{max(0.05,en[i]-.12):.2f});')
        H.append("</div>"); J.append(f'tl.fromTo("#tel",{{rotationY:14,rotationX:8,y:60,scale:.95}},{{rotationY:5,rotationX:2,y:0,scale:1,duration:1.2,ease:"power3.out"}},0);tl.to("#tel",{{rotationY:-4,duration:{max(1,D-1.2):.2f},ease:"sine.inOut"}},1.2);')
    if T == "cuenta":
        H.append('<div class="obj papel" id="tk" style="left:430px;top:80px;width:1060px;height:%dpx;padding:56px 70px;background:#fffdf7;clip-path:polygon(0 0,100%% 0,100%% 97%%,%s)"><div style="text-align:center;font-weight:900;font-size:44px;letter-spacing:10px">LA CUENTA</div><div style="text-align:center;font-weight:600;font-size:30px;color:#6b7687;margin-top:8px">números de ejemplo</div><div style="border-top:4px dashed #9aa4b3;margin:34px 0 14px"></div>' % (850, ",".join(f"{100-i*2.5}% {97 if i%2 else 100}%" for i in range(1, 41))))
        for i, (a, b) in enumerate(q["filas"]):
            ult = i == len(q["filas"]) - 1; c = "#c2392f" if "−" in b else "#16233b"
            H.append(f'<div id="r{i}" style="display:flex;justify-content:space-between;align-items:center;height:{132 if not ult else 160}px;font-weight:{700 if not ult else 900};font-size:{44 if not ult else 48}px;color:{c}"><span style="max-width:480px;line-height:1.15">{es(a)}</span><span style="font-size:{56 if not ult else 62}px;font-weight:900;white-space:nowrap;letter-spacing:-1px">{es(b)}</span></div>')
            J.append(f'tl.fromTo("#r{i}",{{opacity:0,y:-26}},{{opacity:1,y:0,duration:.3,ease:"power3.out"}},{en[i]:.2f});')
        y = 205 + 132 * (len(q["filas"]) - 1); H.append(trazo("M40 70C60 -14 780 -34 960 40C1010 128 640 168 300 160C40 152 -30 110 60 40", en[-1] + max(.5, F[q["en"][-1]][1] * .7), "#c2392f" if q.get("malo") else "#1d6fc4", 9, .7, f"left:22px;top:{y+10}px"))
        H.append("</div>"); J.append(f'tl.fromTo("#tk",{{rotationX:22,rotationZ:3,y:150,scale:.95}},{{rotationX:5,rotationZ:.9,y:0,scale:1,duration:1.1,ease:"power3.out"}},0);tl.to("#tk",{{rotationZ:-.8,scale:1.03,duration:{max(1,D-1.1):.2f},ease:"sine.inOut"}},1.1);')
    if T == "entrada":  # primer fotograma con la cara y el titular ya puestos; la segunda línea entra al decirse
        H.append(f'<div class="full" id="ft" style="background:url(assets/{q.get("foto","entrada.jpg")}) center/cover"></div><div class="full" style="background:linear-gradient(90deg,#0a1018 0,#0a1018 22%,rgba(10,16,24,.82) 38%,rgba(10,16,24,0) 60%)"></div>')
        for i, (l, col, tam, y) in enumerate(q["lineas"]): H.append(f'<div id="l{i}" style="position:absolute;left:110px;top:{y}px;font-weight:900;font-size:{tam}px;line-height:1;letter-spacing:-6px;white-space:pre;color:{col};text-shadow:0 10px 60px rgba(0,0,0,.7);transform-origin:0 60%">{es(l)}</div>')
        J.append(f'tl.fromTo("#ft",{{scale:1}},{{scale:1.1,transformOrigin:"66% 42%",duration:{D},ease:"none"}},0);tl.fromTo("#l0",{{scale:1.06}},{{scale:1,duration:.5,ease:"power3.out"}},0);')
        for i, t in enumerate(q["seg"], 1):  # 0 = ya puesta; "F1" = al empezar la frase 1
            t = F[int(t[1:])][0] - .08 if isinstance(t, str) else t
            if t: J.append(f'tl.fromTo("#l{i}",{{opacity:0,scale:1.35,filter:"blur(12px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:.22,ease:"power4.out"}},{t});')
    H.append("</div>")
    (dst / "index.html").write_text(f'<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=1920, height=1080"><script src="assets/gsap.min.js"></script><style>{CSS}</style></head><body><div id="root" data-composition-id="main" data-start="0" data-duration="{D}" data-width="1920" data-height="1080">{"".join(H)}</div><script>const tl=gsap.timeline({{paused:true}});{"".join(J)}window.__timelines=window.__timelines||{{}};window.__timelines["main"]=tl;</script></body></html>', encoding="utf-8")
if __name__ == "__main__":
    d = json.load(open(sys.argv[1])); C = Path(sys.argv[2]).resolve(); hf = Path(sys.argv[3]).resolve(); solo = [int(x) for x in sys.argv[4].split(",")] if len(sys.argv) > 4 else None
    env = {**os.environ, "HYPERFRAMES_NO_TELEMETRY": "1", "DO_NOT_TRACK": "1"}
    F = []
    for n, bl in (("mesa", 9), ("madera", 3)):  # el desenfoque se hace una vez en la foto: en vivo multiplica el tiempo de render
        for pre, sat in (("", 95), ("frio-", 55)):
            f = C / f"{pre}listo-{n}.jpg"; F.append((f, f"{pre}fondo-{n}.jpg"))
            subprocess.run(["convert", str(C / f"fondo-{n}.jpg"), "-resize", "2040x1200^", "-gravity", "center", "-extent", "2040x1200", "-blur", f"0x{bl}", "-modulate", f"62,{sat}", "-quality", "92", str(f)], check=True)
    for i, e in enumerate(d["escenas"]):
        if not e.get("hf") or (solo and i not in solo): continue
        P = C / f"p{i}"; (P / "assets").mkdir(parents=True, exist_ok=True); (P / "hyperframes.json").write_text('{"name":"mesa"}')
        for f in (M / "reels-pro/Montserrat.woff2", M.parent / "01-marca/fuentes/Caveat.ttf", hf / "cli/node_modules/gsap/dist/gsap.min.js"): shutil.copy(f, P / "assets")
        for f, n in F + [(x, x.name) for x in C.glob("entrada*.jpg")]: f.exists() and shutil.copy(f, P / "assets" / n)
        out = C / f"{e.get('clip') or 'hf-%d' % i}.mp4"
        hacer(e, P, hf)
        if os.environ.get("SOLO_HTML") or out.exists(): continue
        r = subprocess.run([str(hf / "cli/node_modules/.bin/hyperframes"), "render", "-w", "4", "-o", str(out)], cwd=P, env=env, capture_output=True, text=True); print(i, e["hf"]["t"], "ok" if out.exists() else (r.stdout + r.stderr)[-800:], flush=True)
