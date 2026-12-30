// Pestaña «Día 8»: el premio por terminar la ruta. Cerrada hasta el octavo día desde la compra
// (lo decide el servidor: antes solo llegan el título y cuándo se abre). Dentro: el grupo privado
// de la manada y la masterclass «Crea tu micro app paso a paso».
import { cuando } from './progreso.js';
import { crearPrompt } from './prompt.js';
import { esc } from './util.js';

const CANDADO = '<svg viewBox="0 0 24 24" width="40" height="40" aria-hidden="true"><path fill="currentColor" d="M12 2a5 5 0 0 0-5 5v3H6a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-8a2 2 0 0 0-2-2h-1V7a5 5 0 0 0-5-5Zm-3 8V7a3 3 0 1 1 6 0v3H9Z"/></svg>';

export function render(vista, { contenido }) {
  const p = contenido.dia8;
  if (!p) {
    vista.innerHTML = '<section class="premio"><h1>Día 8</h1><p>Muy pronto.</p></section>';
    return;
  }

  if (p.bloqueada) {
    vista.innerHTML = `
      <section class="premio premio-cerrado">
        <div class="premio-candado">${CANDADO}</div>
        <small>Se abre ${esc(cuando(p.abre))}</small>
        <h1>${esc(p.titulo)}</h1>
        <p>${esc(p.bloqueado)}</p>
        <p class="premio-nota">Mientras, sigue tu ruta: una misión cada día. 🐺</p>
      </section>`;
    return;
  }

  const g = p.grupo || {};
  const m = p.masterclass || {};
  // Uno o varios vídeos: «video» (uno) o «videos» [{ titulo, url }]
  const videos = m.videos?.length ? m.videos.filter((v) => v.url) : m.video ? [{ url: m.video }] : [];
  vista.innerHTML = `
    <section class="premio">
      <img src="img/lobo-512.webp" alt="" width="120" height="124">
      <small>🎁 Tu premio</small>
      <h1>${esc(p.titulo)}</h1>
      <p>${esc(p.texto)}</p>

      <article class="premio-tarjeta">
        <h2>🎬 ${esc(m.titulo)}</h2>
        <p>${esc(m.texto)}</p>
        ${videos.length
          ? videos.map((v, i) => `
            ${videos.length > 1 ? `<h3>${i + 1}. ${esc(v.titulo || `Parte ${i + 1}`)}</h3>` : ''}
            <div class="mision-video"><video playsinline controls preload="metadata" poster="img/lobo-512.webp" src="${esc(v.url)}"></video></div>`).join('')
          : '<p class="premio-pronto">La masterclass se está grabando. Aparecerá aquí muy pronto.</p>'}
        ${m.prompts?.length ? '<h3>Los prompts de la clase</h3><div class="premio-prompts"></div>' : ''}
        ${m.reto ? `<p class="premio-reto">🐺 <b>Reto:</b> ${esc(m.reto)}</p>` : ''}
      </article>

      <article class="premio-tarjeta">
        <h2>🐺 ${esc(g.titulo)}</h2>
        <p>${esc(g.texto)}</p>
        ${g.url
          ? `<a class="boton" href="${esc(g.url)}" target="_blank" rel="noopener">Entrar al grupo</a>`
          : '<p class="premio-pronto">El enlace del grupo llega muy pronto.</p>'}
      </article>
    </section>`;
  const caja = vista.querySelector('.premio-prompts');
  m.prompts?.forEach((pr) => caja.append(crearPrompt(pr)));
}
