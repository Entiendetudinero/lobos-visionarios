#!/usr/bin/env python3
"""Diseño de sonido por escenas: arranque distinto en cada reel, ambiente del lugar, silencios y música que sube y baja con la historia.
Uso: python3 sonido-cine.py escenas.json voz.wav eventos.json salida.wav [guion.txt]
Se activa poniendo "sonido" en alguna escena (tiempos en segundos desde el inicio de esa escena):
  "sonido": {"arranque": "mensaje",            solo en la 1ª escena; ver ARRANQUES. Sin él se elige uno por el texto del reel
             "ambiente": "lluvia",             ver AMBIENTES
             "energia": 0.4,                   0 = música lejana y apagada, 1 = abierta y fuerte
             "silencio": [[4.7, 5.35]],        corta música, ambiente y efectos: solo queda la voz
             "fx": [["portazo", 14.1, 0.8]],   efectos sueltos: [nombre, segundo, volumen]
             "paso": false,                    quita el cambio de escena (o pon uno: "paso_grave"). Con voz clonada, sin pasos de aire: suenan a «shhh»
             "firma": true}                    aullido y golpe de marca justo antes de esta escena (en el outro sale solo)
  "musica": "house" en una escena cambia de pista desde ahí.
Todo está generado por código: sin derechos de terceros. Salida a -14 LUFS sin aplastar los contrastes."""
import json, sys, subprocess, tempfile, hashlib, re
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly

SR = 44100; AQUI = Path(__file__).resolve().parent
rng = np.random.default_rng(3)
tt = lambda n: np.arange(n) / SR
ns = lambda s: int(s * SR)
ruido = lambda n: rng.standard_normal(n)
def filt(x, f, tipo): return sosfilt(butter(2, f, tipo, fs=SR, output='sos'), x, axis=0)
bp = lambda x, a, b: filt(x, [a, b], 'band')
lp = lambda x, f: filt(x, f, 'low')
hp = lambda x, f: filt(x, f, 'high')
def seno(f, n):  # f fija o curva
    return np.sin(2 * np.pi * np.cumsum(np.broadcast_to(f, n)) / SR)
def une(*trozos):  # [(segundo, sonido, volumen)] -> un solo sonido
    x = np.zeros(max(ns(t) + len(s) for t, s, _ in trozos))
    for t, s, g in trozos: x[ns(t):ns(t) + len(s)] += s * g
    return x
def sala(x, d=1.2, mezcla=.3, brillo=5000):  # reverberación de sala
    n = ns(d); ir = lp(ruido(n), brillo) * np.exp(-tt(n) * 5 / d); ir /= np.sqrt((ir ** 2).sum())
    seco = np.concatenate([x, np.zeros(n - 1)]); return seco + fftconvolve(x, ir) * mezcla
def norma(x): return x / (np.abs(x).max() + 1e-9)

# ---------- efectos ----------
def movil(x, g=.55):  # el altavoz del móvil no da graves: les pone armónicos (300-1800 Hz) para que el golpe se oiga igual
    y = norma(x); return norma(y + bp(np.tanh(6 * y) + np.abs(np.tanh(3 * y)), 300, 1800) * g)
def golpe():  # impacto grave corto
    n = ns(1.3); t = tt(n); return movil(sala(np.tanh(2 * seno(40 + 75 * np.exp(-t * 14), n) * np.exp(-t * 4)) + bp(ruido(n), 150, 1500) * np.exp(-t * 22) * .9, 1.4, .25, 2200), .9)
def vibra():  # móvil vibrando en la mesa, dos veces
    def z():
        n = ns(.34); t = tt(n); e = np.minimum(1, np.minimum(t / .02, (.34 - t) / .04))
        return (np.tanh(2.5 * seno(168 + 4 * np.sin(2 * np.pi * 9 * t), n)) * .6 + bp(ruido(n), 250, 2200) * (.5 + .5 * np.sign(seno(168., n))) * .5) * e
    return norma(sala(une((0, z(), 1), (.48, z(), .9)), .35, .25, 2500))
