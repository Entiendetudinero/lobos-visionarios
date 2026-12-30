// Arranque y router por #hash. Cada pantalla es un módulo que exporta render(vista, ctx).
import { leer } from './almacen.js';
import { cargarContenido, sesion } from './api.js';
import * as biblioteca from './biblioteca.js';
import * as diagnostico from './diagnostico.js';
import * as entrada from './entrada.js';
import * as ruta from './ruta.js';
import * as mision from './mision.js';
import * as reto from './reto.js';
import * as premio from './premio.js';
import { fijarCalendario, premio as estadoPremio } from './progreso.js';
import { sincronizar } from './sync.js';

const vista = document.getElementById('vista');
const ctx = { contenido: null, ir };
let sincronizado = false;

// Las pantallas se añaden aquí a medida que se construyen.
const pantallas = { entrada, diagnostico, ruta, mision, reto, biblioteca, premio };

// Pantallas con la barra de pestañas abajo
const CON_PESTANAS = ['ruta', 'biblioteca', 'premio'];
const pestanas = document.getElementById('pestanas');

export function ir(ruta) {
  if (location.hash === `#${ruta}`) mostrar();
  else location.hash = ruta;
}

async function mostrar() {
  const [nombre, ...params] = location.hash.slice(1).split('/');

  if (!sesion()) return pintar('entrada', params);
  if (!ctx.contenido) ctx.contenido = await cargarContenido();
  if (!ctx.contenido) return pintar('entrada', params);
  fijarCalendario(ctx.contenido);
  if (!sincronizado) {
    sincronizado = true;
    await sincronizar();
  }

  const destino = !nombre || nombre === 'entrada' ? 'ruta' : nombre;
  // La primera vez, antes de la ruta, el diagnóstico
  pintar(destino === 'ruta' && !leer('diagnostico') ? 'diagnostico' : destino, params);
}

function pintar(nombre, params) {
  const pantalla = pantallas[nombre];
  vista.replaceChildren();
  pestanas.hidden = true;
  document.body.classList.remove('con-pestanas');
  if (!pantalla) {
    vista.innerHTML = `<div class="cargando"><img src="img/lobo-512.webp" alt="" width="120" height="124"></div>`;
    return;
  }
  pantalla.render(vista, { ...ctx, params });
  const conPestanas = CON_PESTANAS.includes(nombre);
  pestanas.hidden = !conPestanas;
  document.body.classList.toggle('con-pestanas', conPestanas);
  pestanas.querySelectorAll('a').forEach((a) => a.classList.toggle('activa', a.hash === `#${nombre}`));
  pestanas.querySelector('.pestana-premio').classList.toggle('cerrada', estadoPremio().bloqueado);
  window.scrollTo(0, 0);
}

addEventListener('hashchange', mostrar);
mostrar();

if ('serviceWorker' in navigator) {
  navigator.serviceWorker.register('sw.js').catch(() => {});
}
