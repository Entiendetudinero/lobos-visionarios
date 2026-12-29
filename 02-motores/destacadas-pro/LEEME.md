# Historias destacadas (5 × 10)

Mezcla de imágenes (JPG) y vídeos (MP4 con voz y música), 1080x1920, sobre clips reales de Pixabay.

1. `guion.py` tiene los textos y escribe `piezas.json`; `clips.json` dice qué clip lleva cada historia.
2. Clips: pedido en `../largos/clips/destacadas.json` (lo busca GitHub) y recorte a 1080x1920, centrado en la persona.
3. Voz: `../largos/voz-viva.py` (la `|` del guion separa frases).
4. `hacer.py clips/ salida/ imagenes|videos [filtro]`, con el Python que tenga numpy, scipy y soundfile. `muestra` saca un fotograma de cada vídeo para revisar.
5. `node portadas.js salida/portadas` hace las 5 portadas.

Reglas: el texto queda entre los 230 px de arriba y los 300 de abajo, donde Instagram pone sus botones. Los avisos de venta van marcados como «Recreación» y los casos de otras personas llevan su fuente. La API no admite el sticker de enlace: `5-unete-10` se sube a mano con el sticker debajo de la flecha, y `5-unete-auto-10` es la versión para el robot.
