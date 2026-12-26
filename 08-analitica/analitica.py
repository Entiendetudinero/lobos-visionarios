#!/usr/bin/env python3
"""Analítica diaria de Lobos Visionarios: nuestras cuentas + referentes de IA. Solo lee, no publica.

  python3 08-analitica/analitica.py
  python3 08-analitica/analitica.py ficha USUARIO   # analiza una cuenta y la imprime, sin guardar nada

Deja hoy.md, datos/AAAA-MM-DD.json e historial.json en esta carpeta.
El repo es público: aquí solo se guardan cifras que cualquiera ve en la red
(seguidores, vistas, me gusta, comentarios). Alcance y retención NO se guardan.
Los referentes y las vistas de Instagram necesitan que IG_TOKEN tenga instagram_manage_insights.
"""
import json, os, re, sys, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path
from statistics import median
from zoneinfo import ZoneInfo

AQUI = Path(__file__).resolve().parent
API = "https://graph.facebook.com/" + os.environ.get("IG_API_VERSION", "v27.0") + "/"
PROPIA, PRINCIPAL = "lobosvisionariosia", "andersonjaramillol"
CAMPOS = "timestamp,caption,media_type,media_product_type,like_count,comments_count,view_count,permalink"
# "comenta IA", "comment CODES": palabra clave en los comentarios para recibir algo
CLAVE = re.compile(r"\b(?i:coment[aá]|escribe|comment)\b[^\n]{0,25}?(?:[\"“'‘«]([^\W_][\w ]{0,24})[\"”'’»]|\b([A-ZÁÉÍÓÚÑ]{2,}\d*)\b)")
ENVIO = re.compile(r"env[ií]a(?:le|lo|selo)|m[aá]nda(?:le|lo|selo)|comp[aá]rte|reenv[ií]a|p[aá]sale|send this|share this", re.I)


class ErrorAPI(RuntimeError):
    pass


def leer(ruta, token, **p):
    p["access_token"] = token
    try:
        with urllib.request.urlopen(API + ruta + "?" + urllib.parse.urlencode(p), timeout=40) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        cuerpo = e.read().decode(errors="replace")
        try:
            err = json.loads(cuerpo)["error"]
            msj = err.get("message", "")
            raise ErrorAPI((msj if msj.startswith("(#") else f"(#{err.get('code')}) {msj}")[:250]) from None
        except (ValueError, KeyError):
            raise ErrorAPI(f"HTTP {e.code}") from None
    except OSError as e:
        raise ErrorAPI(f"sin conexión: {type(e).__name__}") from None


def fecha(s):
    return datetime.strptime(s, "%Y-%m-%dT%H:%M:%S%z")


def limpio(texto, n=90):
    return re.sub(r"\s+", " ", texto or "").strip()[:n].replace("|", "/")


def post(m):
    """Un post con los mismos nombres, venga de Instagram o de Facebook."""
    pie = m.get("caption") or m.get("description") or ""
    clave = CLAVE.search(pie)
    enlace = m.get("permalink") or m.get("permalink_url") or ""
    return {
        "fecha": m.get("timestamp") or m.get("created_time"),
        "tipo": m.get("media_product_type") or m.get("media_type") or "REELS",
        "vistas": m.get("view_count", m.get("views")),
        "likes": m.get("like_count", (m.get("likes") or {}).get("summary", {}).get("total_count")),
        "comentarios": m.get("comments_count", (m.get("comments") or {}).get("summary", {}).get("total_count")),
        "gancho": limpio(pie), "clave": (clave[1] or clave[2]) if clave else None, "pide_envio": bool(ENVIO.search(pie)),
        "enlace": "https://www.facebook.com" + enlace if enlace.startswith("/") else enlace,
    }


def resumen(perfil, ahora):
    """Mediana, ritmo y piezas que se salen de lo normal en su propia cuenta."""
    posts = perfil["posts"]
    seg = perfil.get("seguidores") or 0
    inter = [(p["likes"] or 0) + (p["comentarios"] or 0) for p in posts]
    vistas = [p["vistas"] for p in posts if p["vistas"]]
    med = median(vistas) if vistas else None
    for p in posts:
        p["veces"] = round(p["vistas"] / med, 1) if med and p["vistas"] else None
    n = len(posts)
    dias = max((ahora - fecha(posts[-1]["fecha"])).total_seconds() / 86400, 1) if posts else None
    perfil.update(
        mediana_vistas=med,
        interaccion=round(100 * median(inter) / seg, 2) if inter and seg else None,
        posts_semana=round(7 * n / dias, 1) if dias else None,
        pct_clave=round(100 * sum(bool(p["clave"]) for p in posts) / n) if n else None,
        pct_envio=round(100 * sum(p["pide_envio"] for p in posts) / n) if n else None,
    )
    return perfil


