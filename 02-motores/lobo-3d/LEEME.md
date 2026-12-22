# Lobo presentador 3D (piloto)
Modelo: el ORIGINAL de Tripo (349 MB, en la raíz de la carpeta del proyecto), copiado aquí como `lobo.glb`. NO usar la versión aligerada (`lobo-presentador-ligero.glb`): pierde el detalle de la cara y pon `node_modules/three` (npm i three@0.170).
1. Voz: `voz-anderson.py` (Chatterbox Multilingual, venv py3.11 con `chatterbox-tts` y `setuptools<81`) → `/tmp/vz/lobo.wav` + `tl.json`. Envolvente a 30 fps → `env.json`.
2. Servir la carpeta (`python3 -m http.server 8765`) y `recall.sh` (3 procesos Playwright, swiftshader) → fotogramas + mp4.
3. Mezcla con `voz-musica/mezclar-pro.sh` (música `noticiero` + sintonía).
Sin esqueleto: la cabeza se mueve deformando los vértices por encima del cuello (peso por altura) al ritmo de la voz. La boca necesita esqueleto o mandíbula aparte.
