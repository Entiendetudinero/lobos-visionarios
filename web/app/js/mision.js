// Pantalla 4 · Misión: vídeo vertical arriba y, debajo, tarjetas que se deslizan como historias:
// Ejemplo real → Prompt → Hazlo ahora → Reto. Marcar el reto desbloquea la misión siguiente.
import { crearPrompt } from './prompt.js';
import { hecha, marcarHecha, marcarPaso, pasosHechos, situacion } from './progreso.js';
import { preparar } from './sonido.js';
import { esc } from './util.js';

export function render(vista, { contenido, params, ir }) {
  const dia = Number(params[0]);
  const mision = contenido.misiones.find((m) => m.dia === dia);
  if (!mision || situacion(dia) === 'bloqueada') return ir('ruta');

  const tarjetas = [
    { id: 'ejemplo', nombre: 'Ejemplo real' },
    ...(mision.prompts?.length ? [{ id: 'prompt', nombre: mision.prompts.length > 1 ? 'Prompts' : 'Prompt' }] : []),
    { id: 'pasos', nombre: 'Hazlo ahora' },
    { id: 'reto', nombre: 'Reto' },
  ];

  vista.innerHTML = `
    <header class="mision-cabecera">
      <button class="volver" type="button" aria-label="Volver a la ruta">‹</button>
      <div><small>Misión ${dia} · ${mision.minutos} min</small><h1>${esc(mision.titulo)}</h1></div>
    </header>

    <div class="mision-video">
      <video playsinline controls preload="metadata" poster="img/lobo-512.webp"><source src="${esc(mision.video)}" type="video/mp4"></video>
      <div class="mision-video-pronto" hidden><img src="img/lobo-512.webp" alt="" width="96" height="99"><p>El vídeo de esta misión llega muy pronto.<br>Mientras, aquí tienes lo que cuenta.</p></div>
    </div>
    ${mision.guion?.length ? `<details class="mision-guion"><summary>Lo que dice el vídeo</summary>${mision.guion.map((l) => `<p>${esc(l)}</p>`).join('')}</details>` : ''}

    <nav class="tarjetas-nav" aria-label="Partes de la misión">
      ${tarjetas.map((t, i) => `<button type="button" data-i="${i}">${t.nombre}</button>`).join('')}
    </nav>
    <div class="tarjetas">
      ${tarjetas.map((t) => `<section class="tarjeta" data-id="${t.id}"></section>`).join('')}
    </div>`;

  vista.querySelector('.volver').addEventListener('click', () => ir('ruta'));

  // Vídeo bajo demanda; si aún no existe, se muestra el aviso y el guion abierto
  const video = vista.querySelector('video');
  const fuente = video.querySelector('source');
  const sinVideo = () => {
    video.hidden = true;
    video.parentElement.classList.add('sin-video');
    vista.querySelector('.mision-video-pronto').hidden = false;
    vista.querySelector('.mision-guion')?.setAttribute('open', '');
  };
  // El aviso solo sale si el archivo de verdad no existe (404). Un error suelto de reproducción
  // (Safari a veces lo lanza al cargar los metadatos) no esconde el vídeo.
  const comprobar = () => fetch(fuente.src, { method: 'HEAD' }).then((r) => r.status === 404 && sinVideo()).catch(() => {});
  fuente.addEventListener('error', comprobar);
  comprobar();

  const t = (id) => vista.querySelector(`.tarjeta[data-id="${id}"]`);

  // Ejemplo real
  t('ejemplo').innerHTML = `
    <h2>Cómo lo hicimos en Lobos</h2>
    <p>${esc(mision.ejemplo?.texto)}</p>
    ${mision.ejemplo?.imagen ? `<img src="${esc(mision.ejemplo.imagen)}" alt="Captura del ejemplo real" loading="lazy" onerror="this.remove()">` : ''}`;

  // Prompts
  if (t('prompt')) {
    t('prompt').innerHTML = `<h2>${mision.prompts.length > 1 ? 'Tus prompts' : 'Tu prompt'}</h2>`;
    mision.prompts.forEach((p) => t('prompt').append(crearPrompt(p)));
  }

  // Hazlo ahora
  const marcados = new Set(pasosHechos(dia));
  t('pasos').innerHTML = `
    <h2>Hazlo ahora</h2>
    <ul class="pasos">
      ${mision.pasos.map((p, i) => `
        <li><label><input type="checkbox" data-i="${i}" ${marcados.has(i) ? 'checked' : ''}><span>${esc(p)}</span></label></li>`).join('')}
    </ul>`;
  t('pasos').addEventListener('change', (e) => {
    if (e.target.dataset.i !== undefined) marcarPaso(dia, Number(e.target.dataset.i), e.target.checked);
  });

  // Reto
  const yaHecho = hecha(dia);
  t('reto').innerHTML = `
    <h2>🐺 Reto de cierre</h2>
    <p class="reto-texto">${esc(mision.reto)}</p>
    ${yaHecho
      ? '<p class="reto-hecho">✓ Reto completado</p><button class="boton secundario" type="button" data-accion="ruta">Volver a la ruta</button>'
      : '<button class="boton" type="button" data-accion="hecho">¡Reto hecho!</button><small class="reto-nota">Al marcarlo se abre la misión siguiente.</small>'}`;
  t('reto').addEventListener('click', (e) => {
    const accion = e.target.dataset.accion;
    if (accion === 'ruta') ir('ruta');
    if (accion === 'hecho') {
      preparar();
      marcarHecha(dia);
      ir(`reto/${dia}`);
    }
  });

  // Carrusel: las pestañas siguen al deslizar y llevan a cada tarjeta al tocarlas.
  // Al cambiar de tarjeta, si la página está más abajo, sube al principio de la nueva.
  const carril = vista.querySelector('.tarjetas');
  const nav = vista.querySelector('.tarjetas-nav');
  const botones = [...nav.querySelectorAll('button')];
  let actual = 0;
  const activar = (i) => {
    botones.forEach((b, j) => b.classList.toggle('activa', i === j));
    if (i !== actual && scrollY > carril.offsetTop - nav.offsetHeight) {
      scrollTo({ top: carril.offsetTop - nav.offsetHeight, behavior: 'smooth' });
    }
    actual = i;
  };
  botones.forEach((b, i) =>
    b.addEventListener('click', () => carril.scrollTo({ left: carril.children[i].offsetLeft - carril.offsetLeft, behavior: 'smooth' })),
  );
  carril.addEventListener('scroll', () => activar(Math.round(carril.scrollLeft / (carril.children[0].offsetWidth + 12))), { passive: true });
  activar(0);
}
