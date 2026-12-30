#!/usr/bin/env python3
"""
Almacén de vídeos: los MP4 viven en "releases" de GitHub (gratis, sin límite de tamaño total),
no en la web de GitHub Pages, que admite 1 GB.

03-contenido/medios.json dice qué vídeo está en el almacén. La clave es la ruta sin
"03-contenido/aprobado/" ni "03-contenido/publicado/", para que valga antes y después de publicar.

  python3 05-publicador/medios.py estado               # qué hay aquí y qué hay en el almacén
  python3 05-publicador/medios.py guardar              # sube y quita de aquí lo publicado y lo que falta más de 2 días
  python3 05-publicador/medios.py subir RUTA [RUTA…]   # guarda solo esos vídeos (03-contenido/aprobado/x.mp4)
  python3 05-publicador/medios.py traer RUTA DESTINO   # baja un vídeo del almacén

Nada se quita de aquí sin comprobar antes que la copia subida es idéntica (SHA-256).
"guardar" y "subir" usan el programa `gh`, con GH_TOKEN.
"""
import hashlib, json, os, re, subprocess, sys, tempfile, time, urllib.parse, urllib.request
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

RAIZ = Path(__file__).resolve().parent.parent
INDICE = RAIZ / "03-contenido" / "medios.json"
REPO = os.environ.get("GITHUB_REPOSITORY", "Entiendetudinero/lobos-visionarios")
DIAS = 2          # lo que sale en menos de 2 días se queda también aquí, como segunda vía
SEGUNDOS = 480    # tope por ejecución: lo que falte se guarda en la siguiente
FUERA = ("videos-largos/",)  # las partes de los vídeos largos las gestiona youtube-largo.py


def clave(ruta):
    for p in ("03-contenido/aprobado/", "03-contenido/publicado/"):
        if ruta.startswith(p):
            return ruta[len(p):]
    return ruta


def indice():
    return json.loads(INDICE.read_text(encoding="utf-8")) if INDICE.exists() else {}


