"""Vídeos largos que triunfan en canales pequeños (muchas más vistas que suscriptores): ideas con demanda probada.
Solo usa la API oficial de YouTube y datos públicos. Imprime una línea JSON por vídeo."""
import json, os, re, urllib.parse, urllib.request
CLAVE = os.environ["YOUTUBE_API_KEY"]; BASE = "https://www.googleapis.com/youtube/v3/"
FICHA = "mi2wUjaNUtI"
BUSQUEDAS = [("en", q) for q in ("how to use AI to start a small business beginner full course", "AI automation for small business step by step", "sell digital products with AI beginner",
             "Claude AI full tutorial for beginners", "ChatGPT for people over 50", "starting over at 50 with no money", "side business after work while working full time",
             "money lessons after divorce starting over", "build an app with AI no code beginner", "AI agents explained for beginners")] + \
            [("es", q) for q in ("curso inteligencia artificial desde cero completo", "negocio con inteligencia artificial paso a paso", "empezar de cero a los 50 años")]


def pedir(ruta, **p):
    with urllib.request.urlopen(BASE + ruta + "?" + urllib.parse.urlencode({**p, "key": CLAVE}), timeout=30) as r:
        return json.load(r)["items"]


def minutos(d):
    h, m, s = (int(x or 0) for x in re.match(r"P(?:\d+D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", d).groups())
    return h * 60 + m + round(s / 60)


v = pedir("videos", part="snippet,statistics,contentDetails", id=FICHA)
for x in v:
    c = pedir("channels", part="statistics", id=x["snippet"]["channelId"])[0]["statistics"]
    print("FICHA", json.dumps({"t": x["snippet"]["title"], "canal": x["snippet"]["channelTitle"], "fecha": x["snippet"]["publishedAt"][:10], **x["statistics"],
                               "min": minutos(x["contentDetails"]["duration"]), "subs": c.get("subscriberCount"), "desc": x["snippet"]["description"][:1200]}, ensure_ascii=False))
vistos = set()
for idioma, q in BUSQUEDAS:
    try:
        ids = [i["id"]["videoId"] for i in pedir("search", part="id", q=q, type="video", maxResults=50, videoDuration="long", relevanceLanguage=idioma,
                                                  order="viewCount" if idioma == "es" else "relevance", publishedAfter="2026-01-01T00:00:00Z")]
        vs = [x for x in pedir("videos", part="snippet,statistics,contentDetails", id=",".join(ids)) if x["id"] not in vistos] if ids else []
        subs = {c["id"]: int(c["statistics"].get("subscriberCount", 0)) for c in pedir("channels", part="statistics", id=",".join({x["snippet"]["channelId"] for x in vs}))} if vs else {}
    except Exception as e:
        print("ERROR", q, type(e).__name__, getattr(e, "code", "")); continue
    for x in vs:
        vistos.add(x["id"]); n, s = int(x["statistics"].get("viewCount", 0)), subs.get(x["snippet"]["channelId"], 0)
        if 0 < s <= 250000 and n >= 20000 and n >= s:
            print("OP", json.dumps({"q": q, "t": x["snippet"]["title"], "canal": x["snippet"]["channelTitle"], "vistas": n, "subs": s, "veces": round(n / s, 1), "min": minutos(x["contentDetails"]["duration"]),
                                    "fecha": x["snippet"]["publishedAt"][:10], "id": x["id"], "audio": x["snippet"].get("defaultAudioLanguage")}, ensure_ascii=False))
