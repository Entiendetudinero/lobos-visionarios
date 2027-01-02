# Changelog · Lobos Visionarios IA

Formato: [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/). Fechas en hora de España.

## [1.69.0] · 2027-01-02 · Control de la voz clonada: ni «shhh» ni palabras repetidas
- Nuevo `voz-musica/revisa-voz.py`: detecta soplos antes de las frases y palabras repetidas; `--quita` calla los soplos.
- `voz-clon.py` no guarda tomas con fallos y `sonido-cine.py` no mezcla una voz que no pase el control.
- Borrador del reel «Lo vende todo y no le queda nada» (fuentes, sin programar).

## [1.68.0] · 2027-01-01 · YouTube: dos largos con suspenso y voz clonada
### Añadido
- «5 tareas que la IA te quita de encima hoy» (6 ene, 18:00) y «Empezar de cero a los 50» (10 ene, 18:00), aprobados y programados, con guiones, pruebas de los encargos y créditos.
- Fichas, miniatura y subtítulos de la entrevista (1 ene).
- `hyperframes/mesa.py` (libreta, chat, calendario, cuenta y entradas) y `largos/voz-clon.py` (voz clonada con comprobación de cada frase).
- Norma de suspenso en `largos/LEEME.md`: empezar por el desenlace y cerrar la pregunta al final.

## [1.67.0] · 2026-12-31 · Radar del 31 dic: «No es IA» (borrador)
### Añadido
- LV-093 «Una tienda gigante se hizo viral diciendo NO a la IA», el 4 ene a las 16:40 como franja extra y sin YouTube.

## [1.66.0] · 2026-12-31 · «Todavía despierto», primer reel con la voz de Anderson
### Añadido
- LV-092 «Todavía despierto», 1 ene, 22:40. Montaje reutilizable en `02-motores/hyperframes/todavia-despierto`.
- `voz-musica/limpia-clon.py`: quita el «shhh» que deja la voz clonada al empezar cada trozo.
- `sonido-cine.py`: arranque `llaves` y opción `"paso"` para elegir o quitar el sonido de cambio de escena.

## [1.65.1] · 2026-12-30 · Instagram baja los vídeos del almacén
### Corregido
- El envío directo a Instagram falla a menudo con los reels (HTTP 400). Ahora Instagram baja el vídeo de su dirección pública, la de Pages o la del almacén, y el envío directo queda como segunda vía. Facebook, al revés: envío directo y, si falla, la dirección.
### Cambiado
- `publicar.py probar-envio` prueba las dos vías con tres reels pendientes reales, sin publicarlos.

## [1.65.0] · 2026-12-30 · Tercera tanda en YouTube y títulos nuevos
### Cambiado
- «¿Me vas a quitar el trabajo? Entrevisté a una IA», programado en YouTube para el 1 de enero a las 18:00.
- «La historia de Jhon» y «Ese abogado que te arregla los papeles» programados en YouTube.
- 8 reels de enero llevan título propio para YouTube, en forma de historia o pregunta.

## [1.64.0] · 2026-12-30 · Vídeos fuera de la web y acceso para varias apps
### Añadido
- `05-publicador/medios.py`: almacén de vídeos en releases de GitHub. El robot pasa allí lo publicado y lo que sale dentro de más de 2 días.
- Acceso por app: `web/netlify/data/apps.mjs`, con pruebas en `web/netlify/tests/`.
- `publicar.py probar-envio`: envía un vídeo a Instagram y Facebook sin publicarlo.
### Cambiado
- Los vídeos se envían directamente a Instagram y Facebook, sin pasar por GitHub Pages. Si falla y el vídeo sigue en Pages, se usa el camino anterior.
### Corregido
- Un segundo pago cancelado o devuelto ya no quita el acceso a quien tiene otra compra activa.

## [1.63.0] · 2026-12-30 · Cuatro piezas dan lo que prometen, y vídeos solo para TikTok
### Añadido
- El publicador admite piezas que no van a Instagram (`"redes": ["tiktok"]`). Primera: `LV-T01`, vídeo de 12 s hecho con `reels-pro/tiktok-sofa.py`.
### Cambiado
- LV-026, LV-028, LV-041 y LV-066: lo que prometían va dentro de la pieza, y «Comenta IA» entrega la guía de /gratis.

## [1.62.0] · 2026-12-29 · Canal de YouTube lleno antes de la rutina, y dos vídeos largos nuevos
### Añadido
- Guiones `animar-fotos.json` y `entrevista-ia.json` (entrevista a dos voces), sin clips de otros vídeos.
- `SOLO=desde,hasta` en `render.js`: dibuja solo un tramo, para corregir una escena sin repetir el vídeo.
### Cambiado
- El vídeo de WhatsApp y los Shorts aprobados se adelantan al 28, 29 y 30 de diciembre.
- Desde el 3 de enero, dos reels al día van también a YouTube.

## [1.61.1] · 2026-12-29 · «Comenta IA» entrega la guía nueva
### Cambiado
- ManyChat (F1): el botón lleva a lobosvisionarios.es/gratis. `manychat.py` admite regalos que viven en la web (`enlace`).

## [1.61.0] · 2026-12-29 · Diseño de sonido por escenas
### Añadido
- `voz-musica/sonido-cine.py`: 9 arranques, 6 ambientes, silencios, música que cambia con la historia y firma del lobo. Se activa con `"sonido"` en el guion; lo ya aprobado no cambia. Guía en `00-docs/sonido-reels.md`.

## [1.60.0] · 2026-12-29 · Acentos corregidos en las historias destacadas
### Cambiado
- 10 vídeos de `historias-destacadas` con la voz regrabada y revisada con `acentos.py` («Todo empezó lejos de casa» sonaba «empezo»). Cinco frases cambian de palabras porque la voz no acertaba.

