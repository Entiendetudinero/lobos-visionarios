#!/usr/bin/env python3
"""Muestras de timbre para voz-viva.py. «lobo» es la voz grave del lobo mentor de la serie «El toque».
Uso: python3 voz-lobo.py muestras            -> ~/.cache/voz-viva/ref-em_alex.wav y ref-lobo.wav
     python3 voz-lobo.py oscurecer guion.json -> baja el tono de las frases [lobo] ya generadas (una sola vez por frase)"""
import hashlib, json, re, subprocess, sys
from pathlib import Path
import soundfile as sf
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "voz-musica"))
C = Path.home() / ".cache/voz-viva"; C.mkdir(parents=True, exist_ok=True)
def grave(a, b, z): subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(a), "-af", f"asetrate=24000*{z},aresample=24000,atempo={1 / z * .95:.4f},bass=g=3:f=130,equalizer=f=2600:t=q:w=1.2:g=7", str(b)], check=True)
if sys.argv[1] == "muestras":
    import voz as V
    k = V.modelo(); T = "Escúchame bien, porque solo voy a contarlo una vez. Lo que buscas no está lejos: está en tus manos, y siempre lo ha estado. ¿Y sabes qué es lo mejor? Que nadie te lo puede quitar."
    for v, n in (("em_alex", "ref-em_alex.wav"), ("em_santa", "_santa.wav")):
        a, sr = V.decir(k, T, v, .95, tono="normal"); sf.write(C / n, a, sr)
    grave(C / "_santa.wav", C / "ref-lobo.wav", .86)
else:
    for e in json.load(open(sys.argv[2])):
        for fr in e["frases"]:
            if "[lobo]" not in fr: continue
            m = re.match(r"\{(\w+)\}", fr); tono = m.group(1) if m else e.get("tono", "normal"); t = re.sub(r"\{\w+\}|\[lobo\]", "", fr).strip()
            f = C / (hashlib.md5(f"lobo|{tono}|{t}".encode()).hexdigest() + ".wav"); marca = f.with_suffix(".grave")
            if f.exists() and not marca.exists(): grave(f, C / "_g.wav", .84); (C / "_g.wav").replace(f); marca.touch(); print(t)
