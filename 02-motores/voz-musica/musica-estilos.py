#!/usr/bin/env python3
"""Pistas propias en varios estilos, 100% generadas por código (sin derechos de terceros).
Uso: python3 musica-estilos.py <segundos> salida.wav <estilo> [semilla]
Estilos: trap (el de siempre), lofi, house, cine, dembow, epico, noticiero, novena.
También las pistas de 01-marca/musica/ia (creadas con musica-ia.py): ia-dolor, ia-suspenso, ia-logro, ia-noticiero, ia-latino, ia-himno.
Cada estilo usa una progresión y una semilla distintas, así dos reels no suenan igual."""
import numpy as np, soundfile as sf, sys, subprocess, os
from scipy.signal import butter, sosfilt
SR = 44100
DUR = float(sys.argv[1]); OUT = sys.argv[2]; EST = sys.argv[3] if len(sys.argv) > 3 else 'trap'
SEM = int(sys.argv[4]) if len(sys.argv) > 4 else 7
if EST.startswith('ia-'):  # pista de la biblioteca; si el vídeo es más largo, se repite con un fundido de 2 s
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../01-marca/musica/ia', EST + '.mp3')
    if not os.path.exists(f): sys.exit(f'No existe la pista "{EST}" en 01-marca/musica/ia')
    a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, 'float32').reshape(-1, 2)
    a = a[:np.flatnonzero(np.abs(a).max(1) > .01)[-1] + 1].astype(float); n = int(SR * DUR); x = 2 * SR; r = np.sqrt(np.linspace(0, 1, x))[:, None]; o = a.copy()
    while len(o) < n: o = np.concatenate([o[:-x], o[-x:] * r[::-1] + a[:x] * r, a[x:]])
    o = o[:n]; fo = min(n, int(SR * 1.2)); o[-fo:] *= np.linspace(1, 0, fo)[:, None]
    o /= np.abs(o).max() * 1.12; sf.write(OUT, o, SR); print(OUT, DUR, 's', EST); sys.exit()
if EST == 'trap':  # el original
    subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), 'musica-pro.py'), str(DUR), OUT], check=True); sys.exit()
rng = np.random.default_rng(SEM)
N = int(SR * (DUR + 2)); L = np.zeros(N); R = np.zeros(N)
tt = lambda n: np.arange(n) / SR
mtof = lambda m: 440 * 2 ** ((m - 69) / 12)
lp = lambda x, f: sosfilt(butter(2, f, 'low', fs=SR, output='sos'), x)
hp = lambda x, f: sosfilt(butter(2, f, 'high', fs=SR, output='sos'), x)
bp = lambda x, a, b: sosfilt(butter(2, [a, b], 'band', fs=SR, output='sos'), x)
def add(s, t0, pan=0, g=1):
    i = int(t0 * SR); j = min(N, i + len(s))
    if 0 <= i < N: L[i:j] += s[:j - i] * g * (1 - pan); R[i:j] += s[:j - i] * g * (1 + pan)
def env(n, a=.01, d=.3):
    t = tt(n); return np.minimum(1, t / a) * np.exp(-t / d)
def kick(f0=50, dec=.35, punch=4):
    n = int(.5 * SR); t = tt(n); f = f0 * (1 + punch * np.exp(-t * 35))
    return np.tanh(1.5 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-t / dec)
def snare(tone=190, dec=.12):
    n = int(.3 * SR); t = tt(n)
    return hp(rng.standard_normal(n), 1500) * np.exp(-t / dec) * .7 + np.sin(2 * np.pi * tone * t) * np.exp(-t * 30) * .5
def hat(dec=.03, f=7000):
    n = int(.12 * SR); return hp(rng.standard_normal(n), f) * np.exp(-tt(n) / dec)
def shaker():
    n = int(.09 * SR); t = tt(n); return bp(rng.standard_normal(n), 4000, 10000) * np.sin(np.pi * t / .09) ** 2
