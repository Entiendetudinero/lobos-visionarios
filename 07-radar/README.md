# 🐺 Radar Lobo · tendencias del nicho cada día

Cada mañana (06:15 España) y cada tarde (18:15) un robot de GitHub Actions mira qué se mueve en nuestro nicho y deja el informe aquí.

**Verlo en el móvil:** https://entiendetudinero.github.io/lobos-visionarios/07-radar/
**Informe de hoy en GitHub:** [`hoy.md`](hoy.md) · Anteriores: [`informes/`](informes/)

## Qué mira
| Fuente | Para qué |
|---|---|
| 🔎 Google Trends Colombia y España | Lo que la gente busca HOY (newsjacking: 🎯 si se conecta con el nicho) |
| 📰 Google Noticias CO y ES (14 búsquedas del nicho, últimas 24 h) | Qué cuentan los medios de IA, ventas online, Instagram, TikTok, WhatsApp… |
| 👀 YouTube Colombia y España (7 búsquedas, últimas 72 h) | Lo más VISTO del nicho, ordenado por vistas por hora: lo que se hace viral ahora. Necesita el secreto gratuito `YOUTUBE_API_KEY` |
| 🌍 YouTube en otros idiomas (5 búsquedas en inglés, EE. UU.) | Lo que arrasa fuera y aún no ha llegado en español: Claude traduce los títulos los lunes y jueves y lo cuenta con guion y datos propios (nunca se traduce ni se resube el vídeo de otro) |
| 💬 Reddit · 🧑‍💻 Hacker News · 🚀 Product Hunt · 🤗 Hugging Face · ⭐ GitHub | Herramientas nuevas que despegan en EE. UU. antes de llegar a habla hispana (**llegar antes**) |

## Cómo puntúa
- Cada tema de [`temas.json`](temas.json) suma puntos por cada señal (Google Trends del país pesa más).
- Compara con los últimos 7 días (`historial.json`): 🚀 se dispara (x2) · 📈 sube · ➡️ estable · 📉 baja · 🆕 nuevo.
- "Palabras que suben": términos que aparecen hoy en titulares mucho más que la media de la semana (aunque no estén en la lista de temas).

## Ideas de contenido
Saca 5 ideas para publicar en 48 h con una fórmula de venta (PAS, AIDA, PASTOR, Antes/Después, Mito vs realidad), gancho, guion corto y CTA. Se acumulan en `ideas.json`.
- Sin clave: plantillas propias.
- Con el secreto `ANTHROPIC_API_KEY` en el repo: las escribe Claude con enfoque de neuroventas (céntimos al día).

## Ritmo (desde el 26 dic 2026)
El radar sigue leyendo cada día (hace falta para saber qué SUBE), pero las noticias son contenido extra: **2 publicaciones por semana como máximo**.
El aviso de WhatsApp sale lunes y jueves, y esos días Claude propone en el hilo las 2 mejores noticias con la estructura **Sorpresa (0-3 s) → Atención → Interés → Deseo → Acción**, dando prioridad a lo más visto.

### Clave gratis de YouTube (5 min)
1. https://console.cloud.google.com/ → crea un proyecto (p. ej. "radar-lobo").
2. **APIs y servicios → Biblioteca → YouTube Data API v3 → Habilitar**.
3. **Credenciales → Crear credenciales → Clave de API** y cópiala.
4. En GitHub: **Settings → Secrets and variables → Actions → New repository secret**, nombre `YOUTUBE_API_KEY`.
Cuota gratuita: 10.000 unidades al día; el radar gasta unas 1.400 por pasada. No pide tarjeta.

## Cambiar lo que vigila
Edita `temas.json` (temas, palabras, peso 1-2 y búsquedas de noticias). Al guardar, el radar se ejecuta solo.
A mano: pestaña **Actions → Radar de tendencias → Run workflow**.
