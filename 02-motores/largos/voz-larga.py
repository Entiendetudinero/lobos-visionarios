#!/usr/bin/env python3
"""Voz de un vídeo largo, frase a frase, con tiempos exactos para subtítulos.
Uso: python3 voz-larga.py guiones/x.json salida/   -> voz.wav, tiempos.json y subtitulos.srt (para subir a YouTube)
Guion: [{"escena": "ciudad", "tono": "intriga", "cola": 1.0, "clip": "carpeta" (opcional), "frases": ["...", "{golpe}..."]}]"""
import hashlib, json, re, sys
from pathlib import Path
import numpy as np, soundfile as sf
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "voz-musica"))
import voz as V

guion, sal = json.load(open(sys.argv[1])), Path(sys.argv[2]); sal.mkdir(parents=True, exist_ok=True)
VOZ = sys.argv[3] if len(sys.argv) > 3 else "em_alex"
CACHE = Path.home() / ".cache/voz-larga"; CACHE.mkdir(parents=True, exist_ok=True)
# Palabras inglesas escritas como suenan (los subtítulos conservan la forma original)
SUENA = {"YouTube": "yutúb", "Instagram": "ínstagram", "Facebook": "féisbuk", "TikTok": "tíktok", "WhatsApp": "guásap", "Shorts": "chorts", "Short": "chort", "reels": "rils", "reel": "ril", "online": "onláin", "prompt": "prómt", "prompts": "prómts", "ChatGPT": "chat yipití", "Gemini": "yémini", "Google": "gúguel", "NotebookLM": "Notebook ele eme"}
suena = lambda s: re.sub(r"\w+", lambda m: SUENA.get(m.group(0), m.group(0)), s)
NIVEL = {"intriga": .72, "calma": .8, "golpe": 1.18, "alerta": 1.15, "ilusion": 1.08}  # el volumen también cuenta la historia
def sala(a, mezcla):  # eco de sala corto: da peso a las frases clave
    n = int(.9 * SR); ir = np.random.default_rng(3).standard_normal(n) * np.exp(-np.arange(n) / SR * 6.5); ir /= np.sqrt((ir ** 2).sum())
    b = np.concatenate([a, np.zeros(int(.35 * SR))]); w = np.fft.irfft(np.fft.rfft(b, len(b) + n) * np.fft.rfft(ir, len(b) + n))[:len(b)]
    w[-2400:] *= np.linspace(1, 0, 2400); return b + w * mezcla
k, SR, t, pista, esc, subs = None, 24000, 0.0, [], [], []
def silencio(s):
    global t
    n = int(s * SR); pista.append(np.zeros(n)); t += n / SR
for e in guion:
    t0 = t; silencio(e.get("entrada", .5)); frases = []
    for fr in e["frases"]:
        m = re.match(r"\{(\w+)\}", fr); tono = m.group(1) if m else e.get("tono", "normal"); txt = re.sub(r"\{\w+\}", "", fr).strip()
        otra = re.match(r"\[(\w+)\]", txt); voz = otra.group(1) if otra else VOZ; txt = re.sub(r"^\[\w+\]\s*", "", txt)  # "[ef_dora] ..." = segunda voz
        vel = e.get("vel", .97); f = CACHE / (hashlib.md5(f"{voz}|{vel}|{tono}|{suena(txt)}".encode()).hexdigest() + ".npy")  # solo se genera lo que cambia
        viva = Path.home() / ".cache/voz-viva" / (hashlib.md5(f"{voz}|{tono}|{txt}".encode()).hexdigest() + ".wav")  # toma con más emoción (voz-viva.py), si existe
        if viva.exists():
            a, sr = sf.read(viva); assert sr == SR; a = a / (np.sqrt(np.mean(a ** 2)) + 1e-9) * .1 * NIVEL.get(tono, 1)
            if tono in ("golpe", "intriga"): a = sala(a, .22 if tono == "golpe" else .12)
        elif f.exists(): a = np.load(f)
        else:
            k = k or V.modelo(); a, SR = V.decir(k, suena(txt), voz, vel, tono=tono); np.save(f, a)
        a = a * e.get("vol", 1)  # para una voz que queda tapada en la mezcla
        frases.append({"t": round(t, 3), "d": round(len(a) / SR, 3), "txt": txt, **({"v": voz} if otra else {})}); pista.append(a); t += len(a) / SR
        silencio(.42 * V.TONOS[tono][3])
    silencio(e.get("cola", .5))
    esc.append({**{c: v for c, v in e.items() if c != "frases"}, "t0": round(t0, 3), "t1": round(t, 3), "frases": frases}); subs += frases
w = np.concatenate(pista); w *= .9 / np.abs(w).max()
h = SR // 30; env = np.sqrt([np.mean(w[i:i + h] ** 2) for i in range(0, len(w), h)]); env /= env.max()
for e in esc:  # volumen de la voz a 30 fps, para las escenas que se mueven con ella
    if e.get("escena") in ("negro", "onda"): e["env"] = [round(float(q), 2) for q in env[round(e["t0"] * 30):round(e["t1"] * 30) + 1]]
sf.write(sal / "voz.wav", w, SR)
json.dump({"tot": round(t, 3), "escenas": esc}, open(sal / "tiempos.json", "w"), ensure_ascii=False, indent=1)
f = lambda s: "%02d:%02d:%02d,%03d" % (s // 3600, s // 60 % 60, s % 60, s * 1000 % 1000)
(sal / "subtitulos.srt").write_text("\n".join(f"{i}\n{f(s['t'])} --> {f(s['t'] + s['d'])}\n{s['txt']}\n" for i, s in enumerate(subs, 1)), encoding="utf-8")
print(f"{t:.1f} s, {len(subs)} frases")
