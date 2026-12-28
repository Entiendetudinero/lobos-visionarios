# 📊 Analítica Lobo

Cada tarde un robot de GitHub Actions lee nuestras cuentas y las de los referentes de IA. No publica nada.

- **Informe de hoy:** [`hoy.md`](hoy.md) · histórico en `datos/` y `historial.json`
- **A quién vigilamos:** [`referentes.json`](referentes.json). Para añadir una cuenta, escribe su usuario sin @. Tiene que ser profesional.
- **Analizar una cuenta suelta:** `gh api -X POST repos/Entiendetudinero/lobos-visionarios/dispatches -f event_type=analitica -f 'client_payload[cuenta]=USUARIO'` y leer el log. No guarda nada en el repositorio.
- **Desmontar un reel que arrasa:** `gh api -X POST repos/Entiendetudinero/lobos-visionarios/dispatches -f event_type=desmontar`. Elige solo el que más destaca; para uno concreto, añade `-f 'client_payload[usuario]=USUARIO' -f 'client_payload[enlace]=ENLACE'`. Mide duración, cortes, voz y ritmo, y guarda las cifras en `desmontados.json`. El guion y los fotogramas salen cifrados en el registro, porque son de otra persona. Si Instagram no entrega el vídeo, se salta.
- **Lanzarlo a mano:** Actions → Analítica diaria → Run workflow

## Qué hace falta
- `IG_TOKEN` con `instagram_manage_insights`: sin él no hay vistas de Instagram ni datos de referentes.
- `FB_PAGE_ID` y `FB_PAGE_TOKEN`: ya configurados.

El repo es público: aquí solo se guardan cifras que cualquiera ve en la red. El alcance y la retención no se guardan.
