// Guía de primera vez y ayuda para instalar la app.
// · Si se abre dentro de Instagram, Facebook o TikTok, explica cómo salir a Safari o Chrome.
// · Si se abre en el navegador, explica cómo ponerla en la pantalla de inicio (iPhone y Android).
// · «Cómo funciona»: 4 pasos que salen la primera vez que se ve la ruta y con el botón ? de la ruta.
import { guardar, leer } from './almacen.js';

const URL_APP = 'https://lobosvisionarios.es/app/';
const ua = navigator.userAgent || '';

export const esIOS = /iPhone|iPad|iPod/i.test(ua) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
export const esAndroid = /Android/i.test(ua);

// Navegador interno de una red social (no deja instalar la app)
export function navegadorInterno() {
  if (/Instagram/i.test(ua)) return 'Instagram';
  if (/FBAN|FBAV|FB_IAB|FBIOS/i.test(ua)) return 'Facebook';
  if (/musical_ly|TikTok|Bytedance/i.test(ua)) return 'TikTok';
  return null;
}

export const instalada = () =>
  window.matchMedia?.('(display-mode: standalone)').matches || navigator.standalone === true;

// Android/Chrome avisa cuando la app se puede instalar: guardamos el aviso para el botón «Instalar»
let avisoInstalar = null;
addEventListener('beforeinstallprompt', (e) => {
  e.preventDefault();
  avisoInstalar = e;
  document.querySelectorAll('[data-instalar-directo]').forEach((b) => (b.hidden = false));
});

async function copiarEnlace(boton) {
  try {
    await navigator.clipboard.writeText(URL_APP);
    boton.textContent = '✓ Enlace copiado';
  } catch {
    boton.textContent = URL_APP;
  }
}

// Tarjeta con los pasos según dónde esté abierta. Devuelve '' si ya está instalada.
export function tarjetaInstalar({ cerrable = false } = {}) {
  if (instalada()) return '';
  const red = navegadorInterno();

  if (red) {
    const pasos = esAndroid
      ? `<li>Toca los <b>tres puntos ⋮</b> de arriba a la derecha.</li><li>Elige <b>«Abrir en Chrome»</b> (o «Abrir en el navegador»).</li>`
      : `<li>Toca los <b>tres puntos •••</b> de arriba a la derecha.</li><li>Elige <b>«Abrir en el navegador externo»</b> (o «Abrir en Safari»).</li>`;
    const abrir = esAndroid
      ? `<a class="boton" href="intent://lobosvisionarios.es/app/#Intent;scheme=https;package=com.android.chrome;end">Abrir en Chrome</a>`
      : esIOS
        ? `<a class="boton" href="x-safari-https://lobosvisionarios.es/app/">Abrir en Safari</a>`
        : '';
    return `
      <aside class="guia-instalar aviso-red">
        <strong>📲 Estás dentro de ${red}</strong>
        <p>Desde aquí la app no se puede instalar. Ábrela en ${esAndroid ? 'Chrome' : 'Safari'} y ponla en tu pantalla de inicio:</p>
        <ol>${pasos}</ol>
        ${abrir}
        <button class="boton secundario" type="button" data-copiar>Copiar enlace de la app</button>
        <small>Si no ves la opción, copia el enlace y pégalo en ${esAndroid ? 'Chrome' : 'Safari'}.</small>
      </aside>`;
  }

  const pasos = esIOS
    ? `<li>Toca <b>Compartir</b> <span aria-hidden="true">⬆︎</span> (abajo en Safari).</li><li>Baja y elige <b>«Añadir a pantalla de inicio»</b>.</li><li>Toca <b>Añadir</b>. Ya tienes el lobo entre tus apps.</li>`
    : `<li>Toca el menú <b>⋮</b> de Chrome (arriba a la derecha).</li><li>Elige <b>«Instalar app»</b> o <b>«Añadir a pantalla de inicio»</b>.</li><li>Confirma. Ya tienes el lobo entre tus apps.</li>`;
  return `
    <aside class="guia-instalar">
      ${cerrable ? '<button class="guia-cerrar" type="button" aria-label="Cerrar" data-cerrar>×</button>' : ''}
      <strong>📲 Ponla en tu pantalla de inicio</strong>
      <ol>${pasos}</ol>
      <button class="boton" type="button" data-instalar-directo ${avisoInstalar ? '' : 'hidden'}>Instalar app</button>
      <small>Al abrirla desde el icono, entra con tu email una vez más. Tu avance se guarda con tu email y te espera ahí.</small>
    </aside>`;
}

