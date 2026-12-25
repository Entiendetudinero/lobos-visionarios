// Pantalla 2 · Diagnóstico (solo la primera vez): 5 preguntas con botones grandes y el resultado
// Lobo Cachorro / Explorador / Cazador con su misión clave. Preguntas y resultados vienen de misiones.json.
import { guardar } from './almacen.js';
import { esc } from './util.js';

export function render(vista, { contenido, ir }) {
  const { titulo, intro, preguntas, resultados } = contenido.diagnostico;
  const respuestas = [];

  const portada = () => {
    vista.innerHTML = `
      <section class="diag diag-portada">
        <img src="img/lobo-512.webp" alt="" width="150" height="155">
        <h1>${esc(titulo)}</h1>
        <p>${esc(intro)}</p>
        <button class="boton" type="button">Empezar</button>
      </section>`;
    vista.querySelector('button').addEventListener('click', () => pregunta(0));
  };

  const pregunta = (i) => {
    const p = preguntas[i];
    vista.innerHTML = `
      <section class="diag">
        <div class="diag-puntos" aria-label="Pregunta ${i + 1} de ${preguntas.length}">
          ${preguntas.map((_, j) => `<span class="${j < i ? 'hecho' : j === i ? 'actual' : ''}"></span>`).join('')}
        </div>
        ${i > 0 ? '<button class="diag-atras" type="button">‹ Atrás</button>' : ''}
        <small>Pregunta ${i + 1} de ${preguntas.length}</small>
        <h2>${esc(p.texto)}</h2>
        <div class="diag-opciones">
          ${p.opciones.map((o, j) => `<button class="boton secundario" type="button" data-j="${j}">${esc(o.texto)}</button>`).join('')}
        </div>
      </section>`;
    vista.querySelector('.diag-atras')?.addEventListener('click', () => pregunta(i - 1));
    vista.querySelector('.diag-opciones').addEventListener('click', (e) => {
      const j = e.target.closest('[data-j]')?.dataset.j;
      if (j === undefined) return;
      respuestas[i] = p.opciones[j].puntos;
      e.target.classList.add('elegida');
      setTimeout(() => (i + 1 < preguntas.length ? pregunta(i + 1) : resultado()), 220);
    });
  };

  const resultado = () => {
    const puntos = respuestas.reduce((a, b) => a + b, 0);
    const r = resultados.find((x) => puntos >= x.min && puntos <= x.max) || resultados[0];
    guardar('diagnostico', { nivel: r.nivel, puntos, mision_clave: r.mision_clave, fecha: Date.now() });
    vista.innerHTML = `
      <section class="diag diag-resultado">
        <img src="img/lobo-512.webp" alt="" width="170" height="176">
        <small>Tu punto de partida</small>
        <h1>Eres ${esc(r.nivel)}</h1>
        <p>${esc(r.texto)}</p>
        <p class="diag-clave">⭐ Tu misión clave: la <b>${r.mision_clave}</b>. La verás marcada en tu ruta.</p>
        <button class="boton" type="button">Ver mi ruta</button>
      </section>`;
    vista.querySelector('button').addEventListener('click', () => ir('ruta'));
  };

  portada();
}