def descubrir(usuario, ig_id, token, n=25):
    q = f"business_discovery.username({usuario}){{username,name,followers_count,media_count,media.limit({n}){{{CAMPOS}}}}}"
    d = leer(ig_id, token, fields=q)["business_discovery"]
    posts = sorted((post(m) for m in d.get("media", {}).get("data", [])), key=lambda p: p["fecha"], reverse=True)
    return {"usuario": usuario, "nombre": d.get("name"), "seguidores": d.get("followers_count"),
            "publicaciones": d.get("media_count"), "posts": posts}


def nuestra_ig(ig_id, token):
    c = leer(ig_id, token, fields="username,followers_count,media_count")
    m = leer(f"{ig_id}/media", token, fields=CAMPOS.replace(",view_count", ""), limit=30)
    return {"usuario": c["username"], "seguidores": c["followers_count"], "publicaciones": c["media_count"],
            "posts": [post(x) for x in m.get("data", [])]}


def colaborador(ig_id, token, n=6):
    """¿Aceptó @andersonjaramillol la invitación de colaborador en lo último publicado?"""
    m = leer(f"{ig_id}/media", token, fields="timestamp,media_product_type", limit=n).get("data", [])
    return {x["timestamp"][:16]: [f"{c.get('username')}: {c.get('invite_status')}" for c in
            leer(f"{x['id']}/collaborators", token, fields="username,invite_status").get("data", [])] for x in m}


def nuestra_fb(pagina, token):
    p = leer(pagina, token, fields="name,followers_count,access_token")
    r = leer(f"{pagina}/video_reels", p.get("access_token") or token, limit=30,
             fields="description,created_time,views,permalink_url,likes.summary(true).limit(0),comments.summary(true).limit(0)")
    return {"usuario": p["name"], "seguidores": p["followers_count"], "posts": [post(x) for x in r.get("data", [])]}


def intentar(f, *a):
    try:
        return f(*a)
    except ErrorAPI as e:
        return {"error": str(e)}


def num(x):
    if x is None:
        return "–"
    return f"{x:,.0f}".replace(",", ".") if isinstance(x, int) or x >= 100 else f"{x:g}".replace(".", ",")


def delta(historial, hoy, clave, valor, dias):
    """Diferencia con el registro más reciente que tenga al menos `dias` días."""
    tope = (datetime.fromisoformat(hoy) - timedelta(days=dias)).date().isoformat()
    previos = [f for f in sorted(historial) if f <= tope and historial[f].get(clave) is not None]
    return None if valor is None or not previos else valor - historial[previos[-1]][clave]


def signo(x):
    return "–" if x is None else f"{'+' if x > 0 else ''}{num(x)}" if x >= 0 else f"-{num(-x)}"


def informe(datos, historial):
    hoy = datos["fecha"]
    s = [f"# 📊 Analítica Lobo · {hoy}", "", "## Nuestras cuentas",
         "| Cuenta | Seguidores | Desde ayer | 7 días | Mediana vistas | Posts/sem |", "|---|---|---|---|---|---|"]
    for red, c in datos["nuestras"].items():
        if "error" in c:
            s.append(f"| {red} | sin datos: {c['error'][:90]} | | | | |")
            continue
        s.append(f"| {red} | {num(c['seguidores'])} | {signo(delta(historial, hoy, red, c['seguidores'], 1))} | "
                 f"{signo(delta(historial, hoy, red, c['seguidores'], 7))} | {num(c['mediana_vistas'])} | {num(c['posts_semana'])} |")
    for red, c in datos["nuestras"].items():
        if red == "principal" or not c.get("posts"):
            continue
        s += ["", f"### Últimas piezas · {red}", "| Fecha | Vistas | Likes | Com. | Pieza |", "|---|---|---|---|---|"]
        s += [f"| {p['fecha'][:10]} | {num(p['vistas'])} | {num(p['likes'])} | {num(p['comentarios'])} | [{p['gancho'][:60]}]({p['enlace']}) |"
              for p in c["posts"][:14]]
    s += ["", "## Colaborador en las últimas piezas"]
    s += [f"- {f}: {', '.join(v) if isinstance(v, list) and v else v or 'sin invitación'}" for f, v in datos["colaborador"].items()]
    refs = [r for r in datos["referentes"] if "error" not in r]
    fallos = [r for r in datos["referentes"] if "error" in r]
    if refs:
        s += ["", "## Referentes", "| Cuenta | Seguidores | 7 días | Mediana vistas | Interacción | Posts/sem | Palabra clave | Pide enviar |",
              "|---|---|---|---|---|---|---|---|"]
        for r in sorted(refs, key=lambda r: r.get("interaccion") or 0, reverse=True):
            s.append(f"| @{r['usuario']} | {num(r['seguidores'])} | {signo(delta(historial, hoy, r['usuario'], r['seguidores'], 7))} | "
                     f"{num(r['mediana_vistas'])} | {num(r['interaccion'])} % | {num(r['posts_semana'])} | {r['pct_clave']} % | {r['pct_envio']} % |")
        limite = datetime.now(timezone.utc) - timedelta(days=14)
        top = [(p, r) for r in refs for p in r["posts"] if p["veces"] and p["veces"] >= 2 and fecha(p["fecha"]) >= limite]
        s += ["", "## Piezas que se salen (≥2 veces la mediana de su cuenta, últimos 14 días)"]
        s += [f"- **{num(p['veces'])}x** · @{r['usuario']} · {num(p['vistas'])} vistas · {p['fecha'][:10]} · [{p['gancho']}]({p['enlace']})"
              for p, r in sorted(top, key=lambda t: t[0]["veces"], reverse=True)[:12]] or ["- Ninguna."]
    if fallos:
        s += ["", "## Sin datos"]
        s += [f"- @{r['usuario']}: {r['error']}" for r in fallos]
    return "\n".join(s) + "\n"


