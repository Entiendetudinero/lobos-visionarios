#!/usr/bin/env python3
"""
Comprueba que cada "Comenta X" del calendario tenga su flujo de ManyChat listo.

ManyChat no permite crear flujos por API (solo enviar mensajes y gestionar
contactos), así que los flujos se montan a mano con la guía y su estado vive
en 06-manychat/flujos.json. Este script cruza ese archivo con el calendario.

  python3 06-manychat/manychat.py revisar [--dias 14] [--web]   # avisos de los próximos días
  python3 06-manychat/manychat.py textos IA                      # textos del flujo, listos para pegar
"""
import json, re, sys, unicodedata, urllib.request
from datetime import date, timedelta
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CAL = RAIZ / "04-calendario" / "calendario.json"
FLU = Path(__file__).resolve().parent / "flujos.json"


def norm(p):
    return unicodedata.normalize("NFKD", p).encode("ascii", "ignore").decode().upper().strip()


def palabra_cta(cta):
    m = re.search(r"[Cc]omenta\s+[\"“]?([A-ZÁÉÍÓÚÑ]{2,})", cta or "")
    return norm(m.group(1)) if m else None


def flujo_de(flujos, palabra, dia):
    for f in flujos["flujos"]:
        palabras = set(norm(p) for p in f.get("palabras", []))
        for desde, ps in (f.get("rotacion") or {}).items():
            palabras |= set(norm(p) for p in ps)
        if palabra in palabras:
            return f
    return None


def url_regalo(flujos, f):
    """Enlace público del regalo: 'enlace' si vive en la web, o la página en regalos/."""
    if f.get("enlace"):
        return f["enlace"]
    r = f.get("regalo")
    return f"{flujos['base_regalos']}/{r.split('regalos/', 1)[-1]}" if r else ""


def url_ok(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=15) as r:
            return r.status < 400
    except Exception:
        return False


def revisar(dias=14, web=False):
    cal = json.loads(CAL.read_text())
    flu = json.loads(FLU.read_text())
    hoy, fin = date.today(), date.today() + timedelta(days=dias)
    pro = set(norm(p) for p in flu.get("pro", {}).get("palabras", []))
    avisos = 0
    print(f"ManyChat · piezas con 'Comenta X' del {hoy} al {fin}\n")
    for it in sorted(cal["items"], key=lambda i: i["fecha"]):
        d = date.fromisoformat(it["fecha"])
        if not (hoy <= d <= fin) or it.get("estado") in ("archivado",):
            continue
        p = palabra_cta(it.get("cta"))
        if not p:
            continue
        f = flujo_de(flu, p, d)
        linea = f"{it['fecha']} {it['id']:7} {p:9}"
        if not f:
            extra = " (palabra de plan Pro: cambia el CTA a 'Comenta IA' o pasa a Pro)" if p in pro else ""
            print(f"  FALTA  {linea} sin flujo{extra}")
            avisos += 1
            continue
        estado = f.get("estado")
        regalo = f.get("regalo")
        url = url_regalo(flu, f)
        problema = []
        if estado != "activo":
            problema.append(f"flujo {f['id']} en '{estado}'")
        if regalo and not (RAIZ / regalo / "index.html").exists():
            problema.append(f"falta la página {regalo}")
        elif web and url and not url_ok(url):
            problema.append(f"el regalo no responde: {url}")
        if problema:
            avisos += 1
            print(f"  AVISO  {linea} " + "; ".join(problema))
        else:
            print(f"  OK     {linea} {f['nombre']}")
    print(f"\n{avisos} aviso(s).")
    return avisos


def textos(palabra):
    flu = json.loads(FLU.read_text())
    f = flujo_de(flu, norm(palabra), date.today())
    if not f:
        sys.exit(f"No hay flujo para {palabra}")
    print(f"# {f['nombre']}  (etiqueta {f.get('etiqueta')})\n")
    if f.get("regalo"):
        print(f"Enlace del regalo: {url_regalo(flu, f)}\n")
    for k, v in f.items():
        if k.startswith(("dm_", "boton_", "respuestas")):
            print(f"## {k}\n" + ("\n".join("- " + x for x in v) if isinstance(v, list) else v) + "\n")


def main():
    a = sys.argv[1:] or ["revisar"]
    if a[0] == "revisar":
        dias = int(a[a.index("--dias") + 1]) if "--dias" in a else 14
        revisar(dias, "--web" in a)
    elif a[0] == "textos" and len(a) > 1:
        textos(a[1])
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
