#!/usr/bin/env python3
"""Busca y baja un clip gratis de Pixabay (con PIXABAY_KEY) o de Pexels (licencias de uso comercial, sin atribución obligatoria)
y lo deja listo como fondo para reels-pro.
Uso: python3 stock.py "busqueda en inglés" clips/nombre [duracion_s] [n_resultado]
Pixabay: variable de entorno PIXABAY_KEY. Pexels: Network secret (api.pexels.com, cabecera Authorization) o PEXELS_KEY.
Imprime el JSON a pegar en la escena: {"clip": "...", "clipN": N} y guarda la fuente en clips/nombre/fuente.txt."""
import json, os, subprocess, sys, urllib.parse, urllib.request
q, dest = sys.argv[1], sys.argv[2]
dur = float(sys.argv[3]) if len(sys.argv) > 3 else 6
pick = int(sys.argv[4]) if len(sys.argv) > 4 else 0
if os.environ.get('PIXABAY_KEY'):
    url = 'https://pixabay.com/api/videos/?' + urllib.parse.urlencode({'key': os.environ['PIXABAY_KEY'], 'q': q, 'video_type': 'film', 'safesearch': 'true', 'per_page': 20})
    hits = [h for h in json.load(urllib.request.urlopen(url, timeout=30)).get('hits', []) if h.get('duration', 0) >= 4]
    if not hits: sys.exit('Sin resultados para: ' + q)
    hits.sort(key=lambda h: -(h['videos']['large'].get('height', 0) >= h['videos']['large'].get('width', 1)))  # verticales primero
    h = hits[min(pick, len(hits) - 1)]; vv = h['videos']
    link = (vv.get('large') or {}).get('url') or vv['medium']['url']
    page, autor, src = h['pageURL'], h.get('user', ''), 'Pixabay'
else:
    url = 'https://api.pexels.com/videos/search?' + urllib.parse.urlencode({'query': q, 'orientation': 'portrait', 'size': 'medium', 'per_page': 15})
    req = urllib.request.Request(url, headers={'User-Agent': 'reels-pro'})
    if os.environ.get('PEXELS_KEY'): req.add_header('Authorization', os.environ['PEXELS_KEY'])
    data = json.load(urllib.request.urlopen(req, timeout=30))
    vids = [v for v in data.get('videos', []) if v.get('duration', 0) >= 4]
    if not vids: sys.exit('Sin resultados para: ' + q)
    v = vids[min(pick, len(vids) - 1)]
    files = [f for f in v['video_files'] if f.get('height') and f['height'] >= f.get('width', 0) and f['height'] <= 2000]
    f = max(files or v['video_files'], key=lambda f: f.get('height') or 0)
    link, page, autor, src = f['link'], v['url'], v['user']['name'], 'Pexels'
tmp = f'/tmp/stock_{os.getpid()}.mp4'
urllib.request.urlretrieve(link, tmp)
n = subprocess.run([os.path.join(os.path.dirname(__file__), 'clip.sh'), tmp, dest, '0', str(dur)], capture_output=True, text=True, check=True).stdout.strip()
os.remove(tmp)
open(os.path.join(dest, 'fuente.txt'), 'w').write(f"{src} · {page} · autor: {autor} · búsqueda: {q}\n")
print(json.dumps({'clip': dest, 'clipN': int(n)}), '|', src, page, '|', autor)
