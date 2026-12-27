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
FONETICA = {"ChatGPT": "Chat G P T", " IA ": " I A ", "IAs": "I As", "Canva": "Canva"}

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

# Pausas como las haría un locutor humano (segundos tras cada signo)
PAUSAS = {",": 0.16, ";": 0.28, ":": 0.30, ".": 0.42, "?": 0.48, "!": 0.42, "…": 0.65, "|": 0.55}

def trozos_frase(t):
    """Corta el texto en frases por la puntuación fuerte, conservando el signo, para leer cada frase con su entonación
    y meter pausas reales. '|' fuerza una pausa dramática sin signo visible. Las comas se quedan dentro de la frase
    (Kokoro las respira) y además alargan un poco la pausa."""
    import re
    partes = re.findall(r"[^.?!…;:|]+[.?!…;:|]*", t)
    return [p.strip() for p in partes if p.strip(" |")]

# Tonos de locutor: {tono} dentro de "voz" cambia la forma de hablar desde ahí (o "tono" en la escena).
# (velocidad, semitonos, volumen, pausas): intriga = más lento, grave, más bajo y con silencios largos.
TONOS = {"normal": (1, 0, 1, 1), "intriga": (.86, -1.6, .78, 1.7), "alerta": (1.1, .8, 1, .7),
         "ilusion": (1.05, 1.3, 1, .9), "calma": (.94, -.7, .88, 1.25), "golpe": (.88, -1.2, 1, 2.1),
         "cercano": (.98, .4, .92, 1.1), "susurro": (.82, -.8, .62, 1.9), "epico": (.9, -2.4, 1, 1.5), "prisa": (1.18, 1.2, 1, .45)}

# Palabras inglesas con su sonido real (no "españolizadas"), en fonemas IPA. Pedido de Anderson (27 dic 2026).
FON = {"instagram": "ˈinstaɡɾam", "facebook": "fˈeisbuk", "youtube": "jutˈub", "tiktok": "tˈiktok", "reel": "rˈil", "reels": "rˈils",
       "whatsapp": "ɡwˈasap", "business": "bˈisnes", "shorts": "ʃˈoɾts", "online": "onlˈain", "chatgpt": "tʃˌat dʒˌi pi tˈi", "canva": "kˈanba", "canvas": "kˈanbas", "photoshop": "fˈotoʃop", "github": "ɡˈitxab", "gemini": "dʒˈeminai", "claude": "klˈod", "dropshipping": "dɾopʃˈipin", "notebook": "nˈoutbuk"}

def kcrear(k, txt, voz, v):
    import re
    if not any(re.sub(r"[^a-z]", "", w.lower()) in FON for w in txt.split()):
        return k.create(txt, voice=voz, speed=v, lang="es")
    out, buf = [], []
    for w in re.split(r"(\s+)", txt):
        key = re.sub(r"[^a-z]", "", w.lower())
        if key in FON:
            if "".join(buf).strip(): out.append(k.tokenizer.phonemize("".join(buf), "es"))
            buf = []; out.append(re.match(r"^\W*", w).group() + FON[key] + re.search(r"\W*$", w).group())
        else: buf.append(w)
    if "".join(buf).strip(): out.append(k.tokenizer.phonemize("".join(buf), "es"))
    return k.create(" ".join(out), voice=voz, speed=v, is_phonemes=True)

def tono_audio(k, txt, voz, v, semi, SR):
    """Cambia el tono sin cambiar la velocidad final: genera más lento/rápido y remuestrea."""
    if not semi:
        return kcrear(k, txt, voz, v)
    from scipy.signal import resample_poly
    r = 2 ** (semi / 12)
    a, SR = kcrear(k, txt, voz, v / r)
    p, q = int(round(1000 / r)), 1000
    return resample_poly(a, p, q).astype(np.float32), SR

