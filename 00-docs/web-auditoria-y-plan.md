# lobosvisionarios.es · Auditoría y plan ordenado

Revisado el 14 dic 2026 (escritorio y móvil, código de la página, checkout de Hotmart desde España).
**Regla: no se toca nada en la web sin el OK de Anderson.** Cada cambio se marca aquí con fecha cuando se haga.

---

## 1. Lo que hay hoy (en 1 minuto)

| Pieza | Estado |
|---|---|
| Página de venta | Una sola página larga de **Dominando la IA PRO**, 24,99 $, en Netlify. |
| Botones de compra | 5 botones → `pay.hotmart.com/P105666440I` (funcionan). |
| Checkout Hotmart (desde España) | Se llama **"Domina la IA PRO"** y cobra **26,00 € IVA incl.** No vi el order bump de los 500 prompts. |
| Downsell | `/downsell` → Checklist a 4,99 $ → `pay.hotmart.com/Y105736747G`. Solo aparece en ordenador (ver punto 7). |
| WhatsApp | Formulario nombre + teléfono → abre `wa.me/34614882187`. |
| Píxel de Meta | Instalado **con el ID de ejemplo `TU_PIXEL_ID_AQUI`** → hoy no mide nada. |
| Páginas legales | No existen. `/aviso-legal`, `/privacidad`, `/cookies` muestran la portada. |
| Peso | **10 MB** por visita (una sola imagen, `avatar.png`, pesa 6,4 MB). |

Lo que ya está bien y se queda: la estructura (problema → historia → qué recibes → garantía → FAQ → cierre), las FAQ, la garantía de 7 días de Hotmart, los botones bien enlazados, el `lang="es"`, la meta descripción y el canonical.

---

## 2. Plan por orden (qué va primero y por qué)

### FASE 0 · Antes de mandar más tráfico (esta semana)
Son cosas que hoy hacen perder dinero o exponen a una sanción. Todas son rápidas.

**0.1 Poner el píxel real (15 min).** Ahora mismo cada visita que llega desde Instagram, ManyChat o Facebook se pierde: no hay audiencias para remarketing ni forma de saber qué reel vende.
- En `index.html` cambiar `TU_PIXEL_ID_AQUI` por el ID real (Administrador de eventos de Meta → Orígenes de datos).
- Ponerlo también en `/downsell` (hoy no tiene píxel).
- En Hotmart: Producto → Herramientas → Píxel de conversión → añadir el mismo ID de Meta. Así la **compra** (Purchase) la manda Hotmart, que es donde ocurre.
- Los eventos que ya están en el código (InitiateCheckout al pulsar comprar, ViewContent al llegar al cierre, Lead en WhatsApp) están bien hechos: solo les falta el ID.

**0.2 Banner de cookies + páginas legales (1 h).** En España el píxel de Meta solo puede cargarse **después** de que la persona acepte (guía de cookies de la AEPD). Y una web que vende tiene que mostrar quién es el titular (LSSI art. 10).
- Banner con "Aceptar" y "Rechazar" al mismo nivel; el píxel se carga solo si acepta. Opción gratis y sencilla: el código de la sección 4.1 y 4.2 en vez de una herramienta de pago.
- Tres páginas: Aviso legal, Privacidad, Cookies (borradores en sección 4.5). Enlazarlas en el pie.
- Al formulario de WhatsApp añadir una línea de privacidad (texto en 4.5). Y quitar el campo "teléfono": el código no lo usa (abre WhatsApp igual), así que se pide un dato personal para nada.

**0.3 Quitar la escasez y las ventas inventadas (20 min).** El código hoy:
- reinicia el contador de "Precio de lanzamiento termina en" cada 24 h para siempre,
- inventa "personas viendo" y "quedan X accesos" con números aleatorios,
- muestra avisos de "Carlos M. acaba de adquirir la guía" que son una lista fija,
- en el downsell, un contador de 10 min que no cambia nada.

En la UE esto entra en las prácticas desleales "en todo caso" (Directiva 2005/29, anexo I: decir que algo solo está disponible por tiempo muy limitado cuando no es así) y la Directiva Ómnibus obliga a que las reseñas mostradas sean de compradores reales. Además, quien llega desde la manada ve el mismo contador al volver al día siguiente y deja de confiar. Se sustituye por escasez **real** (sección 3.3).

