"""Radiografía de una cuenta profesional de Instagram con la API oficial: perfil y últimas publicaciones. Solo lee.
Los textos son de otra persona y el repo es público: el resultado sale cifrado.  python3 cuenta.py USUARIO"""
import base64, json, os, subprocess, sys, tempfile
from pathlib import Path
from analitica import AQUI, leer

CAMPOS = "timestamp,caption,media_type,media_product_type,like_count,comments_count,view_count,permalink"
usuario, posts, despues, perfil = sys.argv[1], [], "", {}
for _ in range(4):
    q = f"business_discovery.username({usuario}){{username,name,biography,website,followers_count,follows_count,media_count,media{despues}.limit(50){{{CAMPOS}}}}}"
    d = leer(os.environ["IG_USER_ID"], os.environ["IG_TOKEN"], fields=q)["business_discovery"]
    m = d.pop("media", {})
    perfil = perfil or d
    posts += m.get("data", [])
    c = m.get("paging", {}).get("cursors", {}).get("after")
    if not c:
        break
    despues = f".after({c})"
print("publicaciones leídas:", len(posts))
with tempfile.TemporaryDirectory() as t:
    t = Path(t)
    (t / "cuenta.json").write_text(json.dumps({"perfil": perfil, "posts": posts}, ensure_ascii=False), encoding="utf-8")
    subprocess.run(["tar", "-czf", t / "p.tgz", "-C", t, "cuenta.json"], check=True)
    subprocess.run(["openssl", "cms", "-encrypt", "-binary", "-aes256", "-outform", "DER", "-in", t / "p.tgz", "-out", t / "p.cms", AQUI / "desmontar-cert.pem"], check=True)
    b = base64.b64encode((t / "p.cms").read_bytes()).decode()
print("CIFRADO-INICIO")
for i in range(0, len(b), 4000):
    print(b[i:i + 4000])
print("CIFRADO-FIN")