def trozos_tono(texto, tono, voz):
    """{tono} cambia la forma de hablar y [voz] cambia de locutor desde ahí ([ef_dora], [em_santa]…; [yo] vuelve al de siempre)."""
    import re
    base = voz
    for parte in re.split(r"(\{\w+\}|\[\w+\])", texto):
        m = re.fullmatch(r"\{(\w+)\}", parte)
        if m: tono = m.group(1) if m.group(1) in TONOS else tono; continue
        m = re.fullmatch(r"\[(\w+)\]", parte)
        if m: voz = base if m.group(1) == "yo" else m.group(1); continue
        for i, p in enumerate(parte.split("|")):
            if i: yield "|", tono, voz
            for fr in trozos_frase(p): yield fr, tono, voz

def decir(k, texto, voz, vel, SR=24000, tono="normal"):
    sal = []; marcas = [0.0]; decir.marcas = marcas  # segundo en que empieza cada frase separada por «|»
    for fr, tn, vz in trozos_tono(texto, tono, voz):
        if fr == "|": marcas.append(sum(map(len, sal)) / SR); continue
        sv, semi, vol, pm = TONOS[tn]
        signo = fr[-1] if fr[-1] in PAUSAS else ","
        limpio = fr.rstrip("|").strip()
        if not limpio: continue
        v = vel * sv * (1.04 if limpio.endswith("?") else 1.0)  # las preguntas, un pelín más vivas
        a, SR = tono_audio(k, fonetica(limpio), vz, v, semi, SR)
        a = a * vol
        on = np.abs(a) > 0.008
        if on.any(): a = a[np.argmax(on): len(a) - np.argmax(on[::-1])]  # recorta silencios
        f = min(len(a), int(0.012 * SR)); a[-f:] *= np.linspace(1, 0, f)  # sin clics
        sal += [a, np.zeros(int(PAUSAS[signo] * pm * SR))]
    return (np.concatenate(sal[:-1]) if sal else np.zeros(1)), SR

def main():
    esc, salida = sys.argv[1], sys.argv[2]
    voz = sys.argv[3] if len(sys.argv) > 3 else "em_alex"
    vel = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
    k = modelo(); escenas = json.load(open(esc)); SR = 24000
    trozos = []
    for c in escenas:
        if c.get("voz"):
            a, SR = decir(k, c["voz"], voz, float(c.get("velvoz", vel)), tono=c.get("tono", "normal"))
        else:
            a = np.zeros(1)
        entrada = 0.25  # la voz entra un poco después del corte, como un editor humano
        c["dur"] = round(max(c["dur"], entrada + len(a) / SR + 0.45), 2)
        c["v0"], c["vd"] = entrada, round(max(0.5, len(a) / SR), 2)  # para subtítulos sincronizados
        for x in c.get("cortes", []) + c.get("avisos", []) + c.get("sfx", []):  # "f": 2 -> al empezar la 3ª frase
            if "f" in x: x["t"] = round(entrada + decir.marcas[min(x["f"], len(decir.marcas) - 1)] + x.get("mas", 0), 2)
        pista = np.zeros(int(c["dur"] * SR)); i = int(entrada * SR)
        pista[i:i + len(a)] = a[: len(pista) - i]
        trozos.append(pista)
        # envolvente de la voz a 30 fps (para mover la boca del presentador)
        h = SR // 30; e = np.sqrt(np.mean(pista[: len(pista) // h * h].reshape(-1, h) ** 2, axis=1))
        c["env"] = [round(float(x), 3) for x in e / max(1e-6, e.max())]
    voz_wav = np.concatenate(trozos); voz_wav /= max(1e-9, np.abs(voz_wav).max()); voz_wav *= 0.9
    sf.write(salida + "_voz.wav", voz_wav, SR)
    json.dump(escenas, open(salida + ".json", "w"), ensure_ascii=False)
    print(f"{salida}: {sum(c['dur'] for c in escenas):.1f}s con voz {voz}")

if __name__ == "__main__":
    main()
