#!/usr/bin/env python3
"""Radar de tendencias de Lobos Visionarios IA.

Cada mañana mira qué se está moviendo en nuestro nicho (vender con el celular + IA,
negocios digitales) en Colombia, España y en el mundo tech, y deja:

  07-radar/informes/AAAA-MM-DD.md   informe del día (se lee en GitHub)
  07-radar/index.html               el mismo informe en versión móvil (GitHub Pages)
  07-radar/historial.json           puntuaciones de cada día, para ver qué SUBE
  07-radar/ideas.json               ideas de contenido acumuladas (para el calendario)

Solo usa la librería estándar de Python. Cada fuente es opcional: si una falla, sigue.
Si existe YOUTUBE_API_KEY (gratis), añade lo más VISTO del nicho en YouTube (72 h).
Si existe ANTHROPIC_API_KEY, Claude escribe las ideas con neuroventas (AIDA, PAS, PASTOR…);
si no, se usan plantillas propias.

Uso:  python3 07-radar/radar.py            (informe de hoy)
      python3 07-radar/radar.py --sin-red  (prueba con datos de ejemplo)
"""
import datetime as dt
import html
import json
import os
import re
import sys
import unicodedata
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path
from zoneinfo import ZoneInfo

AQUI = Path(__file__).resolve().parent
TZ = ZoneInfo("Europe/Madrid")
HOY = dt.datetime.now(TZ).date()
UA = "Mozilla/5.0 (radar-tendencias; +https://github.com/Entiendetudinero/lobos-visionarios)"
MODELO_CLAUDE = os.environ.get("RADAR_MODELO", "claude-sonnet-5-5")
LOG = []

# Cuánto vale una aparición según la fuente (las búsquedas del país pesan más).
PESO_FUENTE = {
    "trends-CO": 5, "trends-ES": 5,
    "noticias-CO": 2, "noticias-ES": 2,
    "reddit": 1.5, "hackernews": 1.5, "producthunt": 1.5,
    "huggingface": 1, "github": 1,
}
MERCADO = {"trends-CO": "🇨🇴", "trends-ES": "🇪🇸", "noticias-CO": "🇨🇴", "noticias-ES": "🇪🇸"}


# ---------------------------------------------------------------- utilidades
def norm(t):
    t = unicodedata.normalize("NFKD", (t or "").lower())
    return "".join(c for c in t if not unicodedata.combining(c))