def ficha(usuario):
    """Resumen de una cuenta, con los pies completos de sus 8 piezas más vistas."""
    ig_id, token = os.environ["IG_USER_ID"], os.environ["IG_TOKEN"]
    q = f"business_discovery.username({usuario}){{username,name,biography,website,followers_count,media_count,media.limit(50){{{CAMPOS}}}}}"
    d = leer(ig_id, token, fields=q)["business_discovery"]
    crudos = d.get("media", {}).get("data", [])
    c = resumen({"seguidores": d.get("followers_count"),
                 "posts": sorted((post(m) for m in crudos), key=lambda p: p["fecha"], reverse=True)}, datetime.now(timezone.utc))
    print(f"# @{usuario} · {d.get('name')} · {num(c['seguidores'])} seguidores · {num(d.get('media_count'))} publicaciones")
    print("Bio:", limpio(d.get("biography"), 400), "·", d.get("website"))
    print({k: c[k] for k in ("mediana_vistas", "interaccion", "posts_semana", "pct_clave", "pct_envio")})
    for p in c["posts"]:
        print(p["fecha"][:16], p["tipo"], "vistas", num(p["vistas"]), "likes", num(p["likes"]), "com", num(p["comentarios"]), "·", p["gancho"][:70])
    for m in sorted(crudos, key=lambda m: m.get("view_count") or m.get("like_count") or 0, reverse=True)[:8]:
        print(f"\n--- {m.get('view_count')} vistas · {m.get('like_count')} likes · {m.get('comments_count')} com · {m['timestamp'][:10]} · {m.get('permalink')}\n{m.get('caption') or ''}")


def main():
    if sys.argv[1:2] == ["ficha"]:
        return ficha(sys.argv[2].lstrip("@"))
    ig_id, ig_tok = os.environ["IG_USER_ID"], os.environ["IG_TOKEN"]
    pagina, fb_tok = os.environ.get("FB_PAGE_ID"), os.environ.get("FB_PAGE_TOKEN")
    ahora = datetime.now(timezone.utc)
    hoy = datetime.now(ZoneInfo("Europe/Madrid")).date().isoformat()
    lista = json.loads((AQUI / "referentes.json").read_text(encoding="utf-8"))["referentes"]
    with ThreadPoolExecutor(6) as ex:
        ig = ex.submit(intentar, descubrir, PROPIA, ig_id, ig_tok, 30)   # así salen también las vistas
        pr = ex.submit(intentar, descubrir, PRINCIPAL, ig_id, ig_tok)
        fbk = ex.submit(intentar, nuestra_fb, pagina, fb_tok) if pagina and fb_tok else None
        col = ex.submit(intentar, colaborador, ig_id, ig_tok)
        refs = list(ex.map(lambda r: {**r, **intentar(descubrir, r["usuario"], ig_id, ig_tok)}, lista))
        ig = ig.result()
        if "error" in ig:                                                # sin permiso: al menos likes y comentarios
            ig = intentar(nuestra_ig, ig_id, ig_tok)
        nuestras = {"instagram": ig, "facebook": fbk.result() if fbk else {"error": "sin configurar"}, "principal": pr.result()}
    for c in [*nuestras.values(), *refs]:
        if "error" not in c:
            resumen(c, ahora)
    datos = {"fecha": hoy, "hora": ahora.isoformat(timespec="minutes"), "nuestras": nuestras, "colaborador": col.result(), "referentes": refs}

    fh = AQUI / "historial.json"
    historial = json.loads(fh.read_text(encoding="utf-8")) if fh.exists() else {}
    foto = {k: c["seguidores"] for k, c in nuestras.items() if "error" not in c}
    foto |= {r["usuario"]: r["seguidores"] for r in refs if "error" not in r}
    historial[hoy] = {**historial.get(hoy, {}), **foto}
    texto = informe(datos, historial)

    (AQUI / "datos").mkdir(exist_ok=True)
    (AQUI / "datos" / f"{hoy}.json").write_text(json.dumps(datos, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    fh.write_text(json.dumps(historial, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (AQUI / "hoy.md").write_text(texto, encoding="utf-8")
    print(texto)
    if "error" in nuestras["instagram"] and "error" in nuestras["facebook"]:
        sys.exit("No se pudo leer ninguna de nuestras cuentas")


if __name__ == "__main__":
    main()
