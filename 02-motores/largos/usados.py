#!/usr/bin/env python3
"""Clips e imágenes de banco que ya salen en algún vídeo o portada, según los *creditos.txt del repo.
Uso: python3 usados.py   -> los más repetidos"""
import re, subprocess
from pathlib import Path
RAIZ = Path(__file__).resolve().parents[2]
ENLACE = re.compile(r"(pixabay)\.com/(?:[a-z]{2}(?:-[a-z]{2})?/)?(videos?|photos?|[a-z]+)/(?:[^\s/]*-)?(\d+)/?(?=\s|$)", re.I)
OTROS = re.compile(r"(coverr\.co|stocksnap\.io|rawpixel\.com)/\S*?([^\s/?]+)/?(?=[\s?]|$)", re.I)
def clave(url):
    """Pixabay numera por separado vídeos y fotos: «pixabay-v-27400», «pixabay-f-1234». En los demás, el final de la dirección."""
    m = ENLACE.search(url)
    return f'{m[1].lower()}-{"v" if m[2].lower().startswith("video") else "f"}-{m[3]}' if m else (f'{o[1].split(".")[0].lower()}-{o[2]}' if (o := OTROS.search(url)) else None)
def usados(menos=None):
    """{clave: {archivos donde sale}}. Mira esta copia y, si están bajadas, las ramas de los demás hilos."""
    d = {}
    def apunta(texto, donde):
        for l in texto.splitlines():
            k = clave(l)
            if k: d.setdefault(k, set()).add(donde)
    propio = Path(menos).name if menos else None
    for f in RAIZ.glob("0*/**/*creditos.txt"):
        if f.name != propio: apunta(f.read_text(encoding="utf-8"), f.name)
    git = lambda *a: subprocess.run(["git", *a], cwd=RAIZ, capture_output=True, text=True).stdout
    for r in git("for-each-ref", "--format=%(refname)", "refs/remotes/origin").split():
        for l in git("grep", "-E", r"(pixabay|coverr|stocksnap|rawpixel)\.(com|co|io)/", r, "--", "*creditos.txt").splitlines():
            ruta, texto = l[len(r) + 1:].split(":", 1)
            if ruta.rsplit("/", 1)[-1] != propio: apunta(texto, ruta.rsplit("/", 1)[-1])
    return d
if __name__ == "__main__":
    d = usados(); print(len(d), "clips o imágenes ya usados")
    for k, v in sorted(d.items(), key=lambda x: -len(x[1]))[:15]: print(k, len(v), sorted(v)[:6])