def bajar(url, cabeceras=None, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": UA, **(cabeceras or {})})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read().decode("utf-8", "replace")
    except Exception as e:  # una fuente caída no para el radar
        LOG.append(f"⚠️ {urllib.parse.urlsplit(url).netloc}: {e}")
        return None


def tag(el):
    return el.tag.rsplit("}", 1)[-1]


def hijo(el, nombre):
    for c in el:
        if tag(c) == nombre:
            return (c.text or "").strip()
    return ""


def xml(texto):
    try:
        return ET.fromstring(texto)
    except Exception as e:
        LOG.append(f"⚠️ XML ilegible: {e}")
        return None


def item(fuente, titulo, url="", extra="", valor=1.0):
    return {"fuente": fuente, "titulo": html.unescape(titulo.strip()), "url": url, "extra": extra, "valor": valor}


# ---------------------------------------------------------------- fuentes
def google_trends(geo):
    """Búsquedas que más suben HOY en Google en ese país."""
    raiz = xml(bajar(f"https://trends.google.com/trending/rss?geo={geo}") or "")
    if raiz is None:
        return []
    out = []
    for it in raiz.iter():
        if tag(it) != "item":
            continue
        titulo, trafico = hijo(it, "title"), hijo(it, "approx_traffic")
        noticias = [(hijo(n, "news_item_title"), hijo(n, "news_item_url")) for n in it if tag(n) == "news_item"]
        contexto = " · ".join(t for t, _ in noticias[:2])
        url = noticias[0][1] if noticias else f"https://trends.google.com/trends/explore?geo={geo}&q={urllib.parse.quote(titulo)}"
        n = int(re.sub(r"\D", "", trafico) or 0)
        out.append(item(f"trends-{geo}", titulo, url, f"{trafico} búsquedas · {contexto}".strip(" ·"), 1 + min(n, 500000) / 100000))
    return out


def google_news(consulta, pais):
    hl, ceid = ("es-419", "CO:es-419") if pais == "CO" else ("es", "ES:es")
    q = urllib.parse.quote(f"{consulta} when:1d")
    raiz = xml(bajar(f"https://news.google.com/rss/search?q={q}&hl={hl}&gl={pais}&ceid={ceid}") or "")
    if raiz is None:
        return []
    return [item(f"noticias-{pais}", hijo(it, "title"), hijo(it, "link"), consulta)
            for it in list(raiz.iter("item"))[:12]]


def hackernews():
    t = bajar("https://hn.algolia.com/api/v1/search?tags=front_page&hitsPerPage=40")
    if not t:
        return []
    ia = re.compile(r"\b(ai|llm|gpt|model|models|agent|agents|open.?source|launch|show hn|app|tool|voice|video|image)\b", re.I)
    return [item("hackernews", h.get("title") or "", h.get("url") or f"https://news.ycombinator.com/item?id={h['objectID']}",
                 f"{h.get('points', 0)} puntos", 1 + (h.get("points") or 0) / 300) for h in json.loads(t).get("hits", []) if ia.search(h.get("title") or "")]


def producthunt():
    raiz = xml(bajar("https://www.producthunt.com/feed") or "")
    if raiz is None:
        return []
    out = []
    for e in raiz.iter():
        if tag(e) != "entry":
            continue
        link = next((c.get("href") for c in e if tag(c) == "link"), "")
        resumen = re.sub(r"<[^>]+>", " ", hijo(e, "content"))
        out.append(item("producthunt", hijo(e, "title"), link, re.sub(r"\s+", " ", resumen).strip()[:140]))
    return out[:25]


def huggingface():
    t = bajar("https://huggingface.co/api/models?sort=trendingScore&direction=-1&limit=15")
    if not t:
        return []
    return [item("huggingface", m["id"], f"https://huggingface.co/{m['id']}",
                 f"{m.get('likes', 0)} likes · {m.get('pipeline_tag') or ''}".strip(" ·")) for m in json.loads(t)]


def github():
    desde = (HOY - dt.timedelta(days=7)).isoformat()
    q = urllib.parse.quote(f"created:>{desde} stars:>80")
    cab = {"Accept": "application/vnd.github+json"}
    if os.environ.get("GITHUB_TOKEN"):
        cab["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    t = bajar(f"https://api.github.com/search/repositories?q={q}&sort=stars&order=desc&per_page=15", cab)
    if not t:
        return []
    return [item("github", f"{r['full_name']}: {r.get('description') or ''}"[:160], r["html_url"],
                 f"⭐ {r['stargazers_count']} en 7 días", 1 + r["stargazers_count"] / 2000)
            for r in json.loads(t).get("items", [])]


def reddit(sub):
    t = bajar(f"https://www.reddit.com/r/{sub}/top.json?t=day&limit=10")
    if not t:
        return []
    try:
        hijos = json.loads(t)["data"]["children"]
    except Exception:
        return []
    return [item("reddit", p["data"]["title"], "https://www.reddit.com" + p["data"]["permalink"],
                 f"r/{sub} · {p['data'].get('ups', 0)} votos", 1 + p["data"].get("ups", 0) / 3000) for p in hijos]


def recoger(cfg):
    items = google_trends("CO") + google_trends("ES")
    for c in cfg["busquedas_noticias"]:
        items += google_news(c, "CO") + google_news(c, "ES")
    items += hackernews() + producthunt() + huggingface() + github()
    for s in cfg.get("subreddits", []):
        items += reddit(s)
    # quitar duplicados (misma noticia en varias búsquedas)
    vistos, unicos = set(), []
    for i in items:
        k = (i["fuente"][:8], norm(i["titulo"])[:70])
        if k not in vistos:
            vistos.add(k)
            unicos.append(i)
    return unicos


def youtube_vistos(cfg):
    """Lo más VISTO del nicho en YouTube (Shorts y vídeos) de las últimas 72 h, en Colombia y España.

    Usa la YouTube Data API v3 (gratis: 10.000 unidades/día; esto gasta ~1.300). Solo si existe
    el secreto YOUTUBE_API_KEY. Devuelve vídeos ordenados por vistas por hora (lo que se está
    haciendo viral AHORA, no lo que acumuló vistas durante años)."""
    clave = os.environ.get("YOUTUBE_API_KEY")
    if not clave:
        return [], []
    desde = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=72)).strftime("%Y-%m-%dT%H:%M:%SZ")
    ids, origen = [], {}
    busquedas = [(q, pais, "es") for q in cfg.get("busquedas_youtube", []) for pais in ("CO", "ES")]
    busquedas += [(q, "US", "en") for q in cfg.get("busquedas_youtube_fuera", [])]  # otros mercados: llegar antes
    for q, pais, idioma in busquedas:
        try:
            url = "https://www.googleapis.com/youtube/v3/search?" + urllib.parse.urlencode({
                "part": "id", "type": "video", "q": q, "order": "viewCount", "publishedAfter": desde,
                "regionCode": pais, "relevanceLanguage": idioma, "maxResults": 30, "key": clave})
            r = bajar(url)
            if not r:
                continue
            for r in json.loads(r).get("items", []):
                v = r["id"]["videoId"]
                if v not in origen:
                    ids.append(v)
                    origen[v] = set()
                if pais in ("CO", "ES"):
                    origen[v].add(pais)
        except Exception as ex:  # noqa: BLE001
            LOG.append(f"youtube «{q}» {pais}: {str(ex).replace(clave, '***')[:120]}")
    vids = []
    for n in range(0, len(ids), 50):
        try:
            url = "https://www.googleapis.com/youtube/v3/videos?" + urllib.parse.urlencode({
                "part": "snippet,statistics,contentDetails", "id": ",".join(ids[n:n + 50]), "key": clave})
            r = bajar(url)
            if not r:
                continue
            for v in json.loads(r).get("items", []):
                st, sn = v.get("statistics", {}), v["snippet"]
                vistas = int(st.get("viewCount", 0))
                pub = dt.datetime.fromisoformat(sn["publishedAt"].replace("Z", "+00:00"))
                horas = max(1.0, (dt.datetime.now(dt.timezone.utc) - pub).total_seconds() / 3600)
                dur = v.get("contentDetails", {}).get("duration", "")
                corto = not re.search(r"\d+H", dur) and int((re.search(r"(\d+)M", dur) or [0, 0])[1]) < 3
                vids.append({"es": en_espanol(sn), "idioma": idioma_de(sn), "titulo": html.unescape(sn["title"]), "canal": sn["channelTitle"], "vistas": vistas,
                             "likes": int(st.get("likeCount", 0)), "comentarios": int(st.get("commentCount", 0)),
                             "por_hora": vistas / horas, "horas": round(horas), "corto": corto,
                             "paises": "".join(MERCADO[f"trends-{x}"] for x in sorted(origen.get(v["id"], ()))),
                             "url": f"https://www.youtube.com/watch?v={v['id']}"})
        except Exception as ex:  # noqa: BLE001
            LOG.append(f"youtube vídeos: {str(ex).replace(clave, '***')[:120]}")
    vids.sort(key=lambda x: x["por_hora"], reverse=True)
    unicos, vistos = [], set()
    for v in vids:  # el mismo vídeo resubido con el mismo título cuenta una vez
        k = norm(v["titulo"])[:60]
        if k not in vistos:
            vistos.add(k)
            unicos.append(v)
    return [v for v in unicos if v["es"]][:12], [v for v in unicos if not v["es"]][:10]


