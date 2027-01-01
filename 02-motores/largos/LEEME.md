# Vídeos largos 16:9 (YouTube)

`bash hacer.sh guiones/x.json salida.mp4 cine` hace todo: voz Kokoro, escenas animadas, subtítulos palabra a palabra, música propia y efectos. También deja un `.srt` para YouTube.

- Escenas en `motor.html`: ciudad (`apagado`), reloj, hora, mente, cuerpo, espiritu, final, monedas, titular (`l1`, `l2`), capitulo (`n`, `t`), lista (`t`, `items`), chat (`p`, `r`, `desde`) y fuego. Desde el 27 dic también negro y onda (se mueven con la voz; onda: `rot` por frase), codigo, capas (`capas`), pistas (`pistas`, `calla`), tira (`pasos`) y puertas (`puertas`). `desde` es la primera frase que activa un elemento. Cada una es una función `(p, s, e)`.
- En cualquier escena: `palabra` grande desde la frase `en`, `musica` para abrir una parte con otro estilo, `mudo` para bajar la música antes de la primera frase (`"todo"`: toda la escena), `sfx`, `entrada` y `cola`.
- Fotos de prueba: `node render.js /tmp/largo foto 3.5 12`.
- Clips de Pixabay y Coverr y fotos de Pixabay: subir `clips/x.json` (`{"calle": "people walking city"}`). GitHub los busca con los secretos `PIXABAY_KEY` y `COVERR_KEY` (opcional; con clips de Coverr, poner «Videos by Coverr» y su enlace en la descripción) y escribe los candidatos en el registro. Con ese registro, `bajar-clips.py ver` hace las hojas de miniaturas y `bajar-clips.py elegir` baja los que use el guion (`"clip": "calle-2"`). `lento: 1.2` si el clip es más corto que la escena.
- No repetir: el buscador no ofrece nada que ya salga en un `*creditos.txt`, y `elegir` avisa si algo se repite. Para volver a usar clips a propósito (el lobo): `{"lobo": {"q": "wolf", "repetir": true}}`. Fotos: `"calle-f1"`, entran como clip con acercamiento lento. `python3 usados.py` lista lo más repetido. Todo vídeo guarda su `*creditos.txt` en el repo, o los demás no sabrán qué está usado.
- Vertical 9:16 para Shorts: `"vertical": true` en la primera escena; `foco` (0 a 1) elige qué parte del clip se ve. Ejemplos: `guiones/short-*.json`.
- Medido el 26 dic 2026 (4 núcleos, sin GPU): 62 s de vídeo en unos 2 min 20 s.
- Cada vídeo necesita guion y escenas propias: YouTube no monetiza plantillas repetidas en masa.
- Palabras inglesas: se escriben normal en el guion; `SUENA` en `voz-larga.py` las lee como suenan y el subtítulo no cambia.
- `cta2` en la escena final: segunda línea, por ejemplo el Instagram.
- Shorts con formato propio (`escenas-short.js`): navegador (`modo` sello, sube o salidas), deudas, gritos, cartas, adivina, ficha y perfil (cierre). En cualquier escena: `noti`, `zarpa`, `nota`, `velo` y `sub` (color del subtítulo). Otra voz en una frase: `[ef_dora] texto`. Ejemplos: `guiones/short-prohibida-1.json`, `short-cena.json`.
- Voz con más emoción (opcional): `voz-viva.py guion.json` graba cada frase en `~/.cache/voz-viva` y `hacer.sh` la usa sola. Tarda unos 40 s por frase con 4 núcleos. Los efectos pueden ir pegados a una frase: `["sello", "f1", 0]`, o a su final: `["reloj", "f1+", 0.15, 4]`.
- Serie «El toque» (`escenas-midas.js`): `"oro": {"en": "f1", "mas": 0, "x": 0.5, "y": 0.5, "dur": 1.5}` convierte el clip en oro desde ese punto al empezar la frase 1. Voces: `voz-lobo.py muestras`, `voz-viva.py guion.json`, `voz-lobo.py oscurecer guion.json` y después `hacer.sh`.
- Acentos: `voz-viva.py` comprueba cada toma con `acentos.py` y repite las que fallan; lo que quede como «⚠️ ACENTO DUDOSO» hay que escucharlo. Audio suelto, aunque lleve música: `python acentos.py trozo.wav "Texto exacto"` (recortar a la frase; números y siglas escritos como se dicen).

## Texto sobre personas en horizontal
- `"burbujas": [["yo", "Hola", 0, 0.2, "ok"], ["otro", "¿Precio?", 1, 0]]`: quién habla, texto, frase, retraso y estado (`visto`, `ok` o `tacha`). Retraso -1: ya está en pantalla al empezar.
- `"cifras": [["2 HORAS", "cada día", 2, 0.1, "#ff5f6d"]]`: número, qué es, frase, retraso y color.
- `"lado": "izq"` o `"der"`: dónde se colocan. Por defecto, las burbujas a la derecha y las cifras a la izquierda.
- Para usar el mismo clip en varias escenas con otro `ini`, copiarlo con otro nombre (`elena-1`, `elena-2`).

## Vídeo largo con la voz clonada (receta del 31 dic 2026, «Empezar de cero a los 50», 20:50)
1. `voz-clon.py guion.json 0 2` y `1 2` a la vez (unas 2 frases por minuto entre los dos; 300 frases, algo más de 2 h). Cambiar la frase si repite aviso.
2. `voz-larga.py guion.json carpeta anderson` da los tiempos. `../hyperframes/mesa.py` anima las escenas con `"hf"` (3 s de espera por segundo de vídeo) y se copian a `carpeta/clips`.
3. `sonido-largo.py carpeta mezcla.wav`: sonido sin aires, silencio antes de cada `{golpe}` (2 min).
4. `render.js carpeta 4` (20 min) y unir con la mezcla. `"pronto": true` en la 1ª escena quita el fundido desde negro. Mirar los clips enteros: uno de un móvil acababa con una llamada entrante.

### Suspenso (norma de Anderson, 1 ene 2027)
Abrir con una escena del desenlace sin resolver, decir «quédate hasta el final», volver atrás y cerrar la pregunta solo al final; un gancho al acabar cada parte. Para añadir escenas a un vídeo ya montado no hace falta generarlo entero: se dibujan solo las nuevas (`SOLO=desde,hasta node render.js`), se cortan los tramos viejos por los límites de escena y se rehace el sonido completo.