// Conecta los botones de una tarjeta ya pintada dentro de `raiz`
export function activarTarjeta(raiz) {
  const tarjeta = raiz.querySelector('.guia-instalar');
  if (!tarjeta) return;
  tarjeta.querySelector('[data-copiar]')?.addEventListener('click', (e) => copiarEnlace(e.currentTarget));
  tarjeta.querySelector('[data-cerrar]')?.addEventListener('click', () => {
    guardar('instalar-cerrado', Date.now());
    tarjeta.remove();
  });
  tarjeta.querySelector('[data-instalar-directo]')?.addEventListener('click', async () => {
    if (!avisoInstalar) return;
    avisoInstalar.prompt();
    await avisoInstalar.userChoice.catch(() => {});
    avisoInstalar = null;
    tarjeta.remove();
  });
}

// En la ruta: la tarjeta sale hasta que la cierran (dentro de Instagram sale siempre)
export const mostrarEnRuta = () => !instalada() && (navegadorInterno() || !leer('instalar-cerrado'));

const PASOS = [
  { icono: '🐺', titulo: 'Esta es tu ruta', texto: 'Cada parada es una misión de unos 15 minutos. La que late con el lobo es la de hoy. Tócala para entrar.' },
  { icono: '▶️', titulo: 'Dentro de cada misión', texto: 'Mira el vídeo de 1 minuto. Debajo, desliza las tarjetas: Ejemplo real → Prompt (cópialo y pégalo en ChatGPT) → Hazlo ahora → Reto.' },
  { icono: '✅', titulo: 'Una misión cada día', texto: 'Cuando hagas el reto, toca «¡Reto hecho!» y la misión queda en azul. Cada día se abre una nueva: así te da tiempo a ponerla en práctica. Hazlas seguidas y sube tu racha 🔥.' },
  { icono: '🎁', titulo: 'Tu premio del día 8', texto: 'Al octavo día se abre la pestaña «Día 8»: tu entrada al grupo privado de la manada y la masterclass para crear tu propia micro app paso a paso.' },
  { icono: '📚', titulo: 'Todo a mano', texto: 'En «Biblioteca», abajo, tienes todos los prompts del curso y tus bonos. Si te atascas, escríbenos por Instagram @lobosvisionariosia.' },
];

export const guiaVista = () => Boolean(leer('guia-vista'));

export function abrirGuia() {
  let i = 0;
  const capa = document.createElement('div');
  capa.className = 'guia-capa';
  capa.setAttribute('role', 'dialog');
  capa.setAttribute('aria-modal', 'true');
  capa.setAttribute('aria-label', 'Cómo funciona la app');

  const cerrar = () => {
    guardar('guia-vista', Date.now());
    capa.remove();
    removeEventListener('hashchange', cerrar);
  };
  // Si se cambia de pantalla (atrás del móvil, enlace), la guía no se queda encima
  addEventListener('hashchange', cerrar);

  const pintar = () => {
    const p = PASOS[i];
    const ultimo = i === PASOS.length - 1;
    capa.innerHTML = `
      <div class="guia-caja">
        <button class="guia-cerrar" type="button" aria-label="Cerrar" data-cerrar>×</button>
        <div class="guia-icono" aria-hidden="true">${p.icono}</div>
        <small>Cómo funciona · ${i + 1} de ${PASOS.length}</small>
        <h2>${p.titulo}</h2>
        <p>${p.texto}</p>
        <div class="guia-puntos" aria-hidden="true">${PASOS.map((_, j) => `<span class="${j === i ? 'actual' : ''}"></span>`).join('')}</div>
        <div class="guia-botones">
          ${i > 0 ? '<button class="boton secundario" type="button" data-atras>Atrás</button>' : ''}
          <button class="boton" type="button" data-sigue>${ultimo ? '¡Vamos!' : 'Siguiente'}</button>
        </div>
      </div>`;
    capa.querySelector('[data-cerrar]').addEventListener('click', cerrar);
    capa.querySelector('[data-atras]')?.addEventListener('click', () => { i--; pintar(); });
    capa.querySelector('[data-sigue]').addEventListener('click', () => (ultimo ? cerrar() : (i++, pintar())));
  };

  pintar();
  document.body.append(capa);
  capa.querySelector('[data-sigue]').focus();
}