ES_PALABRAS = re.compile(r"\b(de|que|el|la|los|las|con|para|como|tu|tus|por|una|uno|esto|asi|gratis|dinero|negocio|vender|celular|movil|aprende|cuanto|hacer|ganar|nadie|nunca)\b")


IDIOMAS = {"en": "inglés", "hi": "hindi", "ru": "ruso", "pt": "portugués", "ar": "árabe", "ta": "tamil", "te": "telugu",
           "ja": "japonés", "ko": "coreano", "zh": "chino", "fr": "francés", "de": "alemán", "it": "italiano",
           "id": "indonesio", "tr": "turco", "bn": "bengalí", "ur": "urdu"}


def idioma_de(sn):
    cod = (sn.get("defaultAudioLanguage") or sn.get("defaultLanguage") or "").lower().split("-")[0]
    if cod:
        return IDIOMAS.get(cod, cod)
    t = sn.get("title", "")
    for rango, nombre in ((r"[\u0400-\u04FF]", "ruso"), (r"[\u0900-\u097F]", "hindi"), (r"[\u0B80-\u0BFF]", "tamil"),
                          (r"[\u0600-\u06FF]", "árabe"), (r"[\u3040-\u30ff]", "japonés"), (r"[\uac00-\ud7af]", "coreano"),
                          (r"[\u4e00-\u9fff]", "chino")):
        if re.search(rango, t):
            return nombre
    return "inglés u otro"


def en_espanol(sn):
    """YouTube no filtra bien por país: nos quedamos con lo que está en español."""
    idioma = (sn.get("defaultAudioLanguage") or sn.get("defaultLanguage") or "").lower()
    if idioma.startswith("es"):
        return True
    if idioma and not idioma.startswith("es"):
        return False
    texto = sn.get("title", "") + " " + sn.get("description", "")[:300]
    if re.search(r"[\u0400-\u04FF\u0900-\u0DFF\u0600-\u06FF\u3040-\u30ff\u4e00-\u9fff]", texto):
        return False
    return len(ES_PALABRAS.findall(norm(texto))) >= 3 or bool(re.search(r"[ñ¿¡]", texto))


def miles(n):
    return f"{n / 1e6:.1f} M".replace(".", ",") if n >= 1e6 else f"{n / 1e3:.0f} mil" if n >= 1e3 else str(n)


# ---------------------------------------------------------------- análisis
def patrones(cfg):
    return {t["nombre"]: (re.compile(r"\b(" + "|".join(re.escape(norm(p)) for p in t["palabras"]) + r")\b"), t.get("peso", 1))
            for t in cfg["temas"]}


def puntuar(items, cfg):
    pats = patrones(cfg)
    temas = defaultdict(lambda: {"puntos": 0.0, "items": [], "mercados": set()})
    for i in items:
        texto = norm(i["titulo"] + " " + i["extra"])
        for nombre, (pat, peso) in pats.items():
            if pat.search(texto):
                t = temas[nombre]
                t["puntos"] += PESO_FUENTE.get(i["fuente"], 1) * i["valor"] * peso
                t["items"].append(i)
                t["mercados"].add(MERCADO.get(i["fuente"], "🌍"))
    return temas


STOP = set(norm(w) for w in """a al algo ante antes asi aunque bajo cada como con contra cual cuando de del desde donde dos e el ella ellos en entre era es esa ese eso esta este esto estos fue ha han hasta hay hoy la las le les lo los mas me mi muy mucho nada ni no nos o otra otro para pero por porque que quien se ser si sin sobre son su sus tambien te tiene tienen todo todos tras tu un una uno unos y ya va van vez años año dia dias nuevo nueva nuevos nuevas puede segun según asi así como cómo qué esto ahora mejor parte forma hacer
the a an and or of to in on for with by from at is are was be as it its this that how why what new your you we our not can will just more than over into about after vs""".split())


def palabras_que_suben(items, historial, cfg):
    """Palabras que aparecen hoy en titulares de Colombia/España mucho más que la última semana."""
    cont = Counter()
    for i in items:
        if i["fuente"].startswith(("trends", "noticias")):
            titulo = re.sub(r"\s+-\s+[^-]+$", "", i["titulo"])  # quita " - Medio"
            for w in set(re.findall(r"[a-z0-9ñ][a-z0-9ñ\-]{3,}", norm(titulo))):
                if w not in STOP and not w.isdigit():
                    cont[w] += 1
    for w in norm(" ".join(cfg["busquedas_noticias"])).split():
        cont.pop(w, None)  # las palabras que nosotros buscamos siempre salen: no cuentan
    previos = [d.get("palabras", {}) for d in historial[-7:]]
    suben = []
    for w, n in cont.most_common(300):
        media = sum(p.get(w, 0) for p in previos) / max(len(previos), 1)
        if n >= 3 and n >= 2.5 * (media + 0.5):
            suben.append((w, n, round(media, 1)))
    return dict(cont.most_common(400)), suben[:12]


