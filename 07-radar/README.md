# 🐺 Radar Lobo · tendencias del nicho cada día

Cada mañana (06:15 España) y cada tarde (18:15) un robot de GitHub Actions mira qué se mueve en nuestro nicho y deja el informe aquí.

**Verlo en el móvil:** https://entiendetudinero.github.io/lobos-visionarios/07-radar/
**Informe de hoy en GitHub:** [`hoy.md`](hoy.md) · Anteriores: [`informes/`](informes/)

## Qué mira
| Fuente | Para qué |
|---|---|
| 🔎 Google Trends Colombia y España | Lo que la gente busca HOY (newsjacking: 🎯 si se conecta con el nicho) |
| 📰 Google Noticias CO y ES (14 búsquedas del nicho, últimas 24 h) | Qué cuentan los medios de IA, ventas online, Instagram, TikTok, WhatsApp… |
| 💬 Reddit · 🧑‍💻 Hacker News · 🚀 Product Hunt · 🤗 Hugging Face · ⭐ GitHub | Herramientas nuevas que despegan en EE. UU. antes de llegar a habla hispana (**llegar antes**) |

## Cómo puntúa
- Cada tema de [`temas.json`](temas.json) suma puntos por cada señal (Google Trends del país pesa más).
- Compara con los últimos 7 días (`historial.json`): 🚀 se dispara (x2) · 📈 sube · ➡️ estable · 📉 baja · 🆕 nuevo.
- "Palabras que suben": términos que aparecen hoy en titulares mucho más que la media de la semana (aunque no estén en la lista de temas).

## Ideas de contenido
Saca 5 ideas para publicar en 48 h con una fórmula de venta (PAS, AIDA, PASTOR, Antes/Después, Mito vs realidad), gancho, guion corto y CTA. Se acumulan en `ideas.json`.
- Sin clave: plantillas propias.
- Con el secreto `ANTHROPIC_API_KEY` en el repo: las escribe Claude con enfoque de neuroventas (céntimos al día).

## Cambiar lo que vigila
Edita `temas.json` (temas, palabras, peso 1-2 y búsquedas de noticias). Al guardar, el radar se ejecuta solo.
A mano: pestaña **Actions → Radar de tendencias → Run workflow**.
