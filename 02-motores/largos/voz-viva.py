#!/usr/bin/env python3
"""Voces con más emoción para los guiones: genera cada frase con Chatterbox (gratis, CPU) copiando el timbre de la voz de Kokoro que ya usamos.
Uso (entorno con chatterbox-tts, "setuptools<81" y faster-whisper): python voz-viva.py guion.json [guion2.json ...]
Deja cada frase en ~/.cache/voz-viva; voz-larga.py la usa sola si existe. Whisper escucha cada toma y se queda con la que dice bien el texto."""
import difflib, hashlib, json, re, sys, time, unicodedata
from pathlib import Path
import numpy as np, soundfile as sf, torch
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
from faster_whisper import WhisperModel
C = Path.home() / ".cache/voz-viva"; C.mkdir(parents=True, exist_ok=True)
# tono: (emoción, apego al ritmo de la muestra, temperatura)
TONO = {"normal": (.55, .4, .75), "intriga": (.6, .3, .75), "alerta": (.95, .35, .85), "ilusion": (.85, .4, .8), "calma": (.4, .4, .7), "golpe": (.8, .25, .8), "cercano": (.65, .45, .8)}
SUENA = {"YouTube": "Yutúb", "Instagram": "Ínstagram", "NotebookLM": "Nóutbuk ele eme", "Notebook": "Nóutbuk", "Gemini": "Yéminai", "Dropshipping": "Dropshípin", "prompt": "prómt", "like": "laik", "PDF": "pe de efe"}
norm = lambda s: re.sub(r"[^a-z ]", "", unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode())
m = ChatterboxMultilingualTTS.from_pretrained(device="cpu"); W = WhisperModel("small", device="cpu", compute_type="int8")
for g in sys.argv[1:]:
    for e in json.load(open(g)):
        for fr in e["frases"]:
            q = re.match(r"\{(\w+)\}", fr); tono = q.group(1) if q else e.get("tono", "normal"); t = re.sub(r"\{\w+\}", "", fr).strip()
            v = re.match(r"\[(\w+)\]", t); voz = v.group(1) if v else "em_alex"; t = re.sub(r"^\[\w+\]\s*", "", t)
            f = C / (hashlib.md5(f"{voz}|{tono}|{t}".encode()).hexdigest() + ".wav")
            if f.exists(): continue
            h = re.sub(r"\w+", lambda x: SUENA.get(x.group(0), x.group(0)), t); ex, cfg, tp = TONO[tono]; mejor = None; t0 = time.time()
            for sd in (7, 21, 33, 45):
                torch.manual_seed(sd); a = m.generate(h, language_id="es", audio_prompt_path=str(C / f"ref-{voz}.wav"), exaggeration=ex, cfg_weight=cfg, temperature=tp)[0].numpy()
                sf.write("/tmp/_vv.wav", a, m.sr); s = list(W.transcribe("/tmp/_vv.wav", language="es", word_timestamps=True)[0]); oido = " ".join(x.text for x in s)
                r = difflib.SequenceMatcher(None, norm(oido).split(), norm(h).split()).ratio(); fin = max([w.end for x in s for w in x.words] or [len(a) / m.sr])
                if mejor is None or r > mejor[0]: mejor = (r, a[:int((fin + .22) * m.sr)], oido)
                if r > .82: break
            a = mejor[1]; on = np.abs(a) > .01; a = a[np.argmax(on):]; n = int(.03 * m.sr); a = a.copy(); a[-n:] *= np.linspace(1, 0, n)
            sf.write(f, a, m.sr); print(f"{mejor[0]:.2f} {len(a)/m.sr:.1f}s {time.time()-t0:.0f}s [{tono}] {t} => {mejor[2]}", flush=True)
print("FIN")