**0.4 Precio y nombre coherentes (10 min).**
- El tachado "$143" no ha sido nunca el precio. Con la Ómnibus, un precio tachado tiene que ser el más bajo de los 30 días anteriores. Propuesta: quitar el tachado y decir "Precio de lanzamiento" sin precio inventado, o usar "valor de los materiales" solo en la tabla de contenido.
- En la web hay tres "valores" distintos: 143 $, 116 $ y 97 $. Dejar uno.
- España paga en euros (26 € con IVA) y Colombia verá pesos. Poner: **"24,99 USD · en España 26 € IVA incluido · Hotmart te lo muestra en tu moneda"**.
- Unificar nombre: o la web dice "Domina la IA PRO" o se cambia el producto en Hotmart a "Dominando la IA PRO". Recomiendo cambiar Hotmart (el nombre de la web es el que ya circula).
- Order bump de 500 prompts: confirmar en Hotmart que está activo; si no, quitar ese bloque o activarlo.

**0.5 Que cargue rápido en el móvil (30 min).** Casi todo el tráfico viene del móvil y con 10 MB, con datos en Colombia, mucha gente se va antes de ver el botón.
- Convertir las 7 imágenes PNG a WebP o JPG a 1080 px de ancho máximo y calidad 80. Objetivo: página total < 1,5 MB.
- `loading="lazy"` en todas las imágenes salvo la primera.
- La animación de entrada esconde el titular ~1 s al cargar: quitar la clase `reveal` a `.hero-content` y `.hero-image`.

**0.6 Arreglar lo que rompe las vistas previas y Google (15 min).** Netlify devuelve la portada para cualquier dirección. Por eso:
- `og-image.jpg` no existe → al pegar el enlace en WhatsApp, Instagram o Facebook sale **sin imagen**. Subir una imagen 1200×630 (lobo real azul + "Vende con tu celular + IA").
- `robots.txt` y `sitemap.xml` devuelven HTML. Crear los dos (texto en 4.6).
- Cualquier enlace roto muestra la portada en vez de un 404. Revisar el `_redirects` de Netlify: si tiene `/* /index.html 200`, quitarlo y añadir una `404.html`.
- Favicon: cambiar el emoji 🐺 por el lobo real (`01-marca/lobo-real/foto-perfil-lobo-real.png` a 512 px).

### FASE 1 · Que la web hable como la manada (semana del 21 dic)

**1.1 El hueco del embudo.** Los regalos (guía, prompt, Navidad) hablan de *"¡Hola familia!"*, celular + IA, azul y lobo real, euros y pesos. El botón **"Empieza gratis"** lleva a una página morada que abre con *"¿Harto de...?"*, promete *+$20,000* y empuja con contadores. Es otro tono, otra marca y otra moneda: quien viene de un regalo siente que le cambiaron de sitio.

Solución, sin rehacer la web: **una sección de bienvenida arriba del todo** con el tono de la manada (textos listos en 3.1), y la página de venta sigue debajo. Así el que llega de ManyChat reconoce a quien le dio el regalo.

**1.2 Identidad visual azul.** Pasar el degradado morado a la paleta de los regalos (`--azul:#2EA8FF`, `--hondo:#125f9e`, `--negro:#0B0E10`, `--carta:#121820`), la fuente Montserrat y el lobo real en la cabecera en vez del emoji. Pie: "Lobos Visionarios IA" (hoy dice "Lobos Visionarios Marketing").

**1.3 Quitar lo que es para otro público.**
- La sección **"Arquitectura de Conversión"** (anclaje, facilidad cognitiva…) habla de técnicas de venta *de la agencia*; al comprador le suena a que lo están manipulando. Sustituir por **"Así trabaja la manada"** (texto en 3.2).
- El bloque de 3 iconos "Sistema 1 · Decisiones rápidas / ROI real · Experiencia probada" no explica nada. Sustituir por 3 datos concretos (3.2).

