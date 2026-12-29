#!/usr/bin/env python3
"""Monta las historias destacadas. Uso: hacer.py carpeta_clips carpeta_salida [imagenes|muestra|videos|capas|monta] [filtro_id]
Antes: guion.py (piezas.json), clips.json (clip por historia), voces de largos/voz-viva.py en ~/.cache/voz-viva.
Los clips llegan ya recortados a 1080x1920. Solo se renderiza la animación del texto; el resto lo compone ffmpeg."""
import concurrent.futures as cf, hashlib, json, os, re, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.ndimage import uniform_filter1d
D = Path(__file__).resolve().parent; CL, OUT, MODO = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]; FIL = sys.argv[4] if len(sys.argv) > 4 else ''
T = Path('/tmp/destacadas'); T.mkdir(exist_ok=True); OUT.mkdir(parents=True, exist_ok=True); SR = 48000
M = json.load(open(D / 'clips.json')); INI = {}
P = [p for p in json.load(open(D / 'piezas.json')) if re.search(FIL or '.', p['id'])]
MUS = {'1': 'cine', '2': 'lofi', '3': 'house', '4': 'epico', '5': 'trap'}
run = lambda *a: subprocess.run([str(x) for x in a], check=True)
def nombres(p): return M[f"{p['dest']}-{p['n']:02d}"]
def foto(n):
    f = T / f'{n}.jpg'
    if not f.exists(): run('ffmpeg', '-v', 'error', '-y', '-ss', '1.6', '-i', CL / f'{n}.mp4', '-frames:v', '1', '-vf', 'eq=contrast=1.05:saturation=1.05', '-q:v', '2', f)
    return str(f)
def locucion(p):
    a = []
    for i, x in enumerate(p['voz'].split('|')):
        f = Path.home() / '.cache/voz-viva' / (hashlib.md5(f"em_alex|{p['tono']}|{x.strip()}".encode()).hexdigest() + '.wav')
        s, sr = sf.read(f); s = np.interp(np.arange(0, len(s), sr / SR), np.arange(len(s)), s); a += ([np.zeros(int(.35 * SR))] if i else []) + [s]
    return np.concatenate([np.zeros(int(.45 * SR))] + a)
def prepara(p):
    s = dict(p); F = {}; ns = nombres(p)
    if p['tipo'] == 'i':
        for k, n in enumerate(ns):
            F[str(k)] = foto(n)
        if 'mosaico' in p: s['mosaico'] = [[str(i), t] for i, (_, t) in enumerate(p['mosaico'])]
        elif 'partida' in p: s['partida'] = [[str(i), *r[1:]] for i, r in enumerate(p['partida'])]
        else: s['foto'] = '0'
        return dict(s=s, F=F, out=str(OUT / f"{p['id']}.jpg"))
    j = dict(s=s, F={}, out=str(T / p['id']))
    if p.get('onda') and MODO in ('videos', 'capas'):
        v = locucion(p); h = SR // 30; e = np.array([np.sqrt(np.mean(v[i:i + h] ** 2)) for i in range(0, len(v), h)]); e = np.convolve(e / e.max(), [.25, .5, .25], 'same'); j['env'] = [round(float(x), 3) for x in e] + [0] * 6
    if MODO == 'muestra': j['solo'] = True; j['out'] = str(T / ('m-' + p['id']))
    return j
def capas(J, k):
    f = T / f'trabajo{k}.json'; f.write_text(json.dumps(J, ensure_ascii=False)); subprocess.run(['node', str(D / 'capas.js'), str(f)], check=True)
