#!/usr/bin/env python3
"""Sube un vídeo largo aprobado a YouTube con su miniatura. Lo ejecuta youtube-largo.yml.
Uso: python3 05-publicador/youtube-largo.py 05-publicador/largos/x.json
Con "publicar_en" (fecha con zona horaria) queda programado en YouTube. Un Short va igual, sin "miniatura".
No sube nada si la ficha ya tiene youtube_id, si no está aprobada o si el canal ya tiene un vídeo con ese título."""
import hashlib, json, os, sys, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from datetime import datetime, timezone
import publicar as P

f = json.load(open(sys.argv[1], encoding="utf-8"))
def miniatura(vid):
    try:
        P.yt_abrir(urllib.request.Request(f"{P.YT}/upload/youtube/v3/thumbnails/set?videoId={vid}&uploadType=media", data=(P.RAIZ / f["miniatura"]).read_bytes(), method="POST",
                   headers={"Authorization": f"Bearer {P.yt_token()}", "Content-Type": "image/jpeg"}), "miniatura")
        print("Miniatura: ok")
    except Exception as e: print("Miniatura: NO,", e)  # 403 = falta verificar el teléfono en youtube.com/verify

if f.get("youtube_id"):
    print("Ya publicado:", f["youtube_id"])
    if f.get("miniatura") and not f.get("miniatura_puesta"): miniatura(f["youtube_id"])
    sys.exit()
if f.get("subir_desde") and datetime.now(timezone.utc) < datetime.fromisoformat(f["subir_desde"]):  # reparte las subidas: YouTube limita los vídeos por día
    sys.exit(print("En espera hasta", f["subir_desde"]))
if not f.get("aprobado"): sys.exit("La ficha no está aprobada")
aut = {"Authorization": f"Bearer {P.yt_token()}"}
canal, cid = P.yt_canal()
if cid != os.environ["YOUTUBE_CHANNEL_ID"]: sys.exit(f"El permiso es del canal «{canal}», no del de la marca: no subo nada")
lista = "UU" + cid[2:]  # lista automática con todo lo subido al canal
r = P.yt_abrir(urllib.request.Request(f"{P.YT}/youtube/v3/playlistItems?part=snippet&maxResults=50&playlistId={lista}", headers=aut), "vídeos del canal")[1]
for v in r.get("items", []):
    if v["snippet"]["title"].strip() == f["titulo"].strip(): sys.exit(print("Ya está en el canal:", v["snippet"]["resourceId"]["videoId"]))
partes = sorted(P.RAIZ.glob(f["partes"])); datos = b"".join(p.read_bytes() for p in partes)
if hashlib.sha256(datos).hexdigest() != f["sha256"]: sys.exit("El vídeo no está completo: no coincide su huella")
meta = {"snippet": {"title": f["titulo"][:100], "description": f["descripcion"][:5000], "tags": f["etiquetas"], "categoryId": "27", "defaultLanguage": "es", "defaultAudioLanguage": "es"},
        "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False, "containsSyntheticMedia": True}}
if f.get("publicar_en"):
    if datetime.fromisoformat(f["publicar_en"]) <= datetime.now(timezone.utc): sys.exit("La fecha programada ya pasó: cambia publicar_en")
    meta["status"].update(privacyStatus="private", publishAt=f["publicar_en"])  # YouTube lo hace público a esa hora
cab, _ = P.yt_abrir(urllib.request.Request(f"{P.YT}/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status", data=json.dumps(meta).encode(), method="POST",
    headers={**aut, "Content-Type": "application/json; charset=UTF-8", "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(len(datos))}), "inicio de subida")
_, v = P.yt_abrir(urllib.request.Request(cab["Location"], data=datos, method="PUT", headers={"Content-Type": "video/mp4"}), "subida")
print(f"SUBIDO {v['id']} · {v.get('status', {}).get('privacyStatus')} · {v.get('status', {}).get('publishAt', 'ya')} · https://www.youtube.com/watch?v={v['id']}", flush=True)
if f.get("miniatura"): miniatura(v["id"])
