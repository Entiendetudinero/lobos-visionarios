#!/usr/bin/env python3
"""1) python3 bajar-clips.py ver registro.txt hojas/          -> hojas de miniaturas para elegir y candidatos.json
2) python3 bajar-clips.py elegir hojas/candidatos.json guion.json /tmp/largo -> baja los clips del guion ("clip": "noche-2") y guarda los créditos"""
import json, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
def abre(u): return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=120).read()
if sys.argv[1] == "ver":
    import io
    from PIL import Image, ImageDraw
    sal = Path(sys.argv[3]); sal.mkdir(parents=True, exist_ok=True)
    C = [json.loads(l[l.index("CLIP{") + 4:]) for l in open(sys.argv[2], encoding="utf-8") if "CLIP{" in l and '"mini"' in l]
    def mini(c):
        try: return Image.open(io.BytesIO(abre(c["mini"]))).convert("RGB").resize((320, 180))
        except Exception as e: print(c["n"], e); return Image.new("RGB", (320, 180))
    M = list(ThreadPoolExecutor(8).map(mini, C)); filas = []
    for c, m in zip(C, M):
        ImageDraw.Draw(m).rectangle((0, 0, 130, 14), fill="black"); ImageDraw.Draw(m).text((3, 1), f'{c["n"]} {c["seg"]}s', fill="white")
        g = c["n"].rsplit("-", 1)[0]
        if not filas or filas[-1][0] != g: filas.append((g, []))
        filas[-1][1].append(m)
    for h in range(0, len(filas), 10):
        H = Image.new("RGB", (1920, 1800))
        for y, (_, ms) in enumerate(filas[h:h + 10]):
            for x, m in enumerate(ms): H.paste(m, (x * 320, y * 180))
        H.save(sal / f"hoja-{h // 10 + 1}.jpg")
    json.dump({c["n"]: c for c in C}, open(sal / "candidatos.json", "w"), ensure_ascii=False, indent=1); print(len(C), "candidatos")
else:
    C, G, T = json.load(open(sys.argv[2])), json.load(open(sys.argv[3])), Path(sys.argv[4]) / "clips"; T.mkdir(parents=True, exist_ok=True)
    usados = [C[n] for n in dict.fromkeys(e["clip"] for e in G if e.get("clip"))]
    def baja(c):
        f = T / f'{c["n"]}.mp4'
        if not f.exists(): f.write_bytes(abre(c["url"]))
    list(ThreadPoolExecutor(4).map(baja, usados))
    Path(sys.argv[3]).with_suffix(".creditos.txt").write_text("".join(f'{c["n"]}: {c["autor"]}, {c["pagina"]}\n' for c in usados), encoding="utf-8"); print(len(usados), "clips")
