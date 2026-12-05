import re,sys
raw=open('lobo-ia.svg').read()
raw=re.sub(r'<metadata>.*?</metadata>','',raw,flags=re.S)
raw=re.sub(r'\s+xmlns:c2pa="[^"]*"','',raw)
BLUE={'#3CE37A':'#2EA8FF','#57f597':'#6cc4ff','#2fc46a':'#1f8fe0','#46e488':'#47b5ff','#38d47a':'#33a3f5','#27b05f':'#1a7cc9','#6bffaa':'#8fd4ff','#3ad178':'#2b9bef','#229a52':'#156cb0','#2bb463':'#1d83d1','#1a7d43':'#10568f','#15683a':'#0d4778','#1d8a4a':'#125f9e','#24a057':'#1773bd','#0f3d23':'#0a2a47','#F2C75C':'#BFF0FF'}
PAL={'verde':dict(A='#3CE37A',A2='#1e8c4b',ACC='#D4A843',RGB='60,227,122',M={}),
     'azul':dict(A='#2EA8FF',A2='#125f9e',ACC='#C9D3DD',RGB='46,168,255',M=BLUE)}
def wolf(p,uid):
    s=raw
    for k,v in p['M'].items(): s=s.replace(k,v)
    s=s.replace('id="glow"',f'id="glow{uid}"').replace('url(#glow)',f'url(#glow{uid})').replace('id="eg"',f'id="eg{uid}"').replace('url(#eg)',f'url(#eg{uid})').replace('id="shade"',f'id="shade{uid}"').replace('id="lh"',f'id="lh{uid}"')
    return s.replace('<svg ','<svg width="100%" height="100%" ',1)
n=[0]
def W(p):
    n[0]+=1
    if p.get('real'): return '<img src="lobo-real.png" style="width:100%;height:100%;object-fit:contain;filter:drop-shadow(0 0 30px rgba(46,168,255,.45))">'
    return wolf(p,n[0])
