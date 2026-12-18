# 🐺 Lobos Visionarios IA · @lobosvisionariosia

Cuenta de Instagram de negocios digitales de Anderson Jaramillo: vender por internet con el celular + IA. Concepto de manada / familia ("¡Hola familia!"). Mercados: Colombia y España. Lleva a la cuenta personal @andersonjaramillol.

## Estructura

| Carpeta | Qué hay |
|---|---|
| `00-docs/` | Resumen del proyecto, guía de publicación gratis, convenciones, locución y textos |
| `01-marca/` | Identidad azul: lobo real (mitad pelo, mitad circuito), kit de marca, fuentes, prompts de imagen |
| `02-motores/` | Nuestros generadores propios: Reels (azul, pixel, cómic) y carrusel |
| `03-contenido/` | Piezas finales: `borradores/` → `aprobado/` → `publicado/` |
| `04-calendario/` | Calendario editorial (`calendario.json` es la fuente de verdad; `calendario.csv` se abre en Excel/Numbers) |
| `05-publicador/` | Script propio que publica en Instagram con la API oficial + alternativa para Mac |
| `.github/workflows/` | Automatización gratis en GitHub Actions (publicar cada 30 min, renovar token cada mes) |
| `07-radar/` | Radar de tendencias diario (Google CO/ES, noticias, herramientas nuevas) con ideas de contenido |
| `99-archivo/` | Versiones anteriores (verde v1, vectorial v2, azul vectorial v3). No se borra nada |

## Identidad (vigente desde 4 dic 2026)
- Azul principal `#2EA8FF` · azul profundo `#125F9E` · acento `#C9D3DD` · negro `#0B0E10`
- Tipografía: Montserrat (titulares), Inter (texto)
- Símbolo: lobo realista mitad pelo / mitad circuito azul (`01-marca/lobo-real/lobo-real.png`)
- Foto de perfil: `01-marca/lobo-real/foto-perfil-lobo-real.png`

## Enlaces
- Repositorio: https://github.com/Entiendetudinero/lobos-visionarios
- Archivos públicos (GitHub Pages): https://entiendetudinero.github.io/lobos-visionarios

## Flujo de trabajo
1. Se produce la pieza con un motor de `02-motores/` y se guarda en `03-contenido/borradores/`.
2. Anderson la aprueba → se mueve a `03-contenido/aprobado/` y su fila del calendario pasa a `"estado": "aprobado"`.
3. El publicador la sube a Instagram a su hora y la mueve a `03-contenido/publicado/`.

Detalles: [`00-docs/guia-publicacion-gratis.md`](00-docs/guia-publicacion-gratis.md) · Reglas: [`00-docs/convenciones.md`](00-docs/convenciones.md) · Historial: [`CHANGELOG.md`](CHANGELOG.md)
