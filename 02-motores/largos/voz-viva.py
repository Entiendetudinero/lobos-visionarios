#!/usr/bin/env python3
"""Voces con más emoción para los guiones: genera cada frase con Chatterbox (gratis, CPU) copiando el timbre de la voz de Kokoro que ya usamos.
Uso (entorno con chatterbox-tts, "setuptools<81" y faster-whisper): python voz-viva.py guion.json [guion2.json ...]
Deja cada frase en ~/.cache/voz-viva; voz-larga.py la usa sola si existe. Whisper escucha cada toma y se queda con la que dice bien el texto;
acentos.py comprueba además que el acento cae donde toca («empezó», no «empezo»). Las frases ya guardadas también se revisan, una vez, y se repiten si fallan."""
import difflib, hashlib, json, os, re, sys, time, unicodedata
from pathlib import Path
import numpy as np, soundfile as sf, torch
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
from faster_whisper import WhisperModel
sys.path.insert(0, str(Path(__file__).resolve().parent))
from acentos import dudosas
C = Path.home() / ".cache/voz-viva"; C.mkdir(parents=True, exist_ok=True)
# tono: (emoción, apego al ritmo de la muestra, temperatura)
TONO = {"normal": (.55, .4, .75), "intriga": (.6, .3, .75), "alerta": (.95, .35, .85), "ilusion": (.85, .4, .8), "calma": (.4, .4, .7), "golpe": (.8, .25, .8), "cercano": (.65, .45, .8)}
SUENA = {"YouTube": "Yutúb", "Instagram": "Ínstagram", "NotebookLM": "Nóutbuk ele eme", "Notebook": "Nóutbuk", "Gemini": "Yéminai", "Dropshipping": "Dropshípin", "prompt": "prómt", "like": "laik", "WhatsApp": "Guásap", "Google": "Gúguel", "Flow": "Flóu", "Business": "Bísnes", "spam": "espam", "PDF": "pe de efe", "QR": "cu erre"}
SEMILLAS = [int(x) for x in os.environ.get("SEMILLAS", "7,21,33,45,58,71").split(",")]; MINIMO = float(os.environ.get("MINIMO", ".9"))  # para repetir una frase: borrar su wav y cambiar las semillas
PROPIAS = {x for v in SUENA.values() for x in v.lower().split()}  # palabras inglesas escritas como suenan: el reconocedor no las conoce
acentos = lambda *a: [d for d in dudosas(*a) if d[0] not in PROPIAS]
TMP = f"/tmp/_vv{os.getpid()}.wav"
from num2words import num2words
norm = lambda s: re.sub(r"[^a-z ]", "", unicodedata.normalize("NFD", re.sub(r"\d+", lambda n: num2words(int(n.group()), lang="es"), s.lower())).encode("ascii", "ignore").decode())
m = ChatterboxMultilingualTTS.from_pretrained(device="cpu"); W = WhisperModel("small", device="cpu", compute_type="int8")
for g in sys.argv[1:]:
    for e in json.load(open(g)):
        for fr in e["frases"]:
            q = re.match(r"\{(\w+)\}", fr); tono = q.group(1) if q else e.get("tono", "normal"); t = re.sub(r"\{\w+\}", "", fr).strip()
            v = re.match(r"\[(\w+)\]", t); voz = v.group(1) if v else "em_alex"; t = re.sub(r"^\[\w+\]\s*", "", t)
            f = C / (hashlib.md5(f"{voz}|{tono}|{t}".encode()).hexdigest() + ".wav")
            h = re.sub(r"\w+", lambda x: SUENA.get(x.group(0), x.group(0)), t); visto = f.with_suffix(".acentos")
            if f.exists():
                if visto.exists(): continue
                malas = acentos(*sf.read(f), h)
                if not malas: visto.touch(); continue
                print(f"REPITO por el acento de {malas}: {t}", flush=True)
            ex, cfg, tp = TONO[tono]; mejor = None; t0 = time.time()
            for sd in SEMILLAS:  # las frases de una sola sílaba («No.») rompen el modelo: unirlas a la siguiente en el guion
                torch.manual_seed(sd); a = m.generate(h, language_id="es", audio_prompt_path=str(C / f"ref-{voz}.wav"), exaggeration=ex, cfg_weight=cfg, temperature=tp)[0].numpy()
                sf.write(TMP, np.concatenate([a, np.zeros(m.sr)]), m.sr);  # el silencio evita que Whisper falle con frases de una palabra
                s = list(W.transcribe(TMP, language="es", word_timestamps=True)[0]); oido = " ".join(x.text for x in s)
                r = max(difflib.SequenceMatcher(None, norm(oido).replace(" ", ""), norm(x).replace(" ", "")).ratio() for x in (h, t)); ws = [w for x in s for w in x.words]
                fin = max([w.end for w in ws] or [len(a) / m.sr]); ult = [norm(x).split()[-1] for x in (h, t)]  # a veces añade palabras sueltas al final: se corta tras la última palabra del guion
                for i in range(len(ws) - 1, 0, -1):
                    if i >= len(ws) - 5 and max(difflib.SequenceMatcher(None, norm(ws[i].word).strip(), u).ratio() for u in ult) > .75:
                        if i < len(ws) - 1: fin = min(ws[i].end, ws[i + 1].start - .15); oido = "".join(w.word for w in ws[:i + 1])
                        break
                toma = a[:int((fin + .22) * m.sr)]; malas = acentos(toma, m.sr, h); nota = (r > MINIMO, -len(malas), r)
                if mejor is None or nota > mejor[0]: mejor = (nota, toma, oido, malas)
                if r > MINIMO and not malas: break
            r, malas = mejor[0][2], mejor[3]; visto.touch()
            if malas: print(f"⚠️ ACENTO DUDOSO, escuchar: {malas} en «{t}» (probar otras SEMILLAS o cambiar la palabra)", flush=True)
            a = mejor[1]; on = np.abs(a) > .01; a = a[np.argmax(on):]; n = int(.03 * m.sr); a = a.copy(); a[-n:] *= np.linspace(1, 0, n)
            sf.write(f, a, m.sr); print(f"{r:.2f} {len(a)/m.sr:.1f}s {time.time()-t0:.0f}s [{tono}] {t} => {mejor[2]}", flush=True)
print("FIN")
