#!/usr/bin/env python3
"""Baja de Pixabay los clips de un vídeo largo. Lo ejecuta GitHub (clips.yml), donde vive el secreto PIXABAY_KEY.
Uso: python3 buscar-clips.py clips/x.json salida/     Pedido: {"nombre": "city night"} -> salida/nombre-1.mp4 a -3.mp4 para elegir, y creditos.json"""
import json, os, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path
clave = os.environ.get("PIXABAY_KEY", "").strip()
if not clave: sys.exit("Falta el secreto PIXABAY_KEY")
UA, cred = {"User-Agent": "Mozilla/5.0"}, []
def abre(u): return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=90).read()
sal = Path(sys.argv[2]); sal.mkdir(parents=True, exist_ok=True)
for nombre, q in json.load(open(sys.argv[1])).items():
    par = urllib.parse.urlencode({"key": clave, "q": q, "video_type": "film", "min_width": 1920, "safesearch": "true", "per_page": 10})
    try: r = json.loads(abre("https://pixabay.com/api/videos/?" + par))
    except urllib.error.HTTPError as e: sys.exit(f"Pixabay respondió {e.code} al buscar «{q}»")  # sin la URL: lleva la clave
    buenos = [h for h in r["hits"] if h["videos"]["medium"]["width"] > h["videos"]["medium"]["height"] and h["duration"] >= 6][:3]
    print(f"{nombre}: {len(buenos)} de {r['totalHits']} para «{q}»")
    for i, h in enumerate(buenos, 1):
        (sal / f"{nombre}-{i}.mp4").write_bytes(abre(h["videos"]["medium"]["url"]))
        cred.append({"archivo": f"{nombre}-{i}.mp4", "autor": h["user"], "pagina": h["pageURL"]})
    time.sleep(1)
json.dump(cred, open(sal / "creditos.json", "w"), ensure_ascii=False, indent=1)
