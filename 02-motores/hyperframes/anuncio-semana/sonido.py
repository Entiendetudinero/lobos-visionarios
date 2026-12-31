#!/usr/bin/env python3
"""Sonido del anuncio «Mi semana»: lápiz, papel y música propia. Uso: sonido.py salida.wav"""
import sys, subprocess, tempfile, importlib.util as U
from pathlib import Path
import numpy as np, soundfile as sf
s = U.spec_from_file_location('sc', Path(__file__).resolve().parents[2] / 'voz-musica/sonido-cine.py'); sc = U.module_from_spec(s); s.loader.exec_module(sc)
T = Path(tempfile.mkdtemp()); n = sc.ns(12); fx = sc.pista(n)
def lapiz(d, trazos):  # roce de lápiz sobre papel, con un vaivén por trazo
    m = sc.ns(d); t = sc.tt(m); return sc.norma(sc.bp(sc.ruido(m), 1800, 6500) * (np.abs(np.sin(np.pi * trazos * t / d)) ** .7) * np.sin(np.pi * t / d) ** .4)
for t, d, k in [(3.0,.45,5),(3.55,.38,5),(3.95,.35,5),(4.3,.3,4),(4.6,.25,4),(4.85,.38,5),(5.35,.38,5),(6.05,.88,10),(7.7,.6,8)]: sc.pon(fx, lapiz(d, k), t, .13)
sc.pon(fx, sc.golpe(), 6.9, .25)
sc.pon(fx, sc.aviso(), 8.3, .2)
sc.pon(fx, sc.toctoc(), 0, .3); sc.pon(fx, sc.paso_papel(), 2.55, .45); sc.pon(fx, sc.golpe(), 9.05, .5); sc.pon(fx, sc.aullido(), 9.5, .16)
a = sc.musica('cine', 3.2, 7, T)[:sc.ns(3)]; b = sc.musica('lofi', 10.5, 8, T)[:n - sc.ns(2.7)]; mus = sc.pista(n)
r = sc.ns(.3); a[-r:] *= np.linspace(1, 0, r)[:, None]; b[:r] *= np.linspace(0, 1, r)[:, None]; mus[:len(a)] += sc.lp(a, 900) * .6; mus[sc.ns(2.7):sc.ns(2.7) + len(b)] += b * .8
m = mus + fx * .8; r = sc.ns(.4); m[-r:] *= np.linspace(1, 0, r)[:, None]; sf.write(T / 'm.wav', m, sc.SR, subtype='FLOAT')
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(T / 'm.wav'), '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', sys.argv[1]], check=True)