def aviso():  # campanita de mensaje propia
    n = ns(.7); t = tt(n); f = lambda h: (seno(h, n) + .3 * seno(h * 2.01, n) * np.exp(-t * 12)) * np.exp(-t * 9) * np.minimum(1, t * 400)
    return norma(sala(une((0, f(987.8), .8), (.09, f(1480.), 1)), .6, .2))
def enviar():  # burbuja que sale
    n = ns(.3); t = tt(n); return norma(seno(420 + 900 * (t / .3) ** 2, n) * np.sin(np.pi * t / .3) ** 2 * .7 + bp(ruido(n), 1500, 6000) * np.sin(np.pi * t / .3) ** 2 * .25)
def portazo():
    n = ns(.6); t = tt(n); g = np.tanh(3 * (seno(62 + 90 * np.exp(-t * 45), n) * np.exp(-t * 13) + bp(ruido(n), 150, 1800) * np.exp(-t * 38)))
    c = bp(ruido(ns(.05)), 1500, 5000) * np.exp(-tt(ns(.05)) * 120); return movil(sala(une((0, c, .5), (.06, g, 1)), 1.6, .45, 2200), .8)
def llaves():  # llaves que tintinean, giran y abren
    x = []
    for d, g in ((0, .7), (.07, .5), (.16, .9), (.23, .4), (.33, .6), (.52, .5)):
        n = ns(.22); t = tt(n); b = rng.uniform(2600, 3600)
        x.append((d, sum(seno(b * k, n) * a for k, a in ((1, 1), (1.47, .7), (2.09, .45))) * np.exp(-t * 26) + hp(ruido(n), 4000) * np.exp(-t * 60) * .4, g))
    c = lambda: bp(ruido(ns(.07)), 700, 4200) * np.exp(-tt(ns(.07)) * 85)
    return norma(sala(une(*x, (.72, c(), 1.6), (.82, c(), 1.9)), .7, .3, 4500))
def toctoc():  # nudillos en la puerta
    def k():
        n = ns(.16); t = tt(n); return (seno(175 + 60 * np.exp(-t * 80), n) + .6 * seno(410., n) + bp(ruido(n), 400, 2500) * .5) * np.exp(-t * 42)
    return norma(sala(une((0, k(), .8), (.2, k(), .85), (.4, k(), 1)), .8, .35, 2600))
def cinta():  # la música se frena de golpe
    n = ns(.75); t = tt(n); f = 330 * np.maximum(.04, 1 - t / .75) ** 1.6
    x = sum(np.sign(seno(f * k, n)) * .4 for k in (1, 1.26, 1.5)); return norma(lp(x, 1800) * np.minimum(1, (.75 - t) / .1) + bp(ruido(n), 800, 4000) * .12)
def rebobina():
    n = ns(.7); t = tt(n); f = 500 + 1900 * (t / .7) + 260 * np.sign(np.sin(2 * np.pi * 21 * t))
    return norma((seno(f, n) * .35 + bp(ruido(n), 1200, 7000) * (.6 + .4 * np.sin(2 * np.pi * 27 * t))) * np.minimum(1, np.minimum(t / .03, (.7 - t) / .02)))
def llamada():  # tono de línea esperando respuesta
    n = ns(1.); t = tt(n); return norma(bp(seno(425., n), 300, 3400) * np.minimum(1, np.minimum(t / .02, (1 - t) / .03)))
def alarma():
    n = ns(.09); b = np.sign(seno(1040., n)) * np.sin(np.pi * tt(n) / .09) ** .5
    return norma(sala(lp(une(*[(g * .55 + k * .125, b, 1) for g in range(2) for k in range(3)]), 5000), .3, .2))
def respira():  # algo respira muy cerca
    n = ns(1.5); t = tt(n); e = np.sin(np.pi * np.clip(t / .65, 0, 1)) ** 2 + 1.2 * np.sin(np.pi * np.clip((t - .75) / .75, 0, 1)) ** 2
    return norma((bp(ruido(n), 250, 1100) + bp(ruido(n), 1800, 3600) * .35) * e * (.75 + .25 * np.sin(2 * np.pi * 31 * t)))
