#!/usr/bin/env python3
"""
Publicador propio de Lobos Visionarios IA (sin pagar a nadie).

Lee 04-calendario/calendario.json y publica en Instagram, con la API oficial
(Instagram API con inicio de sesión de Instagram, graph.instagram.com), las
piezas que estén en estado "aprobado" y cuya fecha/hora ya haya llegado.
Después marca la pieza como "publicado" (o "error") en el calendario.

Solo usa la librería estándar de Python 3.9+: no hay nada que instalar.

Variables de entorno:
  IG_TOKEN       token de larga duración de Instagram (obligatorio para publicar)
  MEDIA_BASE_URL URL pública donde están los archivos del repo, por ejemplo
                 https://TU-USUARIO.github.io/lobos-visionarios  (GitHub Pages)
  IG_USER_ID     ID de la cuenta de Instagram (solo con inicio de sesión unificado)
  IG_API_VERSION opcional, por defecto v27.0

Comandos:
  python3 05-publicador/publicar.py revisar        # qué toca publicar (no publica)
  python3 05-publicador/publicar.py publicar       # publica lo que ya toca
  python3 05-publicador/publicar.py publicar --id LV-001   # fuerza una pieza aprobada
  python3 05-publicador/publicar.py token          # comprueba el token y la cuenta
  python3 05-publicador/publicar.py renovar-token  # renueva el token (+60 días) y lo imprime
  python3 05-publicador/publicar.py limite         # cuántas publicaciones por API te quedan hoy
  python3 05-publicador/publicar.py csv            # regenera calendario.csv desde el JSON
"""
import csv, json, os, sys, time, urllib.parse, urllib.request, urllib.error
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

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


def exportar_csv(cal):
    items = cal["items"]
    with CSV.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(list(items[0]))
        for it in items:
            w.writerow(["|".join(v) if isinstance(v, list) else v for v in it.values()])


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
        raise RuntimeError(f"No existe el archivo {ruta}")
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
        c = crear_con_reintento("POST", f"{ig_id}/media", media_type="REELS", video_url=url_publica(archivos[0]),
                                caption=pie, share_to_feed="true", **extra)
        esperar(c)
        return c
    if fmt == "imagen":
        c = crear_con_reintento("POST", f"{ig_id}/media", image_url=url_publica(archivos[0]), caption=pie, **extra)
        esperar(c)
        return c
    if fmt == "historia":
        clave = "video_url" if archivos[0].endswith(".mp4") else "image_url"
        c = llamar("POST", f"{ig_id}/media", media_type="STORIES", **{clave: url_publica(archivos[0])})["id"]
        esperar(c)
        return c
    if fmt == "carrusel":
        if not 2 <= len(archivos) <= 20:
            raise RuntimeError("Un carrusel necesita entre 2 y 20 archivos.")
        hijos = []
        for a in archivos:
            if a.endswith(".mp4"):
                h = crear_con_reintento("POST", f"{ig_id}/media", media_type="VIDEO", is_carousel_item="true", video_url=url_publica(a))
            else:
                h = crear_con_reintento("POST", f"{ig_id}/media", is_carousel_item="true", image_url=url_publica(a))
            esperar(h)
            hijos.append(h)
        c = llamar("POST", f"{ig_id}/media", media_type="CAROUSEL", children=",".join(hijos), caption=pie, **extra)["id"]
        esperar(c)
        return c
    raise RuntimeError(f"Formato no soportado: {fmt}")


def archivar(it):
    """Mueve lo publicado de 03-contenido/aprobado a 03-contenido/publicado."""
    nuevos, movidos = [], set()
    for a in it["archivos"]:
        origen = RAIZ / a
        rel = Path(a).relative_to("03-contenido/aprobado") if a.startswith("03-contenido/aprobado/") else None
        if rel is None:
            nuevos.append(a)
            continue
        top = rel.parts[0]  # archivo suelto o carpeta del carrusel
        if top not in movidos and (RAIZ / "03-contenido/aprobado" / top).exists():
            (RAIZ / "03-contenido/aprobado" / top).rename(RAIZ / "03-contenido/publicado" / top)
            movidos.add(top)
        nuevos.append(str(Path("03-contenido/publicado") / rel))
    it["archivos"] = nuevos


def cmd_publicar(forzar_id=None):
    cal = cargar()
    cola = list(pendientes(cal, forzar_id))
    if not cola:
        log("Nada que publicar ahora.")
        return 0
    ig_id = mi_id()
    fallos = 0
    for it in cola:
        log(f"Publicando {it['id']} · {it['formato']} · {it['titulo']}")
        try:
            cont = crear(ig_id, it)
            media = llamar("POST", f"{ig_id}/media_publish", creation_id=cont)["id"]
            link = llamar("GET", media, fields="permalink").get("permalink", "")
            it.update(estado="publicado", publicado_id=media,
                      publicado_en=datetime.now(ZoneInfo("Europe/Madrid")).isoformat(timespec="minutes"),
                      notas=(it.get("notas", "") + f" {link}").strip())
            log("  ✅ publicado:", link)
            archivar(it)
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
            for a in it["archivos"]:
                if not (RAIZ / a).exists():
                    log("  ⚠️ falta archivo:", a)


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
    elif c == "csv":
        exportar_csv(cargar())
        print("calendario.csv regenerado")
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
