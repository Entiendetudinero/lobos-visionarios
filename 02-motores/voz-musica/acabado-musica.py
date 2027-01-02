#!/usr/bin/env python3
"""Acabado de una pista para que se oiga en el móvil y no tape la voz.
Uso: acabado-musica.py pista.wav salida.wav
     acabado-musica.py --voz voz.wav pista.wav salida.wav [segundos_antes_de_la_voz]
1. Quita lo que hay por debajo de 35 Hz y junta los graves en el centro (muchos móviles suenan casi en mono).
2. Los graves se «traducen»: se añaden sus armónicos entre 350 y 1400 Hz, que el móvil sí da.
3. Brillo suave desde 8 kHz. Con --voz, la zona de 1 a 4 kHz se aparta mientras se habla y vuelve en las pausas."""
import sys, subprocess, tempfile, os, numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt
SR = 48000
def lee(f):
    r = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True)
    return np.frombuffer(r.stdout, 'float32').reshape(-1, 2).astype(float)
def fil(x, f, t): return sosfiltfilt(butter(2, f, t, fs=SR, output='sos'), x, axis=0)
def rms(x): return np.sqrt(np.mean(x ** 2)) + 1e-9
def movil(x):
    m = x.mean(1); return 100 * np.mean(fil(m, 350, 'high') ** 2) / np.mean(m ** 2)
def acaba(x, objetivo=30):
    x = fil(x, 35, 'high'); g = fil(x, 150, 'low'); x = x - g + g.mean(1, keepdims=True)
    b = fil(x.mean(1), [40, 180], 'band'); b /= np.percentile(np.abs(b), 99.5) + 1e-9
    arm = fil(np.tanh(3 * b + .6) - np.tanh(.6), [350, 1400], 'band'); arm *= rms(x) / rms(arm)
    if movil(x) < objetivo: x = x - .35 * fil(x, 120, 'low') + .22 * arm[:, None]      # solo si es demasiado grave
    return x + .25 * fil(x, 8000, 'high')
def normaliza(x, sal, lufs):
    t = tempfile.mktemp('.wav'); sf.write(t, x / max(1, np.abs(x).max()), SR, subtype='FLOAT')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', t, '-af', f'loudnorm=I={lufs}:TP=-1.5:LRA=14', '-ar', str(SR), sal], check=True); os.remove(t)
def con_voz(v, x, antes):
    n = len(v) + int((antes + 1.5) * SR); x = np.pad(x, ((0, max(0, n - len(x))), (0, 0)))[:n]
    V = np.zeros((n, 2)); i = int(antes * SR); V[i:i + len(v)] = v; V *= 10 ** (-17 / 20) / rms(v[np.abs(v).max(1) > .02])
    p = int(.02 * SR); e = np.array([rms(V[k:k + p]) for k in range(0, n, p)]) > .012
    a = np.zeros(len(e)); y = 0.
    for k, h in enumerate(e): y += ((1. if h else 0.) - y) * (.45 if h else .07); a[k] = y   # baja rápido, vuelve despacio
    a = np.interp(np.arange(n), np.arange(len(a)) * p, a)[:, None]
    x *= 10 ** (-22 / 20) / rms(x[np.abs(x).max(1) > .005]); med = fil(x, [1000, 4000], 'band'); x = x - med
    f = int(.6 * SR); m = (x * 10 ** (-5 * a / 20)) + med * 10 ** (-12 * a / 20); m[-f:] *= np.linspace(1, 0, f)[:, None]
    return V + m
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == '--voz':
        normaliza(con_voz(lee(a[1]), lee(a[2]), float(a[4]) if len(a) > 4 else 1.2), a[3], -15)
    else:
        x = lee(a[0]); y = acaba(x); normaliza(y, a[1], -16)
        print(f"{a[1]}: en el móvil {movil(x):.0f} % -> {movil(y):.0f} %, en mono pierde {20*np.log10(rms(y.mean(1))/rms(y)):.1f} dB")
