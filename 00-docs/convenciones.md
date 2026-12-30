# Convenciones

## Nombres de archivo
`AAAA-MM-DD_formato_slug[_variante].ext`

- **AAAA-MM-DD**: día de publicación previsto (ordena solo por fecha).
- **formato**: `reel`, `carrusel`, `imagen`, `historia`.
- **slug**: tema en minúsculas, sin tildes, con guiones (`quien-esta-detras`).
- **variante** (opcional): estilo o versión (`_pixel`, `_comic`, `_v2`).
- Carruseles: una carpeta con ese nombre y láminas `01.jpg`, `02.jpg`… (también el `.png` original).

Ejemplos: `2026-12-07_reel_quien-esta-detras.mp4` · `2026-12-09_carrusel_empieza-aqui/01.jpg`

## Estados del calendario
`por-producir` → `borrador` → `aprobado` → `publicado` (o `error`)

`manual`: aprobado, pero lo publica Anderson desde la app (por ejemplo, Reels con sonido en tendencia o Texto a voz). El script no lo toca.

- Solo se publica lo que está en `aprobado`. **Nada sale sin que Anderson lo apruebe.**
- Si algo falla queda en `error` con el motivo en `notas`; se corrige y se vuelve a poner `aprobado`.

## Carpetas de contenido
- `03-contenido/borradores/`: pruebas y piezas pendientes de visto bueno.
- `03-contenido/aprobado/`: listo para salir (el publicador lo toma de aquí).
- `03-contenido/publicado/`: lo mueve el publicador tras subirlo.

## Espacio y copias (norma desde el 27 dic 2026, aprobada por Anderson)
- **Una sola copia por pieza.** Al aprobar un vídeo, imagen o carrusel: se copia a `aprobado/`, se comprueba que las dos copias son idénticas (`sha256sum`) y se borra la de `borradores/`. Manda siempre la de `aprobado/` o `publicado/`.
- **Los originales pesados viven en el PC**, no en la carpeta del proyecto: grabaciones de cámara, modelos 3D sin aligerar y copias de seguridad en zip. Van a `C:\Lobos\respaldo-proyecto\<AAAA-MM-DD>\`, y aquí solo se queda la versión ligera que se usa.
- **Antes de quitar un original de aquí** se comprueba por SHA-256 que la copia del PC es idéntica. Si no se puede comprobar, no se borra.
- Un borrador sin otra copia no se borra sin preguntar a Anderson.

## Almacén de vídeos (desde el 30 dic 2026)
- GitHub Pages admite 1 GB por web, así que los MP4 viven en las *releases* `medios-AAAA-MM` del repo. `03-contenido/medios.json` dice dónde está cada uno.
- No hay que hacer nada distinto: se deja el MP4 en `03-contenido/aprobado/` y se pone en el calendario. Después de cada publicación, el robot pasa al almacén lo publicado y lo que sale dentro de más de 2 días, tras comprobar que la copia es idéntica.
- Si un MP4 del calendario no está en la carpeta, está en el almacén: `python3 05-publicador/medios.py traer 03-contenido/aprobado/x.mp4 /tmp/x.mp4`.
- Para corregir un vídeo ya guardado, se vuelve a dejar el archivo nuevo en `aprobado/` con el mismo nombre: manda el de la carpeta.
- No borrar esas releases.

## Especificaciones técnicas (API de Instagram, dic 2026)
- Imágenes: **solo JPEG**. Carrusel 4:5 (1080×1350) o 1:1; máximo 20 láminas; todas se recortan a la proporción de la primera.
- Reels: MP4 H.264 + AAC, 9:16 (1080×1920). El audio va dentro del MP4: la API no añade sonidos en tendencia.
- Franjas (desde el 15 dic 2026): 13:40 y 19:40 en España (07:40 y 13:40 en Colombia).
- **Todo reel lleva `portada`** (JPG 1080×1920, menos de 8 MB): persona o lobo y titular de 2 a 5 palabras entre y=240 e y=1680. Se hace con `02-motores/portadas/hacer.js`.
- **Todo reel que va a YouTube lleva `titulo_youtube`** (la promesa del vídeo, no el nombre interno) y `etiquetas_youtube`.
- `redes`: dónde sale cada pieza (`instagram`, `facebook`, `tiktok` solo vídeo). `estado_redes` lo rellena el publicador. Ver `00-docs/guia-facebook-tiktok.md`.

## Versiones y archivo
- Lo que se sustituye va a `99-archivo/<versión>/`, no se borra. Excepción: las copias repetidas y los originales ya guardados en el PC (ver «Espacio y copias»).
- Cada cambio relevante se anota en `CHANGELOG.md`.

## Pilares de contenido (mezcla semanal)
historia · valor · noticia · venta · comunidad. Tono de colega, cercano, de manada. Saludo: "¡Hola familia!" 🐺