**1.4 Testimonios.** Los cuatro de la web: si son personas reales con permiso, dejarlos y añadir foto o captura (y corregir la frase en inglés "Tripling my output, same hours" del de Isabel). Si no lo son, quitarlos hasta tener reales. Cómo conseguirlos en 2 semanas: sección 3.4.

**1.5 Regalos en el mismo dominio.** Mover los regalos de `entiendetudinero.github.io/lobos-visionarios/regalos/` a `lobosvisionarios.es/regalos/` (son HTML estático, se copian tal cual a Netlify). Ganas: un solo píxel para todo el embudo, el dominio de marca en ManyChat (más confianza al tocar el enlace) y Google indexa tu contenido. Después, actualizar los enlaces de `06-manychat/flujos.json` y dejar GitHub Pages redirigiendo.

### FASE 2 · Medir y crecer (enero)

**2.1 Saber qué canal vende.** Hotmart guarda de dónde viene cada venta con el parámetro `src` en el enlace de pago. Convención:

| Origen | Enlace a la web | Botón a Hotmart añade |
|---|---|---|
| Bio de Instagram | `lobosvisionarios.es/?src=ig_bio` | `?src=ig_bio` |
| ManyChat guía | `…/?src=mc_guia` | `?src=mc_guia` |
| ManyChat prompt / Navidad | `…/?src=mc_prompt` / `mc_navidad` | igual |
| Facebook botón | `…/?src=fb_boton` | `?src=fb_boton` |
| TikTok bio | `…/?src=tt_bio` | `?src=tt_bio` |

Un script de 6 líneas (4.3) copia el `src` de la web a todos los botones de Hotmart. En Hotmart → Ventas → filtro "Origen" ves qué canal vendió.

**2.2 Downsell que funcione en el móvil.** La ventana "¡Espera!" sale al mover el ratón fuera de la ventana: en el móvil no existe. Opciones: mostrarla al 70 % del scroll si no pulsó comprar, o ponerla como bloque fijo antes del pie ("¿Aún no? Empieza por el Checklist de 4,99 $"). Recomiendo el bloque fijo (sin ventanas que molesten).

**2.3 Escalera de productos.** Hoy la web solo vende Dominando la IA PRO (+ downsell). Cuando haya ventas, añadir al final "Siguiente paso de la manada" con Brújula IA. Una sola oferta por página hasta entonces.

**2.4 Revisión mensual** (primer lunes de cada mes): ventas por `src` en Hotmart, tasa clic → compra, píxel sin errores en Administrador de eventos, enlaces de ManyChat vivos (`06-manychat/manychat.py revisar --web`).

---

## 3. Textos nuevos, listos para pegar

### 3.1 Bienvenida (va arriba del todo, sustituye al titular actual)

> **Etiqueta:** Para la manada 🐺
>
> **Titular (H1):** Vende por internet con tu celular y la IA, aunque empieces de cero
>
> **Subtítulo:** ¡Hola familia! Soy Anderson. Colombiano en Valencia, hice mi primera venta online en 2020 y me tocó aprender a golpes. *Dominando la IA PRO* es el camino ordenado que me habría ahorrado años: qué vender, cómo hacerlo con la IA y cómo cobrar, paso a paso y desde el móvil.
>
> **Botón:** Quiero empezar · 24,99 USD
>
> **Debajo del botón:** Pago único · Acceso de por vida · 7 días de garantía de Hotmart · En España 26 € IVA incl.
>
> **Enlace secundario:** ¿Aún no? Llévate la guía gratis → (a `/regalos/guia/`)

### 3.2 Sustituto de "Arquitectura de Conversión" y de los 3 iconos

**Tres datos (en lugar de "Sistema 1 / ROI real"):**
- 📱 **Solo con el celular** · sin portátil ni herramientas de pago para empezar
- 🧭 **5 módulos y un plan de 90 días** · sabes qué hacer cada semana
- 🇨🇴🇪🇸 **Pensado para Colombia y España** · precios en pesos y euros, ejemplos reales