def rim():
    n = int(.08 * SR); t = tt(n); return (np.sin(2 * np.pi * 1700 * t) + bp(rng.standard_normal(n), 2000, 6000)) * np.exp(-t * 60)
def epiano(m, d=1.2):  # Rhodes simple (FM)
    n = int(d * SR); t = tt(n); f = mtof(m)
    return np.sin(2 * np.pi * f * t + 1.2 * np.exp(-t * 3) * np.sin(2 * np.pi * f * 14 * t)) * env(n, .005, d * .5)
def pad(ms, d, cut=1200):
    n = int(d * SR); t = tt(n); x = np.zeros(n)
    for m in ms:
        for det in (-.08, 0, .08): x += 2 * ((mtof(m + det) * t + rng.random()) % 1) - 1
    return lp(x, cut) / (3 * len(ms)) * np.minimum(1, t / .5) * np.minimum(1, (d - t) / .4)
def bass(m, d, kind='sub'):
    n = int(d * SR); t = tt(n); f = mtof(m)
    if kind == 'sub': x = np.sin(2 * np.pi * f * t)
    else: x = lp(2 * ((f * t) % 1) - 1, 500)
    return x * np.minimum(1, t / .01) * np.minimum(1, (d - t) / .03)
def pluck(m, d=.35):
    n = int(d * SR); t = tt(n); x = np.sign(np.sin(2 * np.pi * mtof(m) * t)) * .4 + np.sin(2 * np.pi * mtof(m) * t)
    return lp(x, 3000) * np.exp(-t * 10)
def strings(ms, d):
    n = int(d * SR); t = tt(n); x = np.zeros(n)
    for m in ms:
        vib = 1 + .004 * np.sin(2 * np.pi * 5.2 * t)
        for det in (-.12, .12): x += 2 * ((np.cumsum(mtof(m + det) * vib) / SR) % 1) - 1
    return lp(x, 2200) / (2 * len(ms)) * np.minimum(1, t / 1.0) * np.minimum(1, (d - t) / .6)
def taiko():
    n = int(1 * SR); t = tt(n); f = 70 * (1 + np.exp(-t * 20))
    return np.tanh(2 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4) + bp(rng.standard_normal(n), 100, 600) * np.exp(-t * 18))
def riser(d):
    n = int(d * SR); t = tt(n); return bp(rng.standard_normal(n), 1500, 9000) * (t / d) ** 2.5 * .6

def lofi():
    B = 60 / 76; bar = 4 * B
    prog = [[50, 53, 57, 60, 64], [55, 59, 62, 65], [48, 52, 55, 59, 62], [45, 48, 52, 55, 59]]  # Dm9 G7 Cmaj9 Am9
    for b in range(int(DUR / bar) + 2):
        s = b * bar; ch = prog[b % 4]
        for m in ch: add(epiano(m, bar), s + rng.uniform(0, .03), rng.uniform(-.4, .4), .11)
        add(bass(ch[0] - 12, bar * .9), s, 0, .3)
        for k in (0, 2.5): add(kick(48, .25, 3), s + k * B, 0, .55)
        for k in (1, 3): add(snare(180, .09), s + k * B, .1, .25)
        for h in range(8):
            sw = .06 if h % 2 else 0
            add(hat(.025), s + h * B / 2 + sw * B, .3, .08 if h % 2 else .12)
    crackle = np.zeros(N); idx = rng.integers(0, N, int(DUR * 60)); crackle[idx] = rng.uniform(-.6, .6, len(idx))
    hiss = hp(rng.standard_normal(N), 5000) * .01
    L[:] = lp(L, 5000) + crackle * .05 + hiss * .5; R[:] = lp(R, 5000) + crackle * .05 + hiss * .5

