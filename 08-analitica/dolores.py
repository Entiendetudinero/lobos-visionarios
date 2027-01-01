"""Lee comentarios públicos de YouTube (API oficial) para entender los problemas reales de nuestro público.
No guarda nombres ni enlaces de quien comenta. El resultado sale cifrado: el repo es público."""
import base64, json, os, re, subprocess, tempfile, urllib.parse, urllib.request
from pathlib import Path

CLAVE = os.environ["YOUTUBE_API_KEY"]
BASE = "https://www.googleapis.com/youtube/v3/"
TEMAS = {
    "fin de mes": [("no llego a fin de mes trabajando", "ES"), ("el sueldo no alcanza Colombia salario mínimo", "CO")],
    "economía": [("por qué cada vez somos más pobres economía", "ES"), ("costo de vida Colombia 2026", "CO")],
    "jefe y trabajo": [("jefe tóxico me hace la vida imposible", "ES"), ("odio mi trabajo quiero renunciar", "CO")],
    "quemado": [("estoy cansado de todo burnout trabajo rutina", "ES")],
    "ruptura": [("divorcio empezar de cero sin dinero", "ES"), ("separación con hijos cómo salir adelante sola", "CO")],
    "padres presentes": [("no tengo tiempo para mis hijos trabajo", "ES"), ("padres ausentes por trabajar hijos crecen", "CO")],
    "vida corta": [("de qué se arrepiente la gente antes de morir", "ES")],
    "inmigrante": [("la realidad de emigrar a España colombiano", "ES")],
    "negocio digital": [("ganar dinero por internet estafa cursos la verdad", "ES"), ("cómo empecé a vender por internet desde cero", "CO")],
    "IA y empleo": [("la inteligencia artificial me va a quitar el trabajo", "ES")],
}


def pedir(ruta, **p):
    with urllib.request.urlopen(BASE + ruta + "?" + urllib.parse.urlencode({**p, "key": CLAVE}), timeout=30) as r:
        return json.load(r)


def main():
    salida, vistos = [], set()
    for tema, busquedas in TEMAS.items():
        for q, pais in busquedas:
            try:
                ids = [i["id"]["videoId"] for i in pedir("search", part="snippet", q=q, type="video", maxResults=12, regionCode=pais,
                       relevanceLanguage="es", order="relevance", publishedAfter="2024-06-01T00:00:00Z")["items"]]
                vids = pedir("videos", part="snippet,statistics", id=",".join(ids))["items"]
            except Exception as e:
                print(tema, "búsqueda:", type(e).__name__, getattr(e, "code", "")); continue
            vids = [v for v in vids if v["id"] not in vistos]
            vids.sort(key=lambda v: -int(v["statistics"].get("commentCount", 0)))
            for v in vids[:6]:
                vistos.add(v["id"])
                try:
                    cs = pedir("commentThreads", part="snippet", videoId=v["id"], maxResults=100, order="relevance", textFormat="plainText")["items"]
                except Exception as e:
                    print(tema, "comentarios:", type(e).__name__, getattr(e, "code", "")); continue
                filas = []
                for c in cs:
                    s = c["snippet"]["topLevelComment"]["snippet"]
                    t = re.sub(r"@\S+|https?://\S+", "", s["textDisplay"]).strip()
                    if len(t) > 25:
                        filas.append({"likes": s["likeCount"], "resp": c["snippet"]["totalReplyCount"], "t": t[:900]})
                salida.append({"tema": tema, "busqueda": q, "video": v["id"], "titulo": v["snippet"]["title"], "canal": v["snippet"]["channelTitle"],
                               "fecha": v["snippet"]["publishedAt"][:10], "vistas": int(v["statistics"].get("viewCount", 0)), "comentarios": filas})
    print("vídeos:", len(salida), "comentarios:", sum(len(x["comentarios"]) for x in salida))
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        (d / "dolores.json").write_text(json.dumps(salida, ensure_ascii=False), encoding="utf-8")
        subprocess.run(["tar", "-czf", d / "p.tgz", "-C", d, "dolores.json"], check=True)
        subprocess.run(["openssl", "cms", "-encrypt", "-binary", "-aes256", "-outform", "DER", "-in", d / "p.tgz", "-out", d / "p.cms",
                        Path(__file__).parent / "desmontar-cert.pem"], check=True)
        b = base64.b64encode((d / "p.cms").read_bytes()).decode()
    print("CIFRADO-INICIO")
    for i in range(0, len(b), 4000):
        print(b[i:i + 4000])
    print("CIFRADO-FIN")


main()
