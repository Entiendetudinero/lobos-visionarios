#!/usr/bin/env python3
"""Música que cambia con el vídeo: cada escena con "musica": "lofi" abre una parte nueva. "mudo": true baja la música en esa escena.
Uso: python3 musica-partes.py tiempos.json salida.wav estilo_por_defecto"""
import json, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np, soundfile as sf
d = json.load(open(sys.argv[1])); SR, X, P = 44100, 1.6, []
for e in d["escenas"]:
    if e.get("musica") or not P: P.append([e["t0"], e.get("musica", sys.argv[3])])
fin = [p[0] for p in P[1:]] + [d["tot"]]; T = Path(tempfile.mkdtemp())
def hace(i):
    subprocess.run([sys.executable, str(Path(__file__).resolve().parent.parent / "voz-musica/musica-estilos.py"), str(fin[i] - P[i][0] + X + .2), str(T / f"{i}.wav"), P[i][1], str(7 + i * 5)], check=True, stdout=subprocess.DEVNULL)
    return sf.read(T / f"{i}.wav", always_2d=True)[0]
out = np.zeros((int(d["tot"] * SR) + SR, 2))
for i, a in enumerate(ThreadPoolExecutor(3).map(hace, range(len(P)))):
    if a.shape[1] == 1: a = np.repeat(a, 2, 1)
    a = a[:int((fin[i] - P[i][0] + X) * SR)]; a = a * (.1 / (np.sqrt((a ** 2).mean()) + 1e-9)); n = int(X * SR)
    a[:n] *= np.linspace(0 if i else .3, 1, n)[:, None]; a[-n:] *= np.linspace(1, 0, n)[:, None]
    j = int(P[i][0] * SR); a = a[:len(out) - j]; out[j:j + len(a)] += a
for e in d["escenas"]:
    if e.get("mudo"):  # true: silencio hasta la primera frase; "todo": toda la escena sin música
        a, b, r = int(e["t0"] * SR), int((e["t1"] if e["mudo"] == "todo" else e["frases"][0]["t"]) * SR), SR // 2; r = min(r, (b - a) // 2); g = np.ones(b - a); g[:] = .12; g[:r] = np.linspace(1, .12, r); g[-r:] = np.linspace(.12, 1, r); out[a:b] *= g[:, None]
out *= .9 / np.abs(out).max(); sf.write(sys.argv[2], out[:int(d["tot"] * SR)], SR); print([p[1] for p in P])
