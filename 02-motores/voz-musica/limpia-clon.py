#!/usr/bin/env python3
"""Quita el «shhh» que el clon de voz (Qwen3-TTS) deja al empezar cada trozo: unos 0,12 s de ruido ancho y un hueco antes de hablar.
Uso: limpia-clon.py voz.wav limpia.wav     (misma duración: no mueve los tiempos)"""
import sys, numpy as np, soundfile as sf
def limpia(a, s, avisa=print):
    b = a.copy(); n = int(.01 * s)
    m = a if a.ndim == 1 else a.mean(1)
    e = np.array([20 * np.log10(np.sqrt((m[i:i + n] ** 2).mean()) + 1e-6) for i in range(0, len(m) - n, n)])
    i, sil = 0, 99
    while i < len(e) - 60:
        if e[i] < -50: sil += 1; i += 1; continue
        if sil >= 15:                                   # empieza un trozo tras un silencio limpio
            f = i + 8
            while f < i + 22 and e[f] > -33: f += 1     # fin del soplo
            v = next((k for k in range(f + 1, min(f + 200, len(e) - 6)) if e[k] > -34 and e[k:k + 8].mean() > -24), None)
            if f < i + 22 and v:
                fin = (v - 4) * n; r = int(.03 * s); g = np.linspace(0, 1, r) ** 2
                b[max(0, i - 2) * n:fin] = 0; b[fin:fin + r] = (b[fin:fin + r].T * g).T
                avisa(f"{i/100:.2f} s: soplo de {(f-i)*10} ms quitado, la voz entra en {v/100:.2f}")
            else: avisa(f"{i/100:.2f} s: empieza sin soplo claro, sin tocar")
        sil = 0; i += 1
    # pausas dentro de cada trozo: el clon deja una respiración o un fondo de ruido; se baja 22 dB sin tocar los finales de palabra
    m = b if b.ndim == 1 else b.mean(1)
    e = np.array([20 * np.log10(np.sqrt((m[i:i + n] ** 2).mean()) + 1e-6) for i in range(0, len(m) - n, n)])
    g = np.ones(len(e)); i = 0
    while i < len(e):
        j = i
        while j < len(e) and e[j] < -29: j += 1
        if j - i >= 16: g[i + 8:j - 4] = .08; avisa(f"{i/100:.2f}-{j/100:.2f} s: pausa limpiada")
        i = max(j, i + 1)
    g = np.convolve(np.pad(g, 3, mode="edge"), np.ones(7) / 7, "valid")
    G = np.interp(np.arange(len(b)), (np.arange(len(g)) + .5) * n, g)
    return (b.T * G).T
if __name__ == "__main__":
    a, s = sf.read(sys.argv[1]); sf.write(sys.argv[2], limpia(a, s), s)