def aullido():  # lobo lejano
    n = ns(2.1); t = tt(n); f = np.interp(t, [0, .35, .7, 1.4, 2.1], [270, 430, 505, 485, 350]) * (1 + .006 * np.sin(2 * np.pi * 5.3 * t))
    x = sum(seno(f * k, n) * a for k, a in ((1, 1), (2, .38), (3, .14), (4, .05))) + bp(ruido(n), 400, 1300) * .06
    return norma(sala(x * np.minimum(1, t / .3) * np.minimum(1, (2.1 - t) / .8), 2.6, .9, 2600))
def moneda():
    n = ns(.9); t = tt(n); return norma(une((0, sum(seno(f, n) for f in (2489., 3730., 5210.)) * np.exp(-t * 11), .6), (.08, sum(seno(f, n) for f in (3322., 4980.)) * np.exp(-t * 6), 1)))
def tension(d=1.4):  # crece y se corta
    n = ns(d); t = tt(n) / d; return norma(bp(ruido(n), 500, 6000) * t ** 3 + seno(90 + 250 * t ** 2, n) * t ** 2 * .6)
# cambios de escena: se van turnando para que no suene siempre el mismo "fiu"
def paso_aire():
    n = ns(.5); t = tt(n) / .5; return norma(bp(ruido(n), 250, 1600) * np.sin(np.pi * t) ** 3)
def paso_plato():
    n = ns(.7); t = tt(n) / .7; return norma(hp(ruido(n), 4500) * t ** 4 * np.minimum(1, (1 - t) / .02))
def paso_grave():
    n = ns(.6); t = tt(n); return movil(seno(110 * np.exp(-t * 3) + 32, n) * np.sin(np.pi * t / .6), .8)
def paso_foto():  # clic de cámara
    c = lambda d, a, b: bp(ruido(ns(d)), a, b) * np.exp(-tt(ns(d)) * 90); return norma(une((0, c(.06, 1800, 7000), 1), (.09, c(.09, 900, 4500), .8)))