def tendencia(nombre, puntos, historial):
    previos = [d["temas"].get(nombre, 0) for d in historial[-7:] if "temas" in d]
    if not previos:
        return "🆕", None
    media = sum(previos) / len(previos)
    if media < 1:
        return ("🚀" if puntos >= 8 else "🆕"), None
    r = puntos / media
    return ("🚀" if r >= 2 else "📈" if r >= 1.25 else "📉" if r <= 0.7 else "➡️"), round(r, 1)


def oportunidades(top, trends):
    """Lo más importante del día: dónde hay más opciones de viralidad (actuar en 24-48 h)."""
    out = []
    for nombre, t in top[:12]:
        fuentes = {i["fuente"].split("-")[0] for i in t["items"]}
        motivos, mult = [], 1.0
        if t["flecha"] in ("🚀", "📈"):
            mult *= 1.6 if t["flecha"] == "🚀" else 1.25
            motivos.append(f"sube x{t['ratio']} frente a la semana" if t["ratio"] else "está subiendo")
        if "trends" in fuentes:
            mult *= 1.5
            motivos.append("la gente lo está buscando en Google hoy")
        if {"🇨🇴", "🇪🇸"} <= t["mercados"]:
            mult *= 1.3
            motivos.append("pega en Colombia y en España a la vez")
        if fuentes & {"hackernews", "producthunt", "github", "huggingface"} and fuentes & {"noticias", "trends"}:
            mult *= 1.2
            motivos.append("ya se mueve en el mundo tech y empieza en medios hispanos")
        elif fuentes & {"hackernews", "producthunt", "github", "huggingface"} and not fuentes & {"noticias", "trends"}:
            mult *= 1.15
            motivos.append("aún no ha llegado a medios hispanos: llegamos antes")
        n_med = sum(1 for i in t["items"] if i["fuente"].startswith("noticias"))
        if n_med >= 8:
            motivos.append(f"{n_med} noticias en 24 h")
        out.append({"tema": nombre, "puntos": round(t["puntos"] * mult), "motivos": motivos or ["volumen alto de noticias"],
                    "titular": re.sub(r"\s+-\s+[^-]+$", "", t["items"][0]["titulo"]), "url": t["items"][0]["url"],
                    "flecha": t["flecha"]})
    out.sort(key=lambda o: o["puntos"], reverse=True)
    ops = out[:3]
    # búsqueda de Google del país que se puede conectar con el nicho (newsjacking)
    ruido = re.compile(r"sorteo|resultado|numero ganador|chance|loteria .* (dia|noche)|baloto", re.I)
    for i in sorted(trends, key=lambda i: i["valor"], reverse=True):  # la búsqueda con más tráfico primero
        if i.get("nicho") and not ruido.search(norm(i["titulo"] + " " + i["extra"])):
            ops.append({"tema": f"Newsjacking: «{i['titulo']}»", "puntos": 0, "flecha": "🎯",
                        "motivos": [f"tendencia en Google {MERCADO[i['fuente']]} ({i['extra'].split(' · ')[0]})", "conéctalo con vender por internet o con IA"],
                        "titular": i["extra"].split(" · ", 1)[-1][:120], "url": i["url"]})
            break
    for n, o in enumerate(ops):
        o["nivel"] = "🔥🔥🔥" if n == 0 else "🔥🔥" if n < 3 else "🎯"
    return ops


# ---------------------------------------------------------------- ideas
FORMULAS = [
    ("PAS", "Reel 30-45 s",
     "Problema: «{titular}». Agitación: mientras la mayoría solo lo comenta, otros ya lo están usando para vender o para que no les quiten clientes. Solución: qué significa para ti y 3 pasos para aprovecharlo hoy desde el celular.",
     "Comenta IA y te paso los 3 pasos"),
    ("AIDA", "Carrusel 7 láminas",
     "Atención: «{titular}» (lámina 1, titular grande). Interés: qué cambia y por qué ahora, en 2 láminas. Deseo: un caso de alguien en Colombia o España que ya lo aprovecha. Acción: guárdalo y prueba el paso 1 hoy.",
     "Guárdalo para cuando lo necesites"),
    ("PASTOR", "Reel con historia 45-60 s",
     "Problema: «{titular}». Amplificar: lo que cuesta quedarse quieto. Story: Anderson en Valencia, de camarero a vender con el móvil. Transformación: cómo se ve tu negocio usando {corto}. Oferta: Edición Lobo. Respuesta: comenta CURSO.",
     "Comenta CURSO"),
    ("Antes / Después (BAB)", "Reel antes-después 30 s",
     "Antes: cómo lo hace la mayoría (lento, a mano, sin enterarse de «{titular}»). Después: cómo lo hace un lobo con {corto}. Puente: la herramienta o el truco exacto, en pantalla del móvil.",
     "Sígueme para el truco de mañana"),
    ("Mito vs realidad", "Reel con sello FALSO 30 s",
     "Mito que la gente repite estos días sobre {corto} → sello FALSO → la realidad con el dato de «{titular}» → qué hacer tú esta semana.",
     "Compártelo con quien se lo crea"),
]

GANCHOS = [
    "Esto que pasó con {corto} te puede hacer ganar (o perder) clientes en 2027",
    "Casi nadie en Colombia ni en España está hablando de esto: {corto}",
    "Si vendes por internet, mira esto antes de que se haga viral",
    "El error que todos van a cometer con {corto} esta semana",
    "{corto}: lo que puedes hacer HOY desde el celular",
]


def por_que(i):
    titulo = re.sub(r"\s+-\s+[^-]+$", "", i["titulo"])
    if i["fuente"].startswith("trends"):
        return f"«{titulo}» es tendencia en Google {MERCADO[i['fuente']]} ({i['extra']})"
    return f"{titulo} ({ico(i['fuente'])} {i['fuente']})"


