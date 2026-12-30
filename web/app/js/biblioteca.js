// Pantalla 7 · Biblioteca: todos los prompts del curso (con su misión) y los bonos, con buscador.
import { crearPrompt } from './prompt.js';
import { esc } from './util.js';

const sinAcentos = (t) => t.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();

export function render(vista, { contenido }) {
  const prompts = contenido.misiones.flatMap((m) =>
    (m.prompts || []).map((p) => ({ ...p, mision: m, busca: sinAcentos(`${p.titulo} ${p.texto} ${m.titulo}`) })),
  );
  const bonos = contenido.bonos || [];

  vista.innerHTML = `
    <header class="biblio-cabecera">
      <h1>Biblioteca</h1>
      <p>${prompts.length} prompts listos para copiar y tus bonos.${contenido.misiones.some((m) => m.bloqueada) ? ' Cada día se suman los de tu misión nueva.' : ''}</p>
      <input class="biblio-buscar" type="search" placeholder="Buscar: oferta, reel, bio…" aria-label="Buscar en la biblioteca">
    </header>
    <section>
      <h2 class="biblio-seccion">Prompts</h2>
      <div class="biblio-prompts"></div>
      <p class="biblio-vacio" hidden>No hay nada con esa búsqueda. Prueba con otra palabra.</p>
    </section>
    ${bonos.length ? `<section>
      <h2 class="biblio-seccion">Bonos</h2>
      <div class="biblio-bonos">
        ${bonos.map((b) => b.url
          ? `<a class="bono" href="${esc(b.url)}" target="_blank" rel="noopener"><b>${esc(b.titulo)}</b><span>${esc(b.texto)}</span><i>Abrir ›</i></a>`
          : `<div class="bono pronto"><b>${esc(b.titulo)}</b><span>${esc(b.texto)}</span><i>Muy pronto</i></div>`).join('')}
      </div>
    </section>` : ''}`;

  const lista = vista.querySelector('.biblio-prompts');
  const vacio = vista.querySelector('.biblio-vacio');

  // Cada prompt va plegado; se monta al abrirlo para no cargar todos los campos de golpe
  const items = prompts.map((p) => {
    const item = document.createElement('details');
    item.className = 'biblio-item';
    item.innerHTML = `<summary><small>Misión ${p.mision.dia} · ${esc(p.mision.titulo)}</small><b>${esc(p.titulo)}</b></summary>`;
    item.addEventListener('toggle', () => {
      if (item.open && !item.querySelector('.prompt')) item.append(crearPrompt(p));
    });
    lista.append(item);
    return { item, busca: p.busca };
  });

  vista.querySelector('.biblio-buscar').addEventListener('input', (e) => {
    const q = sinAcentos(e.target.value.trim());
    let visibles = 0;
    items.forEach(({ item, busca }) => {
      const ver = !q || q.split(/\s+/).every((palabra) => busca.includes(palabra));
      item.hidden = !ver;
      visibles += ver;
    });
    vacio.hidden = visibles > 0;
  });
}
