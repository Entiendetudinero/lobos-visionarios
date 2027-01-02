#!/usr/bin/env python3
"""Control de la voz ANTES de mezclar: soplos («shhh») delante de las frases y palabras repetidas, que sobran o que faltan.
Uso: revisa-voz.py voz.wav ["guion completo" | guion.txt]      sale con error (1) si hay algún fallo
     revisa-voz.py voz.wav --quita limpia.wav                          calla los soplos sin mover los tiempos (las palabras no se arreglan: otra toma)
Hay que pasarle la voz sola: con música debajo no se puede comprobar. Sin guion solo busca soplos y repeticiones.
Por qué: el clon de voz dijo «publicó un vídeo, un vídeo en Instagram» y llegó a Anderson (2 ene 2027)."""
import difflib, re, sys, unicodedata
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt, resample_poly

def soplos(a, s):
    """[(inicio, fin, dB respecto a la voz)] de cada ruido suelto antes de que empiece una frase."""
    a = np.asarray(a, float); a = a if a.ndim == 1 else a.mean(1)
    if s != 24000: a = resample_poly(a, 24000, s); s = 24000
    n = s // 100; N = len(a) // n
    nivel = lambda x: 10 * np.log10((x[:N * n].reshape(N, n) ** 2).mean(1) + 1e-12)
    voz = nivel(sosfiltfilt(butter(4, [90, 1000], "band", fs=s, output="sos"), a)); todo = nivel(a)
    ref = np.percentile(todo, 85)                       # volumen normal al hablar
    g = resample_poly(np.pad(a, 480), 1, 3); tono = np.zeros(N)           # una vocal tiene tono (se repite 70-350 veces por segundo); un soplo, no
    for i in np.flatnonzero(voz > ref - 20):
        w = g[i * 80:i * 80 + 400]; w = w - w.mean(); c = np.correlate(w, w, "full")[len(w) - 1:]; tono[i] = c[23:115].max() / (c[0] + 1e-9) if len(w) == 400 else 0
    v = (voz > ref - 20) & (tono > .45)
    alto = todo > ref - 26; islas, i = [], 0            # trozos de sonido separados por al menos 0,05 s de silencio
    while i < N:
        if alto[i]:
            j = i
            while j < N and alto[j:j + 5].any(): j += 1
            islas.append((i, j)); i = j
        else: i += 1
    sal, habla = [], -99
    for i, j in islas:
        t = [k for k in range(j - i - 5) if v[i + k:i + k + 6].all()]   # 0,06 s seguidos con tono: ya es una vocal
        if not t:                                       # ruido suelto, sin voz
            if j - i >= 4 and i - habla > 12: sal.append((i / 100, j / 100, round(float(max(todo[i:j]) - ref))))
            continue
        # pegado a la voz: la consonante inicial (s, f, ch...) dura menos de 0,25 s; más largo es una respiración
        if t[0] > 25 and i - habla > 12: sal.append((i / 100, (i + t[0] - 12) / 100, round(float(max(todo[i:i + t[0] - 12]) - ref))))
        habla = j
    return sal

