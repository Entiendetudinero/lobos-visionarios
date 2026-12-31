#!/usr/bin/env python3
"""1) python3 bajar-clips.py ver registro.txt hojas/          -> hojas de miniaturas para elegir y candidatos.json
2) python3 bajar-clips.py elegir hojas/candidatos.json guion.json /tmp/largo -> baja los clips del guion ("clip": "noche-2") y guarda los créditos
Una foto («noche-f1») se baja como clip de 12 s con un acercamiento lento. Avisa si algo elegido ya sale en otro vídeo."""
import json, subprocess, sys, time, urllib.error, urllib.request
from pathlib import Path
from usados import clave, usados
def abre(u):  # de una en una y respetando la espera que pida el banco
    for _ in range(4):
        time.sleep(.8)
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=120).read()
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            s = min(int(e.headers.get("Retry-After") or 60), 180) + 2; print("espera", s, flush=True); time.sleep(s)
    sys.exit("El banco sigue limitando las descargas; probar más tarde")
if sys.argv[1] == "ver":
    import io
    from PIL import Image, ImageDraw
    sal = Path(sys.argv[3]); sal.mkdir(parents=True, exist_ok=True)
    C = [json.loads(l[l.index("CLIP{") + 4:]) for l in open(sys.argv[2], encoding="utf-8") if "CLIP{" in l and '"mini"' in l]
    def mini(c):
        try: return Image.open(io.BytesIO(abre(c["mini"]))).convert("RGB").resize((320, 180))
        except Exception as e: print(c["n"], e); return Image.new("RGB", (320, 180))
    M = [mini(c) for c in C]; filas = []
    for c, m in zip(C, M):
        ImageDraw.Draw(m).rectangle((0, 0, 130, 14), fill="black"); ImageDraw.Draw(m).text((3, 1), f'{c["n"]} ' + (f'{c["seg"]}s' if c["seg"] else "foto"), fill="white")
        g = c["n"].rsplit("-", 1)[0]
        if not filas or filas[-1][0] != g: filas.append((g, []))
        filas[-1][1].append(m)
    for h in range(0, len(filas), 10):
        H = Image.new("RGB", (320 * max(len(ms) for _, ms in filas[h:h + 10]), 1800))
        for y, (_, ms) in enumerate(filas[h:h + 10]):
            for x, m in enumerate(ms): H.paste(m, (x * 320, y * 180))
        H.save(sal / f"hoja-{h // 10 + 1}.jpg")
    json.dump({c["n"]: c for c in C}, open(sal / "candidatos.json", "w"), ensure_ascii=False, indent=1); print(len(C), "candidatos")
else:
    C, G, T = json.load(open(sys.argv[2])), json.load(open(sys.argv[3])), Path(sys.argv[4]) / "clips"; T.mkdir(parents=True, exist_ok=True)
    elegidos = [C[n] for n in dict.fromkeys(e["clip"] for e in G if e.get("clip") and not e.get("hf"))]
    def baja(c):
        f = T / f'{c["n"]}.mp4'
        if f.exists(): return
        if c.get("tipo") != "foto": f.write_bytes(abre(c["url"])); return
        j = f.with_suffix(".jpg"); j.write_bytes(abre(c["url"]))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", j, "-vf", "scale=3840:2160:force_original_aspect_ratio=increase:flags=lanczos,crop=3840:2160,zoompan=z='1+0.10*on/360':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)/2':d=360:s=1920x1080:fps=30", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", f], check=True); j.unlink()
    ya = usados(menos=Path(sys.argv[3]).with_suffix(".creditos.txt"))
    for c in elegidos:
        k = clave(c["pagina"])
        if k in ya: print(f'⚠️ {c["n"]} ya sale en: {", ".join(sorted(ya[k]))}')
        baja(c)
    Path(sys.argv[3]).with_suffix(".creditos.txt").write_text("".join(f'{c["n"]}: {c["autor"]}, {c["pagina"]}\n' for c in elegidos), encoding="utf-8"); print(len(elegidos), "clips")
