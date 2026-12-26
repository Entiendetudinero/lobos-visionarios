# Publicador propio

`publicar.py` publica en Instagram lo que esté `aprobado` en `04-calendario/calendario.json` cuando llega su hora. Usa la API oficial (Instagram API con inicio de sesión de Instagram) y solo la librería estándar de Python.

```bash
python3 05-publicador/publicar.py revisar        # qué toca y qué falta (no publica)
python3 05-publicador/publicar.py token          # comprueba el token
python3 05-publicador/publicar.py publicar       # publica lo que ya toca
python3 05-publicador/publicar.py publicar --id LV-001
python3 05-publicador/publicar.py limite         # cupo de publicaciones de hoy
python3 05-publicador/publicar.py csv            # regenera el CSV y movil/piezas.json
python3 05-publicador/publicar.py redes          # estado de Facebook, TikTok y YouTube
```

Variables: `IG_TOKEN` (secreto) y `MEDIA_BASE_URL` (GitHub Pages del repo). Facebook y TikTok (opcionales): ver `00-docs/guia-facebook-tiktok.md`. YouTube (opcional): ver `00-docs/guia-youtube.md`.
Se ejecuta solo con `.github/workflows/publicar.yml`, o en el Mac con `publicar-mac.sh` + el `.plist`.
Guía completa: `00-docs/guia-publicacion-gratis.md`.