def house():
    B = 60 / 122; bar = 4 * B
    prog = [[57, 60, 64, 67], [53, 57, 60, 64], [48, 52, 55, 59], [55, 59, 62, 65]]  # Am7 Fmaj7 Cmaj7 G7
    for b in range(int(DUR / bar) + 2):
        s = b * bar; ch = prog[b % 4]
        for k in range(4): add(kick(52, .3, 5), s + k * B, 0, .6)
        for k in (1, 3): add(snare(210, .1), s + k * B, 0, .22)
        for k in range(4): add(hat(.05, 8000), s + k * B + B / 2, .25, .14)
        for k in range(16): add(shaker(), s + k * B / 4, -.3, .05)
        for k in (0, .75, 1.5, 2.5, 3.25):
            for m in ch: add(epiano(m + 12, .3), s + k * B, rng.uniform(-.3, .3), .06)
        for k, o in ((0, 0), (1.5, 0), (2, 12), (3.5, 0)): add(bass(ch[0] - 12 + o, B * .45, 'saw'), s + k * B, 0, .22)
    # sidechain: bombeo con el bombo
    t = tt(N); duck = .45 + .55 * np.minimum(1, ((t % B) / (B * .5)))
    L[:] *= duck; R[:] *= duck

def cine():
    B = 60 / 100; bar = 4 * B
    prog = [[50, 57, 62, 65], [46, 53, 58, 62], [43, 50, 55, 58], [45, 52, 57, 61]]  # Dm Bb Gm A
    for b in range(int(DUR / bar) + 2):
        s = b * bar; ch = prog[b % 4]
        add(strings(ch, bar + .3), s, 0, .32)
        for k in range(16): add(pluck(ch[(k * 3) % len(ch)] + 12, .2), s + k * B / 4, -.4 if k % 2 else .4, .07)
        add(bass(ch[0] - 12, bar, 'sub'), s, 0, .35)
        for k in (0, 1.5, 2, 3.5): add(taiko(), s + k * B, rng.uniform(-.2, .2), .35 if k in (0, 2) else .2)
        if b % 4 == 3: add(riser(bar), s, 0, .25)

def dembow():
    B = 60 / 95; bar = 4 * B
    prog = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]  # Am F C G
    for b in range(int(DUR / bar) + 2):
        s = b * bar; ch = prog[b % 4]
        for k in range(4): add(kick(55, .25, 4), s + k * B, 0, .55)
        for k in range(4):
            add(snare(230, .07), s + k * B + .75 * B, .1, .2); add(snare(230, .07), s + k * B + 1.5 * B if k % 2 == 0 else s + k * B + .5 * B, -.1, .17)
        for k in range(8): add(hat(.03), s + k * B / 2, .3, .08)
        for k in (0, 1, 2, 3): add(rim(), s + k * B + .75 * B, -.4, .1)
        for k, m in enumerate([ch[0], ch[1], ch[2], ch[1]] * 2): add(pluck(m + 12, .3), s + k * B / 2, .4 if k % 2 else -.4, .08)
        add(pad(ch, bar, 900), s, 0, .25); add(bass(ch[0] - 12, bar * .95), s, 0, .32)

def epico():
    cine()
    B = 60 / 100; bar = 4 * B
    for b in range(int(DUR / bar) + 2):
        for k in range(8): add(kick(45, .4, 3), b * bar + k * B / 2, 0, .3 if k % 2 else .5)

def noticiero():  # tensión de informativo: reloj, ostinato en semicorcheas, pulso grave y golpes de timbal
    B = 60 / 118; bar = 4 * B
    prog = [[52, 59, 64, 67], [52, 59, 64, 67], [48, 55, 60, 64], [50, 57, 62, 66]]  # Em Em C D
    for b in range(int(DUR / bar) + 2):
        s = b * bar; ch = prog[b % 4]
        add(pad([ch[0] - 12, ch[0] - 5], bar + .3, 500), s, 0, .22)              # dron grave
        for k in range(16):                                                         # ostinato nervioso
            m = ch[0] + (12 if k % 4 == 2 else 0) + (7 if k % 8 == 7 else 0)
            add(pluck(m, .16), s + k * B / 4, -.35 if k % 2 else .35, .09 if k % 4 else .13)
        for k in range(8): add(bass(ch[0] - 24, B / 2 - .04, 'saw'), s + k * B / 2, 0, .22)  # pulso
        for k in range(4): add(rim(), s + k * B, .5 if k % 2 else -.5, .06)        # reloj
        for k in range(16): add(hat(.02, 9000), s + k * B / 4, .2, .05 if k % 2 else .09)
        add(taiko(), s, 0, .4)
        if b % 2 == 1: add(taiko(), s + 2.5 * B, 0, .25)
        if b % 4 == 0: add(strings(ch, bar * .9), s, 0, .22)                       # golpe de cuerdas
        if b % 4 == 3: add(riser(bar), s, 0, .22)