## [1.59.0] · 2026-12-28 · La voz pone los acentos en su sitio
### Añadido
- `02-motores/largos/acentos.py`: oye si la palabra suena «empezó» o «empezo». Whisper no lo detectaba.
### Cambiado
- `voz-viva.py` repite la toma si el acento cae mal (hasta 6 semillas), revisa también las frases ya guardadas y avisa de las que queden dudosas.

## [1.58.0] · 2026-12-28 · Dos reels aprobados
### Añadido
- LV-090 «Lo dejaste en la estantería» (8 ene, 22:40), con su historia LV-H118, y LV-091 «Pregúntale esto antes de pagar» (15 ene, 19:40), con portadas.
- `reels-pro/guardia.js`: escenas de SMS, chat de IA con teclado y recuadros rojos, anuncio y lobo en la calle.

## [1.57.0] · 2026-12-28 · 50 historias para las destacadas
### Añadido
- Motor `02-motores/destacadas-pro`: 5 destacadas de 10 historias (mitad vídeo con voz, mitad imagen) y sus 5 portadas.
- 49 historias programadas del 29 de diciembre al 2 de enero, una destacada al día: 5 a las 13:40 y 5 a las 19:40. La última de «Únete» la sube Anderson a mano, porque la API no admite el sticker de enlace.

## [1.56.0] · 2026-12-28 · Más bancos de imágenes y sin repetir clips
### Añadido
- `buscar-clips.py` ofrece fotos además de vídeos y admite Coverr como segundo banco de vídeos (secreto `COVERR_KEY`); las fotos entran como clip con acercamiento lento.
- `usados.py`: lista de clips que ya salen en algún vídeo, también en las ramas de otros hilos.
### Cambiado
- `clips.yml` ya no baja los vídeos del repo: tarda segundos en vez de minutos.
- El buscador ya no ofrece clips usados, mira 200 resultados en vez de 20 y da como mucho 2 del mismo autor por búsqueda. `elegir` avisa si algo se repite.

## [1.55.0] · 2026-12-28 · «Mamá, soy yo» sale en Nochevieja
### Cambiado
- LV-080 y su historia (LV-H101) pasan del 8 de enero al 31 de diciembre a las 16:40, a petición de Anderson, con una primera línea sobre la palabra secreta en familia. A YouTube, el 8 de enero va LV-078.

## [1.55.0] · 2026-12-28 · Vídeo largo «Vender por WhatsApp sin perseguir a nadie», aprobado para el 6 de enero
### Añadido
- `burbujas`: conversación de WhatsApp sobre un clip en horizontal, con las dos palomitas y texto tachado.
- `cifras` y `nota` funcionan también en 16:9; `lado` («izq» o «der») las aparta de la persona.
- Guion `whatsapp.json` y pedido de clips `clips/whatsapp.json`.

## [1.54.0] · 2026-12-27 · 3 Shorts de matemáticas, aprobados para el 9, 11 y 12 de enero
### Añadido
- Versión 2 con personas: `cifras` pone números grandes sobre clips reales. Los guiones ya no usan estas escenas.
- Escenas `calcu`, `personas`, `comanda` y `etiqueta` en `escenas-short.js`, y guiones «5 ventas», «camarero» y «tu hora», con los supuestos en pantalla.
- `voz-viva.py` compara los números aunque Whisper los escriba en cifras.

## [1.53.0] · 2026-12-27 · 5 Shorts de impacto, cada uno con su formato
- Escenas propias en `02-motores/largos/escenas-short.js`: navegador, deudas, gritos, cartas, adivina, ficha y perfil; notificaciones y zarpazo encima de cualquier escena.
- Segunda voz en una frase: `[ef_dora] texto`. Efectos nuevos: vibra, zarpa, grunido, viento, rasga, sello y subida.
- Voz con más emoción: `voz-viva.py` (Chatterbox en local, gratis) graba cada frase y `voz-larga.py` la usa si existe. `mezclar-viva.sh` conserva los cambios de volumen.
- Aprobados y en cola para el 4 al 8 de enero a las 17:00, con enlace a la guía gratis.

## [1.52.0] · 2026-12-27 · Vídeo largo «Cómo crear vídeos con IA» y 5 Shorts
### Añadido
- `02-motores/largos`: siete escenas nuevas (negro, onda, codigo, capas, pistas, tira, puertas) y palabras inglesas leídas como suenan.
- Guion del vídeo largo del 3 de enero y de 5 Shorts del 30 dic al 3 ene, aprobados y programados en YouTube.
- `subir_desde` en las fichas: reparte las subidas, porque YouTube limita los vídeos por día.

## [1.54.0] · 2026-12-28 · Radar del 28 dic: 2 reels (borrador)
### Añadido
- LV-088 «Un audio con TU voz pide el pago a otra cuenta» (12 ene, 13:40) y LV-089 «Le pedí a la IA una app de pedidos» (13 ene, 13:40).
- La app de pedidos de ejemplo, generada con IA: `02-motores/reels-pro/capturas/app-pedidos.html` y sus capturas.

## [1.54.0] · 2026-12-28 · Portadas, títulos de YouTube y camino a la web
### Añadido
- `portada` en el calendario: portada propia para los 36 reels programados de Instagram (`03-contenido/aprobado/portadas/`). Sin ella salía el primer fotograma, oscuro y sin titular. Si Instagram la rechaza, el reel sale sin portada.
- `02-motores/portadas`: plantilla y script para hacerlas (fondos de Pixabay, titular dentro del recorte 3:4 del perfil).
- `titulo_youtube` y `etiquetas_youtube` en los 19 reels que van al canal, que salían con el nombre interno.
- Enlace corto `/yt` a la guía gratis, con origen `youtube` hasta Hotmart.
### Cambiado
- «Comenta X» en YouTube pasa a ser la dirección de la guía o del curso; en Facebook se añade el enlace del perfil de la página, sin URL en el texto.