def paso_papel():
    n = ns(.4); t = tt(n); g = np.repeat(rng.uniform(.2, 1, n // 300 + 1), 300)[:n]; return norma(bp(ruido(n), 1500, 7500) * g * np.sin(np.pi * t / .4) ** 1.5)
# nombre: (función, volumen de partida)
FX = {k: (globals()[k], g) for k, g in dict(golpe=.62, vibra=.42, aviso=.26, enviar=.3, portazo=.6, toctoc=.55, llaves=.3, cinta=.34, rebobina=.3, llamada=.28, alarma=.26,
      respira=.4, aullido=.22, moneda=.24, tension=.3, paso_aire=.26, paso_plato=.15, paso_grave=.4, paso_foto=.26, paso_papel=.22).items()}
PASOS = ['paso_aire', 'paso_plato', 'paso_grave', 'paso_papel', 'paso_foto']

# ---------- arranques: el primer segundo ----------
ARRANQUES = {
    'mensaje': [('vibra', 0, 1), ('aviso', .5, .9)],            # alguien te escribe
    'llamada': [('llamada', 0, 1)],                             # nadie contesta
    'puerta': [('toctoc', 0, 1)],                               # alguien llama
    'llaves': [('llaves', 0, 1), ('portazo', .98, .35)],         # alguien llega a casa
    'alarma': [('alarma', 0, 1), ('golpe', 1.15, .7)],          # suena el despertador
    'cinta': [('cinta', 0, 1), ('golpe', .75, .8)],             # todo se para
    'rebobina': [('rebobina', 0, 1), ('golpe', .7, .8)],        # volvemos atrás
    'lobo': [('respira', 0, 1), ('golpe', 1.5, .6)],            # algo respira cerca
    'moneda': [('moneda', 0, 1), ('moneda', .22, .6)],          # cae una moneda
    'golpe': [('golpe', 0, 1)]}

# ---------- ambientes: dónde estamos ----------
def lento(n, periodo):  # vaivén suave al azar
    k = max(4, int(n / SR / periodo) + 3); return np.interp(np.linspace(0, k - 1, n), np.arange(k), rng.uniform(.6, 1, k))
def a_lluvia(n):
    x = bp(ruido(n), 900, 9000) * .5 + bp(ruido(n), 200, 900) * .35; m = int(n / SR * 26)
    for i in rng.integers(0, max(1, n - 1200), m): k = 1100; x[i:i + k] += seno(rng.uniform(900, 3200), k) * np.exp(-tt(k) * 220) * rng.uniform(.4, 1.6)
    return x * lento(n, 3)
def a_ciudad(n):
    x = lp(ruido(n), 260) * 1.5 + bp(ruido(n), 300, 1600) * .5
    for s in np.arange(1.5, n / SR - 3, 5.5):  # coches que pasan
        k = ns(3); i = ns(s + rng.uniform(-1, 1)); i = max(0, min(i, n - k)); x[i:i + k] += bp(ruido(k), 250, 1800) * np.sin(np.pi * tt(k) / 3) ** 4 * .8
    return x * lento(n, 4)
def a_metro(n):
    x = lp(ruido(n), 180) * 2 + bp(ruido(n), 350, 1700) * .6
    for s in np.arange(.4, n / SR - .6, 1.35):  # juntas de la vía: ta-tac
        for d, g in ((0, 1), (.16, .8)):
            k = ns(.12); i = ns(s + d); x[i:i + k] += (seno(95., k) * 1.6 + bp(ruido(k), 300, 2500)) * np.exp(-tt(k) * 45) * g * 1.5
    return x
def a_noche(n):
    x = lp(ruido(n), 350) * .5; t = tt(n)
    for f, r, p in ((4100, 2.1, 0), (4650, 1.6, .4)): x += seno(float(f), n) * (np.sin(2 * np.pi * 28 * t) > 0) * (((t * r + p + .3 * np.sin(t * .7 + p)) % 1) < .3) * .07  # grillos
    return x * lento(n, 3)
def a_oficina(n):
    x = lp(ruido(n), 220) * .9 + seno(100., n) * .04 + bp(ruido(n), 500, 2500) * .08; i = 0
    while i < n - 2000:  # teclado lejano
        k = 1100; x[i:i + k] += bp(ruido(k), 1500, 5500) * np.exp(-tt(k) * 240) * rng.uniform(.3, .8); i += ns(rng.choice([.09, .12, .16, .9]))
    return x
def a_plato(n): return lp(ruido(n), 150) * 1.4 + seno(55., n) * .25 + seno(82.5, n) * .12 * lento(n, 2)
AMBIENTES = {'lluvia': (a_lluvia, .045), 'ciudad': (a_ciudad, .05), 'metro': (a_metro, .055), 'noche': (a_noche, .035), 'oficina': (a_oficina, .035), 'plato': (a_plato, .04)}

# ---------- montaje ----------
def pista(n): return np.zeros((n, 2))
def pon(p, x, t, g=1, pan=0.):
    i = max(0, ns(t)); x = x[max(0, -ns(t)):][:max(0, len(p) - i)]
    p[i:i + len(x), 0] += x * g * (1 - pan); p[i:i + len(x), 1] += x * g * (1 + pan)
def suave(puntos, n, tot):  # curva por tramos
    a, b = zip(*puntos); return np.interp(np.linspace(0, tot, n), a, b)
def musica(estilo, d, sem, T):
    f = T / f'm{sem}.wav'; subprocess.run([sys.executable, str(AQUI / 'musica-estilos.py'), str(d), str(f), estilo, str(sem)], check=True, stdout=subprocess.DEVNULL)
    a = sf.read(f, always_2d=True)[0]; a = np.repeat(a, 2, 1) if a.shape[1] == 1 else a; return a * (.1 / (np.sqrt((a ** 2).mean()) + 1e-9))

def control(voz, guion=None):
    """No se monta ninguna voz con «shhh» delante de las frases ni con palabras repetidas (Anderson, 2 ene 2027)."""
    import importlib.util as iu, os
    if os.environ.get('SIN_REVISAR'): return print('AVISO: voz sin revisar, por', os.environ['SIN_REVISAR'])
    p = iu.spec_from_file_location('rv', AQUI / 'revisa-voz.py'); rv = iu.module_from_spec(p); p.loader.exec_module(rv)
    guion = guion or os.environ.get('GUION'); a, s = sf.read(voz); f = [f'soplo en {x:.2f}-{y:.2f} s (se quita con revisa-voz.py voz.wav --quita limpia.wav)' for x, y, _ in rv.soplos(a, s)]
    try: f += rv.palabras(a, s, open(guion, encoding='utf-8').read() if guion else None)
    except ImportError as e: print(f'AVISO: falta {e.name}; las palabras repetidas NO se han comprobado. Instala transformers, torch y num2words, o pasa revisa-voz.py donde los tengas')
    if f: sys.exit('VOZ CON FALLOS, no se mezcla:\n  ' + '\n  '.join(f) + '\nSi el guion repite a propósito, pásalo como quinto argumento o en GUION=guion.txt. Saltarse el control: SIN_REVISAR="motivo"')
def main(esc, voz, evf, out, guion=None):
    control(voz, guion)
    E = json.load(open(esc)); ev = json.load(open(evf)); t0 = np.cumsum([0] + [e['dur'] for e in E]); tot = ev['tot']; n = ns(tot)
    T = Path(tempfile.mkdtemp()); S = [e.get('sonido') or {} for e in E]; semilla = int(hashlib.md5(json.dumps([e.get('voz', '') for e in E]).encode()).hexdigest(), 16)
    fx, amb, mus = pista(n), pista(n), pista(n)
    def suena(k, t, g=1, pan=0.):
        if k not in FX: sys.exit(f'No existe el sonido "{k}". Hay: {", ".join(FX)}')
        f, v = FX[k]; pon(fx, f(), t, v * g, pan)
    # 1. arranque
    A = S[0].get('arranque') or list(ARRANQUES)[semilla % len(ARRANQUES)]
    if A not in ARRANQUES: sys.exit(f'No existe el arranque "{A}". Hay: {", ".join(ARRANQUES)}')
    for k, t, g in ARRANQUES[A]: suena(k, t, g)
    # 2. cambios de escena, efectos sueltos y firma del lobo
    for i, e in enumerate(E):
        paso = S[i].get('paso', PASOS[(semilla + i) % len(PASOS)])
        if i and paso: suena(paso, t0[i] - .3, 1, rng.uniform(-.3, .3))
        for f in S[i].get('fx', []): suena(f[0], t0[i] + f[1], f[2] if len(f) > 2 else 1, rng.uniform(-.25, .25))
        if S[i].get('firma', e['tipo'] == 'outro') and i: suena('aullido', t0[i] - 1.5); suena('golpe', t0[i] + .1, .7)
    # 3. efectos pegados a lo que se ve (teclado, mensajes, listas); fuera los golpes repetidos de siempre
    quita = {'impact', 'latido', 'whoosh', 'boom', 'rise'}
    json.dump({'tot': tot, 'ev': [x for x in ev['ev'] if x['k'] not in quita]}, open(T / 'ev.json', 'w'))
    subprocess.run([sys.executable, str(AQUI / 'sfx.py'), str(T / 'ev.json'), str(T / 'sfx.wav')], check=True, stdout=subprocess.DEVNULL)
    a = sf.read(T / 'sfx.wav', always_2d=True)[0][:n]; fx[:len(a)] += a * .55
    # 4. ambiente de cada escena, con fundidos
    for i, s in enumerate(S):
        if not s.get('ambiente'): continue
        if s['ambiente'] not in AMBIENTES: sys.exit(f'No existe el ambiente "{s["ambiente"]}". Hay: {", ".join(AMBIENTES)}')
        f, v = AMBIENTES[s['ambiente']]; a0 = max(0, t0[i] - .3); m = ns(t0[i + 1] + .3 - a0); r = ns(.02 if i == 0 else .5)
        g = np.ones(m); g[:r] = np.linspace(0, 1, r); g[-ns(.5):] = np.linspace(1, 0, ns(.5))
        for c in (0, 1): x = f(m); x *= v / np.sqrt((x ** 2).mean()) * g; k = ns(a0); x = x[:n - k]; amb[k:k + len(x), c] += x
    # 5. música por partes, con energía: lejana al principio, abierta en la solución
    cortes = [i for i, e in enumerate(E) if i == 0 or e.get('musica')]; X = .5
    for j, i in enumerate(cortes):
        a0 = t0[i]; b0 = t0[cortes[j + 1]] if j + 1 < len(cortes) else tot; m = musica(E[i].get('musica', 'cine'), b0 - a0 + X + 1.3, 7 + i, T)[:ns(b0 - a0 + X)]
        r = ns(X); m[-r:] *= np.linspace(1, 0, r)[:, None]; k = ns(a0); m = m[:n - k]; mus[k:k + len(m)] += m
    en = [s.get('energia', .3 if i == 0 else 1 if i >= len(E) - 2 else .65) for i, s in enumerate(S)]; P = []
    for i, v in enumerate(en): P += [(t0[i] + (.15 if i else 0), v), (max(t0[i] + .2, t0[i + 1] - .15), v)]
    c = suave(P, n, tot)[:, None]; mus = (lp(mus, 700) * (1 - c) + mus * c) * (.35 + .65 * c)
    # 6. silencios: se corta todo menos la voz; los efectos se cortan también para que se note
    mudo = np.ones(n)
    for i, s in enumerate(S):
        for a, b in s.get('silencio', []):
            a, b = ns(t0[i] + a), min(n, ns(t0[i] + b)); r = ns(.03); mudo[a:b] = .02; r = min(r, a); mudo[a - r:a] *= np.linspace(1, .02, r)
    # 7. voz y mezcla: la música se aparta cuando habla
    v, vs = sf.read(voz, always_2d=True); v = resample_poly(v.mean(1), SR, vs)[:n]; v = np.pad(v, (0, n - len(v)))
    sf.write(T / 'v.wav', v, SR); subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(T / 'v.wav'), '-af', 'highpass=f=75,acompressor=threshold=-14dB:ratio=1.8:attack=12:release=160,equalizer=f=180:t=q:w=1:g=1.5,equalizer=f=3200:t=q:w=1:g=2.5', '-ar', str(SR), str(T / 'v2.wav')], check=True)
    v = sf.read(T / 'v2.wav')[0][:n]; v *= .13 / np.sqrt((v[np.abs(v) > .01] ** 2).mean())
    env = np.abs(v); p = ns(.02); env = np.repeat(np.array([env[i:i + p].max() for i in range(0, n, p)]), p)[:n]
    env = sosfilt(butter(1, 2.5, 'low', fs=SR, output='sos'), (env > .02).astype(float))
    baja = 1 - .62 * np.clip(env, 0, 1)
    fondo = mus * .75 * baja[:, None] + amb * (1 - .35 * np.clip(env, 0, 1))[:, None] + fx * .8 * (1 - .3 * np.clip(env, 0, 1))[:, None]
    fin = np.ones(n); r = ns(.35); fin[-r:] = np.linspace(1, 0, r); mez = (fondo * mudo[:, None] + v[:, None]) * fin[:, None]
    sf.write(T / 'mez.wav', mez, SR, subtype='FLOAT')
    def lufs(f):
        o = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(f), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', o)[-1])
    g = -14 - lufs(T / 'mez.wav')
    for _ in range(2):  # el limitador resta un poco: se corrige una vez
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(T / 'mez.wav'), '-af', f'volume={g}dB,aresample=192000,alimiter=limit=0.82:attack=4:release=90:level=0,aresample=48000', str(out)], check=True); g += -14 - lufs(out)
    print(f'{out}: arranque «{A}», {tot:.1f} s')

if __name__ == '__main__': main(*sys.argv[1:6])
