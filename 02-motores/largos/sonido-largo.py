#!/usr/bin/env python3
"""Sonido de cine para un vídeo largo con voz clonada (sin aires que suenen a «shhh»). Usa voz-musica/sonido-cine.py.
Uso: sonido-largo.py carpeta-de-trabajo salida.wav      (lee tiempos.json y voz.wav)
En el guion: "son": {"arranque", "ambiente", "energia", "fx": [["enviar", "f2+", 0.1, 0.8]]} y "musica". La energía y el ambiente siguen hasta que otra escena los cambie.
Solo: silencio antes de cada frase {golpe} o {calma}, papel al pasar el calendario, burbujas y monedas en las escenas de mesa."""
import json, subprocess, sys; from pathlib import Path
T = Path(sys.argv[1]); d = json.load(open(T / "tiempos.json")); G = json.load(open(T / "guion.json")); A = Path(__file__).resolve().parent.parent / "voz-musica"
E, en, am = [], .3, None
for i, (e, g) in enumerate(zip(d["escenas"], G)):
    s = dict(e.get("son") or {}); en = s.get("energia", en); am = s.get("ambiente", am); t0 = e["t0"]; F = [(f["t"] - t0, f["d"]) for f in e["frases"]]; fx, sil = [], []
    for f in s.get("fx", []):
        t = F[int(f[1][1:].rstrip("+"))][0] + (F[int(f[1][1:].rstrip("+"))][1] if f[1][-1] == "+" else 0) + f[2] if isinstance(f[1], str) else f[1]; fx.append([f[0], round(t, 2), f[-1]])
    for j, fr in enumerate(g["frases"]):
        if fr.startswith(("{golpe}", "{calma}")): sil.append([round(max(0, F[j][0] - (.45 if j else .25)), 2), round(F[j][0] + F[j][1], 2)])
        if fr.startswith("{golpe}"): fx.append(["golpe", round(F[j][0] + F[j][1] + .05, 2), .5])
    h = g.get("hf") or {}; q = [F[k][0] for k in h.get("en", [])]
    for k in range(1, len(q)): q[k] = max(q[k], q[k - 1] + .75) if q[k] <= q[k - 1] + .05 else q[k]
    if h.get("t") == "dia": fx += [["paso_papel", .3, 1.1], ["golpe", .8, .45]]
    if h.get("t") == "chat" and not h.get("r"): fx.append(["enviar", round(F[h.get("marca", len(F))-1][0] + F[h.get("marca", len(F))-1][1] + .15, 2), .9])
    if h.get("t") == "chat" and h.get("r"): fx.append(["aviso", max(0, round(F[h.get("rdesde", 1)][0] - .45, 2)), .7])
    if h.get("t") == "mensaje": fx += [["enviar", round(max(0, x - .1), 2), .8] for x in q]
    if h.get("t") == "cuenta": fx += [["moneda", round(x + .05, 2), .5] for x in q]
    if h.get("t") == "compara": fx.append(["paso_papel", round(q[1] - .3, 2), .9])
    if h.get("t") == "lista": fx += [["paso_plato", round(x + .6, 2), .5] for x in q]
    E.append({"tipo": "escena", "dur": e["t1"] - t0, "voz": " ".join(f["txt"] for f in e["frases"]), **({"musica": e["musica"]} if e.get("musica") else {}),
      "sonido": {"energia": en, "fx": fx, "silencio": sil, "paso": s.get("paso", False), "firma": bool(s.get("firma")), **({"ambiente": am} if am else {}), **({"arranque": s.get("arranque", "golpe")} if not i else {})}})
json.dump(E, open(T / "sonido.json", "w"), ensure_ascii=False); json.dump({"tot": d["tot"], "ev": []}, open(T / "ev.json", "w"))
subprocess.run([sys.executable, str(A / "sonido-cine.py"), str(T / "sonido.json"), str(T / "voz.wav"), str(T / "ev.json"), sys.argv[2]], check=True)