## [1.53.0] · 2026-12-28 · Tanda 3 aprobada (8 al 10 ene)
### Cambiado
- Aprobados por Anderson 9 reels (LV-078 a LV-086) y 24 historias (LV-H094 a LV-H117). Vídeos en `03-contenido/aprobado/`, unos 20 MB por reel.

## [1.52.0] · 2026-12-27 · Tanda 3 con personas
### Añadido
- `reels-pro`: modo `limpio` (sin rejilla, luces ni partículas sobre vídeo real), `cortes` (varios planos por escena) y `luz` fría o cálida. Avisos sobre el vídeo con `sinMovil`.
- `voz.py`: `"f": n` en cortes, avisos y efectos los coloca al empezar la frase n.
### Cambiado
- Tanda 3 (r28 a r38 y 24 historias) con escenas de personas: el dolor y el logro en imagen, a petición de Anderson. Créditos en `largos/clips/ritmo-enero-t3.creditos.txt`.

## [1.51.0] · 2026-12-27 · Serie «El toque», capítulo 1 aprobado
### Añadido
- Piloto de «El toque», la serie del rey Midas digital: guion `largos/guiones/midas-1.json`, LV-087, aprobado por Anderson: lunes 11 de enero de 2027 a las 19:40.
- `largos/escenas-midas.js`: onda que convierte en oro cualquier clip (`"oro": {"en": "f1", "x": .5, "y": .5}`) y escenas `tesoro`, `polvo`, `mensaje` y `eltoque`.
- `render.js`: `vf` (encuadre propio), `luz` (color propio) y copia en oro del clip. `sfx.py`: efecto `dorado`.
- `voz-larga.py`: `vol` por escena. `voz-lobo.py`: voz grave del lobo para `voz-viva.py`.

## [1.50.0] · 2026-12-27 · Sin promesas de ingresos
### Cambiado
- Por decisión de Anderson, nada de lo programado suena a ingreso asegurado: LV-H030, LV-023 (precio también en USD) y LV-H050 rehechas, y los reels LV-048 y LV-052 con la frase cambiada.
### Añadido
- `voz.py`: `[ef_dora]` o `[em_santa]` cambia de locutor a mitad de frase; tonos `susurro`, `epico` y `prisa`.
- `sfx.py`: teléfono, aullido y tensión. Campo `sfx` por escena; si la primera lo lleva, sustituye al golpe y al latido de serie.
- Escena `avisos` (notificaciones recreadas, siempre rotuladas) y guiones de la tanda 3 (r30 a r38), con 9 reels y 24 historias en borrador en el calendario (LV-078 a LV-086, LV-H094 a LV-H117).
### Corregido
- `clips.yml` ya no falla cuando se sube un archivo de créditos.

## [1.49.0] · 2026-12-27 · Ritmo de enero aprobado (2 al 7 ene)
### Cambiado
- Aprobadas por Anderson las tandas 1 y 2: 12 reels (LV-029, 030, 053 y LV-069 a LV-077) y 38 historias (LV-H056 a LV-H093). Vídeos en `03-contenido/aprobado/`.

## [1.48.0] · 2026-12-27 · Ritmo de enero, tanda 2 (borrador)
### Añadido
- 9 reels en borrador del 4 al 7 de enero (LV-029, 053, 030 y LV-072 a LV-077): con ellos hay 3 reels al día del 3 al 7, uno de ellos con titular de impacto («La voz que estás oyendo no existe»). Sustituyen a tres piezas que estaban sin producir.
- 22 historias en borrador (LV-H072 a LV-H093) para llegar a 8 al día del 5 al 7 de enero, por primera vez con vídeo real de fondo.
- Historias: campo `clip` (fotogramas de `reels-pro/clips`) en `historia.html`. Créditos de Pixabay en `largos/clips/ritmo-enero-t2.creditos.txt`.
### Corregido
- LV-H056 y LV-H061 decían mal el día: el 2 de enero es sábado y el 3, domingo.

## [1.47.0] · 2026-12-27 · Guía gratis «La mina de oro digital» (borrador)
### Añadido
- `web/gratis/` (lobosvisionarios.es/gratis): infoproductos, dropshipping, productos inteligentes y canales de YouTube automatizados, con test, calculadora, prompts para copiar y las 3 llaves que llevan al curso.

## [1.46.0] · 2026-12-27 · Ritmo de enero, tanda 1 (borrador)
### Añadido
- 3.er reel del día a las 22:40 del 2, 3 y 4 de enero (LV-069 a LV-071): plan de 15 minutos, WhatsApp sin sonar a robot y 3 preguntas antes de tu producto digital.
- 16 historias (LV-H056 a LV-H071) a las 08:40, 11:40, 16:40, 21:40 y 22:40 para llegar a 8 al día.
- `voz.py`: las palabras en inglés suenan como en inglés (WhatsApp, YouTube, Instagram…).

## [1.45.0] · 2026-12-27 · Un reel al día en YouTube desde el 2 ene
### Cambiado
- LV-028 (3 ene) y LV-029 (4 ene) con `"youtube": false`: desde el 2 ene, solo el mejor reel de cada día sale también como Short. El otro Short lo saca el hilo de YouTube del vídeo largo, a las 17:00.