def huella(f):
    h = hashlib.sha256()
    with open(f, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def enlace(m):
    return f"https://github.com/{REPO}/releases/download/{m['tag']}/{urllib.parse.quote(m['nombre'])}"


def existe(ruta):
    return (RAIZ / ruta).exists() or clave(ruta) in indice()


def local(ruta):
    """Ruta en disco de un archivo del calendario. Si está en el almacén, lo baja a una
    carpeta temporal (fuera del repo, para que no se vuelva a guardar en git)."""
    f = RAIZ / ruta
    if f.exists():
        return f
    m = indice().get(clave(ruta))
    if not m:
        raise RuntimeError(f"No existe el archivo {ruta} (ni aquí ni en el almacén de vídeos)")
    destino = Path(tempfile.gettempdir()) / "lobos-medios" / m["nombre"]
    if destino.exists() and huella(destino) == m["sha256"]:
        return destino
    destino.parent.mkdir(parents=True, exist_ok=True)
    fallo = ""
    for intento in range(3):
        try:
            with urllib.request.urlopen(enlace(m), timeout=120) as r, open(destino, "wb") as fh:
                while b := r.read(1 << 20):
                    fh.write(b)
            if huella(destino) == m["sha256"]:
                return destino
            fallo = "la copia bajada no coincide"
        except OSError as e:
            fallo = str(e)
        time.sleep(5 * (intento + 1))
    raise RuntimeError(f"No pude bajar {ruta} del almacén: {fallo}")


def gh(*a):
    r = subprocess.run(["gh", "api", *a], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"GitHub: {(r.stderr or r.stdout).strip()[:300]}")
    return json.loads(r.stdout or "{}")


def almacen(tag):
    """La release del mes; la crea si no existe. (Cada release admite 1000 archivos.)"""
    try:
        return gh(f"repos/{REPO}/releases/tags/{tag}")["id"]
    except RuntimeError as e:
        if "404" not in str(e):
            raise
    return gh("-X", "POST", f"repos/{REPO}/releases", "-f", f"tag_name={tag}", "-f", "target_commitish=main",
              "-f", f"name=Almacén de vídeos {tag[7:]}", "-F", "prerelease=true",
              "-f", "body=Vídeos del calendario. Los usa el robot (05-publicador/medios.py): no borrar.")["id"]


def subir(f, rel_id, tag):
    h = huella(f)
    tam = f.stat().st_size
    nombre = f"{h[:10]}-" + re.sub(r"[^A-Za-z0-9._-]+", "-", f.name)  # GitHub cambia los caracteres raros
    url = f"https://uploads.github.com/repos/{REPO}/releases/{rel_id}/assets?name={urllib.parse.quote(nombre)}"
    try:
        r = gh("-X", "POST", url, "-H", "Content-Type: video/mp4", "--input", str(f))
    except RuntimeError as e:
        if "already_exists" not in str(e):
            raise
        r = None  # se subió en una ejecución que no llegó a guardar el índice
        for pag in range(1, 11):
            lista = gh(f"repos/{REPO}/releases/{rel_id}/assets?per_page=100&page={pag}")
            r = next((x for x in lista if x["name"] == nombre), None)
            if r or len(lista) < 100:
                break
        if not r:
            raise RuntimeError(f"{nombre}: GitHub dice que existe, pero no aparece") from None
    if r.get("state") != "uploaded" or r.get("size") != tam or r.get("digest") != f"sha256:{h}":
        raise RuntimeError(f"{nombre}: la copia subida no se pudo comprobar ({r.get('state')}, {r.get('size')} de {tam})")
    return {"tag": tag, "nombre": r["name"], "bytes": tam, "sha256": h}


def videos():
    for carpeta in ("publicado", "aprobado"):
        for f in sorted((RAIZ / "03-contenido" / carpeta).rglob("*.mp4")):
            ruta = f.relative_to(RAIZ).as_posix()
            if not clave(ruta).startswith(FUERA):
                yield f, ruta


def se_quedan(ahora=None):
    """Claves que siguen aquí: lo no publicado que sale pronto (o ya debería haber salido)."""
    cal = json.loads((RAIZ / "04-calendario/calendario.json").read_text(encoding="utf-8"))
    tope = (ahora or datetime.now(ZoneInfo("Europe/Madrid"))) + timedelta(days=DIAS)
    quedan = set()
    for it in cal["items"]:
        if it["estado"] in ("publicado", "archivado"):
            continue
        cuando = datetime.fromisoformat(f"{it['fecha']}T{it.get('hora') or '00:00'}").replace(tzinfo=ZoneInfo(it.get("zona", "Europe/Madrid")))
        if cuando <= tope:
            quedan |= {clave(a) for a in it.get("archivos", [])}
    return quedan


def guardar(lista, quitar=True):
    ind, tag = indice(), f"medios-{datetime.now():%Y-%m}"
    rel_id, inicio, n, tam, fallos = None, time.time(), 0, 0, 0
    try:
        for f, ruta in lista:
            if time.time() - inicio > SEGUNDOS:
                print("Tope de tiempo: el resto, en la próxima ejecución")
                break
            k = clave(ruta)
            if ind.get(k, {}).get("sha256") != huella(f):
                try:
                    rel_id = rel_id or almacen(tag)
                    ind[k] = subir(f, rel_id, tag)
                except RuntimeError as e:  # el vídeo se queda donde está
                    fallos += 1
                    print(f"::warning::No se guardó {ruta}: {e}")
                    if fallos == 3:
                        break
                    continue
                INDICE.write_text(json.dumps(ind, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
            tam += f.stat().st_size
            n += 1
            if quitar:
                f.unlink()
            print("  guardado:", ruta, flush=True)
    finally:
        print(f"Almacén: {n} vídeos, {tam / 1e6:.0f} MB" + (" fuera de la web" if quitar else ""))
    return 0


def main(a):
    if a[:1] == ["guardar"]:
        quedan = se_quedan()
        return guardar([(f, r) for f, r in videos() if clave(r) not in quedan])
    if a[:1] == ["subir"] and a[1:]:
        return guardar([(RAIZ / r, r) for r in a[1:]], quitar=False)
    if a[:1] == ["traer"] and len(a) == 3:
        Path(a[2]).write_bytes(local(a[1]).read_bytes())
        return 0
    if a[:1] == ["estado"]:
        aqui, quedan = list(videos()), se_quedan()
        fuera = [f for f, r in aqui if clave(r) not in quedan]
        print(f"Aquí: {len(aqui)} vídeos, {sum(f.stat().st_size for f, _ in aqui) / 1e6:.0f} MB")
        print(f"Pasarían al almacén: {len(fuera)}, {sum(f.stat().st_size for f in fuera) / 1e6:.0f} MB")
        print(f"Ya en el almacén: {len(indice())}, {sum(m['bytes'] for m in indice().values()) / 1e6:.0f} MB")
        return 0
    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
