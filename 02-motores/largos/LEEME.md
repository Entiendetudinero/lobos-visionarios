# Vídeos largos 16:9 (YouTube)

`bash hacer.sh guiones/x.json salida.mp4 cine` hace todo: voz Kokoro, escenas animadas, subtítulos palabra a palabra, música propia y efectos. También deja un `.srt` para YouTube.

- Escenas en `motor.html`: ciudad, reloj, hora, mente, cuerpo, espiritu, final. Cada una es una función `(p, s)`; se añaden más ahí.
- Fotos de prueba: `node render.js /tmp/largo foto 3.5 12`.
- Clips de Pixabay: subir `clips/x.json` (`{"calle": "people walking city"}`); GitHub los busca con el secreto `PIXABAY_KEY` y deja un artefacto. El elegido se guarda en `/tmp/largo/clips/nombre.mp4` y la escena lleva `"clip": "nombre"`.
- Medido el 26 dic 2026 (4 núcleos, sin GPU): 62 s de vídeo en unos 2 min 20 s.
- Cada vídeo necesita guion y escenas propias: YouTube no monetiza plantillas repetidas en masa.
