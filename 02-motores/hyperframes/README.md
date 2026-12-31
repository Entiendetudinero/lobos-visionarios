# HyperFrames en Lobos

Motor gratuito de HeyGen (Apache 2.0) que convierte HTML en vídeo. Sirve para gráficos en movimiento: títulos, móviles en 3D, transiciones, subtítulos, mapas y gráficas. No inventa imágenes ni personas.

1. `preparar.sh /tmp/hf` instala el programa y baja su manual y su catálogo de piezas.
2. `ejemplo-12s/montar.sh /tmp/hf mezcla.wav salida.mp4` rehace la prueba del 30 dic (12 s, 9:16; algo más de un minuto sin GPU). La mezcla se hace con `02-motores/voz-musica`.

Lleva la telemetría apagada. Las piezas que usan la nube de HeyGen (avatares, voces) sí gastan créditos: no usarlas sin preguntar.
Los clips del ejemplo salen de `reels-pro/clips/an-*`, que no van en el repositorio: hay que bajarlos antes.

`anuncio-nota/montar.sh /tmp/hf suspira-2.mp4 salida.mp4`: anuncio de 12 s con la nota que se escribe y se tacha sola (el clip está en `largos/clips/variacion-nota.creditos.txt`). `sonido.py` hace el lápiz, los tachones y la música.