## [1.44.0] · 2026-12-27 · Norma de espacio y copias
### Cambiado
- `00-docs/convenciones.md`: al aprobar una pieza se borra su borrador idéntico, y los originales pesados se guardan en el PC tras comprobar la copia por SHA-256.

## [1.43.0] · 2026-12-27 · «5 palabras para la foto de tu producto» aprobado
### Cambiado
- LV-068 aprobado por Anderson: sale el 29 dic a las 19:40.

## [1.42.0] · 2026-12-27 · Reel «5 palabras para la foto de tu producto» (borrador)
### Añadido
- LV-068 en borrador para el 29 dic a las 19:40: foto de producto mejorada palabra a palabra, con imágenes reales generadas con IA.
- Motor `02-motores/reels-pro/foto-prompt` (guion.json, build.py, escena.html, render.js, generar-fotos.py).

## [1.41.0] · 2026-12-27 · «Lobo, ¿qué hiciste?» aprobado
### Añadido
- LV-067: primer reel del formato «Lobo, ¿qué hiciste?» (escena 3D con el avatar de Anderson y el Lobo), hoy 27 dic a las 19:40 como reel extra. Aprobado por Anderson.
- Motor 3D en `02-motores/reels-pro/lobo-que-hiciste` (mundo3d.js, escena3d.html, render3d.js, hacer3d.sh). Las palabras en inglés se pronuncian bien.

## [1.40.0] · 2026-12-26 · Shorts del vídeo largo
### Añadido
- El motor de vídeos largos también saca vídeos verticales. Tres Shorts de «¿Dónde está tu hora?» programados en YouTube el 27, 28 y 29 dic a las 17:00: monedas, fuego y lobo.
- `youtube-largo.py` admite `publicar_en` para programar la hora.

## [1.39.0] · 2026-12-26 · Motor de vídeos largos
### Añadido
- `02-motores/largos/`: vídeos 16:9 hechos solo con IA (voz, escenas animadas, subtítulos palabra a palabra, música propia y archivo `.srt`). Muestra: `guiones/muestra-equilibrio.json`.
- Workflow `clips.yml`: busca clips en Pixabay con el secreto `PIXABAY_KEY`; `bajar-clips.py` baja los elegidos.
- Primer vídeo completo, de 8 minutos: `guiones/una-hora.json`. Publicado en YouTube el 26 dic: https://www.youtube.com/watch?v=Li5Cz4efMTI
- Workflow `youtube-largo.yml`: sube a YouTube los vídeos largos aprobados (ficha en `05-publicador/largos/`), sin repetir ninguno.

## [1.38.0] · 2026-12-26 · Carrusel cursos de IA aprobado
- LV-066 aprobado por Anderson (26 dic 22:49): sale el 2 ene 13:40. Regalo regalos/cursos-ia/ en vivo.

## [1.37.0] · 2026-12-26 · Nochevieja «Lejos de casa» aprobada
- LV-065 aprobado por Anderson (26 dic 22:46): sale el 31 dic 19:40.

## [1.36.0] · 2026-12-26 · Carrusel «Cursos gratis de IA con certificado»
- LV-066 en borrador (2 ene 13:40, 7 láminas AIDA). Regalo nuevo regalos/cursos-ia/ con los 3 cursos comprobados, enlazado en la Guía del Lobo (palabra IA).

## [1.35.0] · 2026-12-26 · YouTube Shorts
### Añadido
- `publicar.py` sube cada reel también a YouTube como Short público, después de Instagram, Facebook y TikTok. Queda apagado hasta poner los secretos `YOUTUBE_*`; solo publica en el canal fijado en `YOUTUBE_CHANNEL_ID`. Guía: `00-docs/guia-youtube.md`.
- Página `/legal/`: mención a los servicios de la API de YouTube.
- Imagen del canal en `perfiles/youtube/` (perfil, portada, marca de agua, ejemplos de miniatura y textos). Fuentes y plantilla de miniaturas en `01-marca/youtube/`.

## [1.34.0] · 2026-12-26 · Historias del safari aprobadas
- 4 historias animadas con fotos reales del safari (LV-H052…055, 26 dic 20:41-20:44), aprobadas por Anderson a las 20:38. Motor de historias admite foto de fondo (campos foto/pos).

## [1.33.0] · 2026-12-26 · Serie «Lejos de casa»: Nochevieja
### Añadido
- LV-065 «Lejos de casa: uvas en Valencia, maleta en Colombia» (reel extra 31 dic 19:40, borrador). Guion `reels-pro/piezas/r16-lejos-nochevieja.json`.
- Escena `novena`: modos `uvas` (doce campanadas con contador y dos relojes) y `maleta` (vuelta a la cuadra al amanecer, con el lobo).

## [1.32.0] · 2026-12-25 · Móvil nuevo y Reyes aprobados
### Cambiado
- LV-063 (reel, 26 dic 13:40) y LV-064 (carrusel, 27 dic 13:40) aprobados por Anderson el 25 dic a las 18:12.

## [1.31.0] · 2026-12-25 · Radar 25 dic: móvil nuevo y Reyes
### Añadido
- LV-063 «¿Te regalaron un móvil?» (reel BAB, extra 26 dic 13:40) y LV-064 «Faltan 10 días para Reyes» (carrusel AIDA de 7 láminas, extra 27 dic 13:40), en borrador. Guiones `reels-pro/piezas/r15-movil-nuevo.json` y `carrusel-pro/piezas/lv063-reyes-10-dias.json`.

## [1.30.0] · 2026-12-25 · Precios en USD
### Cambiado
- Decisión de Anderson: los precios se dan siempre en USD. El curso pasa a «14,99 USD» en lo pendiente de publicar: reels LV-021 (27 dic) y LV-048 (31 dic), rehechos con la voz diciendo «catorce dólares con noventa y nueve»; historias animadas del 25 dic, 26 dic (prompt COP y USD), 28 dic, 1 ene y 5 ene (×2); pies y títulos del calendario.

