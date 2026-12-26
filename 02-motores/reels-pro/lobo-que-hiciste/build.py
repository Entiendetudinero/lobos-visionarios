#!/usr/bin/env python3
"""«Lobo, ¿qué hiciste?»: arma la línea de tiempo (voces, planos, subtítulos, efectos) a partir de las voces por frase.
Uso: build.py dialogo.json carpeta_voces salida_dir
- dialogo.json: [[quien('A'|'L'), texto], ...]; voces en carpeta_voces/NN.wav (NN = índice).
- Planos: PLAN de abajo (por índice de frase: lista de [fracción_inicio, cámara, inserto]).
Escribe salida_dir/data.json (para escena.html), voz.wav y eventos.json (para sfx.py)."""
import json, sys, re, numpy as np, soundfile as sf
from scipy.signal import resample_poly
dlg = json.load(open(sys.argv[1])); VD = sys.argv[2]; OUT = sys.argv[3]
SR = 48000; INTRO = 1.0; GAP = 0.42; TAIL = 1.4
PLAN = {0: [[0, 'A', None]], 1: [[0, 'L', None], [.42, 'wide', 'redes']], 2: [[0, 'wide', 'tiktok']], 3: [[0, 'A', None]],
        4: [[0, 'L2', None], [.33, 'wide', 'radar']], 5: [[0, 'wide', 'fabrica']], 6: [[0, 'wide', None]],
        7: [[0, 'L', None], [.4, 'wide', 'aprobado']], 8: [[0, 'A2', None]], 9: [[0, 'wide', 'timer']], 10: [[0, 'sit', None]],
        11: [[0, 'L2', None], [.3, 'wide', 'horario']], 12: [[0, 'L', None], [.3, 'wide', 'cta']], 13: [[0, 'wide', None]]}
EXTRA = {7: .6, 5: .3, 11: .3, 2: .2, 9: .2}  # pausa extra tras la frase (deja respirar el inserto)
SFX = {'redes': [('pop', 0), ('pop', .35), ('pop', .7), ('ding', .95)], 'tiktok': [('whoosh', 0), ('pop', .15)], 'radar': [('scan', 0), ('pop', .3), ('pop', .6), ('pop', .9)],
       'fabrica': [('teclas', 0, .7), ('whoosh', .8), ('whoosh', 1.6), ('impact', 2.4)], 'aprobado': [('pop', 0), ('pop', .45), ('ding', .8)],
       'timer': [('reloj', 0, 1.5), ('ding', 1.45)], 'horario': [('whoosh', 0), ('whoosh', .5)], 'cta': [('impact', 0), ('rise', .1)]}
voz = []; t = INTRO; lines = []
for i, l_ in enumerate(dlg):
    w, txt = l_[0], l_[1]
    a, sr = sf.read(f'{VD}/{i:02d}.wav', always_2d=True); a = a.mean(1)
    if sr != SR: a = resample_poly(a, SR, sr)
    # recorta silencios de los extremos
    e = np.abs(a) > 0.01 * np.abs(a).max(); idx = np.where(e)[0]; a = a[max(0, idx[0] - 800):idx[-1] + 2400]
    d = len(a) / SR; lines.append(dict(i=i, who=w, txt=txt, t0=t, t1=t + d)); voz.append((t, a)); t += d + GAP + EXTRA.get(i, 0)
tot = t + TAIL
V = np.zeros(int(tot * SR) + SR)
for t0, a in voz: j = int(t0 * SR); V[j:j + len(a)] += a
V = V[:int(tot * SR)]; V /= max(1e-6, np.abs(V).max()) / 0.9; sf.write(f'{OUT}/voz.wav', V, SR)
# envolvente del Lobo (50 Hz) para que se mueva al hablar
envL = np.zeros(int(tot * 50) + 1)
for l, (t0, a) in zip(lines, voz):
    if l['who'] != 'L': continue
    hop = SR // 50; n = len(a) // hop; r = np.sqrt((a[:n * hop].reshape(n, hop) ** 2).mean(1)); r = r / max(1e-6, r.max())
    j = int(t0 * 50); envL[j:j + n] = np.maximum(envL[j:j + n], r[:len(envL) - j])
# planos e insertos
shots = [dict(t=0, cam='wide', ins='phone', d=INTRO)]; ev = [dict(k='bomba', t=0.05)] + [dict(k='pop', t=0.05 + .17 * k) for k in range(7)]
for l in lines:
    d = l['t1'] - l['t0']; nxt = next((m['t0'] for m in lines if m['i'] == l['i'] + 1), tot)
    for f, cam, ins in PLAN[l['i']]:
        ts = l['t0'] + f * d; shots.append(dict(t=round(ts, 3), cam=cam, ins=ins, d=round(nxt - ts, 3)))
        ev.append(dict(k='whoosh', t=ts))
        for s in SFX.get(ins, []): ev.append(dict(k=s[0], t=ts + s[1], **({'d': s[2]} if len(s) > 2 else {})))
# subtítulos: trozos de 2-4 palabras repartidos por longitud
subs = []
for l in lines:
    W = l['txt'].replace('I A', 'IA').replace('ías', 'IAs').split(); ch = []; cur = []
    for w in W:
        cur.append(w)
        if len(cur) >= 3 or re.search(r'[.,?!…]$', w) and len(cur) >= 2: ch.append(cur); cur = []
    if cur:
        if ch and len(cur) == 1: ch[-1] += cur
        else: ch.append(cur)
    L = sum(len(' '.join(c)) for c in ch); t0 = l['t0']; d = l['t1'] - l['t0']
    for c in ch:
        dd = d * len(' '.join(c)) / L; key = max(range(len(c)), key=lambda k: len(re.sub(r'\W', '', c[k])))
        subs.append(dict(t0=round(t0, 3), t1=round(t0 + dd + (.12 if c is ch[-1] else 0), 3), who=l['who'], words=c, key=key)); t0 += dd
sit = next(l['t0'] for l in lines if l['i'] == 10)
views = [[0, 'der']] + [[l['t0'], 'frente'] for l in lines if l['i'] == 12]
json.dump(dict(tot=round(tot, 3), shots=shots, subs=subs, envL=[round(x, 3) for x in envL], sit=sit, views=views, lines=lines), open(f'{OUT}/data.json', 'w'), ensure_ascii=False)
json.dump(dict(tot=tot, ev=ev), open(f'{OUT}/eventos.json', 'w'))
print('total', round(tot, 2), 's ·', len(shots), 'planos ·', len(subs), 'subtítulos')
