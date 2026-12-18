#!/usr/bin/env python3
"""Busca y baja un clip vertical gratis de Pexels (licencia Pexels: uso comercial, sin atribución obligatoria)
y lo deja listo como fondo para reels-pro.
Uso: python3 stock.py "busqueda en inglés" clips/nombre [duracion_s] [n_resultado]
La clave va como Network secret del entorno (host api.pexels.com, cabecera Authorization) o en PEXELS_KEY.
Imprime el JSON a pegar en la escena: {"clip": "...", "clipN": N} y guarda la fuente en clips/nombre/fuente.txt."""
import json, os, subprocess, sys, urllib.parse, urllib.request
q, dest = sys.argv[1], sys.argv[2]
dur = float(sys.argv[3]) if len(sys.argv) > 3 else 6
pick = int(sys.argv[4]) if len(sys.argv) > 4 else 0
url = 'https://api.pexels.com/videos/search?' + urllib.parse.urlencode({'query': q, 'orientation': 'portrait', 'size': 'medium', 'per_page': 15})
req = urllib.request.Request(url, headers={'User-Agent': 'reels-pro'})
if os.environ.get('PEXELS_KEY'): req.add_header('Authorization', os.environ['PEXELS_KEY'])
data = json.load(urllib.request.urlopen(req, timeout=30))
vids = [v for v in data.get('videos', []) if v.get('duration', 0) >= 4]
if not vids: sys.exit('Sin resultados para: ' + q)
v = vids[min(pick, len(vids) - 1)]
files = [f for f in v['video_files'] if f.get('height') and f['height'] >= f.get('width', 0) and f['height'] <= 2000]
f = max(files or v['video_files'], key=lambda f: f.get('height') or 0)
tmp = f'/tmp/stock_{os.getpid()}.mp4'
urllib.request.urlretrieve(f['link'], tmp)
n = subprocess.run([os.path.join(os.path.dirname(__file__), 'clip.sh'), tmp, dest, '0', str(dur)], capture_output=True, text=True, check=True).stdout.strip()
os.remove(tmp)
open(os.path.join(dest, 'fuente.txt'), 'w').write(f"Pexels · {v['url']} · autor: {v['user']['name']} · búsqueda: {q}\n")
print(json.dumps({'clip': dest, 'clipN': int(n)}), '|', v['url'], '|', v['user']['name'])
