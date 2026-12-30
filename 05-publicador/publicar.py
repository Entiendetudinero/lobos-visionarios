#!/usr/bin/env python3
"""
Publicador propio de Lobos Visionarios IA (sin pagar a nadie).

Lee 04-calendario/calendario.json y publica en Instagram, con la API oficial,
las piezas que estén en estado "aprobado" y cuya fecha/hora ya haya llegado.
Después marca la pieza como "publicado" (o "error") en el calendario.

Si la pieza lleva "facebook" o "tiktok" en "redes", justo después la sube también:
  - Facebook: a la página, con la API de páginas de Meta (Reels, fotos y carruseles).
  - TikTok: a la bandeja de borradores de TikTok (Content Posting API, "upload").
    Te llega una notificación en la app y la publicas con un toque (y puedes
    ponerle un sonido en tendencia). Sin TikTok configurado queda como "manual"
    y aparece en la página del móvil: <MEDIA_BASE_URL>/movil/
  - YouTube: si está conectado, cada reel sale también como Short público en el canal,
    sin tener que poner "youtube" en "redes" ("youtube": false en la pieza lo evita).
Si "redes" no incluye "instagram" (p. ej. ["tiktok"]), la pieza solo sale en las redes que ponga.
El resultado de cada red se guarda en "estado_redes". Un fallo en Facebook,
TikTok o YouTube nunca cambia el estado de Instagram.

Los vídeos se envían a cada red desde aquí, byte a byte: no hace falta que estén en GitHub Pages.
Si ya no están en el repo, se bajan del almacén (ver medios.py). Las imágenes sí se leen de Pages.

Solo usa la librería estándar de Python 3.9+: no hay nada que instalar.

Variables de entorno:
  IG_TOKEN       token de larga duración de Instagram (obligatorio para publicar)
  MEDIA_BASE_URL URL pública donde están los archivos del repo, por ejemplo
                 https://TU-USUARIO.github.io/lobos-visionarios  (GitHub Pages)
  IG_USER_ID     ID de la cuenta de Instagram (solo con inicio de sesión unificado)
  IG_API_VERSION opcional, por defecto v27.0
  FB_PAGE_ID     ID de la página de Facebook (opcional: sin él no se sube a Facebook)
  FB_PAGE_TOKEN  token de la página con pages_manage_posts (si falta, prueba con IG_TOKEN)
  TIKTOK_CLIENT_KEY, TIKTOK_CLIENT_SECRET, TIKTOK_REFRESH_TOKEN
                 app de TikTok con el permiso video.upload (opcional)
  YOUTUBE_CLIENT_ID, YOUTUBE_CLIENT_SECRET, YOUTUBE_REFRESH_TOKEN
                 cliente OAuth de Google con youtube.upload y youtube.readonly
                 (opcional, ver 00-docs/guia-youtube.md)
  YOUTUBE_CHANNEL_ID
                 canal donde publicar. Sin él, YouTube solo se comprueba: es el
                 seguro para no publicar en el canal equivocado

Comandos:
  python3 05-publicador/publicar.py revisar        # qué toca publicar (no publica)
  python3 05-publicador/publicar.py publicar       # publica lo que ya toca
  python3 05-publicador/publicar.py publicar --id LV-001   # fuerza una pieza aprobada
  python3 05-publicador/publicar.py token          # comprueba el token y la cuenta
  python3 05-publicador/publicar.py renovar-token  # renueva el token (+60 días) y lo imprime
  python3 05-publicador/publicar.py limite         # cuántas publicaciones por API te quedan hoy
  python3 05-publicador/publicar.py csv            # regenera calendario.csv desde el JSON
  python3 05-publicador/publicar.py redes          # comprueba Facebook, TikTok y YouTube (no publica)
  python3 05-publicador/publicar.py redes --id LV-008 --red facebook   # reintenta una red
  python3 05-publicador/publicar.py tiktok-enlace            # enlace para autorizar TikTok (una vez)
  python3 05-publicador/publicar.py tiktok-conectar CODIGO   # cambia el código por el refresh token
"""
import csv, json, os, re, sys, time, urllib.parse, urllib.request, urllib.error
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from concurrent.futures import ThreadPoolExecutor

import medios

RAIZ = Path(__file__).resolve().parent.parent
CAL = RAIZ / "04-calendario" / "calendario.json"
CSV = RAIZ / "04-calendario" / "calendario.csv"
VER = os.environ.get("IG_API_VERSION", "v27.0")
# Dos formas de conectar (ver guía, paso 4):
#  - Inicio de sesión UNIFICADO (recomendado por Meta desde 2026): define IG_USER_ID -> graph.facebook.com
#  - Inicio de sesión de Instagram (anterior): sin IG_USER_ID -> graph.instagram.com
IG_USER_ID = os.environ.get("IG_USER_ID", "").strip()
API = f"https://graph.facebook.com/{VER}" if IG_USER_ID else f"https://graph.instagram.com/{VER}"


def mi_id():
    return IG_USER_ID or llamar("GET", "me", fields="user_id")["user_id"]


def log(*a):
    print(datetime.now().strftime("%H:%M:%S"), *a, flush=True)


