// Lobos Visionarios · landing v2 (25 dic 2026)
var LV_PRECIO = 14.99;
var LV_PRODUCTO = 'Domina la IA PRO: Edición Lobo';

function lvTrack(evento, datos) {
    if (typeof fbq !== 'undefined') fbq('track', evento, datos || {});
}

// Clic en cualquier botón de compra → InitiateCheckout
function trackPurchaseClick() {
    lvTrack('InitiateCheckout', { content_name: LV_PRODUCTO, value: LV_PRECIO, currency: 'USD' });
}
document.querySelectorAll('[data-compra]').forEach(function (a) {
    a.addEventListener('click', trackPurchaseClick);
});

// Menú móvil
var hamb = document.getElementById('hamb');
var menu = document.getElementById('menu');
if (hamb && menu) {
    hamb.addEventListener('click', function () {
        var abierto = menu.classList.toggle('abierto');
        hamb.classList.toggle('abierto', abierto);
        hamb.setAttribute('aria-expanded', abierto);
    });
    menu.querySelectorAll('a').forEach(function (a) {
        a.addEventListener('click', function () {
            menu.classList.remove('abierto');
            hamb.classList.remove('abierto');
            hamb.setAttribute('aria-expanded', 'false');
        });
    });
}

// Navegación sólida, barra móvil
var nav = document.getElementById('nav');
var barra = document.getElementById('barra');
var oferta = document.getElementById('cta');
function alDesplazar() {
    var y = window.scrollY;
    nav.classList.toggle('solida', y > 40);
    if (barra) {
        var r = oferta ? oferta.getBoundingClientRect() : null;
        var enOferta = r && r.top < window.innerHeight && r.bottom > 0;
        barra.classList.toggle('ver', y > window.innerHeight * 0.8 && !enOferta);
    }
}
window.addEventListener('scroll', alDesplazar, { passive: true });
alDesplazar();

// Aparición suave al hacer scroll
if ('IntersectionObserver' in window) {
    var obs = new IntersectionObserver(function (entradas) {
        entradas.forEach(function (e) {
            if (e.isIntersecting) { e.target.classList.add('ok'); obs.unobserve(e.target); }
        });
    }, { threshold: 0.12 });
    document.querySelectorAll('.sec h2, .tarjeta, .mision, .linea li, .col, .caja, .frase, .tira').forEach(function (el) {
        el.classList.add('rev');
        obs.observe(el);
    });
}

// Llega a la oferta → ViewContent (una vez)
if (oferta && 'IntersectionObserver' in window) {
    var obsOferta = new IntersectionObserver(function (entradas) {
        if (entradas[0].isIntersecting) {
            lvTrack('ViewContent', { content_name: LV_PRODUCTO, value: LV_PRECIO, currency: 'USD' });
            obsOferta.disconnect();
        }
    }, { threshold: 0.4 });
    obsOferta.observe(oferta);
}

// Ventana de salida (downsell): ratón sale por arriba en escritorio,
// o en móvil cuando alguien vuelve rápido hacia arriba tras leer la oferta.
var modal = document.getElementById('exit-modal');
var modalVisto = false;
try { modalVisto = sessionStorage.getItem('lv_modal') === '1'; } catch (e) {}
function abrirModal() {
    if (modalVisto || !modal) return;
    modalVisto = true;
    try { sessionStorage.setItem('lv_modal', '1'); } catch (e) {}
    modal.hidden = false;
}
function cerrarModal() { if (modal) modal.hidden = true; }
document.addEventListener('mouseleave', function (e) { if (e.clientY < 0) abrirModal(); });
if (modal) {
    modal.querySelector('.cerrar').addEventListener('click', cerrarModal);
    modal.addEventListener('click', function (e) { if (e.target === modal) cerrarModal(); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') cerrarModal(); });
}
var vioOferta = false, ultY = 0, ultT = 0;
window.addEventListener('scroll', function () {
    if (oferta && oferta.getBoundingClientRect().top < window.innerHeight * 0.5) vioOferta = true;
    var y = window.scrollY, t = Date.now();
    if (vioOferta && window.matchMedia('(max-width:900px)').matches && ultT && (ultY - y) > 900 && (t - ultT) < 600) abrirModal();
    if (t - ultT > 300) { ultY = y; ultT = t; }
}, { passive: true });

// WhatsApp
var waForm = document.getElementById('wa-form');
if (waForm) {
    waForm.addEventListener('submit', function (e) {
        e.preventDefault();
        var nombre = document.getElementById('wa-name').value.trim();
        var msg = encodeURIComponent('Hola Anderson, soy ' + nombre + '. Quiero saber más sobre ' + LV_PRODUCTO);
        lvTrack('Lead', { content_name: 'WhatsApp' });
        window.open('https://wa.me/34614882187?text=' + msg, '_blank');
    });
}

// Avatar en movimiento (WebM con transparencia). Safari/iOS no muestra la
// transparencia del VP9, así que allí se queda la imagen fija.
(function () {
    var img = document.querySelector('.hero-av .av');
    if (!img) return;
    var ua = navigator.userAgent;
    var webkitApple = /iPhone|iPad|iPod/.test(ua) || (/Safari/.test(ua) && !/Chrome|Chromium|Edg|OPR|Firefox/.test(ua));
    var v = document.createElement('video');
    if (webkitApple || !v.canPlayType('video/webm; codecs="vp9"')) return;
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    if (navigator.connection && navigator.connection.saveData) return;
    v.muted = true; v.loop = true; v.autoplay = true; v.playsInline = true;
    v.setAttribute('muted', ''); v.setAttribute('playsinline', '');
    v.poster = img.currentSrc || img.src;
    v.className = img.className;
    v.width = 720; v.height = 880;
    v.setAttribute('aria-label', img.alt);
    v.src = '/assets/v2/anderson-saluda-busto.webm';
    v.addEventListener('playing', function () { img.replaceWith(v); }, { once: true });
    v.style.position = 'absolute'; v.style.opacity = '0';
    img.parentNode.appendChild(v);
    v.play().catch(function () {});
    v.addEventListener('playing', function () { v.style.position = ''; v.style.opacity = ''; }, { once: true });
})();