## [1.29.0] · 2026-12-25 · Web nueva: Edición Lobo a 14,99 USD
### Cambiado
- `web/index.html`, `style.css`, `script.js` rehechos: neuroventas (instinto → emoción → lógica), historia real de Anderson (2020, Valencia 2022, la manada), 7 misiones, antes/después, para quién, oferta, FAQ y cierre. Identidad azul y Montserrat.
- Precio del curso Domina la IA PRO: Edición Lobo a 14,99 USD en toda la página (píxel InitiateCheckout/ViewContent 14.99). Downsell /downsell igual (4,99 USD), ventana de salida en escritorio y móvil.
- Avatar 3D de Anderson con el logo en la camiseta (GLB del hilo del avatar): saludo en bucle WebM con transparencia en el hero (imagen fija en Safari/iOS) y pose de manos abiertas en la oferta. og-image nueva.
### Añadido
- Enlace corto `/curso` → `/?src=mc_curso` (ManyChat CURSO).

## [1.28.0] · 2026-12-25 · Regalo, videollamada y stickers aprobados
### Cambiado
- LV-061 «Se te olvidó un regalo» y LV-060 «La videollamada de Nochebuena» aprobados por Anderson el 25 dic a las 03:30 y publicados al momento (aún Nochebuena en Colombia). LV-062 «Stickers con audio» aprobado para el 25 dic a las 13:40.

## [1.27.0] · 2026-12-24 · Radar 24 dic: regalo con IA y stickers con audio
### Añadido
- LV-061 «Se te olvidó un regalo» (AIDA, extra 24 dic 13:40) y LV-062 «Stickers con audio: trampa» (noticiero, 25 dic 13:40), en borrador. Guiones `reels-pro/piezas/r13-*.json` y `r14-*.json`.

## [1.26.0] · 2026-12-24 · Novena y tío de la cena aprobados
### Cambiado
- LV-058 «El lobo llega a la novena» (24 dic 13:40) y LV-059 «¿Y tú de qué vives?» (24 dic 19:40) aprobados por Anderson el 24 dic a las 10:37; MP4 en `03-contenido/aprobado/`.
- LV-041 (noticia de WhatsApp) pasa del 24 dic al 6 ene 13:40.

## [1.25.0] · 2026-12-23 · Radar 23 dic: el tío de la cena y la videollamada
### Añadido
- LV-059 «¿Y tú de qué vives?» (mito vs realidad, extra 24 dic 19:40) y LV-060 «La videollamada de Nochebuena» (PASTOR, CTA CURSO, extra 25 dic 13:40), en borrador. Guiones `reels-pro/piezas/r11-*.json` y `r12-*.json`.
- Escena `novena`: modos nuevos `cena`, `pedido` y `llamada`.

## [1.24.0] · 2026-12-22 · El lobo llega a la novena
### Añadido
- LV-058 «El lobo llega a la novena» (reel extra jue 24 dic 13:40, borrador pendiente del aprobado de Anderson). Guion `reels-pro/piezas/r10-lobo-novena.json`.
- `reels-pro/novena.js`: escena `novena` (modos puerta, sala, primo, movil, cierre) con el lobo azul oficial en 3D (`lobo3d-frente/izq/der.png`, renders del modelo de Tripo) y la familia de `personas.js`.
- Música propia `novena` (aguinaldo: tiple, guacharaca, maracas, tambora, cascabeles) en `musica-estilos.py` y efecto `timbre` en `sfx.py`.

## [1.23.0] · 2026-12-22 · Radar 22 dic aprobado
### Añadido
- LV-056 «Lo que un lotero sabe de vender y tú no» (extra hoy 22 dic 19:40, solo vale hoy) y LV-057 «Muse, la IA de Meta, en WhatsApp» (formato noticiero, extra lun 28 dic 13:40). Guiones `reels-pro/piezas/r8-*.json` y `r9-*.json`. Aprobados por Anderson el 22 dic a las 10:10.

## [1.22.0] · 2026-12-21 · Formato noticiero y tonos de voz
### Añadido
- `reels-pro`: escenas `intriga` (arranque en frío: pregunta tecleada y frase CLASIFICADA que se desclasifica) y `ultimahora` (destello, rótulo ÚLTIMA HORA que golpea, EN DIRECTO, faldón LOBOS NOTICIAS IA y ticker). `noticia` admite `queTag`.
- `sfx.py`: `bomba` (succión + braam + boom), `noticiero` (sintonía), `reloj` (tic-tac) y `glitch`.
- `musica-estilos.py`: estilo `noticiero` (tensión de informativo).
- `voz.py`: tonos de locutor con `{intriga}`, `{alerta}`, `{calma}`, `{golpe}`, `{cercano}`, `{ilusion}` dentro de la voz, o `"tono"` en la escena (velocidad, tono, volumen y silencios).
- `presentador`: el lobo del logo como presentador holográfico en plató (boca con la envolvente `env` de `voz.py`, parpadeo, cabeceo).
- Pilotos `piezas/r6-ia-decidio-sola-v2.json` y `piezas/n1-lobo-presentador-piloto.json`.

## [1.21.0] · 2026-12-21 · Analítica diaria
### Añadido
- `08-analitica/`: robot de solo lectura que mira cada tarde nuestras cuentas de Instagram y Facebook, si @andersonjaramillol aceptó la invitación de colaborador y las cuentas de `referentes.json`. Informe en `hoy.md`.
- Los referentes y las vistas de Instagram se activan cuando `IG_TOKEN` tenga el permiso `instagram_manage_insights`.

