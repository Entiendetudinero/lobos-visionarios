# YouTube Shorts automático

Cada reel que sale en Instagram se sube después a YouTube como Short público, a la misma hora (13:40 y 19:40). Es gratis: Google permite 100 subidas al día por proyecto.

Un vídeo vertical de hasta 3 minutos es un Short automáticamente. El robot pone el título de la pieza, el mismo texto adaptado que Facebook ("Comenta IA en mi Instagram…"), las etiquetas, "no es para niños" y el aviso de contenido hecho con IA.

Desde el 2 de noviembre de 2026 YouTube ya no bloquea en privado los vídeos subidos por proyectos sin auditar ([historial de la API](https://developers.google.com/youtube/v3/revision_history)). Muchos tutoriales, y alguna página de ayuda de Google, todavía cuentan la regla antigua.

## Conectar el canal (una vez, mejor en el ordenador)

Usa una ventana privada con **una sola sesión**: la cuenta de Google dueña del canal. El modo Personal queda atado para siempre a la cuenta que lo crea.

1. **Canal.** En YouTube, con esa cuenta: foto → *Crear un canal*. Nombre *Lobos Visionarios IA*, usuario *@lobosvisionariosia* si está libre.
2. **Cliente de Google.** Abre <https://console.cloud.google.com/auth/overview/personal> (modo *Personal*: sin revisión de Google y sin permisos que caducan a los 7 días).
   - Tipo de cliente: **Aplicación web**.
   - URI de redirección autorizada: `https://developers.google.com/oauthplayground`
   - Guarda el *ID de cliente* y el *secreto*: el secreto solo se ve una vez.
   - Si la pantalla no ofrece "Aplicación web", para aquí y avisa en el chat.
3. **Activa la API.** En el mismo proyecto: <https://console.cloud.google.com/apis/library/youtube.googleapis.com> → *Habilitar*.
4. **Permiso.** Abre <https://developers.google.com/oauthplayground/>:
   - Rueda dentada → *Use your own OAuth credentials* → pega ID y secreto. *Access type*: Offline.
   - En el paso 1, pega en el cuadro de permisos: `https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly` → *Authorize APIs* → elige la cuenta y el canal de Lobos.
   - En el paso 2, *Exchange authorization code for tokens* → copia el **Refresh token**.
5. **GitHub.** Repo → *Settings → Secrets and variables → Actions → New repository secret*, tres secretos: `YOUTUBE_CLIENT_ID`, `YOUTUBE_CLIENT_SECRET`, `YOUTUBE_REFRESH_TOKEN`.

Nunca pegues estas claves en el chat.

## Activar

*Actions → Comprobar conexión → Run workflow* muestra el nombre y el ID del canal conectado. Si es el correcto, se pone ese ID en la variable `YOUTUBE_CHANNEL_ID` y desde ahí el robot publica. Sin esa variable no sube nada, y si el permiso es de otro canal, tampoco.

## Uso

- Subir a YouTube un reel que ya salió en Instagram: *Actions → Publicar en Instagram → Run workflow*, `id` = `LV-0xx`, `red` = `youtube`.
- Que una pieza no vaya a YouTube: `"youtube": false` en el calendario.
- Textos propios: `titulo_youtube` y `pie_youtube`.
- El resultado queda en `estado_redes.youtube` (enlace y privacidad).
