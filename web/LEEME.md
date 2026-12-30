# web/ · lobosvisionarios.es

Código de la web de venta (Netlify). Netlify publica esta carpeta (base directory `web`) cada vez que cambia algo aquí en `main`.

- Cada cambio va en un PR: Netlify crea una vista previa para revisarlo antes de publicar.
- Píxel de Meta: `lv-consent.js` (`LV_PIXEL_ID`). Solo carga si la persona acepta cookies.
- Plan y auditoría: `00-docs/web-auditoria-y-plan.md`.

## App del curso (`app/`) · Domina la IA PRO: Edición Lobo

PWA en `/app/`, sin build. El contenido no es público: vive en `netlify/data/misiones.json` y solo lo entrega
`/api/misiones` a quien entró con un email de compra.

- Funciones (`netlify/functions/`): `/api/hotmart` (webhook), `/api/acceso` (email → token), `/api/misiones`.
- Variables de entorno en Netlify: `APP_SECRET` (clave larga aleatoria), `HOTMART_HOTTOK` (el hottok del webhook),
  `HOTMART_PRODUCTOS` (id del curso, para que el Pack Lobo no dé ni quite acceso) y, si quieres, `ACCESO_DEMO`
  (emails con acceso sin compra, separados por comas).
- Varias apps: `netlify/data/apps.mjs` dice qué producto de Hotmart abre cada una. Cada compra abre solo la suya. Al entrar, la app nueva manda `{ email, app }` a `/api/acceso` y sus funciones usan `leerToken(token, app)` y `tieneAcceso(email, app)`.
- Pruebas del acceso (en `web/`): `npm ci && node --test --experimental-test-module-mocks netlify/tests/*.mjs`.
- Solo pago único: una suscripción mensual necesita además tratar renovación, impago y baja.
- Probar en local: crea `web/.env` con esas variables y ejecuta `npx netlify-cli dev` dentro de `web/`.
  La app queda en http://localhost:8888/app/.