## [1.20.0] · 2026-12-21 · Siete reels del radar aprobados
### Cambiado
- Aprobados por Anderson (21 dic 23:01): LV-055 (22 dic), LV-054 (23 dic, junto a Kevin), LV-024 (30 dic), LV-048 (31 dic), LV-026 (1 ene), LV-051 y LV-028 (3 ene). MP4 en `03-contenido/aprobado/`.

## [1.19.0] · 2026-12-21 · Radar 21 dic en borrador
### Añadido
- LV-055 «La IA que decidió sola» (OpenAI apaga sus agentes EIM1), pieza extra mar 22 dic 13:40, y LV-024 pasa a «Le pedí a la IA cómo será vender en 2027» (30 dic 19:40). Guiones `reels-pro/piezas/r6-*.json` y `r7-*.json`. Borradores pendientes del aprobado de Anderson.

## [1.18.0] · 2026-12-18 · Sonido variado y clips de stock
### Añadido
- `voz-musica/musica-estilos.py`: músicas propias en 6 estilos (trap, lofi, house, cine, dembow, epico). `hacer.sh` elige con `"musica"` en la 1ª escena, la variable `ESTILO` o, si no, uno fijo según el nombre del guion.
- `sfx.py`: sonidos gancho `latido` (inicio), `teclas` (ASMR al escribir el prompt), `ding` (respuesta y noticias) y `caja` (precio en €).
- Fondos con clip real: escena con `clip`/`clipN` (fotogramas en `reels-pro/clips/`, fuera del repo), tinte azul de marca. `clip.sh` prepara un vídeo y `stock.py` busca y baja clips de Pixabay (PIXABAY_KEY) o Pexels.

## [1.17.0] · 2026-12-18 · Cuatro pilares de contenido
### Añadido
- `02-motores/reels-pro/apps.js`: escena `app` (móvil con ChatGPT/Gemini/Claude: se abre la app, se teclea el prompt y sale la respuesta), `noticia` (titular con cinta de última hora y fuente), `referente` (persona real con dato y fuente) y `pantalla` (captura real de la app del curso con zoom, desplazamiento y focos).
- Fondos dinámicos en `engine.html` (aurora, túnel, ondas, datos, prisma) con paletas por pilar; `fondo`/`tono` por escena o `fondoTodo`/`tonoTodo` para todo el vídeo.
- `capturas/`: pantallas de la app Edición Lobo (diagnóstico, resultado, ruta, misión 0).
- Guiones (borrador): `piezas/p1-noticia-whatsapp-ia.json`, `p2-paso-a-paso-bio.json`, `p3-referente-shopify.json`, `p4-curso-por-dentro.json`, `p5-noticias-diciembre.json`, `p6-curso-fabrica.json`.
### Cambiado
- Calendario: los 6 huecos sin producir del 21 al 27 dic (LV-015, 041, 042, 019, 044, 021) pasan a piezas de los 4 pilares en estado borrador, con pie y fórmula.
- 18 dic 22:07: Anderson aprobó las 6; MP4 en `03-contenido/aprobado`.
## [1.17.0] · 2026-12-18 · TikTok por publicar
### Añadido
- Página del móvil (`movil/`): pestaña "TikTok por publicar", con los borradores en el orden en que llegan a la bandeja, botón para copiar descripción + hashtags y "Publicado ✓".

## [1.16.0] · 2026-12-18 · Colaborador y métricas
### Añadido
- `publicar.py metricas` (workflow publicar con red=metricas): seguidores, publicaciones y estadísticas (las estadísticas necesitan un token con permiso de insights).
### Cambiado
- `comprobar.yml` ya no renueva el token de TikTok (lo rotaba sin guardarlo y lo dejaba caducado).
- Desde el 19 dic, reels, carruseles e imágenes invitan a @andersonjaramillol como colaborador (las historias no lo admiten).

## [1.15.0] · 2026-12-18 · Neuroventas
### Añadido
- `00-docs/neuroventas.md` y campo `formula` en el calendario (AIDA, PAS, PASTOR, Antes-Después-Puente, Pertenencia).
### Cambiado
- Textos (pie) de las 24 piezas aprobadas del 18 dic al 4 ene reescritos con su fórmula y gancho en la primera línea.

## [1.14.0] · 2026-12-18 · Radar de tendencias
### Añadido
- `07-radar/`: radar diario (06:15 y 18:15 España) con Google Trends Colombia/España, Google Noticias del nicho, Reddit, Hacker News, Product Hunt, Hugging Face y GitHub. Puntúa temas, detecta lo que sube frente a la última semana y propone 5 ideas con fórmulas de venta (PAS, AIDA, PASTOR…). Versión móvil en GitHub Pages.

## [1.13.0] · 2026-12-18 · Reels con formato de valor
### Añadido
- Motor reels-pro: escenas `antesdespues` y `mito` (sello FALSO), y texto tecleado (`tw`) en los mensajes del móvil.
- Guiones v2 (`piezas/*-v2.json`) de los reels del 18 dic al 4 ene: abren con un caso, un mito o un antes y después; el lobo solo al final.
### Cambiado
- LV-035, LV-013 y LV-037 usan la versión v2 (aprobada por Anderson el 18 dic 00:32).
- LV-014, 039, 017, 043, 045, 022, 046, 047, 049, 050 y 052 usan la versión v2 (aprobada el 18 dic 07:13). LV-017 y LV-022 cambian su CTA a «Comenta CURSO».

## [1.12.1] · 2026-12-17 · Historias animadas
### Cambiado
- Las 51 historias pasan a MP4 animado de 7 s con música (`historias/render-video.js`, `hacer-video.sh`); el robot publica las animadas (elegido por Anderson).

