#!/usr/bin/env python3
"""¿La voz pone el acento donde toca? Compara, con un reconocedor de letras en español, cuánto encaja el audio con «empezó» y con «empezo».
Whisper no sirve para esto: corrige por contexto. Lo usa voz-viva.py en cada toma.
A mano (mismo entorno que voz-viva.py): python acentos.py audio.wav "Texto tal como se dice"   -> palabras dudosas
Medido el 28 dic 2026 con 12 frases dichas bien y mal a propósito: descubre 10 de 12 fallos (se le escapan «vendio» y «publico») y duda de 1 de 12 correctas."""
import re, sys, unicodedata
import numpy as np, soundfile as sf, torch, torchaudio
from scipy.signal import resample_poly
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
NOMBRE = "jonatasgrosman/wav2vec2-large-xlsr-53-spanish"
MINIMO = 2.5  # aguda con tilde («empezó»): cuánto más debe encajar bien dicha que sin tilde
FLOJA = -5.0  # el resto («móvil», «hablo»): la medida es menos fina y solo se avisa si es muy claro
_m = {}
def _modelo():
    if not _m:
        p = Wav2Vec2Processor.from_pretrained(NOMBRE); _m.update(p=p, m=Wav2Vec2ForCTC.from_pretrained(NOMBRE).eval(), v=p.tokenizer.get_vocab(), b=p.tokenizer.pad_token_id)
    return _m
limpia = lambda t: re.sub(r"\s+", " ", re.sub(r"[^a-záéíóúüñ ]", " ", unicodedata.normalize("NFC", t.lower()))).strip()
SIN = str.maketrans("áéíóú", "aeiou"); CON = dict(zip("aeo", "áéó"))
def notas(audio, sr, texto):
    """[(palabra, variante mal dicha, nota)]: cuanto más alta la nota, más claro que suena bien."""
    M = _modelo(); a = resample_poly(audio, 16000, sr) if sr != 16000 else audio
    on = np.flatnonzero(np.abs(a) > .01)
    if len(on): a = np.concatenate([np.zeros(6400), a[on[0]:on[-1] + 1], np.zeros(6400)])  # sin 0,4 s de silencio a cada lado, la nota de las palabras del borde baila
    with torch.inference_mode(): l = M["m"](M["p"](np.asarray(a, dtype=np.float32), sampling_rate=16000, return_tensors="pt").input_values).logits.log_softmax(-1)
    def encaja(ps): return float(torchaudio.functional.forced_align(l, torch.tensor([[M["v"].get("|" if c == " " else c, M["v"]["<unk>"]) for c in " ".join(ps)]]), blank=M["b"])[1].sum())
    ps = limpia(texto).split(); sal = []
    if not ps or l.shape[1] < len(" ".join(ps)): return sal
    base = encaja(ps)
    for i, w in enumerate(ps):
        if len(re.findall("[aeiouáéíóú]", w)) < 2 or w in ("qué", "quién"): continue  # una sola sílaba: no hay acento que mover
        if re.search("[áéíóú]", w): mal = w.translate(SIN)
        elif w[-1] in CON and len(re.findall("[aeiou]+", w)) > 1: mal = w[:-1] + CON[w[-1]]
        else: continue
        sal.append((w, mal, round(base - encaja(ps[:i] + [mal] + ps[i + 1:]), 1)))
    return sal
def dudosas(audio, sr, texto):
    return [(w, n) for w, mal, n in notas(audio, sr, texto) if n < (MINIMO if re.search("[áéíóú][ns]?$", w) else FLOJA)]
if __name__ == "__main__":
    a, sr = sf.read(sys.argv[1]); a = a.mean(1) if a.ndim > 1 else a
    for w, mal, n in notas(a, sr, sys.argv[2]): print(f"{n:6.1f}  {w}  (mal: {mal})")
    print("DUDOSAS:", dudosas(a, sr, sys.argv[2]) or "ninguna")
