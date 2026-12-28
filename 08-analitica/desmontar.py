#!/usr/bin/env python3
"""Desmonta un reel de la competencia para aprender su estructura. Solo lee, no publica.

  python3 08-analitica/desmontar.py                    # elige solo el que más destaca y aún no se ha desmontado
  python3 08-analitica/desmontar.py USUARIO ENLACE     # uno concreto (de una cuenta profesional)

Pide el vídeo a la API oficial de Instagram (business_discovery), lo mide y lo borra.
Si la API no lo entrega (música protegida o descarga desactivada por su autor), se pasa al siguiente: no se busca otra vía.
El repo y sus registros son públicos: en claro solo salen cifras (duración, cortes, ritmo).
La transcripción y los fotogramas salen cifrados con desmontar-cert.pem; la clave privada no está aquí.
"""
import base64, json, os, re, subprocess, sys, tempfile, urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

from analitica import AQUI, ErrorAPI, fecha, leer, post

VISTOS = AQUI / "desmontados.json"
CAMPOS = "timestamp,caption,media_type,media_product_type,like_count,comments_count,view_count,permalink,media_url"


def codigo(enlace):
    m = re.search(r"/(?:reel|p|tv)/([\w-]+)", enlace or "")
    return m[1] if m else None


def vistos():
    return json.loads(VISTOS.read_text(encoding="utf-8")) if VISTOS.exists() else []


def candidatos():
    """Reels de los últimos 7 días que más superan lo normal en su cuenta.
    Se exige un 0,5 % de me gusta sobre vistas: por debajo suele haber publicidad detrás."""
    datos = json.loads(sorted((AQUI / "datos").glob("*.json"))[-1].read_text(encoding="utf-8"))
    limite, ya, lista = datetime.now(timezone.utc) - timedelta(days=7), {v["codigo"] for v in vistos()}, []
    for r in datos["referentes"]:
        for p in r.get("posts", []):
            if (p["tipo"] == "REELS" and (p.get("veces") or 0) >= 2 and fecha(p["fecha"]) >= limite
                    and (p["likes"] or 0) >= 0.005 * p["vistas"] and codigo(p["enlace"]) not in ya):
                lista.append((p["veces"], r["usuario"], p["enlace"], p["gancho"]))
    salida, pies = [], set()
    for _, u, e, pie in sorted(lista, reverse=True):   # a veces publican el mismo vídeo dos veces
        if (u, pie) not in pies:
            pies.add((u, pie))
            salida.append((u, e))
    return salida


def buscar(usuario, enlace):
    q = f"business_discovery.username({usuario}){{media.limit(50){{{CAMPOS}}}}}"
    d = leer(os.environ["IG_USER_ID"], os.environ["IG_TOKEN"], fields=q)["business_discovery"]
    for m in d.get("media", {}).get("data", []):
        if codigo(m.get("permalink")) == codigo(enlace):
            return m
    raise ErrorAPI("no está entre las 50 últimas publicaciones de la cuenta")


def ejecutar(*args):
    return subprocess.run(args, check=True, capture_output=True, text=True)


def cortes(video):
    r = ejecutar("ffmpeg", "-hide_banner", "-i", video, "-vf", "select='gt(scene,0.3)',showinfo", "-an", "-f", "null", "-")
    return [round(float(t), 2) for t in re.findall(r"pts_time:([\d.]+)", r.stderr)]