def ideas_plantilla(top):
    ideas = []
    for n, (nombre, t) in enumerate(top[:5]):
        corto = nombre.split(" (")[0].split(" / ")[0]
        f, formato, guion, cta = FORMULAS[n % len(FORMULAS)]
        titular = corto
        if t["items"]:
            i0 = t["items"][0]
            base = i0["extra"].split(" · ", 1)[1] if i0["fuente"].startswith("trends") and " · " in i0["extra"] else i0["titulo"]
            titular = re.sub(r"\s+-\s+[^-]+$", "", base.split(" · ")[0])[:120]
        ideas.append({
            "tema": nombre, "formula": f, "formato": formato,
            "gancho": GANCHOS[n % len(GANCHOS)].format(corto=corto),
            "guion": guion.format(corto=corto, titular=titular),
            "cta": cta,
            "por_que_hoy": por_que(t["items"][0]) if t["items"] else "",
            "fuente": t["items"][0]["url"] if t["items"] else "",
        })
    return ideas


def ideas_claude(top, trends, suben):
    clave = os.environ.get("ANTHROPIC_API_KEY")
    if not clave:
        return None
    resumen = []
    for nombre, t in top[:8]:
        tit = "; ".join(i["titulo"][:110] for i in t["items"][:4])
        resumen.append(f"- {nombre} ({round(t['puntos'])} pts, {''.join(sorted(t['mercados']))}): {tit}")
    tr = ", ".join(f"{i['titulo']} ({i['fuente'][-2:]})" for i in trends[:16])
    sub = ", ".join(w for w, _, _ in suben)
    prompt = f"""Eres el estratega de contenido de @lobosvisionariosia (Instagram, Facebook, TikTok). Marca: Anderson, colombiano que vive en Valencia (España); enseña a vender por internet con el celular + IA. Comunidad "la manada", saludo "¡Hola familia!", tono cercano de colega, nada genérico. Mercados: Colombia y España.

Piensa como un mentor de neuroventas al estilo de Jürgen Klarić: habla al cerebro reptil y emocional (seguridad, pertenencia, estatus, miedo a quedarse atrás, curiosidad), usa historias, contrastes y beneficios concretos; nunca promesas de dinero fácil ni cifras inventadas.

Tendencias de hoy ({HOY.isoformat()}):
{chr(10).join(resumen)}

Lo más buscado hoy en Google (CO/ES): {tr}
Palabras que suben hoy: {sub}

Devuelve SOLO un JSON (lista) con 5 ideas para publicar en las próximas 48 h, adelantándonos a la ola. Cada idea: {{"tema","formula" (AIDA, PAS, PASTOR, BAB, 4U o Mito vs realidad),"formato" (Reel 30-60 s, Carrusel, Historia),"gancho" (máx 12 palabras, primera frase del vídeo),"guion" (3-5 frases siguiendo la fórmula),"disparador" (qué emoción/sesgo activa),"cta","por_que_hoy" (una frase con el dato de la tendencia)}}."""
    cuerpo = json.dumps({"model": MODELO_CLAUDE, "max_tokens": 2500,
                         "messages": [{"role": "user", "content": prompt}]}).encode()
    req = urllib.request.Request("https://api.anthropic.com/v1/messages", data=cuerpo, headers={
        "x-api-key": clave, "anthropic-version": "2023-06-01", "content-type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            texto = "".join(b.get("text", "") for b in json.loads(r.read())["content"])
        ideas = json.loads(texto[texto.index("["): texto.rindex("]") + 1])
        for i in ideas:
            i["autor"] = "claude"
        return ideas
    except Exception as e:
        LOG.append(f"⚠️ Claude no respondió, uso plantillas: {e}")
        return None


# ---------------------------------------------------------------- salida
ICONO_FUENTE = {"trends": "🔎", "noticias": "📰", "reddit": "💬", "hackernews": "🧑‍💻",
                "producthunt": "🚀", "huggingface": "🤗", "github": "⭐"}


def ico(f):
    return ICONO_FUENTE.get(f.split("-")[0], "•")


def escribir_md(top, trends, suben, herramientas, ideas, n_items, ops=(), yt=None, fuera=None):
    L = [f"# 🐺 Radar Lobo · {HOY.strftime('%d/%m/%Y')}", "",
         f"_{n_items} señales leídas de Google (Colombia y España), noticias, Reddit, Hacker News, Product Hunt, Hugging Face, GitHub y YouTube._",
         "", "🚀 se dispara · 📈 sube · ➡️ estable · 📉 baja · 🆕 primera vez", "",
         "## ⚡ Lo más importante hoy: oportunidades de viralidad", ""]
    for o in ops:
        L += [f"**{o['nivel']} {o['tema']}** · [{o['titular'][:110]}]({o['url']})", "", "Por qué: " + "; ".join(o["motivos"]) + ".", ""]
    L += ["_Ventana: 24-48 h. Lo primero que hay que publicar sale de aquí._", "", "## 👀 Lo más VISTO del nicho (YouTube, últimas 72 h)", ""]
    if yt:
        L.append("_Ordenado por vistas por hora: lo que se está haciendo viral ahora. 🎬 = Short._")
        L.append("")
        for v in yt:
            L.append(f"- {'🎬' if v['corto'] else '▶️'} **{miles(v['vistas'])} vistas** en {v['horas']} h {v['paises']} · "
                     f"[{v['titulo'][:95]}]({v['url']}) · {v['canal']}")
    else:
        L.append("_Sin datos: falta el secreto YOUTUBE_API_KEY (gratis) o YouTube no respondió._")
    L += ["", "## 🌍 Lo que arrasa en OTROS idiomas (llegar antes a CO y ES)", ""]
    if fuera:
        L += ["_Temas que aún no han llegado en español: se cuentan con guion y datos propios, nunca se traduce ni se resube el vídeo de otro. "
              "Claude traduce los títulos en la pasada de lunes y jueves._", ""]
        for v in fuera:
            L.append(f"- {'🎬' if v['corto'] else '▶️'} **{miles(v['vistas'])} vistas** en {v['horas']} h · {v['idioma']} · "
                     f"[{v['titulo'][:95]}]({v['url']}) · {v['canal']}")
    else:
        L.append("_Sin datos hoy._")
    L += ["", "## 🎯 Ideas para publicar en 48 h", ""]
    for n, i in enumerate(ideas, 1):
        L += [f"### {n}. {i.get('gancho', '')}",
              f"**{i.get('formula', '')}** · {i.get('formato', '')} · tema: {i.get('tema', '')}", "",
              i.get("guion", ""), ""]
        if i.get("disparador"):
            L.append(f"🧠 Disparador: {i['disparador']}")
        L += [f"👉 CTA: {i.get('cta', '')}", f"📌 Por qué hoy: {i.get('por_que_hoy', '')}", ""]
    L += ["## 📊 Temas del nicho, de más a menos caliente", "", "| | Tema | Puntos | Dónde | Titular top |", "|---|---|---|---|---|"]
    for nombre, t in top[:12]:
        it = t["items"][0]
        L.append(f"| {t['flecha']} | {nombre} | {round(t['puntos'])}{' (x' + str(t['ratio']) + ')' if t['ratio'] else ''} | "
                 f"{''.join(sorted(t['mercados']))} | [{it['titulo'][:80].replace('|', '/')}]({it['url']}) |")
    L += ["", "## 🔎 Lo más buscado hoy en Google", ""]
    for pais in ("CO", "ES"):
        fila = [i for i in trends if i["fuente"] == f"trends-{pais}"][:12]
        L.append(f"**{'🇨🇴 Colombia' if pais == 'CO' else '🇪🇸 España'}:** " +
                 (", ".join(f"[{i['titulo']}]({i['url']}){' 🎯' if i.get('nicho') else ''}" for i in fila) or "_sin datos hoy_"))
        L.append("")
    L.append("🎯 = se puede conectar con nuestro nicho (newsjacking).")
    L += ["", "## 📈 Palabras que suben en titulares (vs. la última semana)", ""]
    L.append(", ".join(f"**{w}** ({n} hoy / {m} media)" for w, n, m in suben) or "_Aún no hay historial suficiente: en 2-3 días aparecen._")
    L += ["", "## 🛠️ Herramientas nuevas que despegan (llegar antes)", ""]
    for i in herramientas:
        L.append(f"- {ico(i['fuente'])} [{i['titulo'][:110]}]({i['url']}) · {i['extra'][:90]}")
    if LOG:
        L += ["", "<details><summary>Fuentes que fallaron hoy</summary>", "", *[f"- {x}" for x in LOG], "", "</details>"]
    return "\n".join(L) + "\n"


def escribir_html(md_top, top, trends, suben, herramientas, ideas, ops=(), yt=None, fuera=None):
    e = html.escape
    fuera_h = "".join(f"<li>{'🎬' if v['corto'] else '▶️'} <b>{miles(v['vistas'])}</b> en {v['horas']} h · {e(v['idioma'])} · "
                      f"<a href='{e(v['url'])}'>{e(v['titulo'][:90])}</a><br><small>{e(v['canal'])}</small></li>" for v in (fuera or []))
    vistos = "".join(f"<li>{'🎬' if v['corto'] else '▶️'} <b>{miles(v['vistas'])}</b> en {v['horas']} h {v['paises']} · "
                     f"<a href='{e(v['url'])}'>{e(v['titulo'][:90])}</a><br><small>{e(v['canal'])}</small></li>" for v in (yt or []))
    viral = "".join(f"<div class='c v'><div class=k>{o['nivel']} {e(o['tema'])}</div><p><a href='{e(o['url'])}'>{e(o['titular'][:110])}</a></p>"
                    f"<p class=s>{e('; '.join(o['motivos']))}</p></div>" for o in ops)
    tarjetas = "".join(
        f"<div class=c><div class=k>{e(i.get('formula', ''))} · {e(i.get('formato', ''))}</div><h3>{e(i.get('gancho', ''))}</h3>"
        f"<p>{e(i.get('guion', ''))}</p>"
        + (f"<p>🧠 {e(i['disparador'])}</p>" if i.get("disparador") else "")
        + f"<p>👉 <b>{e(i.get('cta', ''))}</b></p><p class=s>📌 {e(i.get('por_que_hoy', ''))}</p></div>" for i in ideas)
    filas = "".join(
        f"<tr><td>{t['flecha']}</td><td>{e(n)}<br><a href='{e(t['items'][0]['url'])}'>{e(t['items'][0]['titulo'][:90])}</a></td>"
        f"<td>{round(t['puntos'])}</td><td>{''.join(sorted(t['mercados']))}</td></tr>" for n, t in top[:12])
    busq = ""
    for pais, nom in (("CO", "🇨🇴 Colombia"), ("ES", "🇪🇸 España")):
        chips = "".join(f"<a class='p{' n' if i.get('nicho') else ''}' href='{e(i['url'])}'>{e(i['titulo'])}</a>"
                        for i in trends if i["fuente"] == f"trends-{pais}")
        busq += f"<h3>{nom}</h3><div>{chips or '<i>sin datos hoy</i>'}</div>"
    sub = "".join(f"<span class=p>{e(w)} <b>{n}</b></span>" for w, n, _ in suben) or "<i>En 2-3 días aparecen (hace falta historial).</i>"
    herr = "".join(f"<li>{ico(i['fuente'])} <a href='{e(i['url'])}'>{e(i['titulo'][:90])}</a><br><small>{e(i['extra'][:90])}</small></li>"
                   for i in herramientas)
    return f"""<!doctype html><html lang=es><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Radar Lobo · {HOY.strftime('%d/%m')}</title><style>
body{{margin:0;background:#0B0E10;color:#e8eef4;font:16px/1.5 -apple-system,Inter,Segoe UI,sans-serif}}main{{max-width:720px;margin:auto;padding:18px}}
h1{{color:#2EA8FF;margin:.2em 0}}h2{{color:#2EA8FF;border-bottom:1px solid #125F9E;padding-bottom:4px;margin-top:1.6em}}a{{color:#7cc8ff}}
.c{{background:#121a22;border:1px solid #125F9E;border-radius:14px;padding:14px;margin:12px 0}}.v{{border-color:#2EA8FF;background:#0f2a40}}.c h3{{margin:.2em 0 .4em}}.k{{color:#2EA8FF;font-size:13px;font-weight:700;text-transform:uppercase}}
.s{{color:#9fb0c0;font-size:14px}}table{{width:100%;border-collapse:collapse;font-size:14px}}td{{border-bottom:1px solid #1d2a36;padding:6px 4px;vertical-align:top}}
.p{{display:inline-block;background:#121a22;border:1px solid #23384a;border-radius:20px;padding:3px 10px;margin:3px;font-size:14px;text-decoration:none;color:#e8eef4}}
.p.n{{border-color:#2EA8FF;background:#0f2a40}}li{{margin:8px 0}}small{{color:#9fb0c0}}</style></head><body><main>
<h1>🐺 Radar Lobo</h1><div class=s>{HOY.strftime('%d/%m/%Y')} · 🚀 se dispara · 📈 sube · ➡️ estable · 📉 baja · 🆕 nuevo</div>
<h2>⚡ Oportunidades de viralidad</h2>{viral}<p class=s>Ventana de 24-48 h.</p>
<h2>👀 Lo más visto del nicho (YouTube, 72 h)</h2><ul>{vistos or '<i>Sin datos (falta YOUTUBE_API_KEY).</i>'}</ul>
<h2>🌍 Lo que arrasa en otros idiomas (llegar antes)</h2><ul>{fuera_h or '<i>Sin datos hoy.</i>'}</ul>
<h2>🎯 Ideas para publicar en 48 h</h2>{tarjetas}
<h2>📊 Temas del nicho</h2><table>{filas}</table>
<h2>🔎 Lo más buscado hoy en Google</h2>{busq}<p class=s>En azul: se puede conectar con el nicho.</p>
<h2>📈 Palabras que suben</h2><div>{sub}</div>
<h2>🛠️ Herramientas nuevas que despegan</h2><ul>{herr}</ul>
<p class=s><a href="informes/">Informes anteriores</a></p></main></body></html>"""


HILO = "https://claude.ai/code/project/chan_01RzESqup9XzYTcx9Ha5pSNm?thread=cmsg_01RzESqup9XzYTcx9Ha5pSNmTD6VKYr8CiM1czuCmaRLrY"


def resumen_whatsapp(top, trends, ops=(), yt=None, fuera=None):
    """Aviso corto para WhatsApp (CallMeBot)."""
    L = [f"🐺 *Radar Lobo · {HOY.strftime('%d/%m')}*", "", "⚡ *Oportunidades de viralidad (24-48 h):*"]
    for o in ops:
        L.append(f"{o['nivel']} *{o['tema']}*: {o['titular'][:80]} ({o['motivos'][0]})")
    L += ["", "*Lo que se mueve hoy:*"]
    for nombre, t in top[:5]:
        tit = re.sub(r"\s+-\s+[^-]+$", "", t["items"][0]["titulo"])[:70]
        L.append(f"{t['flecha']} {nombre}: {tit}")
    if yt:
        L += ["", "👀 *Lo más visto del nicho (72 h):*"]
        L += [f"{miles(v['vistas'])} · {v['titulo'][:70]}" for v in yt[:3]]
    if fuera:
        L += ["", f"🌍 *Fuera arrasa ({len(fuera)} vídeos en otros idiomas):* el top va traducido en el hilo."]
    nicho = [i["titulo"] for i in trends if i.get("nicho")][:4]
    if nicho:
        L += ["", "🎯 *Búsquedas de Google para aprovechar:* " + ", ".join(nicho)]
    L += ["", "✍️ A las 07:17 te dejo las 2 noticias de la semana con Sorpresa + AIDA y los botones Aprobar / Revisar:", HILO,
          "", "📊 Informe completo: https://entiendetudinero.github.io/lobos-visionarios/07-radar/"]
    return "\n".join(L)


def datos_ejemplo():
    return [
        item("trends-CO", "chatgpt", "https://example.com/1", "50000+ búsquedas · ChatGPT lanza tienda dentro del chat", 1.5),
        item("trends-ES", "lotería de navidad", "https://example.com/2", "2000000+ búsquedas · Comprobar lotería", 6),
        item("trends-ES", "bizum", "https://example.com/3", "20000+ búsquedas · Bizum cambia sus límites", 1.2),
        item("noticias-CO", "WhatsApp Business permite pagar dentro del chat en Colombia - El Tiempo", "https://example.com/4", "WhatsApp Business"),
        item("noticias-ES", "Instagram cambia el algoritmo de los reels: prioriza contenido original - El País", "https://example.com/5", "Instagram novedades"),
        item("noticias-ES", "Agentes de IA que compran por ti llegan a España - Xataka", "https://example.com/6", "agentes de IA"),
        item("hackernews", "Show HN: open source n8n alternative with AI agents", "https://example.com/7", "420 puntos", 2.4),
        item("producthunt", "ReelForge AI", "https://example.com/8", "Turn any idea into a viral reel with AI video"),
        item("github", "foo/agent-shop: AI agent that runs your Instagram shop", "https://example.com/9", "⭐ 3200 en 7 días", 2.6),
    ]


def main():
    cfg = json.loads((AQUI / "temas.json").read_text(encoding="utf-8"))
    hist_p = AQUI / "historial.json"
    historial = json.loads(hist_p.read_text()) if hist_p.exists() else []
    historial = [d for d in historial if d.get("fecha") != HOY.isoformat()]

    items = datos_ejemplo() if "--sin-red" in sys.argv else recoger(cfg)
    if not items:
        print("Ninguna fuente respondió:", *LOG, sep="\n")
        sys.exit(1)

    temas = puntuar(items, cfg)
    pats = patrones(cfg)
    trends = [i for i in items if i["fuente"].startswith("trends")]
    for i in trends:
        i["nicho"] = any(p.search(norm(i["titulo"] + " " + i["extra"])) for p, _ in pats.values())
    for nombre, t in temas.items():
        t["flecha"], t["ratio"] = tendencia(nombre, t["puntos"], historial)
        # primero lo de Colombia/España (sirve para el "por qué hoy"), luego lo global
        t["items"].sort(key=lambda i: (i["fuente"] in MERCADO, PESO_FUENTE.get(i["fuente"], 1) * i["valor"]), reverse=True)
    # ranking: puntos de hoy, con premio a lo que sube
    bonus = {"🚀": 1.6, "📈": 1.25, "🆕": 1.0, "➡️": 1.0, "📉": 0.8}
    top = sorted(temas.items(), key=lambda kv: kv[1]["puntos"] * bonus[kv[1]["flecha"]], reverse=True)

    conteo, suben = palabras_que_suben(items, historial, cfg)
    herramientas = sorted([i for i in items if i["fuente"] in ("producthunt", "huggingface", "github", "hackernews")],
                          key=lambda i: PESO_FUENTE[i["fuente"]] * i["valor"], reverse=True)
    # que no salgan solo de una fuente
    vistas, mezcla = Counter(), []
    for i in herramientas:
        if vistas[i["fuente"]] < 4:
            vistas[i["fuente"]] += 1
            mezcla.append(i)
    herramientas = mezcla[:14]

    ideas = ideas_claude(top, trends, suben) or ideas_plantilla(top)

    ops = oportunidades(top, trends)
    yt, fuera = ([], []) if "--sin-red" in sys.argv else youtube_vistos(cfg)
    md = escribir_md(top, trends, suben, herramientas, ideas, len(items), ops, yt, fuera)
    if "--sin-red" in sys.argv:
        print(md)
        return
    (AQUI / "informes").mkdir(exist_ok=True)
    (AQUI / "informes" / f"{HOY.isoformat()}.md").write_text(md, encoding="utf-8")
    (AQUI / "hoy.md").write_text(md, encoding="utf-8")
    (AQUI / "whatsapp.txt").write_text(resumen_whatsapp(top, trends, ops, yt, fuera), encoding="utf-8")
    (AQUI / "index.html").write_text(escribir_html(md, top, trends, suben, herramientas, ideas, ops, yt, fuera), encoding="utf-8")
    indice = sorted((AQUI / "informes").glob("2*.md"), reverse=True)
    (AQUI / "informes" / "index.html").write_text(
        "<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width'><title>Informes Radar Lobo</title>"
        "<body style='font:16px sans-serif;background:#0B0E10;color:#eee;padding:16px'><h1>🐺 Informes del radar</h1><ul>"
        + "".join(f"<li><a style='color:#7cc8ff' href='https://github.com/Entiendetudinero/lobos-visionarios/blob/main/07-radar/informes/{p.name}'>{p.stem}</a></li>" for p in indice)
        + "</ul>", encoding="utf-8")

    historial.append({"fecha": HOY.isoformat(), "temas": {n: round(t["puntos"], 1) for n, t in temas.items()},
                      "palabras": conteo, "fuentes": {**dict(Counter(i["fuente"] for i in items)), "youtube": len(yt), "youtube-fuera": len(fuera)},
                      "youtube": [{k: v[k] for k in ("titulo", "vistas", "horas", "url")} for v in yt[:8]],
                      "youtube_fuera": [{k: v[k] for k in ("titulo", "idioma", "vistas", "horas", "url")} for v in fuera[:8]]})
    hist_p.write_text(json.dumps(historial[-60:], ensure_ascii=False, indent=1), encoding="utf-8")

    ideas_p = AQUI / "ideas.json"
    banco = json.loads(ideas_p.read_text()) if ideas_p.exists() else []
    banco = [i for i in banco if i.get("fecha") != HOY.isoformat()] + [{"fecha": HOY.isoformat(), **i} for i in ideas]
    ideas_p.write_text(json.dumps(banco[-300:], ensure_ascii=False, indent=1), encoding="utf-8")

    print(f"Radar listo: {len(items)} señales, {len(temas)} temas activos, {len(ideas)} ideas.")
    print("Fuentes:", dict(Counter(i["fuente"] for i in items)))
    for x in LOG:
        print(x)


if __name__ == "__main__":
    main()
