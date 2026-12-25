// Pantalla 5 · Prompt: caja oscura con el texto y botón «Copiar». Si el prompt tiene huecos [así],
// muestra un campo por hueco y copia el texto ya personalizado. Lo que escribe el alumno se recuerda
// entre prompts: si rellena [tu país] una vez, aparece relleno en todos.
import { guardar, leer } from './almacen.js';
import { esc } from './util.js';

const HUECO = /\[([^\]]+)\]/g;

export const huecosDe = (texto) => [...new Set([...texto.matchAll(HUECO)].map((m) => m[1]))];

function rellenar(texto, valores) {
  return texto.replace(HUECO, (todo, nombre) => valores[nombre]?.trim() || todo);
}

async function copiar(texto) {
  try {
    await navigator.clipboard.writeText(texto);
    return true;
  } catch {
    // Respaldo para navegadores sin portapapeles asíncrono
    const area = Object.assign(document.createElement('textarea'), { value: texto });
    area.setAttribute('readonly', '');
    area.style.cssText = 'position:fixed;opacity:0';
    document.body.append(area);
    area.select();
    const ok = document.execCommand('copy');
    area.remove();
    return ok;
  }
}

export function crearPrompt({ titulo, texto }, { subtitulo = '' } = {}) {
  const huecos = huecosDe(texto);
  const valores = leer('huecos', {});

  const caja = document.createElement('article');
  caja.className = 'prompt';
  caja.innerHTML = `
    ${subtitulo ? `<small class="prompt-sub">${esc(subtitulo)}</small>` : ''}
    <h3>${esc(titulo)}</h3>
    ${huecos.length ? `<div class="prompt-huecos">
      <p>Personaliza los huecos y copia tu prompt ya listo. Los que dejes vacíos se copian tal cual.</p>
      ${huecos.map((h, i) => `
        <label><span>${esc(h)}</span>
          <input data-hueco="${i}" type="text" autocomplete="off" value="${esc(valores[h] || '')}" placeholder="${esc(h)}">
        </label>`).join('')}
    </div>` : ''}
    <pre class="prompt-texto"></pre>
    <button class="boton prompt-copiar" type="button">Copiar prompt</button>`;

  const pre = caja.querySelector('.prompt-texto');
  const boton = caja.querySelector('.prompt-copiar');

  // El texto se pinta con los huecos rellenos resaltados y los vacíos marcados
  const pintar = () => {
    pre.innerHTML = texto
      .split(/(\[[^\]]+\])/)
      .map((parte) => {
        const hueco = parte.match(/^\[([^\]]+)\]$/);
        if (!hueco) return esc(parte);
        const valor = valores[hueco[1]]?.trim();
        return valor ? `<mark class="lleno">${esc(valor)}</mark>` : `<mark>${esc(parte)}</mark>`;
      })
      .join('');
  };

  caja.querySelectorAll('input[data-hueco]').forEach((input) => {
    input.addEventListener('input', () => {
      valores[huecos[input.dataset.hueco]] = input.value;
      guardar('huecos', valores);
      pintar();
    });
  });

  boton.addEventListener('click', async () => {
    const ok = await copiar(rellenar(texto, valores));
    boton.textContent = ok ? '¡Copiado! Pégalo en tu IA' : 'No se pudo copiar: mantén pulsado el texto';
    boton.classList.toggle('copiado', ok);
    setTimeout(() => {
      boton.textContent = 'Copiar prompt';
      boton.classList.remove('copiado');
    }, 2200);
  });

  pintar();
  return caja;
}
