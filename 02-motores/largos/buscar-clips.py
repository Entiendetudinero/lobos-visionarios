#!/usr/bin/env python3
"""Busca clips y fotos en Pixabay y Pexels, sin repetir los que ya salen en otro vídeo (usados.py).
Lo ejecuta GitHub (clips.yml), donde viven los secretos PIXABAY_KEY y PEXELS_KEY. Sin PEXELS_KEY busca solo en Pixabay.
Uso: python3 buscar-clips.py clips/x.json
Pedido: {"calle": "city night"}  o  {"lobo": {"q": "wolf", "repetir": true, "fotos": 4, "videos": 8}}
Salida: una línea CLIP{json} por candidato: «calle-1» es vídeo y «calle-f1» es foto. Se bajan después, solo los elegidos: python3 bajar-clips.py"""
import json, os, sys, time, urllib.error, urllib.parse, urllib.request
from usados import clave, usados
PIXABAY, PEXELS = (os.environ.get(k, "").strip() for k in ("PIXABAY_KEY", "PEXELS_KEY"))
if not PIXABAY and not PEXELS: sys.exit("Faltan los secretos PIXABAY_KEY y PEXELS_KEY")
if not PEXELS: print("Sin PEXELS_KEY: busco solo en Pixabay")
def pide(banco, url, cab, q):
    try: r = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", **cab}), timeout=90).read())
    except urllib.error.HTTPError as e:  # sin la URL: la de Pixabay lleva la clave
        print(f"⚠️ {banco} respondió {e.code} al buscar «{q}»"); return {}
    time.sleep(.7); return r
def afines(hits, q):
    """Pixabay rellena con pájaros y peces cuando no encuentra más: fuera lo que no comparte ninguna etiqueta con la búsqueda; primero lo que comparte más."""
    raices = {w[:5] for w in q.lower().split() if len(w) > 2}
    nota = lambda h: sum(any(t.startswith(r) for t in h.get("tags", "").lower().replace(",", " ").split()) for r in raices)
    return sorted((h for h in hits if nota(h)), key=lambda h: -nota(h))
def pixabay(q, foto):
    if not PIXABAY: return []
    par = {"key": PIXABAY, "q": q, "safesearch": "true", "per_page": 200, **({"image_type": "photo", "orientation": "horizontal", "min_width": 1920} if foto else {"video_type": "film", "min_width": 1920})}
    r = pide("Pixabay", "https://pixabay.com/api/" + ("" if foto else "videos/") + "?" + urllib.parse.urlencode(par), {}, q).get("hits", [])
    r = afines(r, q)
    if foto: return [{"id": h["id"], "autor": h["user"], "pagina": h["pageURL"], "seg": 0, "ancho": h["webformatWidth"] * 2, "mini": h["webformatURL"], "url": h["largeImageURL"]} for h in r]
    sal = []
    for h in r:
        m, g = h["videos"]["medium"], h["videos"].get("large") or {}
        if m["width"] > m["height"] and h["duration"] >= 6:
            sal.append({"id": h["id"], "autor": h["user"], "pagina": h["pageURL"], "seg": h["duration"], "ancho": m["width"], "mini": h["videos"]["tiny"]["thumbnail"], "url": m["url"], "grande": g.get("url", ""), "ancho_grande": g.get("width", 0)})
    return sal
def pexels(q, foto):
    if not PEXELS: return []
    par = urllib.parse.urlencode({"query": q, "orientation": "landscape", "per_page": 80})
    r = pide("Pexels", f'https://api.pexels.com/v1/{"" if foto else "videos/"}search?{par}', {"Authorization": PEXELS}, q)
    if foto: return [{"id": h["id"], "autor": h["photographer"], "pagina": h["url"], "seg": 0, "ancho": min(h["width"], 1920), "mini": h["src"]["medium"], "url": h["src"]["original"] + "?auto=compress&cs=tinysrgb&w=1920"} for h in r.get("photos", [])]
    sal = []
    for h in r.get("videos", []):
        fs = sorted((f for f in h["video_files"] if f.get("width") and f["width"] > f["height"] and f.get("file_type") == "video/mp4"), key=lambda f: f["width"])
        hd = [f for f in fs if 1280 <= f["width"] <= 1920]
        if hd and h["duration"] >= 6:
            sal.append({"id": h["id"], "autor": h["user"]["name"], "pagina": h["url"], "seg": h["duration"], "ancho": hd[-1]["width"], "mini": h["image"], "url": hd[-1]["link"], "grande": fs[-1]["link"], "ancho_grande": fs[-1]["width"]})
    return sal
def reparte(listas, n, fuera):
    """Una de cada banco por turnos; como mucho 2 del mismo autor, que suelen ser la misma persona y el mismo sitio."""
    sal, autores = [], {}
    listas = [[c for c in l if clave(c["pagina"]) not in fuera] for l in listas]
    while len(sal) < n and any(listas):
        for l in listas:
            while l:
                c = l.pop(0)
                if autores.get(c["autor"], 0) < 2:
                    autores[c["autor"]] = autores.get(c["autor"], 0) + 1; sal.append(c); break
    return sal[:n]
if __name__ == "__main__":
    ya = set(usados()); print(len(ya), "clips o imágenes ya usados: no se ofrecen")
    vistos = set()  # tampoco se repiten entre búsquedas del mismo pedido
    for nombre, p in json.load(open(sys.argv[1], encoding="utf-8")).items():
        p = {"q": p} if isinstance(p, str) else p
        for foto, n in ((False, p.get("videos", 6)), (True, p.get("fotos", 2))):
            if not n: continue
            C = reparte([pexels(p["q"], foto), pixabay(p["q"], foto)], n, vistos | (set() if p.get("repetir") else ya))
            if not C: print(f'⚠️ sin {"fotos" if foto else "clips"} nuevos para «{p["q"]}»')
            for i, c in enumerate(C, 1):
                vistos.add(clave(c["pagina"]))
                print("CLIP" + json.dumps({"n": f'{nombre}-{"f" if foto else ""}{i}', "tipo": "foto" if foto else "video", **c}, ensure_ascii=False))