def quita(a, s):
    """Calla cada soplo, con entrada y salida suaves."""
    b = np.array(a, float); r = int(.012 * s)
    for _ in range(3):
        z = soplos(b, s)
        for x, y, _d in z:
            i, j = max(0, int((x - .03) * s)), min(len(b), int((y + .03) * s)); g = np.zeros(j - i); k = min(r, (j - i) // 2)
            if i: g[:k] = np.linspace(1, 0, k)
            g[-k:] = np.linspace(0, 1, k); b[i:j] = (b[i:j].T * g).T
        if not z: break
    return b

NOMBRE = "jonatasgrosman/wav2vec2-large-xlsr-53-spanish"; _m = {}
def oido(a, s):
    """Lo que se oye, letra a letra. Whisper no vale: arregla la frase y se calla las repeticiones."""
    import torch; from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
    if not _m: _m.update(p=Wav2Vec2Processor.from_pretrained(NOMBRE), m=Wav2Vec2ForCTC.from_pretrained(NOMBRE).eval())
    a = np.asarray(a, float); a = a if a.ndim == 1 else a.mean(1); a = resample_poly(a, 16000, s) if s != 16000 else a
    R = np.array([np.sqrt((a[i:i + 320] ** 2).mean()) for i in range(0, len(a), 320)]); cor, ini = [], 0  # trozos de unos 12 s cortados en pausas
    while (len(R) - ini) > 750: k = ini + 350 + int(np.argmin(np.convolve(R[ini + 350:ini + 750], np.ones(9), "same"))); cor.append((ini, k)); ini = k
    cor.append((ini, len(R))); pal = []
    for x, y in cor:
        t = np.concatenate([np.zeros(6400), a[x * 320:y * 320], np.zeros(6400)])
        with torch.inference_mode(): l = _m["m"](_m["p"](t.astype("float32"), sampling_rate=16000, return_tensors="pt").input_values).logits[0]
        o = _m["p"].tokenizer.decode(l.argmax(-1).tolist(), output_word_offsets=True)
        pal += [(w["word"], x / 50 + w["start_offset"] * .02 - .4) for w in o.word_offsets]
    return pal
def llano(t):
    from num2words import num2words
    t = re.sub(r"\d+", lambda n: num2words(int(n.group()), lang="es"), t.lower()); return re.sub(r"[^a-z ]", " ", unicodedata.normalize("NFD", t.replace("ñ", "ny")).encode("ascii", "ignore").decode()).split()
igual = lambda x, y: difflib.SequenceMatcher(None, x, y).ratio() > .85
def palabras(a, s, guion=None):
    """Avisos de palabras: repeticiones, y con guion también lo que sobra o falta."""
    P = [(llano(w), t) for w, t in oido(a, s)]; P = [(x, t) for w, t in P for x in w]; W = [w for w, _ in P]; av = []
    G = llano(guion) if guion else None; g = "".join(G) if G else ""
    for k in (4, 3, 2, 1):                              # mismo grupo de palabras dos veces seguidas
        for i in range(len(W) - 2 * k + 1):
            x, y = "".join(W[i:i + k]), "".join(W[i + k:i + 2 * k])
            if len(x) >= 4 and igual(x, y):
                if G and any(igual("".join(G[j:j + k]), x) and igual("".join(G[j + k:j + 2 * k]), y) for j in range(len(G) - 2 * k + 1)): continue  # el guion lo repite a propósito
                av.append(f"{P[i][1]:.2f} s: repite «{' '.join(W[i:i + k])}»")
    L = "".join(W); D = [t for w, t in P for _ in w]; i = 0  # y por letras: «un videun video»
    while i < len(L) - 12:
        k = next((k for k in range(min(40, (len(L) - i) // 2), 5, -1) if difflib.SequenceMatcher(None, L[i:i + k], L[i + k:i + 2 * k]).ratio() > .88), 0)
        if k and not (G and any(difflib.SequenceMatcher(None, L[i:i + 2 * k], g[j:j + 2 * k]).ratio() > .9 for j in range(len(g) - 2 * k + 1))): av.append(f"{D[i]:.2f} s: repite «{L[i:i + 2 * k]}»"); i += 2 * k
        else: i += 1
    if G:                                               # por letras, para no discutir dónde corta cada palabra
        o = "".join(W); donde = [t for w, t in P for _ in w]
        for op, i, j, u, v in difflib.SequenceMatcher(None, g, o, autojunk=False).get_opcodes():
            if (v - u) - (j - i) >= 5: av.append(f"{donde[min(u, len(donde) - 1)]:.2f} s: sobra algo, se oye «{o[max(0, u - 6):v + 6]}»")
            if (j - i) - (v - u) >= 5: av.append(f"{donde[min(u, len(donde) - 1)]:.2f} s: falta «{g[i:j]}»")
    return av
def revisa(a, s, guion=None):
    return [f"{x:.2f}-{y:.2f} s: soplo («shhh») antes de la frase, {d} dB" for x, y, d in soplos(a, s)] + palabras(a, s, guion)
if __name__ == "__main__":
    a, s = sf.read(sys.argv[1])
    if "--quita" in sys.argv: b = quita(a, s); sf.write(sys.argv[3], b, s); q = soplos(b, s); print("quedan soplos:", q or "ninguno"); sys.exit(bool(q))
    g = sys.argv[2] if len(sys.argv) > 2 else None
    if g and g.endswith(".txt"): g = open(g, encoding="utf-8").read()
    f = revisa(a, s, g); print("\n".join(f) if f else "VOZ LIMPIA: sin soplos ni palabras repetidas" + (", y dice el guion" if g else "")); sys.exit(bool(f))
