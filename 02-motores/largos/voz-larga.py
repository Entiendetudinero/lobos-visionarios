#!/usr/bin/env python3
"""Voz de un vídeo largo, frase a frase, con tiempos exactos para subtítulos.
Uso: python3 voz-larga.py guiones/x.json salida/   -> voz.wav, tiempos.json y subtitulos.srt (para subir a YouTube)
Guion: [{"escena": "ciudad", "tono": "intriga", "cola": 1.0, "clip": "carpeta" (opcional), "frases": ["...", "{golpe}..."]}]"""
import json, re, sys
from pathlib import Path
import numpy as np, soundfile as sf
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "voz-musica"))
import voz as V

guion, sal = json.load(open(sys.argv[1])), Path(sys.argv[2]); sal.mkdir(parents=True, exist_ok=True)
VOZ = sys.argv[3] if len(sys.argv) > 3 else "em_alex"
k, SR, t, pista, esc, subs = V.modelo(), 24000, 0.0, [], [], []
def silencio(s):
    global t
    n = int(s * SR); pista.append(np.zeros(n)); t += n / SR
for e in guion:
    t0 = t; silencio(e.get("entrada", .5)); frases = []
    for fr in e["frases"]:
        m = re.match(r"\{(\w+)\}", fr); tono = m.group(1) if m else e.get("tono", "normal"); txt = re.sub(r"\{\w+\}", "", fr).strip()
        a, SR = V.decir(k, txt, VOZ, e.get("vel", .97), tono=tono)
        frases.append({"t": round(t, 3), "d": round(len(a) / SR, 3), "txt": txt}); pista.append(a); t += len(a) / SR
        silencio(.42 * V.TONOS[tono][3])
    silencio(e.get("cola", .5))
    esc.append({**{c: v for c, v in e.items() if c != "frases"}, "t0": round(t0, 3), "t1": round(t, 3), "frases": frases}); subs += frases
w = np.concatenate(pista); w *= .9 / np.abs(w).max(); sf.write(sal / "voz.wav", w, SR)
json.dump({"tot": round(t, 3), "escenas": esc}, open(sal / "tiempos.json", "w"), ensure_ascii=False, indent=1)
f = lambda s: "%02d:%02d:%02d,%03d" % (s // 3600, s // 60 % 60, s % 60, s * 1000 % 1000)
(sal / "subtitulos.srt").write_text("\n".join(f"{i}\n{f(s['t'])} --> {f(s['t'] + s['d'])}\n{s['txt']}\n" for i, s in enumerate(subs, 1)), encoding="utf-8")
print(f"{t:.1f} s, {len(subs)} frases")
