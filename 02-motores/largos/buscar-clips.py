#!/usr/bin/env python3
"""Busca en Pixabay los clips de un vídeo largo. Lo ejecuta GitHub (clips.yml), donde vive el secreto PIXABAY_KEY.
Uso: python3 buscar-clips.py clips/x.json     Pedido: {"nombre": "city night"} -> una línea CLIP{json} por candidato, con miniatura y enlace.
Los archivos se bajan después, solo los elegidos: python3 bajar-clips.py"""
import json, os, sys, time, urllib.error, urllib.parse, urllib.request
clave = os.environ.get("PIXABAY_KEY", "").strip()
if not clave: sys.exit("Falta el secreto PIXABAY_KEY")
UA = {"User-Agent": "Mozilla/5.0"}
def abre(u): return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=90).read()
for nombre, q in json.load(open(sys.argv[1])).items():
    par = urllib.parse.urlencode({"key": clave, "q": q, "video_type": "film", "min_width": 1920, "safesearch": "true", "per_page": 20})
    try: r = json.loads(abre("https://pixabay.com/api/videos/?" + par))
    except urllib.error.HTTPError as e: sys.exit(f"Pixabay respondió {e.code} al buscar «{q}»")  # sin la URL: lleva la clave
    buenos = [h for h in r["hits"] if h["videos"]["medium"]["width"] > h["videos"]["medium"]["height"] and h["duration"] >= 6][:6]
    for i, h in enumerate(buenos, 1):
        m = h["videos"]["medium"]
        print("CLIP" + json.dumps({"n": f"{nombre}-{i}", "id": h["id"], "autor": h["user"], "pagina": h["pageURL"], "seg": h["duration"], "ancho": m["width"], "mini": h["videos"]["tiny"]["thumbnail"], "url": m["url"], "grande": h["videos"].get("large", {}).get("url", ""), "ancho_grande": h["videos"].get("large", {}).get("width", 0)}, ensure_ascii=False))
    time.sleep(.7)
