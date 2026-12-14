# Facebook y TikTok · 2 publicaciones al día

Desde el **lunes 15 de diciembre de 2026** el calendario tiene dos franjas:

| Franja | Madrid | Colombia | Qué sale |
|---|---|---|---|
| Mediodía | 13:40 | 07:40 | Reel corto (15-25 s): tip, noticia o venta |
| Noche | 19:40 | 13:40 | Reel o carrusel principal de la serie |

Cada pieza lleva `redes` en el calendario (`instagram`, `facebook` y, si es vídeo, `tiktok`). El robot publica primero en Instagram y justo después en las otras redes. Un fallo en Facebook o TikTok nunca toca lo de Instagram: queda anotado en `estado_redes`.

El texto para Facebook y TikTok se adapta solo: ManyChat solo responde en Instagram, así que "Comenta IA" se convierte en "Comenta IA en mi Instagram @lobosvisionariosia y te lo mando". Si una pieza necesita otro texto, se pone en `pie_facebook` o `pie_tiktok`.

## Desde el iPhone, ya (sin configurar nada)

Abre **https://entiendetudinero.github.io/lobos-visionarios/movil/** y guárdala en la pantalla de inicio (Compartir → Añadir a pantalla de inicio).

1. **Vídeo → TikTok / Guardar**: abre el menú de compartir del iPhone con el vídeo; elige TikTok, o "Guardar vídeo".
2. **Copiar texto**: lo pegas como descripción (en TikTok y en Facebook).
3. **Ya lo subí**: tacha la pieza en ese móvil.

En TikTok puedes poner un sonido en tendencia bajo la voz (volumen bajo). La página se actualiza sola cada vez que el robot publica en Instagram.

## Facebook automático (en el Mac, ~10 min)

1. **Página de Facebook** de la marca: si no la tienes, créala desde la app de Facebook (Menú → Páginas → Crear) con el nombre *Lobos Visionarios IA* y la foto del lobo.
2. En **developers.facebook.com** abre la misma app de Meta del publicador → *Casos de uso* → añade **"Administrar todo en tu página"**.
3. **Herramientas → Explorador de la API Graph**: elige la app, *Token de usuario*, marca `pages_show_list`, `pages_read_engagement` y `pages_manage_posts`, y genera el token.
4. **Herramientas → Depurador de tokens**: pega ese token y pulsa **"Ampliar token de acceso"** (pasa a 60 días).
5. Vuelve al Explorador con el token ampliado y consulta `me/accounts`. De tu página copia `id` y `access_token`: ese token de página **no caduca**.
6. En GitHub → repo → *Settings → Secrets and variables → Actions*:
   - Secreto **`FB_PAGE_TOKEN`** = el `access_token` de la página.
   - Variable **`FB_PAGE_ID`** = el `id` de la página.
7. *Actions → Comprobar conexión → Run workflow*. En "Facebook y TikTok" debe salir el nombre de tu página.

Nunca pegues tokens en el chat.

## TikTok automático a tu bandeja (en el Mac, ~20 min + revisión de TikTok)

El robot sube cada vídeo a tu **bandeja de borradores de TikTok**: te llega una notificación, la abres, eliges sonido si quieres y publicas con un toque. (La publicación 100 % automática exige que TikTok audite la app; para una sola cuenta la bandeja es lo más rápido.)

1. Cuenta de TikTok de la marca (**@lobosvisionariosia**) creada desde el iPhone, mejor como cuenta de empresa.
2. **developers.tiktok.com** → inicia sesión → *Manage apps → Connect an app*.
   - Nombre: *Lobos Publicador*. Icono: `01-marca/lobo-real/foto-perfil-lobo-real.jpg`. Categoría: *Business*.
   - Términos: `https://entiendetudinero.github.io/lobos-visionarios/legal/#terminos`
   - Privacidad: `https://entiendetudinero.github.io/lobos-visionarios/legal/#privacidad`
   - Plataforma: *Web*, URL `https://entiendetudinero.github.io/lobos-visionarios/`
3. Añade los productos **Login Kit** (Redirect URI: `https://entiendetudinero.github.io/lobos-visionarios/tiktok/`) y **Content Posting API** (sin "Direct Post"). Permisos: `user.info.basic` y `video.upload`.
4. **Sandbox**: añade tu cuenta de TikTok como *Target user* para probar ya. Después *Submit for review* para pasar a producción (tarda unos días).
5. En la Terminal del Mac, dentro de la carpeta del repo:
   ```bash
   export TIKTOK_CLIENT_KEY=tu-client-key TIKTOK_CLIENT_SECRET=tu-client-secret
   python3 05-publicador/publicar.py tiktok-enlace
   ```
   Abre el enlace, autoriza con la cuenta de la marca y la página `/tiktok/` te muestra un comando. Pégalo en la Terminal: imprime el **refresh token** (dura 365 días).
6. En GitHub: variable **`TIKTOK_CLIENT_KEY`**, secretos **`TIKTOK_CLIENT_SECRET`** y **`TIKTOK_REFRESH_TOKEN`**. Si TikTok cambia el refresh token, el robot lo guarda solo con `GH_PAT` (necesita permiso *Secrets: write*).
7. *Comprobar conexión* debe decir "TikTok: configurado · token renovado: ok".

Límites de TikTok: 5 borradores pendientes cada 24 h (con 2 al día sobra si los publicas) y vídeos de hasta 10 min.

## Reintentar una red

*Actions → Publicar en Instagram → Run workflow* con `id` = `LV-0xx` y `red` = `facebook` o `tiktok`. Sirve también para subir a Facebook los reels que ya salieron en Instagram antes de conectar la página.