def sonido(wav):
    """Pulso y volumen segundo a segundo. No identifica la canción: la API no la da."""
    import librosa, numpy as np
    y, sr = librosa.load(wav, sr=22050, mono=True)
    pulso = float(np.atleast_1d(librosa.beat.beat_track(y=y, sr=sr)[0])[0])
    trozos = [y[i:i + sr] for i in range(0, len(y), sr) if len(y[i:i + sr]) > sr // 4]
    return {"pulso": round(pulso), "volumen_db": [round(float(20 * np.log10(np.sqrt(np.mean(t ** 2)) + 1e-6))) for t in trozos]}


def voz(wav):
    import librosa
    from faster_whisper import WhisperModel
    y, _ = librosa.load(wav, sr=16000, mono=True)   # ya cargado: faster-whisper no abre archivos con las versiones nuevas de PyAV
    segs, info = WhisperModel("small", device="cpu", compute_type="int8").transcribe(y, vad_filter=True)
    return info.language, [{"de": round(s.start, 1), "a": round(s.end, 1), "texto": s.text.strip()} for s in segs]


def laminas(video, dur, carpeta):
    """Dos hojas: los 3 primeros segundos (cada 0,25 s) y el vídeo entero (24 fotogramas)."""
    for nombre, filtro, extra in (("inicio", "fps=4", ["-t", "3"]), ("todo", f"fps={24 / dur:.5f}", [])):
        ejecutar("ffmpeg", "-y", "-loglevel", "error", *extra, "-i", video, "-vf",
                 f"{filtro},scale=216:-2,tile={'6x2' if nombre == 'inicio' else '8x3'}", "-frames:v", "1", "-q:v", "5",
                 str(carpeta / f"{nombre}.jpg"))


def cifrar(carpeta):
    ejecutar("tar", "-czf", str(carpeta / "p.tgz"), "-C", str(carpeta), "base.json", "inicio.jpg", "todo.jpg")
    ejecutar("openssl", "cms", "-encrypt", "-binary", "-aes256", "-outform", "DER", "-in", str(carpeta / "p.tgz"),
             "-out", str(carpeta / "p.cms"), str(AQUI / "desmontar-cert.pem"))
    b = base64.b64encode((carpeta / "p.cms").read_bytes()).decode()
    print("CIFRADO-INICIO")
    for i in range(0, len(b), 4000):
        print(b[i:i + 4000])
    print("CIFRADO-FIN")


def desmontar(usuario, enlace):
    m = buscar(usuario, enlace)
    if not m.get("media_url"):
        raise ErrorAPI("Instagram no entrega este vídeo: lleva música protegida o su autor no permite descargarlo")
    p = post(m)
    with tempfile.TemporaryDirectory() as tmp:
        c = Path(tmp)
        video, wav = str(c / "v.mp4"), str(c / "a.wav")
        with urllib.request.urlopen(m["media_url"], timeout=90) as r:
            Path(video).write_bytes(r.read())
        info = json.loads(ejecutar("ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type", "-of", "json", video).stdout)
        dur = float(info["format"]["duration"])
        cs = cortes(video)
        idioma, frases, audio = None, [], None
        if any(s["codec_type"] == "audio" for s in info["streams"]):
            ejecutar("ffmpeg", "-y", "-loglevel", "error", "-i", video, "-ac", "1", "-ar", "22050", wav)
            idioma, frases = voz(wav)
            audio = sonido(wav)
        hablado = sum(f["a"] - f["de"] for f in frases)
        cifras = {
            "codigo": codigo(enlace), "usuario": usuario, "enlace": p["enlace"], "publicado": p["fecha"][:10],
            "desmontado": datetime.now(timezone.utc).date().isoformat(),
            "vistas": p["vistas"], "likes": p["likes"], "comentarios": p["comentarios"],
            "duracion": round(dur, 1), "cortes": len(cs), "segundos_por_plano": round(dur / (len(cs) + 1), 1),
            "cortes_primeros_3s": sum(t <= 3 for t in cs), "idioma": idioma,
            "pct_con_voz": round(100 * hablado / dur), "palabras_por_minuto": round(60 * sum(len(f["texto"].split()) for f in frases) / dur),
            "pulso_musica": audio and audio["pulso"],
        }
        laminas(video, dur, c)
        (c / "base.json").write_text(json.dumps({**cifras, "pie": m.get("caption"), "cortes_en": cs, "frases": frases, "sonido": audio},
                                                ensure_ascii=False, indent=1), encoding="utf-8")
        print(json.dumps(cifras, ensure_ascii=False, indent=1))
        cifrar(c)
    return cifras


def main():
    pedido = [a for a in sys.argv[1:] if a]
    lista = [(pedido[0].lstrip("@"), pedido[1])] if len(pedido) == 2 else candidatos()[:5]
    for usuario, enlace in lista:
        try:
            cifras = desmontar(usuario, enlace)
        except (ErrorAPI, OSError, subprocess.CalledProcessError) as e:   # sin la dirección del vídeo ni la orden completa
            print(f"@{usuario} {enlace}: {e if isinstance(e, ErrorAPI) else type(e).__name__}")
            continue
        VISTOS.write_text(json.dumps([v for v in vistos() if v["codigo"] != cifras["codigo"]] + [cifras], ensure_ascii=False, indent=1) + "\n",
                          encoding="utf-8")
        return
    sys.exit("No se pudo desmontar ningún vídeo" if lista else "Hoy no hay ningún reel nuevo que destaque")


if __name__ == "__main__":
    main()
