# Guía: publicar en Instagram gratis, con recursos propios

Montamos lo mismo que hacen Metricool o Buffer, pero nuestro: un calendario, un script y un "robot" gratuito de GitHub que publica a la hora. Coste: 0 €.

```
calendario.json ──► GitHub Actions (cada 30 min) ──► publicar.py ──► API oficial de Instagram
        ▲                                                    │
   tú apruebas                                  archivos servidos por GitHub Pages
```

Tiempo de montaje: unos 45 minutos, una sola vez. Se hace mejor en el Mac.

---

## Paso 1 · Cuenta profesional (2 min, en el celular)
1. Instagram de @lobosvisionariosia → Perfil → ☰ → **Configuración y actividad**.
2. **Tipo de cuenta y herramientas** → **Cambiar a cuenta profesional**.
3. Elige **Creador** (o Empresa) y la categoría "Educación" o "Emprendedor digital".

> Con el método que usamos (inicio de sesión de Instagram) **no hace falta página de Facebook**.

## Paso 2 · Cuenta de desarrollador de Meta (5 min)
1. Entra en **developers.facebook.com** → **Empezar** con tu Facebook.
2. Verifica tu teléfono y acepta las condiciones. Es gratis.

## Paso 3 · Crear tu app "Lobos Publicador" (5 min)
1. **Mis apps** → **Crear app**.
2. Nombre: `Lobos Publicador`. Correo: el tuyo.
3. Caso de uso: **Administrar mensajes y contenido en Instagram**.
4. Si te pregunta por un portafolio comercial, puedes dejarlo sin conectar.
5. La app se queda en modo **Desarrollo**: para publicar en tus propias cuentas no necesitas revisión de Meta.

## Paso 4 · Sacar el token (5 min)
1. En la app: **Casos de uso** → Instagram → **Personalizar** → en el menú izquierdo **API setup with Unified login** (la que recomienda Meta; no pide página de Facebook. La de "inicio de sesión con Facebook" es la antigua).
2. Si aparece un botón para añadir permisos de contenido, púlsalo.
3. En "Generar tokens de acceso" → **Agregar cuenta** → entra con @lobosvisionariosia.
4. Acepta la invitación de evaluador desde **instagram.com en el navegador**: Configuración → Permisos del sitio web → Apps y sitios web → **Invitaciones de evaluador**.
5. **Generar token** → cópialo en una nota privada (solo se muestra una vez).
6. Copia también el **ID de Instagram** (número largo junto a la cuenta).

> 🔒 El token es como la llave de tu cuenta. No lo pegues en chats ni en archivos del repo: solo en los "Secrets" de GitHub (paso 6).

## Paso 5 · Repositorio en GitHub + GitHub Pages (10 min)
Instagram no recibe archivos: los descarga desde una dirección pública. GitHub Pages nos la da gratis.

1. Crea cuenta en **github.com** (gratis) e instala **GitHub Desktop** en el Mac.
2. Descarga la carpeta `lobos-visionarios` del proyecto a tu Mac (`~/lobos-visionarios`).
3. GitHub Desktop → **Add local repository** → elige la carpeta → **Publish repository**, nombre `lobos-visionarios`, **desmarca "Keep this code private"** (público = Actions y Pages gratis e ilimitados).
   - El `.gitignore` deja fuera `99-archivo/` y los borradores. El token nunca está en el repo.
4. En github.com → tu repo → **Settings** → **Pages** → Source: **Deploy from a branch** → `main` / `(root)` → Save.
5. Al minuto tendrás `https://TU-USUARIO.github.io/lobos-visionarios`. Prueba abrir:
   `https://TU-USUARIO.github.io/lobos-visionarios/03-contenido/aprobado/2026-12-09_carrusel_empieza-aqui/01.jpg`

## Paso 6 · Guardar secretos (5 min)
En el repo → **Settings** → **Secrets and variables** → **Actions**:
1. Pestaña **Secrets** → New repository secret → `IG_TOKEN` = el token del paso 4.
2. Pestaña **Variables** → `MEDIA_BASE_URL` = `https://TU-USUARIO.github.io/lobos-visionarios` y `IG_USER_ID` = el ID de Instagram del paso 4.
3. Con el inicio de sesión unificado no hace falta `GH_PAT`: si algún día caduca el token, genera otro (paso 4) y pégalo en `IG_TOKEN`. (`GH_PAT` solo sirve para el método antiguo de inicio de sesión de Instagram.)