GR = "eq=contrast=1.06:brightness=-0.02:saturation=1.04,colorbalance=bs=.05:bm=.02"
def monta(p):
    d = T / p['id']; fin = json.load(open(d / 'fin.json'))['fin']; v = locucion(p); dur = round(min(max(len(v) / SR + 1.3, fin + 1.6, 6.5), 15), 2); ns = nombres(p)
    N = int(dur * SR); voz = np.zeros(N); voz[:min(N, len(v))] = v[:N]; voz *= .5 / max(.02, np.sqrt(np.mean(v[np.abs(v) > .02] ** 2)) * 4)
    mus = T / f"{p['id']}_m.wav"; run(sys.executable, D.parent / 'voz-musica/musica-estilos.py', dur, mus, MUS[p['dest']], 10 + p['n'])
    m, sr = sf.read(mus); m = m.mean(1) if m.ndim > 1 else m; m = np.interp(np.arange(0, len(m), sr / SR), np.arange(len(m)), m)[:N]; m = np.pad(m, (0, N - len(m))); m /= max(1e-6, np.sqrt(np.mean(m ** 2)))
    g = uniform_filter1d((np.abs(voz) > .02).astype(float), SR // 3); m = m * (.05 - .025 * np.clip(g * 2, 0, 1)) * np.minimum(1, np.minimum(np.arange(N) / (.3 * SR), (N - np.arange(N)) / (.7 * SR)))
    if p.get('aviso'):  # campanita propia, justo cuando cae el aviso
        t = np.arange(int(.9 * SR)) / SR; b = sum(np.where(t > o, np.sin(2 * np.pi * f * (t - o)) * np.exp(-(t - o) * 7), 0) for o, f in ((0, 1318), (.11, 1760))) * .16; i = int(.75 * SR); m[i:i + len(b)] += b
    a = T / f"{p['id']}_a.wav"; sf.write(a, np.clip(voz + m, -.98, .98), SR)
    e = []; c = dur / len(ns); f = ''
    for i, n in enumerate(ns):
        e += ['-stream_loop', '-1', '-t', f'{c + (.4 if i < len(ns) - 1 else 0):.2f}', '-i', str(CL / f'{n}.mp4')]; f += f"[{i}:v]setpts=PTS-STARTPTS,fps=30,format=yuv420p,{GR}[c{i}];"
    ult = 'c0'
    for i in range(1, len(ns)): f += f"[{ult}][c{i}]xfade=transition=fade:duration=0.4:offset={c * i:.2f}[x{i}];"; ult = f'x{i}'
    f += f'[{ult}]null[b];'
    k = len(ns); f += f"[b][{k}:v]overlay=eof_action=repeat:format=auto,format=yuv420p[v];[{k + 1}:a]loudnorm=I=-14:TP=-1.5:LRA=9[a]"
    run('ffmpeg', '-v', 'error', '-y', *e, '-framerate', '30', '-i', d / '%04d.png', '-i', a, '-filter_complex', f, '-map', '[v]', '-map', '[a]', '-t', dur, '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-maxrate', '9M', '-bufsize', '14M', '-threads', '2', '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-movflags', '+faststart', OUT / f"{p['id']}.mp4")
    return p['id'], dur
if MODO in ('imagenes', 'muestra', 'videos', 'capas', 'monta'):
    t = 'i' if MODO == 'imagenes' else 'v'; Q = [p for p in P if p['tipo'] == t]; J = [prepara(p) for p in Q]; k = 3 if MODO == 'videos' else 2
    if MODO != 'monta':
      with cf.ThreadPoolExecutor(k) as ex: list(ex.map(lambda i: capas(J[i::k], f'{MODO}{i}{FIL}'.replace('|', '')), range(k)))
    if MODO == 'muestra':
        for p in Q:
            n = nombres(p)[0]; run('ffmpeg', '-v', 'error', '-y', '-i', foto(n), '-i', T / ('m-' + p['id']) / '0000.png', '-filter_complex', f'[0]{GR}[a];[a][1]overlay', '-frames:v', '1', '-q:v', '3', T / f"m-{p['id']}.jpg")
    if MODO in ('videos', 'monta'):  # monta = reutiliza las capas ya hechas
        with cf.ThreadPoolExecutor(2) as ex:
            for r in ex.map(monta, Q): print(*r, flush=True)