**Sección "Así trabaja la manada":**
> **Así trabaja la manada**
> Nadie caza solo. Por eso la guía no es un PDF para leer y olvidar:
> 1. **Aprendes a usar 3 IAs gratis** para escribir, diseñar y crear tu producto.
> 2. **Montas tu primera oferta** con el Framework CRAFT, aunque no tengas producto.
> 3. **La pones a vender** con el Método SIAA: contenido, mensajes y WhatsApp que trabajan por ti.
> 4. **No te quedas solo:** dudas por WhatsApp y contenido nuevo cada día en @lobosvisionariosia.

### 3.3 Escasez real (en lugar de los contadores)

Elige una y cúmplela:
- **Fecha real:** "Precio de lanzamiento hasta el 31 de diciembre de 2026. Desde el 1 de enero, 47 USD." (y ese día se sube en Hotmart).
- **Bono con fecha:** "Si entras antes del 31 de diciembre te regalo los 500 prompts." (Bono real que se quita después.)

Barra superior nueva: `🐺 Precio de lanzamiento hasta el 31 dic · 24,99 USD → [Quiero entrar]`

### 3.4 Conseguir testimonios reales (2 semanas)
1. Mensaje a quien ya compró (Hotmart → Ventas → compradores): *"¡Hola! Soy Anderson. ¿Me cuentas en 2 frases qué te sirvió de la guía? Si me dejas, lo pongo en la web con tu nombre y país. Te regalo el Checklist como gracias."*
2. En ManyChat, al día 7 de entregar un regalo: *"¿Probaste los prompts? Respóndeme con lo que conseguiste 🐺"*.
3. Capturas de esos mensajes (con permiso) valen más que texto.

---

## 4. Piezas técnicas

### 4.1 Píxel (en `<head>`, sustituye al actual; se activa solo tras aceptar cookies)
```html
<script>
function cargarPixel(){
  if (window.fbq) return;
  !function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?
  n.callMethod.apply(n,arguments):n.queue.push(arguments)};if(!f._fbq)f._fbq=n;
  n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;
  t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}
  (window,document,'script','https://connect.facebook.net/en_US/fbevents.js');
  fbq('init','PON_AQUI_TU_ID_REAL');
  fbq('track','PageView');
}
if (localStorage.getItem('lv_cookies')==='si') cargarPixel();
</script>
```

### 4.2 Banner de cookies (antes de `</body>`)
```html
<div id="lv-cookies" style="display:none;position:fixed;left:12px;right:12px;bottom:12px;z-index:9999;background:#121820;color:#fff;border:1px solid #1f2a36;border-radius:14px;padding:16px;font:14px/1.4 Montserrat,system-ui,sans-serif">
  Usamos cookies propias y de Meta para medir qué contenido te trae y mostrarte anuncios relevantes. Solo se activan si aceptas.
  <a href="/cookies/" style="color:#2EA8FF">Más info</a>
  <div style="display:flex;gap:8px;margin-top:10px">
    <button onclick="lvCookies('no')" style="flex:1;padding:10px;border-radius:10px;border:1px solid #2EA8FF;background:transparent;color:#fff">Rechazar</button>
    <button onclick="lvCookies('si')" style="flex:1;padding:10px;border-radius:10px;border:0;background:#2EA8FF;color:#0B0E10;font-weight:700">Aceptar</button>
  </div>
</div>
<script>
function lvCookies(v){localStorage.setItem('lv_cookies',v);document.getElementById('lv-cookies').style.display='none';if(v==='si')cargarPixel();}
if(!localStorage.getItem('lv_cookies'))document.getElementById('lv-cookies').style.display='block';
</script>
```
Y en el pie: `<a href="#" onclick="localStorage.removeItem('lv_cookies');location.reload()">Configurar cookies</a>`.

### 4.3 Pasar el `src` a Hotmart (en `script.js`)
```js
const src = new URLSearchParams(location.search).get('src');
if (src) document.querySelectorAll('a[href*="pay.hotmart.com"]').forEach(a => {
  const u = new URL(a.href); u.searchParams.set('src', src); a.href = u.toString();
});
```

### 4.4 Qué borrar de `script.js`
Los bloques `COUNTDOWN TIMER`, `SPOTS COUNTER` y `SOCIAL PROOF TOAST NOTIFICATIONS`, y en `downsell` el `Countdown de 10 minutos`. Quitar del HTML los elementos `#countdown-timer`, `#spots-count`, `#hero-spots`, `#toast-container` y la línea "personas viendo esta página".