def llamar(metodo, ruta, **params):
    token = os.environ.get("IG_TOKEN")
    if not token:
        sys.exit("Falta IG_TOKEN (ver 00-docs/guia-publicacion-gratis.md, paso 4).")
    params["access_token"] = token
    url = ruta if ruta.startswith("http") else f"{API}/{ruta}"
    datos = urllib.parse.urlencode({k: v for k, v in params.items() if v not in (None, "")}).encode()
    if metodo == "GET":
        req = urllib.request.Request(url + "?" + datos.decode())
    else:
        req = urllib.request.Request(url, data=datos, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        cuerpo = e.read().decode(errors="replace")
        raise RuntimeError(f"HTTP {e.code} en {ruta}: {cuerpo}") from None


def cargar():
    return json.loads(CAL.read_text(encoding="utf-8"))


def guardar(cal):
    CAL.write_text(json.dumps(cal, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    exportar_csv(cal)
    exportar_movil(cal)


MOVIL = RAIZ / "movil" / "piezas.json"


def exportar_movil(cal):
    """Datos de la página del móvil (movil/index.html): vídeos y textos listos para TikTok y Facebook."""
    hoy = datetime.now(ZoneInfo("Europe/Madrid")).date().isoformat()
    piezas = []
    for it in cal["items"]:
        if it["estado"] not in ("aprobado", "publicado", "manual") or not it.get("archivos"):
            continue
        piezas.append({
            "id": it["id"], "fecha": it["fecha"], "hora": it["hora"], "formato": it["formato"],
            "titulo": it["titulo"], "estado": it["estado"], "archivos": it["archivos"],
            "redes": it.get("redes", []), "estado_redes": it.get("estado_redes", {}),
            "instagram": (re.findall(r"https://www\.instagram\.com/\S+", it.get("notas", "")) or [""])[-1],
            "textos": {r: pie_para(it, r) for r in ("tiktok", "facebook")},
        })
    piezas.sort(key=lambda x: (x["fecha"], x["hora"]))  # en orden: así TikTok cuenta la historia desde el principio
    MOVIL.parent.mkdir(exist_ok=True)
    MOVIL.write_text(json.dumps({"generado": hoy, "piezas": piezas}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def exportar_csv(cal):
    items = cal["items"]
    cols = list(dict.fromkeys(k for it in items for k in it))
    def celda(v):
        if isinstance(v, list):
            return "|".join(v)
        if isinstance(v, dict):
            return " ".join(f"{k}={(x or {}).get('estado', x) if isinstance(x, dict) else x}" for k, x in v.items())
        return "" if v is None else v
    with CSV.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(cols)
        for it in items:
            w.writerow([celda(it.get(k, "")) for k in cols])


def momento(it):
    return datetime.fromisoformat(f"{it['fecha']}T{it['hora']}").replace(tzinfo=ZoneInfo(it.get("zona", "Europe/Madrid")))


def pendientes(cal, forzar_id=None):
    ahora = datetime.now(ZoneInfo("Europe/Madrid"))
    for it in cal["items"]:
        if it["estado"] != "aprobado":
            continue
        if forzar_id and it["id"] != forzar_id:
            continue
        if forzar_id or momento(it) <= ahora:
            yield it


def url_publica(ruta):
    base = os.environ.get("MEDIA_BASE_URL", "").rstrip("/")
    if not base:
        sys.exit("Falta MEDIA_BASE_URL (la web pública de GitHub Pages del repo).")
    if not (RAIZ / ruta).exists():
        m = medios.indice().get(medios.clave(ruta))
        if not m:
            raise RuntimeError(f"No existe el archivo {ruta}")
        return medios.enlace(m)
    return base + "/" + urllib.parse.quote(ruta)


def crear_con_reintento(*a, **k):
    """Instagram a veces no logra descargar un archivo de Pages a la primera: reintenta 3 veces."""
    for intento in range(3):
        try:
            return llamar(*a, **k)["id"]
        except RuntimeError as e:
            if "2207052" not in str(e) or intento == 2:
                raise
            log("  Instagram no pudo descargar el archivo; reintento en 20 s")
            time.sleep(20)


def esperar(contenedor):
    # Meta pide consultar como mucho una vez por minuto; los vídeos tardan 1-3 min.
    for intento in range(10):
        st = llamar("GET", contenedor, fields="status_code,status").get("status_code")
        log("  estado del contenedor:", st)
        if st == "FINISHED":
            return
        if st in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Instagram rechazó el archivo ({st}). Revisa formato y tamaño.")
        time.sleep(8 if intento == 0 else (30 if intento < 3 else 60))
    raise RuntimeError("El vídeo no terminó de procesarse a tiempo; se reintentará en la próxima ejecución.")


def subir_bytes(url, ruta, token):
    """Envía un vídeo a rupload.facebook.com (Instagram y Facebook usan el mismo sistema)."""
    f = medios.local(ruta)
    req = urllib.request.Request(url, data=f.read_bytes(), method="POST", headers={
        "Authorization": f"OAuth {token}", "offset": "0", "file_size": str(f.stat().st_size),
        "Content-Type": "application/octet-stream"})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            d = json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP {e.code} al enviar el vídeo: {e.read().decode(errors='replace')[:300]}") from None
    except (OSError, ValueError) as e:
        raise RuntimeError(f"Se cortó el envío del vídeo: {e}") from None
    if not d.get("success"):
        raise RuntimeError(f"El envío del vídeo no terminó: {str(d)[:300]}")


def contenedor_video(ig_id, ruta, **params):
    """Crea el contenedor de un vídeo y espera a que esté listo. Primero envía el archivo, dos veces
    si hace falta (Meta falla a ratos: LV-047, 30 dic); si no, usa su dirección pública, que es la
    de Pages o, si el vídeo ya no está aquí, la del almacén."""
    for intento in range(2 if IG_USER_ID else 0):
        try:
            return enviar_video(ig_id, ruta, **params)
        except RuntimeError as e:
            if "collaborator" in str(e).lower():
                raise
            log("  ⚠️ el envío directo falló;", "reintento en 20 s:" if intento == 0 else "pruebo con la dirección pública:", e)
            if intento == 0:
                time.sleep(20)
    c = crear_con_reintento("POST", f"{ig_id}/media", video_url=url_publica(ruta), **params)
    esperar(c)
    return c


def enviar_video(ig_id, ruta, **params):
    r = llamar("POST", f"{ig_id}/media", upload_type="resumable", **params)
    subir_bytes(r.get("uri") or f"https://rupload.facebook.com/ig-api-upload/{VER}/{r['id']}", ruta, os.environ["IG_TOKEN"])
    esperar(r["id"])
    return r["id"]


def crear(ig_id, it):
    pie = it["pie"] + ("\n\n" + it["hashtags"] if it.get("hashtags") else "")
    extra = {}
    if it.get("colaboradores"):
        extra["collaborators"] = json.dumps(it["colaboradores"])
    if it.get("ia", True):
        # Etiqueta "Hecho con IA" (Meta, dic 2026): lo realista sin etiqueta pierde recomendaciones.
        extra["is_ai_generated"] = "true"
    archivos = it["archivos"]
    fmt = it["formato"]
    if fmt == "reel":
        base = dict(media_type="REELS", caption=pie, share_to_feed="true", **extra)
        if it.get("portada"):  # sin portada, Instagram enseña el primer fotograma (oscuro y sin titular)
            try:
                return contenedor_video(ig_id, archivos[0], cover_url=url_publica(it["portada"]), **base)
            except RuntimeError as e:
                log("  ⚠️ no salió con portada; la publico sin ella:", e)
        return contenedor_video(ig_id, archivos[0], **base)
    if fmt == "imagen":
        c = crear_con_reintento("POST", f"{ig_id}/media", image_url=url_publica(archivos[0]), caption=pie, **extra)
        esperar(c)
        return c
    if fmt == "historia":
        if archivos[0].endswith(".mp4"):
            return contenedor_video(ig_id, archivos[0], media_type="STORIES")
        c = llamar("POST", f"{ig_id}/media", media_type="STORIES", image_url=url_publica(archivos[0]))["id"]
        esperar(c)
        return c
    if fmt == "carrusel":
        if not 2 <= len(archivos) <= 20:
            raise RuntimeError("Un carrusel necesita entre 2 y 20 archivos.")
        hijos = []
        for a in archivos:
            if a.endswith(".mp4"):
                h = contenedor_video(ig_id, a, media_type="VIDEO", is_carousel_item="true")
            else:
                h = crear_con_reintento("POST", f"{ig_id}/media", is_carousel_item="true", image_url=url_publica(a))
                esperar(h)
            hijos.append(h)
        c = llamar("POST", f"{ig_id}/media", media_type="CAROUSEL", children=",".join(hijos), caption=pie, **extra)["id"]
        esperar(c)
        return c
    raise RuntimeError(f"Formato no soportado: {fmt}")


def archivar(it):
    """Mueve lo publicado de 03-contenido/aprobado a 03-contenido/publicado.
    Un carrusel (carpeta propia) se mueve entero; en carpetas compartidas
    (p. ej. historias-animadas) solo se mueven los archivos de esta pieza."""
    apr, pub = RAIZ / "03-contenido/aprobado", RAIZ / "03-contenido/publicado"
    propios = {Path(a).relative_to("03-contenido/aprobado") for a in it["archivos"] if a.startswith("03-contenido/aprobado/")}
    nuevos, movidos = [], set()
    for a in it["archivos"]:
        if not a.startswith("03-contenido/aprobado/"):
            nuevos.append(a)
            continue
        rel = Path(a).relative_to("03-contenido/aprobado")
        top = rel.parts[0]
        carpeta = apr / top
        if len(rel.parts) > 1 and carpeta.is_dir():
            tallos = {p.with_suffix("").name for p in propios if p.parts[0] == top}
            ajenos = [f for f in carpeta.rglob("*") if f.is_file() and f.with_suffix("").name not in tallos]
            if not ajenos and top not in movidos:  # carpeta solo de esta pieza (carrusel)
                if (pub / top).exists():
                    for f in carpeta.rglob("*"):
                        if f.is_file():
                            d = pub / f.relative_to(apr); d.parent.mkdir(parents=True, exist_ok=True); f.rename(d)
                else:
                    carpeta.rename(pub / top)
                movidos.add(top)
            elif ajenos:  # carpeta compartida: solo este archivo
                for f in carpeta.glob(str(Path(*rel.parts[1:]).with_suffix("")) + ".*"):
                    d = pub / f.relative_to(apr); d.parent.mkdir(parents=True, exist_ok=True); f.rename(d)
        elif (apr / rel).exists():
            (pub / rel).parent.mkdir(parents=True, exist_ok=True)
            (apr / rel).rename(pub / rel)
        nuevos.append(str(Path("03-contenido/publicado") / rel))
    it["archivos"] = nuevos


def en_instagram(it):
    return "instagram" in (it.get("redes") or ["instagram"])


def publicar_sin_instagram(it):
    """Pieza que no va a Instagram (p. ej. "redes": ["tiktok"]). Devuelve 1 si alguna red falla."""
    otras_redes(it)
    errores = [f"{r}: {(it.get('estado_redes', {}).get(r) or {}).get('error', 'sin subir')}" for r in it["redes"]
               if (it.get("estado_redes", {}).get(r) or {}).get("estado") not in ("publicado", "en-bandeja", "manual")]
    if errores:
        it["estado"] = "error"
        it["notas"] = (it.get("notas", "") + f" [ERROR {datetime.now():%d/%m %H:%M}] " + "; ".join(errores)).strip()[:900]
        return 1
    it.update(estado="publicado", publicado_en=datetime.now(ZoneInfo("Europe/Madrid")).isoformat(timespec="minutes"))
    archivar(it)
    return 0


def cmd_publicar(forzar_id=None):
    cal = cargar()
    cola = list(pendientes(cal, forzar_id))
    if not cola:
        log("Nada que publicar ahora.")
        return 0
    ig_id = mi_id() if any(en_instagram(it) for it in cola) else None
    fallos = 0
    for it in cola:
        log(f"Publicando {it['id']} · {it['formato']} · {it['titulo']}")
        if not en_instagram(it):
            fallos += publicar_sin_instagram(it)
            guardar(cal)
            continue
        try:
            cont = crear(ig_id, it)
            media = llamar("POST", f"{ig_id}/media_publish", creation_id=cont)["id"]
            link = llamar("GET", media, fields="permalink").get("permalink", "")
            it.update(estado="publicado", publicado_id=media,
                      publicado_en=datetime.now(ZoneInfo("Europe/Madrid")).isoformat(timespec="minutes"),
                      notas=(it.get("notas", "") + f" {link}").strip())
            log("  ✅ publicado:", link)
            guardar(cal)
            otras_redes(it)  # antes de archivar: Pages aún sirve los archivos en su ruta de aprobado
            archivar(it)
            guardar(cal)
        except RuntimeError as e:
            if it.get("colaboradores") and "collaborator" in str(e).lower():
                log("  colaboradores no aceptados por la API; reintento sin ellos")
                it["colaboradores"] = []
                cola.append(it)
                continue
            fallos += 1
            it["estado"] = "error"
            it["notas"] = (it.get("notas", "") + f" [ERROR {datetime.now():%d/%m %H:%M}] {e}").strip()[:900]
            log("  ❌", e)
        except Exception as e:  # noqa: BLE001
            fallos += 1
            it["estado"] = "error"  # no se reintenta solo: corrige y vuelve a poner "aprobado"
            it["notas"] = (it.get("notas", "") + f" [ERROR {datetime.now():%d/%m %H:%M}] {e}").strip()[:900]
            log("  ❌", e)
        guardar(cal)
    return 1 if fallos else 0


# ---------------------------------------------------------------- otras redes
ENLACE_IG = "@lobosvisionariosia"
WEB_YT = "lobosvisionarios.es/yt"  # guía gratis; en los Shorts el enlace no se pulsa, así que va corto para escribirlo


def llamada(red, palabra):
    """Lo que sustituye a "Comenta X" fuera de Instagram."""
    if red == "youtube":
        return "👉 El curso, en lobosvisionarios.es" if palabra == "CURSO" else f"👉 Guía gratis: {WEB_YT}"
    ig = f"👉 Comenta {palabra} en mi Instagram {ENLACE_IG} y te lo mando 📩"
    # En Facebook, sin URL en el texto: a las páginas sin suscripción les limitan las publicaciones con enlace (sept 2026)
    return ig + "\nO entra en el perfil de esta página: ahí tienes el enlace 🐺" if red == "facebook" else ig


def pie_para(it, red):
    """Texto para Facebook/TikTok/YouTube. ManyChat solo responde en Instagram, así que
    "Comenta X" se cambia por una invitación a Instagram (salvo pie_<red> propio)."""
    if it.get(f"pie_{red}"):
        texto = it[f"pie_{red}"]
    else:
        lineas = []
        for l in it["pie"].split("\n"):
            # las líneas entre comillas son ejemplos (p. ej. el prompt), no llamadas a la acción
            m = None if l.lstrip().startswith(('"', '“')) else re.search(r'[Cc]omenta\s+"?([A-ZÁÉÍÓÚÑ]{2,})"?', l)
            lineas.append(llamada(red, m.group(1)) if m else l)
        texto = "\n".join(lineas)
    tags = it.get("hashtags", "")
    if red == "youtube" and "lobosvisionarios.es" not in texto:
        texto += "\n\n" + llamada("youtube", "IA")
    if red == "tiktok":
        texto = texto.replace("@andersonjaramillol", "Anderson")
        tags = tags + (" #aprendeentiktok" if tags else "")
    return (texto + ("\n\n" + tags if tags else "")).strip()


def marcar(it, red, estado, **extra):
    it.setdefault("estado_redes", {})[red] = {"estado": estado, "en": datetime.now(ZoneInfo("Europe/Madrid")).isoformat(timespec="minutes"), **extra}


# Facebook (página) ------------------------------------------------------------
FB_VER = os.environ.get("FB_API_VERSION", VER)
FB = f"https://graph.facebook.com/{FB_VER}"


def fb_listo():
    return bool(os.environ.get("FB_PAGE_ID") and (os.environ.get("FB_PAGE_TOKEN") or os.environ.get("IG_TOKEN")))


_fb_token = None


def fb_token():
    """Token de la PÁGINA. Si en FB_PAGE_TOKEN hay un token de usuario, se pide con él
    el de la página en cada ejecución (nunca se imprime)."""
    global _fb_token
    if _fb_token:
        return _fb_token
    base = os.environ.get("FB_PAGE_TOKEN") or os.environ.get("IG_TOKEN")
    _fb_token = base
    try:
        url = f"{FB}/{os.environ['FB_PAGE_ID']}?" + urllib.parse.urlencode({"fields": "access_token", "access_token": base})
        with urllib.request.urlopen(url, timeout=60) as r:
            pag = json.loads(r.read()).get("access_token")
        if pag and pag != base:
            _fb_token = pag
            log("  facebook: uso el token de la página (el guardado es de usuario)")
    except Exception:  # noqa: BLE001  (si ya es de página, se usa tal cual)
        pass
    return _fb_token


def fb(metodo, ruta, cabeceras=None, **params):
    token = fb_token()
    url = ruta if ruta.startswith("http") else f"{FB}/{ruta}"
    if cabeceras is None:
        params["access_token"] = token
    datos = urllib.parse.urlencode({k: v for k, v in params.items() if v not in (None, "")})
    if metodo == "GET":
        req = urllib.request.Request(url + "?" + datos)
    else:
        req = urllib.request.Request(url, data=datos.encode(), method="POST")
    for k, v in (cabeceras or {}).items():
        req.add_header(k, v.replace("{token}", token))
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"Facebook HTTP {e.code} en {ruta.split('?')[0]}: {e.read().decode(errors='replace')}") from None


def publicar_facebook(it):
    page = os.environ["FB_PAGE_ID"]
    texto = pie_para(it, "facebook")
    arch = it["archivos"]
    if it["formato"] == "reel":
        vid = fb("POST", f"{page}/video_reels", upload_phase="start")["video_id"]
        destino = f"https://rupload.facebook.com/video-upload/{FB_VER}/{vid}"
        try:
            subir_bytes(destino, arch[0], fb_token())
        except RuntimeError as e:
            log("  ⚠️ facebook: el envío directo falló; pruebo con la dirección pública:", e)
            fb("POST", destino, cabeceras={"Authorization": "OAuth {token}", "file_url": url_publica(arch[0])})
        for i in range(12):  # esperar a que Facebook descargue el vídeo
            st = fb("GET", vid, fields="status").get("status", {})
            fase = st.get("uploading_phase", {}).get("status")
            log("  facebook subida:", fase)
            if fase == "complete":
                break
            if fase == "error":
                raise RuntimeError(f"Facebook no pudo descargar el vídeo: {st}")
            time.sleep(10)
        fb("POST", f"{page}/video_reels", upload_phase="finish", video_id=vid, video_state="PUBLISHED", description=texto)
        enlace = ""
        for i in range(6):
            time.sleep(20)
            d = fb("GET", vid, fields="status,permalink_url")
            enlace = d.get("permalink_url", "")
            if d.get("status", {}).get("publishing_phase", {}).get("status") == "complete":
                break
        return vid, ("https://www.facebook.com" + enlace) if enlace.startswith("/") else enlace
    if it["formato"] == "imagen":
        r = fb("POST", f"{page}/photos", url=url_publica(arch[0]), message=texto)
        return r.get("post_id", r.get("id")), ""
    if it["formato"] == "carrusel":
        fotos = [fb("POST", f"{page}/photos", url=url_publica(a), published="false")["id"] for a in arch if not a.endswith(".mp4")]
        extra = {f"attached_media[{i}]": json.dumps({"media_fbid": f}) for i, f in enumerate(fotos)}
        r = fb("POST", f"{page}/feed", message=texto, **extra)
        return r["id"], f"https://www.facebook.com/{r['id']}"
    raise RuntimeError(f"Formato {it['formato']} no se sube a Facebook")


# TikTok (bandeja de borradores) ---------------------------------------------
TT = "https://open.tiktokapis.com/v2"


def tt_listo():
    return all(os.environ.get(k) for k in ("TIKTOK_CLIENT_KEY", "TIKTOK_CLIENT_SECRET", "TIKTOK_REFRESH_TOKEN"))


def tt_json(url, cuerpo, token=None, form=False):
    if form:
        datos, tipo = urllib.parse.urlencode(cuerpo).encode(), "application/x-www-form-urlencoded"
    else:
        datos, tipo = json.dumps(cuerpo).encode(), "application/json; charset=UTF-8"
    req = urllib.request.Request(url, data=datos, method="POST", headers={"Content-Type": tipo})
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"TikTok HTTP {e.code}: {e.read().decode(errors='replace')}") from None


_tt_token = None


def tt_token():
    """El token de TikTok dura 24 h: se pide uno nuevo con el refresh token (365 días)."""
    global _tt_token
    if _tt_token:
        return _tt_token
    r = tt_json(f"{TT}/oauth/token/", {
        "client_key": os.environ["TIKTOK_CLIENT_KEY"], "client_secret": os.environ["TIKTOK_CLIENT_SECRET"],
        "grant_type": "refresh_token", "refresh_token": os.environ["TIKTOK_REFRESH_TOKEN"]}, form=True)
    if "access_token" not in r:
        raise RuntimeError(f"TikTok no renovó el token: {r}")
    nuevo = r.get("refresh_token")
    if nuevo and nuevo != os.environ["TIKTOK_REFRESH_TOKEN"] and os.environ.get("TIKTOK_REFRESH_FILE"):
        # El workflow lo guarda como secreto nuevo (nunca se imprime ni se sube al repo).
        Path(os.environ["TIKTOK_REFRESH_FILE"]).write_text(nuevo)
    _tt_token = r["access_token"]
    return _tt_token


def publicar_tiktok(it):
    if it["formato"] != "reel":
        raise RuntimeError("A TikTok solo se suben vídeos")
    ruta = medios.local(it["archivos"][0])
    tam = ruta.stat().st_size
    MB = 1024 * 1024
    trozo = tam if tam <= 64 * MB else 10 * MB
    n = max(1, tam // trozo)
    token = tt_token()
    r = tt_json(f"{TT}/post/publish/inbox/video/init/", {"source_info": {
        "source": "FILE_UPLOAD", "video_size": tam, "chunk_size": trozo, "total_chunk_count": n}}, token)
    if r.get("error", {}).get("code") not in (None, "ok"):
        raise RuntimeError(f"TikTok: {r['error']}")
    pid, subida = r["data"]["publish_id"], r["data"]["upload_url"]
    with ruta.open("rb") as fh:
        for i in range(n):
            ini = i * trozo
            fin = tam - 1 if i == n - 1 else ini + trozo - 1
            fh.seek(ini)
            parte = fh.read(fin - ini + 1)
            req = urllib.request.Request(subida, data=parte, method="PUT", headers={
                "Content-Type": "video/mp4", "Content-Length": str(len(parte)),
                "Content-Range": f"bytes {ini}-{fin}/{tam}"})
            try:
                urllib.request.urlopen(req, timeout=300).read()
            except urllib.error.HTTPError as e:
                raise RuntimeError(f"TikTok subida HTTP {e.code}: {e.read().decode(errors='replace')}") from None
    estado = ""
    for i in range(10):
        time.sleep(10)
        estado = tt_json(f"{TT}/post/publish/status/fetch/", {"publish_id": pid}, token).get("data", {}).get("status", "")
        log("  tiktok:", estado)
        if estado in ("SEND_TO_USER_INBOX", "PUBLISH_COMPLETE"):
            break
        if estado == "FAILED":
            raise RuntimeError("TikTok rechazó el vídeo (FAILED)")
    return pid, estado


# YouTube (Shorts) -------------------------------------------------------------
# Desde el 2 nov 2026 los vídeos subidos por un proyecto sin auditar ya no quedan
# bloqueados en privado (developers.google.com/youtube/v3/revision_history).
# Un vídeo vertical de hasta 3 min es un Short: no hay nada más que indicar.
YT = "https://www.googleapis.com"


def yt_listo():
    return all(os.environ.get(k) for k in ("YOUTUBE_CLIENT_ID", "YOUTUBE_CLIENT_SECRET", "YOUTUBE_REFRESH_TOKEN"))


def yt_activo():
    return yt_listo() and bool(os.environ.get("YOUTUBE_CHANNEL_ID"))


def yt_abrir(req, que):
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            return r.headers, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        cuerpo = e.read().decode(errors="replace")
        pista = " (permiso caducado o revocado: repite el paso 4 de 00-docs/guia-youtube.md)" if "invalid_grant" in cuerpo else ""
        raise RuntimeError(f"YouTube HTTP {e.code} en {que}{pista}: {cuerpo}") from None


_yt_token = None


def yt_token():
    """El token de Google dura 1 h; el refresh token no rota, así que no hay que guardarlo de nuevo."""
    global _yt_token
    if not _yt_token:
        datos = urllib.parse.urlencode({
            "client_id": os.environ["YOUTUBE_CLIENT_ID"], "client_secret": os.environ["YOUTUBE_CLIENT_SECRET"],
            "refresh_token": os.environ["YOUTUBE_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode()
        _yt_token = yt_abrir(urllib.request.Request("https://oauth2.googleapis.com/token", data=datos), "token")[1]["access_token"]
    return _yt_token


def yt_canal():
    req = urllib.request.Request(f"{YT}/youtube/v3/channels?part=snippet&mine=true",
                                 headers={"Authorization": f"Bearer {yt_token()}"})
    canales = yt_abrir(req, "channels")[1].get("items", [])
    if not canales:
        raise RuntimeError("La cuenta de Google autorizada no tiene canal de YouTube")
    return canales[0]["snippet"]["title"], canales[0]["id"]


def yt_datos(it):
    """Título, descripción y ajustes del Short. YouTube no admite < ni > y limita
    el título a 100 caracteres y la descripción a 5000."""
    limpio = lambda t: t.replace("<", "").replace(">", "").strip()  # noqa: E731
    titulo = limpio(it.get("titulo_youtube") or it["titulo"])
    if len(titulo) > 100:
        titulo = titulo[:99].rsplit(" ", 1)[0] + "…"
    return {
        "snippet": {"title": titulo, "description": limpio(pie_para(it, "youtube"))[:5000],
                    "tags": it.get("etiquetas_youtube") or re.findall(r"#(\w+)", it.get("hashtags", ""))[:15],
                    "categoryId": "27",  # Educación
                    "defaultLanguage": "es", "defaultAudioLanguage": "es"},
        "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False,
                   "containsSyntheticMedia": bool(it.get("ia", True))},
    }


def publicar_youtube(it):
    if it["formato"] != "reel":
        raise RuntimeError("A YouTube solo se suben vídeos")
    canal, canal_id = yt_canal()
    if canal_id != os.environ["YOUTUBE_CHANNEL_ID"]:
        raise RuntimeError(f"El permiso guardado es del canal «{canal}» ({canal_id}), no del de la marca: no subo nada")
    ruta = medios.local(it["archivos"][0])
    tam = ruta.stat().st_size
    cab, _ = yt_abrir(urllib.request.Request(
        f"{YT}/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
        data=json.dumps(yt_datos(it)).encode(), method="POST",
        headers={"Authorization": f"Bearer {yt_token()}", "Content-Type": "application/json; charset=UTF-8",
                 "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(tam)}), "inicio de subida")
    _, v = yt_abrir(urllib.request.Request(cab["Location"], data=ruta.read_bytes(), method="PUT",
                                           headers={"Content-Type": "video/mp4"}), "subida")
    return v["id"], f"https://www.youtube.com/shorts/{v['id']}", v.get("status", {}).get("privacyStatus", "")


TT_REDIRECT = os.environ.get("TIKTOK_REDIRECT_URI", "https://entiendetudinero.github.io/lobos-visionarios/tiktok/")


def cmd_tiktok_enlace():
    q = urllib.parse.urlencode({"client_key": os.environ["TIKTOK_CLIENT_KEY"], "scope": "user.info.basic,video.upload",
                                "response_type": "code", "redirect_uri": TT_REDIRECT, "state": "lobos"})
    print(f"https://www.tiktok.com/v2/auth/authorize/?{q}")


def cmd_tiktok_conectar(codigo):
    # Acepta el código solo, el comando entero que copia la página /tiktok/ o la URL de vuelta.
    codigo = codigo.strip()
    m = re.search(r'conectar\s+"([^"]+)"', codigo) or re.search(r"[?&]code=([^&\s]+)", codigo)
    if m:
        codigo = m.group(1)
    r = tt_json(f"{TT}/oauth/token/", {
        "client_key": os.environ["TIKTOK_CLIENT_KEY"], "client_secret": os.environ["TIKTOK_CLIENT_SECRET"],
        "code": urllib.parse.unquote(codigo), "grant_type": "authorization_code", "redirect_uri": TT_REDIRECT}, form=True)
    if "refresh_token" not in r:
        sys.exit(f"TikTok no dio el token: {r}")
    print("Permisos:", r.get("scope"), "· caduca en", r.get("refresh_expires_in", 0) // 86400, "días", file=sys.stderr)
    print("Copia esto en GitHub como secreto TIKTOK_REFRESH_TOKEN:", file=sys.stderr)
    print(r["refresh_token"])


def otras_redes(it, solo=None):
    """Sube la pieza ya publicada en Instagram a Facebook, TikTok y YouTube. Nunca lanza errores."""
    redes = list(it.get("redes", []))
    if yt_activo() and it["formato"] == "reel" and it.get("youtube", True) and "youtube" not in redes:
        redes.append("youtube")
    for red in redes:
        if red == "instagram" or (solo and red != solo):
            continue
        hecho = (it.get("estado_redes", {}).get(red) or {}).get("estado")
        if hecho in ("publicado", "en-bandeja") and not solo:
            continue
        if red == "facebook" and not fb_listo():
            marcar(it, red, "sin-configurar")
            continue
        if red in ("tiktok", "youtube") and not any(a.endswith(".mp4") for a in it.get("archivos", [])):
            marcar(it, red, "no-aplica")  # carrusel o imagen: estas redes solo aceptan vídeo
            continue
        if red == "tiktok" and not tt_listo():
            marcar(it, red, "manual", texto="Súbelo desde el móvil: /movil/")
            continue
        if red == "youtube" and not yt_activo():
            marcar(it, red, "sin-configurar")
            continue
        try:
            log(f"  → {red}")
            if red == "facebook":
                pid, enlace = publicar_facebook(it)
                marcar(it, red, "publicado", id=pid, enlace=enlace)
                log("  ✅ facebook:", enlace or pid)
            elif red == "tiktok":
                pid, st = publicar_tiktok(it)
                marcar(it, red, "en-bandeja", id=pid, tiktok=st)
                log("  ✅ tiktok: en tu bandeja de TikTok, ábrela y publica")
            elif red == "youtube":
                pid, enlace, privacidad = publicar_youtube(it)
                marcar(it, red, "publicado", id=pid, enlace=enlace, privacidad=privacidad)
                log("  ✅ youtube:", enlace, "" if privacidad == "public" else f"⚠️ quedó en «{privacidad}»")
            else:
                marcar(it, red, "sin-soporte")
        except Exception as e:  # noqa: BLE001
            marcar(it, red, "error", error=str(e)[:400])
            log(f"  ❌ {red}:", e)


def cmd_fb_diagnostico():
    """Explica por qué Facebook rechaza publicar (sin imprimir el token)."""
    page = os.environ["FB_PAGE_ID"]
    token = fb_token()
    try:
        d = fb("GET", "debug_token", input_token=token).get("data", {})
        print("Token:", {k: d.get(k) for k in ("type", "app_id", "application", "is_valid", "expires_at", "profile_id", "scopes")})
        for g in d.get("granular_scopes", []):
            print("  ", g.get("scope"), g.get("target_ids"))
    except RuntimeError as e:
        print("debug_token:", e)
    for nombre, ruta, kw in (("yo", "me", {"fields": "id,name"}),
                             ("página", page, {"fields": "id,name,is_published"})):
        try:
            print(nombre + ":", fb("GET", ruta, **kw))
        except RuntimeError as e:
            print(nombre + ":", e)
    try:
        r = fb("POST", f"{page}/feed", message="prueba del robot (no publicada)", published="false")
        print("feed sin publicar: OK", r.get("id"))
    except RuntimeError as e:
        print("feed sin publicar:", e)
    try:
        r = fb("POST", f"{page}/video_reels", upload_phase="start")
        print("reels start: OK", r.get("video_id"))
    except RuntimeError as e:
        print("reels start:", e)


def cmd_redes(forzar_id=None, red=None):
    if not forzar_id:
        print("Facebook:", "configurado" if fb_listo() else "sin configurar (faltan FB_PAGE_ID y FB_PAGE_TOKEN)")
        if fb_listo():
            print(" ", fb("GET", os.environ["FB_PAGE_ID"], fields="id,name,link"))
        print("TikTok:", "configurado" if tt_listo() else "sin configurar (modo manual desde /movil/)")
        if tt_listo() and os.environ.get("TIKTOK_REFRESH_FILE"):
            tt_token()
            print("  token renovado: ok")
        elif tt_listo():
            # Sin dónde guardar el refresh token nuevo no se renueva: TikTok lo rota y el
            # secreto se quedaría con uno caducado (pasó el 18 dic con comprobar.yml).
            print("  no se renueva aquí para no invalidar el refresh token guardado")
        print("YouTube:", "configurado" if yt_listo() else "sin configurar (ver 00-docs/guia-youtube.md)")
        if yt_listo():
            try:
                canal, canal_id = yt_canal()
                esperado = os.environ.get("YOUTUBE_CHANNEL_ID")
                print(f"  canal: {canal} ({canal_id})", "· publicación activada" if canal_id == esperado
                      else "· ⚠️ no es YOUTUBE_CHANNEL_ID" if esperado else "· falta YOUTUBE_CHANNEL_ID para activar la publicación")
            except RuntimeError as e:
                print("  ❌", e)
        return 0
    cal = cargar()
    it = next((x for x in cal["items"] if x["id"] == forzar_id), None)
    if not it or it["estado"] != "publicado":
        sys.exit(f"{forzar_id} no existe o aún no está publicado en Instagram")
    if red and red not in it.get("redes", []):
        it.setdefault("redes", ["instagram"]).append(red)
    otras_redes(it, solo=red)
    guardar(cal)
    return 1 if any((v or {}).get("estado") == "error" for v in it.get("estado_redes", {}).values()) else 0


def cmd_revisar():
    cal = cargar()
    cola = list(pendientes(cal))
    log(f"Toca publicar ahora: {len(cola)}")
    for it in cola:
        log(" ", it["id"], it["fecha"], it["hora"], it["formato"], it["titulo"])
    prox = [it for it in cal["items"] if it["estado"] == "aprobado" and it not in cola]
    for it in prox[:7]:
        log("  próxima:", it["id"], it["fecha"], it["hora"], it["titulo"])
    sin = [it for it in cal["items"] if it["estado"] in ("por-producir", "borrador")]
    log(f"Piezas sin aprobar: {len(sin)} (la siguiente: {sin[0]['fecha']} {sin[0]['titulo']})" if sin else "Todo aprobado.")
    for it in cal["items"]:
        if it["estado"] == "aprobado":
            for a in it["archivos"] + ([it["portada"]] if it.get("portada") else []):
                if not (medios.existe(a) if a.endswith(".mp4") else (RAIZ / a).exists()):
                    log("  ⚠️ falta archivo:", a)


def cmd_probar_envio():
    """Envía reels reales pendientes a Instagram y Facebook SIN publicarlos, con su portada y su pie:
    los contenedores de Instagram caducan solos en 24 h y el de Facebook se queda sin terminar.
    Prueba las dos vías: el envío directo y la dirección del almacén."""
    its = [it for it in cargar()["items"] if it["estado"] == "aprobado" and it["formato"] == "reel" and it.get("portada")
           and not (RAIZ / it["archivos"][0]).exists() and medios.existe(it["archivos"][0])][:3]
    if not its:
        print("No hay reels pendientes en el almacén con los que probar.")
        return 0
    ig_id, mal = mi_id(), 0
    def prueba(nombre, f):
        nonlocal mal
        try:
            f()
            print(f"✅ {nombre}: recibido, sin publicar", flush=True)
        except Exception as e:  # noqa: BLE001
            mal = 1
            print(f"❌ {nombre}: {e}", flush=True)
    def por_url(ruta, kw):
        esperar(llamar("POST", f"{ig_id}/media", video_url=url_publica(ruta), **kw)["id"])
    def facebook(ruta, url=False):
        vid = fb("POST", f"{os.environ['FB_PAGE_ID']}/video_reels", upload_phase="start")["video_id"]
        destino = f"https://rupload.facebook.com/video-upload/{FB_VER}/{vid}"
        if url:
            fb("POST", destino, cabeceras={"Authorization": "OAuth {token}", "file_url": url_publica(ruta)})
        else:
            subir_bytes(destino, ruta, fb_token())
    def probar(it):
        ruta = it["archivos"][0]
        kw = dict(media_type="REELS", caption=it["pie"], share_to_feed="true", is_ai_generated="true")
        con = dict(kw, cover_url=url_publica(it["portada"]))
        prueba(f"{it['id']} Instagram, directo con portada", lambda: enviar_video(ig_id, ruta, **con))
        prueba(f"{it['id']} Instagram, directo sin portada", lambda: enviar_video(ig_id, ruta, **kw))
        prueba(f"{it['id']} Instagram, dirección del almacén", lambda: por_url(ruta, con))
        if fb_listo():
            prueba(f"{it['id']} Facebook, directo", lambda: facebook(ruta))
            prueba(f"{it['id']} Facebook, dirección del almacén", lambda: facebook(ruta, True))
    with ThreadPoolExecutor(3) as ex:
        list(ex.map(probar, its))
    return mal


def cmd_metricas(n=30):
    """Métricas de la cuenta y de las últimas publicaciones (solo lee, no publica nada)."""
    from datetime import timedelta
    ig_id = mi_id()
    def prueba(ruta, **kw):
        try:
            return llamar("GET", ruta, **kw)
        except Exception as e:
            return {"_error": str(e)[:300]}
    print("== CUENTA ==")
    print(json.dumps(prueba(ig_id, fields="username,followers_count,follows_count,media_count"), ensure_ascii=False))
    hoy = datetime.now(ZoneInfo("Europe/Madrid"))
    for dias in (7, 28):
        since = int((hoy - timedelta(days=dias)).timestamp()); until = int(hoy.timestamp())
        print(f"== CUENTA ultimos {dias} dias ==")
        for m in ("reach", "views", "accounts_engaged", "total_interactions", "likes", "comments",
                  "saves", "shares", "follows_and_unfollows", "profile_links_taps"):
            r = prueba(f"{ig_id}/insights", metric=m, period="day", metric_type="total_value",
                       since=since, until=until)
            if "_error" in r:
                print(f"  {m}: ERROR {r['_error'][:160]}")
            else:
                for d in r.get("data", []):
                    tv = d.get("total_value", {})
                    print(f"  {m}: {tv.get('value')} {json.dumps(tv.get('breakdowns', ''), ensure_ascii=False)[:300]}")
    r = prueba(f"{ig_id}/insights", metric="follower_count", period="day",
               since=int((hoy - timedelta(days=28)).timestamp()), until=int(hoy.timestamp()))
    print("== SEGUIDORES por dia ==", json.dumps([(v.get("end_time", "")[:10], v.get("value")) for d in r.get("data", []) for v in d.get("values", [])]) if "_error" not in r else r["_error"][:200])
    for bd in ("age", "gender", "country", "city"):
        r = prueba(f"{ig_id}/insights", metric="follower_demographics", period="lifetime",
                   metric_type="total_value", breakdown=bd, timeframe="this_month")
        print(f"== DEMOGRAFIA {bd} ==", json.dumps(r, ensure_ascii=False)[:600])
    print("== PUBLICACIONES ==")
    med = prueba(f"{ig_id}/media", fields="id,caption,media_type,media_product_type,timestamp,permalink,like_count,comments_count", limit=n)
    if "_error" in med:
        print(med["_error"]); return
    for it in med.get("data", []):
        tipo = it.get("media_product_type", "")
        mets = ["reach", "views", "saved", "shares", "total_interactions", "follows", "profile_visits"]
        if tipo == "REELS":
            mets += ["ig_reels_avg_watch_time", "ig_reels_video_view_total_time"]
        vals = {}
        for m in mets:
            r = prueba(f"{it['id']}/insights", metric=m)
            vals[m] = "x" if "_error" in r else (r.get("data") or [{}])[0].get("values", [{}])[0].get("value")
        cap = (it.get("caption") or "").replace("\n", " ")[:60]
        print(f"{it.get('timestamp','')[:16]} {tipo:7} likes={it.get('like_count')} com={it.get('comments_count')} "
              + " ".join(f"{k}={v}" for k, v in vals.items()) + f" | {cap} | {it.get('permalink')}")


def main():
    args = sys.argv[1:] or ["revisar"]
    c = args[0]
    if c == "revisar":
        cmd_revisar()
    elif c == "publicar":
        fid = args[args.index("--id") + 1] if "--id" in args else None
        sys.exit(cmd_publicar(fid))
    elif c == "token":
        if IG_USER_ID:
            print(llamar("GET", IG_USER_ID, fields="id,username,media_count"))
        else:
            print(llamar("GET", "me", fields="user_id,username,account_type,media_count"))
    elif c == "renovar-token":
        if IG_USER_ID:
            sys.exit("Con inicio de sesión unificado no se renueva así: si caduca, genera otro en Meta (paso 4).")
        r = llamar("GET", "https://graph.instagram.com/refresh_access_token", grant_type="ig_refresh_token")
        print(r["access_token"])
        print(f"Válido {r.get('expires_in', 0) // 86400} días más.", file=sys.stderr)
    elif c == "limite":
        ig_id = mi_id()
        print(llamar("GET", f"{ig_id}/content_publishing_limit", fields="config,quota_usage"))
    elif c == "redes" and "--diagnostico" in args:
        cmd_fb_diagnostico()
    elif c == "redes":
        fid = args[args.index("--id") + 1] if "--id" in args else None
        red = args[args.index("--red") + 1] if "--red" in args else None
        sys.exit(cmd_redes(fid, red))
    elif c == "probar-envio":
        sys.exit(cmd_probar_envio())
    elif c == "metricas":
        cmd_metricas()
    elif c == "tiktok-enlace":
        cmd_tiktok_enlace()
    elif c == "tiktok-conectar":
        cmd_tiktok_conectar(args[1])
    elif c == "csv":
        cal = cargar()
        exportar_csv(cal)
        exportar_movil(cal)
        print("calendario.csv y movil/piezas.json regenerados")
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