## [1.12.0] · 2026-12-17 · Historias diarias
### Añadido
- `02-motores/historias`: motor de historias 1080x1920 (`generar.py` crea el calendario y `render.js` las imágenes).
- Calendario de historias del 18 dic al 5 ene (LV-H001…LV-H051, borrador): 13:40 aviso del post nuevo; 19:40 prompt o tip del día y una historia de manada o de venta de Domina la IA PRO: Edición Lobo (14,99 €, desde el lun 21).
- Historias para destacadas (Empieza aquí, Curso, Herramientas IA) y portada nueva «Curso».

## [1.11.0] · 2026-12-16 · Lote del mes: 17 dic – 4 ene
### Añadido
- `02-motores/carrusel-pro`: motor de carruseles e imágenes PRO (JSON de láminas → JPEG 1080x1350, lobo real, Montserrat). Láminas `portada`, `final`, listas, cajas de ejemplo y notas.
- Borradores de la franja 13:40 y 19:40 hasta el 4 ene: reels LV-033, 034, 035, 013, 037, 039, 017, 043, 045, 022, 046, 047, 049, 050, 052; carruseles LV-012, 016, 020, 023, 027; imágenes LV-018 y LV-025.
### Cambiado
- Llamadas a la acción sin flujo de ManyChat (ERRORES, FLASH, AUTO, PRODUCTO, HOTMART) pasan a Guárdalo, Sígueme o Comenta IA. Las piezas nuevas no dependen del infoproducto actual.
- Títulos: LV-035 "Esta semana la IA empezó a hacer tareas por ti", LV-013 "3 errores en tu primera venta", LV-052 "Vender sin producto propio: afiliados".

## [1.10.0] · 2026-12-15 · Historias de la manada v2
### Añadido
- Escenas `obra`, `bar` y `reparto` en `reels-pro/historia.js`, con cámara lenta hacia dentro, polvo, vapor, grúa y furgoneta.
- Personajes: Jhon (obra), Laura (camarera) y Kevin (repartidor), con casco, chaleco, delantal y gorra; acciones `carry`, `tray`, `shoulder` y `sitphone`.
- Borradores: LV-036 Jhon (sáb 19), LV-038 Laura (lun 21) y LV-040 Kevin (mié 23), a las 13:40, y Dani v2.
### Cambiado
- `personas.js` v2: paso con cadera, inclinación, brazos con inercia, rodilla en el vuelo, respiración, parpadeo y pelo con rebote.
- `render.js`: 3 hilos en paralelo y render a 60 fps mezclado a 30 (desenfoque de movimiento).

## [1.9.0] · 2026-12-14 · Historias con personajes animados
### Añadido
- `02-motores/reels-pro/personas.js` y `historia.js`: personajes animados (caminar, sentarse, teclear, mirar el móvil) y escenas de historia: oficina con reloj en time-lapse, calle con paralaje y peatones, móvil con ventas del día, gráfica de ingresos con hitos.
### Cambiado
- `voz.py`: locución más humana. Lee frase a frase con pausas reales según la puntuación (`|` = pausa dramática).
- Borrador storytelling LV-010 "La historia de Dani" (mar 16, 53 s), CTA Comenta IA.

## [1.8.0] · 2026-12-14 · Auditoría de lobosvisionarios.es
### Añadido
- `00-docs/web-auditoria-y-plan.md`: auditoría de la web de venta (píxel con ID de ejemplo, sin páginas legales ni banner de cookies, escasez simulada, 10 MB por visita, og-image/robots/sitemap inexistentes, precio y nombre distintos a Hotmart, salto de tono entre regalos y web) y plan en 3 fases con textos y código listos. Nada aplicado en la web todavía.

## [1.7.0] · 2026-12-14 · Perfiles de Facebook y TikTok
### Añadido
- Página del móvil `perfiles/`: portada de Facebook (1640 × 924, zona segura para móvil y ordenador), foto de perfil, y todos los textos con botón de copiar (nombre, usuario, bio, categorías, botón de acción, historia) para la página de Facebook y el perfil de TikTok, más los pasos desde el iPhone y cómo vincular Instagram con Facebook.
- `01-marca/perfiles-redes/`: fuente de la portada (`portada.html` + `shot.js`, usa `lobo-real.png` y Montserrat de `01-marca`).

## [1.6.1] · 2026-12-15 · Facebook funcionando
### Arreglado
- Si `FB_PAGE_TOKEN` es un token de usuario, el publicador pide con él el de la página (Facebook rechazaba los Reels con "#200 Subject does not have permission").
### Añadido
- `publicar.py redes --diagnostico` (y `red: diagnostico` en el workflow): tipo de token, permisos y pruebas sin publicar.
- Primer Reel en la página: LV-008 https://www.facebook.com/reel/2376361589791761/

## [1.6.0] · 2026-12-14 · 2 al día en Instagram, Facebook y TikTok
### Añadido
- Calendario a **2 publicaciones al día** desde el 15 dic: franja nueva de mediodía (13:40 Madrid / 07:40 Colombia) con 22 piezas LV-032 … LV-053 (por producir); la de las 19:40 sigue igual.
- Campos `redes` y `estado_redes` en cada pieza. El publicador sube a la **página de Facebook** (Reels, fotos y carruseles) y a la **bandeja de TikTok** justo después de Instagram, si están configurados.
- Texto adaptado por red: "Comenta X" lleva a Instagram, donde responde ManyChat (`pie_facebook` / `pie_tiktok` para textos propios).
- Página del móvil `movil/` (vídeo al menú de compartir del iPhone, copiar texto, marcar como subido) y `movil/piezas.json`, que el robot regenera.
- `tiktok/` (recibe el código de autorización), `legal/` (términos y privacidad para la app de TikTok) y comandos `redes`, `tiktok-enlace`, `tiktok-conectar`.
- Guía `00-docs/guia-facebook-tiktok.md`.
### Cambiado
- `publicar.yml`: variables de Facebook/TikTok, reintento por red y guardado del refresh token de TikTok. `comprobar.yml` revisa Facebook y TikTok (solo avisa).
- `calendario.csv` tolera piezas con columnas distintas.