### 4.5 Borradores legales (revisar con gestor o abogado; faltan tus datos)
**Aviso legal** (`/aviso-legal/`):
> Titular: [nombre completo] · NIF: [NIF/NIE] · Domicilio: [dirección], Valencia, España · Email: [email de contacto].
> Actividad: venta de formación digital sobre inteligencia artificial y negocio online. Los pagos los procesa Hotmart, que actúa como distribuidor y emite la factura.
> Los resultados que se mencionan dependen del trabajo de cada persona; no se garantizan ingresos.

**Privacidad** (`/privacidad/`): responsable (mismos datos), qué datos (nombre en el formulario de WhatsApp; datos de compra los trata Hotmart), finalidad (responder tu consulta), base (tu consentimiento), conservación (hasta que pidas borrarlos), derechos (acceso, rectificación, supresión… escribiendo a [email]; reclamación ante la AEPD).

**Cookies** (`/cookies/`): técnica propia `lv_cookies` (recuerda tu elección); Meta Pixel `_fbp` (publicidad, 90 días, solo si aceptas); cómo cambiar la elección (enlace del pie).

**Línea bajo el formulario de WhatsApp:**
> Al pulsar se abre WhatsApp con tu nombre. Lo usamos solo para responderte. [Privacidad](/privacidad/)

### 4.6 `robots.txt` y `sitemap.xml`
```
User-agent: *
Allow: /
Disallow: /downsell
Sitemap: https://lobosvisionarios.es/sitemap.xml
```
```xml
<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>https://lobosvisionarios.es/</loc></url>
  <url><loc>https://lobosvisionarios.es/aviso-legal/</loc></url>
  <url><loc>https://lobosvisionarios.es/privacidad/</loc></url>
  <url><loc>https://lobosvisionarios.es/cookies/</loc></url>
</urlset>
```
Y añadir `<meta name="robots" content="noindex">` en `/downsell`.

### 4.7 Título y descripción para Google y WhatsApp
- `<title>`: Dominando la IA PRO · Vende con tu celular + IA | Lobos Visionarios
- `description` y `og:description`: Guía paso a paso para vender por internet con tu celular y la inteligencia artificial, aunque empieces de cero. Para Colombia y España. Pago único, 7 días de garantía.

---

## 5. Lo que necesito de Anderson para hacerlo

1. **OK a la Fase 0** (o a los puntos que quieras).
2. **Dónde está el código de la web:** ¿un repositorio de GitHub conectado a Netlify, o se sube a mano a Netlify? Si es un repo, que lo añada al proyecto y preparo los cambios para revisar antes de publicar.
3. **ID del píxel de Meta** (Administrador de eventos).
4. **Datos para el aviso legal:** nombre, NIF/NIE, dirección y email de contacto (o el de la empresa si facturas como sociedad).
5. **Testimonios:** ¿los cuatro de la web son compradores reales con permiso?
6. **Escasez real:** ¿fecha límite del 31 dic con subida a 47 USD, o bono con fecha?

## 6. Registro de cambios
| Fecha | Cambio | Quién aprobó |
|---|---|---|
| 14 dic 2026 | Auditoría inicial | — |

---
Fuentes: [Guía de cookies de la AEPD](https://www.aepd.es/es/prensa-y-comunicacion/notas-de-prensa/aepd-actualiza-guia-cookies-para-adaptarla-a-nuevas-directrices-cepd) · [Prácticas comerciales desleales (EUR-Lex)](https://eur-lex.europa.eu/ES/legal-content/summary/unfair-commercial-practices.html) · [Guía Adigital sobre la Directiva Ómnibus](https://espacio.adigital.org/media/guia-sobre-la-transposicion-de-la-directiva-omnibus.pdf) · [Hotmart: origen de las ventas (src)](https://help.hotmart.com/es/article/216441797/-como-identificar-el-origen-de-mis-ventas-en-hotmart-) · [Hotmart: UTM](https://help.hotmart.com/es/article/360002403031)
