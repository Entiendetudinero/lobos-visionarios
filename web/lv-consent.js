/* ===== Lobos Visionarios · cookies + píxel de Meta =====
   1) Pega aquí el ID de tu píxel (Administrador de eventos de Meta → Orígenes de datos).
      Mientras esté vacío, no se carga nada de Meta.                                    */
var LV_PIXEL_ID = '1476124277386924';

/* 2) El píxel solo se carga si la persona pulsa "Aceptar" (exigencia de la AEPD).    */
function cargarPixel() {
  if (!LV_PIXEL_ID || window.fbq) return;
  !function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?
  n.callMethod.apply(n,arguments):n.queue.push(arguments)};if(!f._fbq)f._fbq=n;
  n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;
  t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}
  (window,document,'script','https://connect.facebook.net/en_US/fbevents.js');
  fbq('init', LV_PIXEL_ID);
  fbq('track', 'PageView');
}

function lvCookies(valor) {
  try { localStorage.setItem('lv_cookies', valor); } catch (e) {}
  var b = document.getElementById('lv-cookies');
  if (b) b.remove();
  if (valor === 'si') cargarPixel();
}

function lvConfigurarCookies() {
  try { localStorage.removeItem('lv_cookies'); } catch (e) {}
  location.reload();
}

(function () {
  var eleccion = null;
  try { eleccion = localStorage.getItem('lv_cookies'); } catch (e) {}
  if (eleccion === 'si') { cargarPixel(); return; }
  if (eleccion === 'no') return;

  function mostrar() {
    var d = document.createElement('div');
    d.id = 'lv-cookies';
    d.setAttribute('role', 'dialog');
    d.setAttribute('aria-label', 'Aviso de cookies');
    d.style.cssText = 'position:fixed;left:12px;right:12px;bottom:12px;z-index:99999;max-width:560px;margin:0 auto;background:#121820;color:#fff;border:1px solid #1f2a36;border-radius:14px;padding:16px;font:14px/1.45 Inter,system-ui,sans-serif;box-shadow:0 10px 40px rgba(0,0,0,.5)';
    d.innerHTML =
      'Usamos cookies propias y de Meta para saber qué contenido te trajo aquí y mostrarte anuncios relevantes. Solo se activan si aceptas. ' +
      '<a href="/cookies/" style="color:#2EA8FF">Más información</a>' +
      '<div style="display:flex;gap:8px;margin-top:12px">' +
      '<button type="button" onclick="lvCookies(\'no\')" style="flex:1;padding:11px;border-radius:10px;border:1px solid #2EA8FF;background:transparent;color:#fff;font-weight:600;cursor:pointer">Rechazar</button>' +
      '<button type="button" onclick="lvCookies(\'si\')" style="flex:1;padding:11px;border-radius:10px;border:0;background:#2EA8FF;color:#0B0E10;font-weight:700;cursor:pointer">Aceptar</button>' +
      '</div>';
    document.body.appendChild(d);
  }
  if (document.body) mostrar(); else document.addEventListener('DOMContentLoaded', mostrar);
})();

/* 3) Origen de la visita (enlaces cortos /ig, /fb, /guia… → ?src=…).
      Se guarda para los botones de Hotmart y se quita de la barra de direcciones,
      así la persona solo ve lobosvisionarios.es.                                     */
(function () {
  var params = new URLSearchParams(location.search);
  var src = params.get('src');
  try {
    if (src) sessionStorage.setItem('lv_src', src); else src = sessionStorage.getItem('lv_src');
  } catch (e) {}
  if (params.has('src') && window.history && history.replaceState) {
    params.delete('src');
    var q = params.toString();
    history.replaceState(null, '', location.pathname + (q ? '?' + q : '') + location.hash);
  }
  if (!src) return;
  document.addEventListener('DOMContentLoaded', function () {
    document.querySelectorAll('a[href*="pay.hotmart.com"]').forEach(function (a) {
      var u = new URL(a.href); u.searchParams.set('src', src); a.href = u.toString();
    });
  });
})();

/* 4) Contador propio: visitas, si se llega a ver la oferta y clics en comprar, por página y origen.
      Solo suma en nuestro servidor. No usa cookies, no guarda la IP y no identifica a nadie.
      Para no contar nuestras propias visitas en un móvil u ordenador: abrir una vez lobosvisionarios.es/?yo=1 */
(function () {
  if (!/^(www\.)?lobosvisionarios\.es$/.test(location.hostname) || navigator.webdriver) return;
  try {
    if (new URLSearchParams(location.search).get('yo') === '1') localStorage.setItem('lv_yo', '1');
    if (localStorage.getItem('lv_yo')) return;
  } catch (e) {}
  if (location.pathname.indexOf('/app') === 0) return;
  var origen = 'directo', hechos = {};
  try { origen = sessionStorage.getItem('lv_src') || origen; } catch (e) {}
  function contar(paso) {
    if (hechos[paso]) return;
    hechos[paso] = 1;
    try { navigator.sendBeacon('/api/embudo', JSON.stringify({ e: paso, p: location.pathname, s: origen })); } catch (e) {}
  }
  contar('visita');
  // Los robots (por ejemplo, los que revisan los anuncios) abren la página pero no la tocan
  ['touchstart', 'wheel', 'pointerdown', 'keydown'].forEach(function (t) {
    addEventListener(t, function () { contar('persona'); }, { passive: true, capture: true, once: true });
  });
  document.addEventListener('click', function (ev) {
    if (ev.target.closest && ev.target.closest('a[href*="pay.hotmart.com"]')) contar('comprar');
  }, true);
  document.addEventListener('DOMContentLoaded', function () {
    var oferta = document.querySelector('#cta a[href*="pay.hotmart.com"]');
    if (!oferta || !window.IntersectionObserver) return;
    new IntersectionObserver(function (vistos, obs) {
      if (vistos.some(function (v) { return v.isIntersecting; })) { contar('oferta'); obs.disconnect(); }
    }).observe(oferta);
  });
})();