## [1.5.0] · 2026-12-14 · Reels nivel PRO
### Añadido
- `02-motores/reels-pro/`: motor nuevo con el lobo realista como logo (sello en esquina, revelado final con barrido de energía), escenas variadas (gancho, titular, demo antes/después, lista en tarjetas de cristal, móvil 3D con chat, mapa Colombia–España, cifra animada), transiciones con barrido y destello. `hacer.sh` hace todo: voz → vídeo → música → efectos → mezcla.
- `02-motores/voz-musica/musica-pro.py` (trap cinematográfico propio) y `sfx.py` (whoosh, impactos, pops y escáner sincronizados con cada escena), mezcla en `mezclar-pro.sh`.
- `02-motores/reels-cine/` incorporado al repo.
### Cambiado
- Borradores PRO para aprobar: LV-008 "Nano Banana 3" (14 dic), LV-011 "Guía gratis" (17 dic) y LV-014 "¿Desde dónde nos lees?" (20 dic).

## [1.4.0] · 2026-12-10 · Voz y música de videojuego
### Añadido
- `02-motores/voz-musica/musica-8bit.py`: pistas propias estilo chiptune (variantes `arcade` y `navidad`), generadas por código.
### Cambiado
- Reels pixel "El prompt que vende" (LV-004) y cómic "Qué vender en Navidad" (LV-005) con voz em_alex + música 8-bit. Aprobados por Anderson: cómic jue 11 y pixel sáb 12 a las 19:40. Versiones mudas en `99-archivo/v4-sin-voz/`.

## [1.3.0] · 2026-12-07 · ManyChat y regalos
### Añadido
- `regalos/guia/`: Guía del Lobo (3 IAs gratis, 10 prompts con botón de copiar, plan de 7 días), regalo de "Comenta IA".
- `regalos/prompt/`: versión completa de "El prompt que vende", regalo de "Comenta PROMPT".
- `06-manychat/`: flujos en `flujos.json` y `manychat.py` para revisar que cada "Comenta X" del calendario tenga flujo y regalo.
- `comprobar.yml` revisa también los flujos de ManyChat (solo avisa).

## [1.1.0] · 2026-12-05 noche · Voz y música propias
### Añadido
- `02-motores/voz-musica/`: locución gratis con Kokoro (`voz.py`, licencia Apache 2.0), música compuesta por código (`musica.py`) y mezcla con ducking a -14 LUFS (`mezclar.sh`).
- Música propia `01-marca/musica/manada-30s.mp3`.
- Reel "Tu celular es tu oficina" con voz en 3 versiones en `03-contenido/borradores/`.
- `00-docs/reglas-alcance-y-seguridad.md` (5 hashtags, etiqueta IA, contenido original, música).
- El publicador etiqueta lo hecho con IA (`is_ai_generated`) por defecto.

## [1.0.0] · 2026-12-05 · Orden profesional y publicación propia
### Añadido
- Estructura `00-docs` … `05-publicador` + `99-archivo`, con README, convenciones y este changelog.
- Calendario editorial de 30 días (7 dic 2026 → 5 ene 2027) en `04-calendario/` (JSON + CSV).
- Publicador propio `05-publicador/publicar.py` (API oficial de Instagram, sin dependencias).
- GitHub Actions: `publicar.yml` (cada 30 min) y `renovar-token.yml` (día 1 de cada mes).
- Alternativa en Mac: `publicar-mac.sh` + `com.lobosvisionarios.publicar.plist`.
- Carrusel "Empieza aquí" exportado también en JPEG (la API solo acepta JPEG).
### Cambiado
- Piezas renombradas con la convención `AAAA-MM-DD_formato_slug`.
- `01-marca/kit-marca/build.py` lee `lobo-ia.svg` de su propia carpeta.
### Movido a archivo
- Verde v1, vectorial v2 y azul vectorial v3 → `99-archivo/`.

## [0.4.0] · 2026-12-04 noche · Lobo realista
- Lobo de Nano Banana (mitad pelo, mitad circuito) como símbolo oficial.
- Kit de marca real, foto de perfil, carrusel azul "Empieza aquí" y Reels 1 y 2 con revelado por escaneo.
- Prompts realistas (tarjeta VIP, rótulo LED, caja de bienvenida, guía A5, isotipo, portada de Reel).

## [0.3.0] · 2026-12-04 · Identidad azul
- Paleta azul elegida por Anderson + Montserrat. Kit de marca azul (vectorial).
- Reels de prueba de estilo: pixel art ("El prompt que vende") y cómic ("Qué vender en Navidad").

## [0.2.0] · 2026-12-03 noche · Premium
- Logo v2 "mitad lobo, mitad IA", motor v2 (lobo que se arma, rejilla 3D, móvil animado) y Reels v2.
- Guía de locución con Texto a voz de Instagram/CapCut.

## [0.1.0] · 2026-12-03 · Nace la cuenta
- Cuenta @lobosvisionariosia creada por Anderson.
- Logo verde v1, Reels "Quién está detrás" y "Tu celular es tu oficina", carrusel "Empieza aquí", textos de lanzamiento.