## Paso 7 · Encender el robot (2 min)
1. Repo → pestaña **Actions** → si pregunta, **Enable workflows**.
2. Verás dos robots:
   - **Publicar en Instagram**: se ejecuta cada 30 min y publica lo `aprobado` cuya hora ya llegó.
   - **Renovar token de Instagram**: el día 1 de cada mes, alarga el token 60 días más.
3. Prueba: **Publicar en Instagram** → **Run workflow** → en `id` escribe `LV-003` (el carrusel "Empieza aquí") el día que quieras estrenarlo.

## Paso 8 · El día a día (desde el celular)
1. Yo produzco el lote de la semana y lo dejo en `borradores` con su fila en el calendario.
2. Tú lo revisas. Para aprobar, en la app de GitHub o en github.com abre `04-calendario/calendario.json`, cambia `"estado": "borrador"` por `"aprobado"` y guarda (Commit).
3. El robot lo publica a su hora (19:40 España / 13:40 Colombia) y lo mueve a `publicado` con su enlace en `notas`.
4. Si algo falla, queda en `error` con el motivo. Se corrige y se vuelve a `aprobado`.

**Estados**: `por-producir` → `borrador` → `aprobado` → `publicado`. `manual` = lo subes tú desde la app (Reels con sonido en tendencia o Texto a voz).

---

## Alternativa: el robot en tu Mac (sin Actions)
Útil si prefieres no depender de Actions; el Mac debe estar encendido a la hora. Los archivos siguen saliendo de GitHub Pages.
1. Copia `.env.ejemplo` como `.env` en `~/lobos-visionarios` y rellénalo.
2. En Terminal:
   ```bash
   cp 05-publicador/com.lobosvisionarios.publicar.plist ~/Library/LaunchAgents/
   # edita TU_USUARIO dentro del archivo y luego:
   launchctl load ~/Library/LaunchAgents/com.lobosvisionarios.publicar.plist
   ```
3. Comprueba con `python3 05-publicador/publicar.py token` y mira el registro en `/tmp/lobos-publicar.log`.

## Plan B sin código (hoy mismo)
- **App de Instagram**: al publicar → **Configuración avanzada** → **Programar** (hasta 75 días). Ideal para Reels con sonido en tendencia.
- **Meta Business Suite** (business.facebook.com, gratis): Planificador → Crear publicación / Reel → Programar. Puede pedirte vincular una página de Facebook; crea una "Lobos Visionarios IA" en un minuto.

---

## Lo que dice Meta hoy (verificado el 5 dic 2026)
- Cuenta de Instagram **profesional**. Inicio de sesión unificado (recomendado): servidor `graph.facebook.com`, permiso `instagram_content_publish`, sin página de Facebook. El script también admite el método anterior (`graph.instagram.com`).
- Publicar = 2 llamadas: crear contenedor (`/media`) y publicar (`/media_publish`). Los vídeos se procesan antes (se consulta `status_code` hasta `FINISHED`).
- Formatos: imagen, Reel (`media_type=REELS`), carrusel (hasta 20, cuenta como 1 publicación) e historias (`STORIES`).
- **Imágenes solo JPEG**. Los archivos deben estar en una URL pública cuando se publica.
- Límite: 100 publicaciones por API cada 24 h (de sobra).
- Token de larga duración: 60 días; se renueva con `refresh_access_token` si tiene más de 24 h y no ha caducado.
- La API **no** pone sonidos en tendencia ni filtros (la biblioteca de audio solo existe con inicio de sesión de Facebook). Por eso, los Reels que salen por API llevan su audio dentro del MP4.

Fuentes: [Content Publishing](https://developers.facebook.com/documentation/instagram-platform/content-publishing) · [Business Login for Instagram](https://developers.facebook.com/documentation/instagram-platform/instagram-api-with-instagram-login/business-login) · [Refresh Access Token](https://developers.facebook.com/documentation/instagram-platform/reference/refresh_access_token) · [Changelog](https://developers.facebook.com/documentation/instagram-platform/changelog)