def rings(p):
    t=''
    for i in range(72):
        import math
        a=i*5*math.pi/180;r1=470;r2=450 if i%6==0 else 460
        t+=f'<line x1="{500+r1*math.cos(a):.1f}" y1="{500+r1*math.sin(a):.1f}" x2="{500+r2*math.cos(a):.1f}" y2="{500+r2*math.sin(a):.1f}" stroke="{p["A"]}" stroke-opacity="{1 if i%6==0 else .4}" stroke-width="{4 if i%6==0 else 2}"/>'
    return f'''<svg viewBox="0 0 1000 1000" width="100%" height="100%"><circle cx="500" cy="500" r="496" fill="#0b0e10"/><circle cx="500" cy="500" r="488" fill="none" stroke="{p["A"]}" stroke-width="8"/>{t}
<circle cx="500" cy="500" r="400" fill="none" stroke="{p["A"]}" stroke-opacity=".35" stroke-width="3" stroke-dasharray="40 14"/>
<path d="M500,12 V100 M500,900 V988 M12,500 H100 M900,500 H988" stroke="{p["A"]}" stroke-width="6"/><circle cx="500" cy="100" r="10" fill="{p["A"]}"/><circle cx="500" cy="900" r="10" fill="{p["A"]}"/><circle cx="100" cy="500" r="10" fill="{p["A"]}"/><circle cx="900" cy="500" r="10" fill="{p["A"]}"/></svg>'''
def build(name):
    p=PAL[name]
    css=f'''@font-face{{font-family:MS;src:url(Montserrat.woff2)}}
*{{box-sizing:border-box}}body{{margin:0;background:#2b2f33;font-family:MS,sans-serif;color:#e9ecef}}
#sheet{{width:2400px;padding:60px 70px 80px;background:linear-gradient(#30353a,#24282c)}}
h1{{margin:0 0 10px;font-size:34px;font-weight:800;letter-spacing:6px;color:#cfd5da;text-align:center}}h1 b{{color:{p['A']}}}
.sub{{text-align:center;color:#8a949c;font-size:20px;letter-spacing:2px;margin-bottom:30px;border-bottom:2px solid #3d444a;padding-bottom:26px}}
.row{{display:flex;gap:60px;align-items:flex-end;margin-top:40px}}
.it{{display:flex;flex-direction:column;align-items:center}}.lab{{margin-top:22px;font-size:26px;font-weight:800;letter-spacing:3px;color:#dfe4e8}}.lab small{{display:block;font-size:17px;font-weight:600;color:#8a949c;letter-spacing:1px;text-align:center;margin-top:6px}}
.dim{{position:relative}}.dim .h{{position:absolute;left:0;right:0;top:-34px;border-top:2px solid #8a949c;text-align:center;font-size:17px;color:#aeb6bc}}.dim .h span{{position:relative;top:-14px;background:#2d3236;padding:0 10px}}
.dim .v{{position:absolute;top:0;bottom:0;left:-38px;border-left:2px solid #8a949c}}.dim .v span{{position:absolute;top:50%;left:-24px;transform:translateY(-50%) rotate(-90deg);font-size:17px;color:#aeb6bc;white-space:nowrap;background:#2b3034;padding:0 8px}}
.A{{color:{p['A']}}}
#logo{{width:760px;height:500px;background:radial-gradient(circle at 50% 35%,{p['A2']}44,#0b0e10 60%);border-radius:10px;display:flex;flex-direction:column;align-items:center;justify-content:center;box-shadow:0 20px 50px #0008}}
#logo .w{{width:330px;height:330px;margin-top:-20px}}#logo .t1{{font-size:50px;font-weight:900;letter-spacing:3px;color:#fff;margin-top:-6px;white-space:nowrap}}#logo .t2{{font-size:22px;font-weight:800;letter-spacing:9px;color:{p['A']};margin-top:6px;white-space:nowrap}}
#iso{{width:420px;height:420px;position:relative;filter:drop-shadow(0 20px 40px #0008)}}#iso .w{{position:absolute;left:12%;top:12%;width:76%;height:76%}}
#led{{width:1000px;height:420px;border-radius:10px;background:radial-gradient(ellipse at 40% 50%,rgba({p['RGB']},.18),transparent 60%),repeating-linear-gradient(0deg,#1d2023 0 38px,#24282b 38px 40px),#1d2023;position:relative;box-shadow:0 20px 50px #0008;overflow:hidden}}
#led .disc{{position:absolute;left:60px;top:65px;width:290px;height:290px;filter:drop-shadow(0 0 18px rgba({p['RGB']},.9)) drop-shadow(0 0 50px rgba({p['RGB']},.6))}}#led .disc .w{{position:absolute;left:13%;top:13%;width:74%;height:74%}}
#led .tx{{position:absolute;left:400px;top:110px;white-space:nowrap;font-weight:900;line-height:.95;font-size:70px;color:#f4fbff;letter-spacing:2px;text-shadow:0 0 6px #fff,0 0 20px rgba({p['RGB']},1),0 0 45px rgba({p['RGB']},.9),0 0 90px rgba({p['RGB']},.7)}}
#led .tx span{{display:block;font-size:30px;letter-spacing:14px;color:{p['A']};text-shadow:0 0 14px rgba({p['RGB']},1),0 0 40px rgba({p['RGB']},.8);margin-top:16px}}
.bolt{{position:absolute;width:16px;height:16px;border-radius:50%;background:#6b7177;box-shadow:inset 0 0 3px #000}}
.card{{width:428px;height:270px;border-radius:22px;position:relative;overflow:hidden;box-shadow:0 18px 40px #000a}}
#cf{{background:linear-gradient(135deg,#1b1f22,#0b0e10 55%,#15191c),#0b0e10}}#cf:before{{content:"";position:absolute;inset:0;background:repeating-linear-gradient(90deg,rgba(255,255,255,.025) 0 2px,transparent 2px 4px)}}
.chip{{position:absolute;left:34px;top:92px;width:62px;height:48px;border-radius:9px;background:linear-gradient(135deg,#f6dc8a,#c99a35 50%,#f2d27a);box-shadow:inset 0 0 0 2px #a67c22}}.chip:after{{content:"";position:absolute;inset:10px 18px;border:2px solid #a67c2299;border-radius:4px}}
#cf .w{{position:absolute;right:-24px;top:6px;width:200px;height:200px;opacity:.9}}#cf .nm{{position:absolute;left:34px;top:30px;font-size:28px;font-weight:900;letter-spacing:3px;color:#fff}}#cf .nm span{{display:block;font-size:10px;letter-spacing:4px;color:{p['A']};margin-top:4px}}
#cf .bar{{position:absolute;left:0;right:0;bottom:0;height:56px;background:linear-gradient(180deg,#e9edf0,#9aa3aa 45%,#dfe4e8);display:flex;align-items:center;justify-content:space-between;padding:0 26px;font-weight:900;color:#0b0e10;letter-spacing:4px;font-size:18px}}
#cb{{background:#0f1214}}#cb .mag{{position:absolute;left:0;right:0;top:28px;height:52px;background:#050607}}#cb .sig{{position:absolute;left:26px;top:100px;width:260px;height:42px;background:repeating-linear-gradient(-45deg,#e9edf0 0 6px,#d7dde1 6px 12px);border-radius:4px;color:#6b7177;font-size:12px;padding:4px 8px}}
#cb .no{{position:absolute;left:300px;top:108px;font-size:22px;font-weight:900;color:{p['A']};letter-spacing:2px}}#cb .tx{{position:absolute;left:26px;right:26px;bottom:22px;font-size:13px;line-height:1.45;color:#aeb6bc}}#cb .tx b{{color:#fff}}
#guide{{width:444px;height:630px;background:#0b0e10;position:relative;overflow:hidden;box-shadow:0 20px 50px #000a;border-radius:4px}}
#guide .grid{{position:absolute;inset:0;background:linear-gradient(rgba({p['RGB']},.10) 1px,transparent 1px) 0 0/30px 30px,linear-gradient(90deg,rgba({p['RGB']},.10) 1px,transparent 1px) 0 0/30px 30px;-webkit-mask:radial-gradient(circle at 50% 50%,transparent 35%,#000 75%)}}
#guide .top{{position:absolute;top:44px;left:0;right:0;text-align:center;font-weight:900;font-size:58px;line-height:.95;color:#fff;letter-spacing:2px}}#guide .top span{{display:block;font-size:24px;letter-spacing:8px;color:{p['A']};margin-top:8px}}
#guide .w{{position:absolute;left:72px;top:180px;width:300px;height:300px}}#guide .bt{{position:absolute;bottom:60px;left:30px;right:30px;text-align:center}}#guide .bt b{{display:block;font-size:34px;font-weight:900;color:#fff;letter-spacing:1px;line-height:1.05}}#guide .bt i{{font-style:normal;display:block;font-size:17px;color:#cfd5da;margin-top:12px}}
#guide .tag{{position:absolute;bottom:22px;left:0;right:0;text-align:center;font-size:14px;letter-spacing:4px;color:{p['ACC']}}}
#box{{width:560px;height:430px;perspective:1600px;position:relative}}#box .c{{position:absolute;left:40px;top:70px;width:420px;height:310px;transform-style:preserve-3d;transform:rotateX(-16deg) rotateY(-26deg)}}
.f{{position:absolute;background:#0b0e10;border:1px solid #222}}#box .fr{{left:0;top:0;width:420px;height:310px}}#box .sd{{width:110px;height:310px;left:420px;top:0;transform:rotateY(90deg);transform-origin:left center;background:#14181b}}#box .tp{{width:420px;height:110px;left:0;top:-110px;transform:rotateX(-90deg);transform-origin:center bottom;background:#1a1f22}}
#box .fr{{overflow:hidden}}#box .fr .w{{position:absolute;left:14px;top:50px;width:190px;height:190px}}#box .fr .t{{position:absolute;left:200px;top:100px;font-weight:900;font-size:28px;line-height:.95;color:#fff}}#box .fr .t span{{display:block;font-size:13px;letter-spacing:3px;color:{p['A']};margin-top:8px}}#box .fr .ft{{position:absolute;left:0;right:0;bottom:0;height:40px;background:{p['A']};color:#0b0e10;font-weight:900;font-size:15px;letter-spacing:4px;display:flex;align-items:center;justify-content:center}}
#box .sd .v{{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%) rotate(90deg);white-space:nowrap;font-weight:800;font-size:16px;letter-spacing:4px;color:{p['A']}}}
#box .tp .t{{position:absolute;inset:0;display:grid;place-items:center;font-weight:900;font-size:22px;letter-spacing:8px;color:#fff}}
.sw{{display:flex;gap:16px;margin-top:10px}}.sw div{{width:120px;text-align:center;font-size:15px;color:#aeb6bc}}.sw i{{display:block;height:70px;border-radius:10px;margin-bottom:8px;border:2px solid #444}}'''
    html=f'''<!doctype html><html><head><meta charset="utf-8"><style>{css}</style></head><body><div id="sheet">
<h1>LOBOS VISIONARIOS <b>IA</b> · KIT DE MARCA</h1><div class="sub">Versión {'AZUL' if name=='real' else name.upper()} · lobo mitad pelaje, mitad circuito · @lobosvisionariosia</div>
<div class="row">
 <div class="it"><div class="dim"><div class="h"><span>Proporción 3:2</span></div><div id="logo"><div class="w">{W(p)}</div><div class="t1">LOBOS VISIONARIOS</div><div class="t2">LA MANADA DIGITAL · IA</div></div></div><div class="lab">1. LOGO PRINCIPAL<small>Fondos oscuros, portadas, firma de videos</small></div></div>
 <div class="it"><div class="dim"><div class="h"><span>512 × 512 px · favicon 32 px</span></div><div id="iso">{rings(p)}<div class="w">{W(p)}</div></div></div><div class="lab">2. ISOTIPO<small>Foto de perfil, favicon, sello</small></div></div>
 <div class="it"><div class="dim"><div class="h"><span>120 cm</span></div><div class="v"><span>40 cm</span></div><div id="led"><div class="disc">{rings(p)}<div class="w">{W(p)}</div></div><div class="tx">LOBOS<br>VISIONARIOS<span>LA MANADA · IA</span></div>
  <div class="bolt" style="left:22px;top:22px"></div><div class="bolt" style="right:22px;top:22px"></div><div class="bolt" style="left:22px;bottom:22px"></div><div class="bolt" style="right:22px;bottom:22px"></div></div></div><div class="lab">3. RÓTULO LUMINOSO LED<small>Letras corpóreas retroiluminadas · para estudio o eventos</small></div></div>
</div>
<div class="row" style="margin-top:110px">
 <div class="it"><div style="display:flex;gap:40px"><div class="dim"><div class="h"><span>85,6 mm</span></div><div class="v"><span>54 mm</span></div><div class="card" id="cf"><div class="w">{W(p)}</div><div class="nm">LA MANADA<span>LOBOS VISIONARIOS IA</span></div><div class="chip"></div><div class="bar"><span>ACCESO EXCLUSIVO</span><span style="color:{p['A2']}">VIP</span></div></div></div>
 <div class="dim"><div class="h"><span>85,6 mm (reverso)</span></div><div class="card" id="cb"><div class="mag"></div><div class="sig">Firma del miembro</div><div class="no">Nº 0001</div><div class="tx"><b>Miembro de la manada.</b> Esta tarjeta da acceso a la comunidad privada, directos y materiales de Lobos Visionarios IA. Instagram: <b>@lobosvisionariosia</b></div></div></div></div>
 <div class="lab">4. TARJETA VIP<small>Tamaño tarjeta bancaria (ISO 7810) · PVC negro mate</small></div></div>
 <div class="it"><div class="dim"><div class="h"><span>14,8 cm</span></div><div class="v"><span>21 cm</span></div><div id="guide"><div class="grid"></div><div class="top">LOBOS<span>VISIONARIOS IA</span></div><div class="w">{W(p)}</div><div class="bt"><b>GUÍA DE INICIO RÁPIDO</b><i>Vende por internet con tu celular + IA</i></div><div class="tag">A5 · LA MANADA DIGITAL</div></div></div><div class="lab">5. PORTADA GUÍA A5<small>PDF descargable o impresa</small></div></div>
 <div class="it"><div class="dim"><div class="h"><span>30 × 22 × 8 cm</span></div><div id="box"><div class="c"><div class="f tp"></div><div class="f fr"><div class="w">{W(p)}</div><div class="t">LOBOS<br>VISIONARIOS<span>KIT DE BIENVENIDA</span></div><div class="ft">@LOBOSVISIONARIOSIA</div></div><div class="f sd"><div class="v">VENDE CON TU CELULAR + IA</div></div></div></div></div><div class="lab">6. PACKAGING<small>Caja de bienvenida: tarjeta VIP, guía y regalo</small></div></div>
</div><div class="row" style="margin-top:60px;border-top:2px solid #3d444a;padding-top:40px"> <div class="it" style="flex-direction:row;gap:60px;align-items:center"><div class="lab" style="margin:0 0 14px">PALETA</div><div class="sw"><div><i style="background:#0b0e10"></i>Negro<br>#0B0E10</div><div><i style="background:{p['A']}"></i>Principal<br>{p['A']}</div><div><i style="background:{p['A2']}"></i>Profundo<br>{p['A2']}</div><div><i style="background:{p['ACC']}"></i>Acento<br>{p['ACC']}</div></div><div class="lab" style="margin:0">TIPOGRAFÍA<small style="text-align:left">Montserrat Black / ExtraBold</small></div></div>
</div></div></body></html>'''
    open(f'kit-{name}.html','w').write(html)
PAL['real']=dict(PAL['azul'],real=True)
for nm in PAL: build(nm)
