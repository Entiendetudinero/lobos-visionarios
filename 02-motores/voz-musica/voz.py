#!/usr/bin/env python3
"""
Locución gratis con Kokoro (licencia Apache 2.0, uso comercial permitido).
Lee un JSON de escenas del motor de Reels; cada escena puede tener "voz": "texto".
Genera la voz de cada escena, ajusta "dur" para que quepa y escribe:
  <salida>.json  (escenas con la duración ajustada, para render.js)
  <salida>_voz.wav (pista de voz completa, alineada con las escenas)

Uso: python3 voz.py escenas.json salida [voz] [velocidad]
Voces en español: em_alex (hombre), em_santa (hombre grave), ef_dora (mujer).
Los modelos (~350 MB) se descargan solos la primera vez en ~/.cache/kokoro.
"""
import json, sys, os, urllib.request
from pathlib import Path
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

CACHE = Path.home() / ".cache" / "kokoro"
URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
# Palabras que la voz pronuncia mejor escritas "como suenan"
FONETICA = {"ChatGPT": "Chat G P T", "NotebookLM": "Notebook L M", " IA ": " I A ", "IAs": "I As", "Canva": "Canva"}

def modelo():
    CACHE.mkdir(parents=True, exist_ok=True)
    for f in ("kokoro-v1.0.onnx", "voices-v1.0.bin"):
        if not (CACHE / f).exists():
            print("Descargando", f); urllib.request.urlretrieve(URL + f, CACHE / f)
    return Kokoro(str(CACHE / "kokoro-v1.0.onnx"), str(CACHE / "voices-v1.0.bin"))

def fonetica(t):
    t = f" {t} "
    for a, b in FONETICA.items(): t = t.replace(a, b)
    return t.strip()

def main():
    esc, salida = sys.argv[1], sys.argv[2]
    voz = sys.argv[3] if len(sys.argv) > 3 else "em_alex"
    vel = float(sys.argv[4]) if len(sys.argv) > 4 else 1.05
    k = modelo(); escenas = json.load(open(esc)); SR = 24000
    trozos = []
    for c in escenas:
        if c.get("voz"):
            a, SR = k.create(fonetica(c["voz"]), voice=voz, speed=vel, lang="es")
            a = a[np.argmax(np.abs(a) > 0.01):]  # quita silencio inicial
        else:
            a = np.zeros(1)
        entrada = 0.25  # la voz entra un poco después del corte, como un editor humano
        c["dur"] = round(max(c["dur"], entrada + len(a) / SR + 0.45), 2)
        c["v0"], c["vd"] = entrada, round(max(0.5, len(a) / SR), 2)  # para subtítulos sincronizados
        pista = np.zeros(int(c["dur"] * SR)); i = int(entrada * SR)
        pista[i:i + len(a)] = a[: len(pista) - i]
        trozos.append(pista)
    voz_wav = np.concatenate(trozos); voz_wav /= max(1e-9, np.abs(voz_wav).max()); voz_wav *= 0.9
    sf.write(salida + "_voz.wav", voz_wav, SR)
    json.dump(escenas, open(salida + ".json", "w"), ensure_ascii=False)
    print(f"{salida}: {sum(c['dur'] for c in escenas):.1f}s con voz {voz}")

if __name__ == "__main__":
    main()