def cascabel():
    n = int(.18 * SR); t = tt(n); x = np.zeros(n)
    for f in (5200, 6300, 7400, 8800): x += np.sin(2 * np.pi * f * t + rng.random() * 6)
    return (x / 4 + .5 * hp(rng.standard_normal(n), 6000)) * np.exp(-t * 22)
def guacharaca(d):  # raspado: ruido con dientes rápidos
    n = int(d * SR); t = tt(n); return bp(rng.standard_normal(n), 2500, 7000) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 38 * t))) * np.minimum(1, t / .01) * np.exp(-t * 6)
def celesta(m, d=.9):
    n = int(d * SR); t = tt(n); f = mtof(m)
    return (np.sin(2 * np.pi * f * t) + .35 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 9)) * env(n, .003, d * .35)
def tiple(ms):  # rasgueo de cuerdas brillantes (tipo tiple), notas escalonadas
    return [(pluck(m, .45) * .8 + epiano(m, .45) * .3, i * .012) for i, m in enumerate(ms)]

def novena():  # aguinaldo propio: tiple rasgueado, guacharaca, maracas, tambora, cascabeles y celesta
    B = 60 / 116; bar = 4 * B
    prog = [[55, 59, 62, 67], [50, 54, 57, 62], [52, 55, 59, 64], [48, 52, 55, 60]]  # G D Em C
    mel = [[74, 0, 71, 72, 74, 0, 79, 0], [78, 76, 74, 0, 74, 72, 71, 0], [71, 72, 74, 76, 79, 0, 76, 74], [72, 0, 71, 69, 67, 0, 0, 0]]
    for b in range(int(DUR / bar) + 2):
        s = b * bar; ch = prog[b % 4]
        for k in range(4):
            add(kick(62, .22, 2), s + k * B, 0, .38 if k % 2 == 0 else .22)           # tambora
            add(guacharaca(B * .45), s + k * B + B / 2, .35, .10)
        for k in range(8): add(shaker(), s + k * B / 2, -.35, .07 if k % 2 else .1)  # maracas
        for k in (0, 1.5, 2, 3, 3.5):                                                  # rasgueo
            for x, dt in tiple([c + 12 for c in ch]): add(x, s + k * B + dt, rng.uniform(-.25, .25), .05)
        for k in range(4): add(bass(ch[0] - 12 if k % 2 == 0 else ch[2] - 12, B * .8), s + k * B, 0, .3)
        if b >= 1:
            for k, m in enumerate(mel[b % 4]):
                if m: add(celesta(m), s + k * B / 2, .1, .13)
        for k in range(4): add(cascabel(), s + k * B + B * .75, .5, .05)
        add(pad(ch, bar + .3, 1400), s, 0, .12)

{'novena': novena, 'noticiero': noticiero, 'lofi': lofi, 'house': house, 'cine': cine, 'dembow': dembow, 'epico': epico}[EST]()
out = np.stack([L, R], 1)[:int(SR * DUR)]
fi = int(SR * .4); out[:fi] *= np.linspace(0, 1, fi)[:, None]
fo = int(SR * 1.2); out[-fo:] *= np.linspace(1, 0, fo)[:, None]
out /= np.abs(out).max() * 1.12; sf.write(OUT, out, SR); print(OUT, DUR, 's', EST)
