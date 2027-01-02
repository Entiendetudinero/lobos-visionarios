#!/usr/bin/env python3
"""Voz de Anderson clonada con Qwen3-TTS (gratis, CPU), frase a frase, para los guiones de vídeo largo.
Uso, desde la carpeta que tiene ref.wav (con permiso de su dueño, fuera del repo) y m/Qwen3-TTS-12Hz-1.7B-Base:
  python voz-clon.py guion.json [parte total]      y después  voz-larga.py guion.json salida/ anderson
Quita el «shhh» del inicio, comprueba con Whisper que dice el texto y con acentos.py que el acento cae bien; se queda con la mejor de hasta 4 tomas."""
import difflib, hashlib, importlib.util, json, os, re, sys, time, unicodedata
from pathlib import Path
import numpy as np, soundfile as sf, torch, librosa
from num2words import num2words
from qwen_tts import Qwen3TTSModel
from faster_whisper import WhisperModel
A = Path(__file__).resolve().parent; sys.path.insert(0, str(A)); from acentos import dudosas
sp = importlib.util.spec_from_file_location("lc", A.parent / "voz-musica/limpia-clon.py"); lc = importlib.util.module_from_spec(sp); sp.loader.exec_module(lc)
sp = importlib.util.spec_from_file_location("rv", A.parent / "voz-musica/revisa-voz.py"); rv = importlib.util.module_from_spec(sp); sp.loader.exec_module(rv)
C = Path.home() / ".cache/voz-viva"; C.mkdir(parents=True, exist_ok=True); torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", "2")))
SUENA = {"ChatGPT": "Chat Yi Pi Ti", "Gemini": "Yémini", "Claude": "Clod", "YouTube": "Yutub", "Instagram": "Ínstagram", "WhatsApp": "Guásap"}
PROPIAS = {x for v in SUENA.values() for x in v.lower().split()}
SEM = [int(x) for x in os.environ.get("SEMILLAS", "7,21,33,45").split(",")]
REF = "conocimiento que yo utilicé desde la primera venta que hice, hasta cómo ha modificado hoy día el tema de agregar la inteligencia artificial, y cómo podemos automatizar todos estos procesos."
norm = lambda s: re.sub(r"[^a-z]", "", unicodedata.normalize("NFD", re.sub(r"\d+", lambda n: num2words(int(n.group()), lang="es"), s.lower())).encode("ascii", "ignore").decode())
pend = []
for e in json.load(open(sys.argv[1])):
    for fr in e["frases"]:
        q = re.match(r"\{(\w+)\}", fr); tono = q.group(1) if q else e.get("tono", "normal"); t = re.sub(r"\{\w+\}", "", fr).strip()
        f = C / (hashlib.md5(f"anderson|{tono}|{t}".encode()).hexdigest() + ".wav")
        if t[0] != "[" and (t, f) not in pend: pend.append((t, f))
if len(sys.argv) > 3: pend = pend[int(sys.argv[2])::int(sys.argv[3])]
pend = [p for p in pend if not p[1].exists()]; print(len(pend), "frases", flush=True)
m = Qwen3TTSModel.from_pretrained("m/Qwen3-TTS-12Hz-1.7B-Base", device_map="cpu", dtype=torch.bfloat16)
P = m.create_voice_clone_prompt(ref_audio="ref.wav", ref_text=REF); W = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=2)
rotas = []
for t, f in pend:
    h = re.sub(r"\w+", lambda x: SUENA.get(x.group(0), x.group(0)), t); mejor = None; t0 = time.time()
    for sd in SEM:
        torch.manual_seed(sd); w, sr = m.generate_voice_clone(text=h, language="Spanish", voice_clone_prompt=P, max_new_tokens=int(40 + len(h) * 1.6))
        a = np.asarray(w[0], dtype="float64"); a = a / (np.sqrt(np.mean(a[np.abs(a) > .01] ** 2)) + 1e-9) * .1
        sil = np.zeros(int(.3 * sr)); a = rv.quita(lc.limpia(np.concatenate([sil, a, sil]), sr, avisa=lambda *_: 0), sr)
        on = np.flatnonzero(np.abs(a) > .012); a = a[max(0, on[0] - int(.02 * sr)):on[-1] + int(.06 * sr)].copy(); n = int(.02 * sr); a[:n] *= np.linspace(0, 1, n); a[-2 * n:] *= np.linspace(1, 0, 2 * n)
        x = librosa.resample(np.concatenate([a, np.zeros(sr)]).astype("float32"), orig_sr=sr, target_sr=16000)
        oido = " ".join(z.text for z in W.transcribe(x, language="es")[0]).strip()
        r = max(difflib.SequenceMatcher(None, norm(oido), norm(z)).ratio() for z in (h, t)); malas = [d for d in dudosas(a, sr, h) if d[0] not in PROPIAS]
        ritmo = len(a) / sr / len(h); raro = ritmo > .115 and len(h) > 25  # toma arrastrada o con cola
        fallos = [f"soplo en {z[0]:.2f}" for z in rv.soplos(np.concatenate([sil, a, sil]), sr)] + [z for z in rv.palabras(a, sr, h) if "repite" in z]  # Whisper se calla las repeticiones
        nota = (not fallos, r > .95, not raro, -len(malas), r)
        if mejor is None or nota > mejor[0]: mejor = (nota, a, oido, malas, ritmo, fallos)
        if r > float(os.environ.get("EXIGE", ".95")) and not malas and not raro and not fallos: break
    if mejor[5]: rotas.append(t); print(f"⛔ NO SE GUARDA: {t} => {mejor[5]}", flush=True); continue  # nunca más un «shhh» o «un vídeo, un vídeo»
    sf.write(f, mejor[1], sr); print(f"{mejor[0][4]:.2f} {len(mejor[1])/sr:.1f}s r{mejor[4]:.3f} {time.time()-t0:.0f}s {t} => {mejor[2]}{'  ⚠️ ' + str(mejor[3]) if mejor[3] else ''}{'' if mejor[0][1] else '  ⚠️ TEXTO'}", flush=True)
print("FIN")
if rotas: sys.exit(f"{len(rotas)} frases sin toma limpia: cambia la frase o prueba con otras SEMILLAS")
