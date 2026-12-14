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

## Especificaciones técnicas (API de Instagram, dic 2026)
- Imágenes: **solo JPEG**. Carrusel 4:5 (1080×1350) o 1:1; máximo 20 láminas; todas se recortan a la proporción de la primera.
- Reels: MP4 H.264 + AAC, 9:16 (1080×1920). El audio va dentro del MP4: la API no añade sonidos en tendencia.
- Franjas (desde el 15 dic 2026): 13:40 y 19:40 en España (07:40 y 13:40 en Colombia).
- `redes`: dónde sale cada pieza (`instagram`, `facebook`, `tiktok` solo vídeo). `estado_redes` lo rellena el publicador. Ver `00-docs/guia-facebook-tiktok.md`.

## Versiones y archivo
- Nunca se borra: lo que se sustituye va a `99-archivo/<versión>/`.
- Cada cambio relevante se anota en `CHANGELOG.md`.

## Pilares de contenido (mezcla semanal)
historia · valor · noticia · venta · comunidad. Tono de colega, cercano, de manada. Saludo: "¡Hola familia!" 🐺
