# Lobo presentador 3D (piloto)
Modelo: `01-marca/lobo-presentador/lobo-presentador-ligero.glb` (carpeta del proyecto, 55 MB; original de Tripo 349 MB, aligerado con `npx gltfpack -si 0.03 -noq`). Cópialo aquí como `lobo-s.glb` y pon `node_modules/three` (npm i three@0.170).
1. Voz: `voz-anderson.py` (Chatterbox Multilingual, venv py3.11 con `chatterbox-tts` y `setuptools<81`) → `/tmp/vz/lobo.wav` + `tl.json`. Envolvente a 30 fps → `env.json`.
2. Servir la carpeta (`python3 -m http.server 8765`) y `recall.sh` (3 procesos Playwright, swiftshader) → fotogramas + mp4.
3. Mezcla con `voz-musica/mezclar-pro.sh` (música `noticiero` + sintonía).
Sin esqueleto: la cabeza se mueve deformando los vértices por encima del cuello (peso por altura) al ritmo de la voz. La boca necesita esqueleto o mandíbula aparte.
