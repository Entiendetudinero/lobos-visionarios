// Pantalla 3 · Ruta: camino vertical con las misiones 0 a 7. Hechas en azul, la de hoy late,
// las bloqueadas en gris con candado. Arriba, racha de días y barra de progreso.
import { TOTAL_DIAS, apertura, completadas, cuando, racha, situacion } from './progreso.js';
import { leer } from './almacen.js';
import { esc } from './util.js';
import { abrirGuia, activarTarjeta, guiaVista, mostrarEnRuta, tarjetaInstalar } from './guia.js';

const NODO = 68;       // diámetro de cada parada
const PASO = 116;      // separación vertical entre paradas
const ARRIBA = 56;     // margen sobre la primera parada

const CANDADO = '<svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true"><path fill="currentColor" d="M12 2a5 5 0 0 0-5 5v3H6a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-8a2 2 0 0 0-2-2h-1V7a5 5 0 0 0-5-5Zm-3 8V7a3 3 0 1 1 6 0v3H9Z"/></svg>';
const CHECK = '<svg viewBox="0 0 24 24" width="28" height="28" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" d="m5 12.5 4.5 4.5L19 7.5"/></svg>';

// Una misión al día: si ya le tocaba (la app llevaba rato abierta), se recarga para traerla
function cuandoAbre(dia) {
  if (apertura(dia) <= Date.now()) {
    location.reload();
    return 'Abriendo tu misión…';
  }
  return `Se abre ${cuando(apertura(dia))}. Una misión cada día: así da tiempo a ponerla en práctica.`;
}

export function render(vista, { contenido, ir }) {
  const misiones = new Map(contenido.misiones.map((m) => [m.dia, m]));
  const hechas = completadas();
  const dias = racha();
  const diag = leer('diagnostico');

  vista.innerHTML = `
    <header class="ruta-cabecera">
      <div class="ruta-fila">
        <img src="img/lobo-512.webp" alt="" width="40" height="41">
        <div class="ruta-titulo">
          <strong>Tu ruta de lobo</strong>
          <span>${diag ? esc(diag.nivel) : 'Edición Lobo'} · ${hechas} de ${TOTAL_DIAS}</span>
        </div>
        <button class="ruta-ayuda" type="button" aria-label="Cómo funciona">?</button>
        <div class="ruta-racha" title="Días seguidos completando retos">🔥 <b>${dias}</b><small>${dias === 1 ? 'día' : 'días'}</small></div>
      </div>
      <div class="ruta-barra" role="progressbar" aria-valuemin="0" aria-valuemax="${TOTAL_DIAS}" aria-valuenow="${hechas}">
        <span style="width:${(hechas / TOTAL_DIAS) * 100}%"></span>
      </div>
    </header>
    ${mostrarEnRuta() ? tarjetaInstalar({ cerrable: true }) : ''}
    <section class="ruta-camino" aria-label="Misiones"></section>
    <p class="ruta-aviso" role="status" hidden></p>`;

  activarTarjeta(vista);
  vista.querySelector('.ruta-ayuda').addEventListener('click', abrirGuia);
  if (!guiaVista()) abrirGuia();

  const camino = vista.querySelector('.ruta-camino');
  const aviso = vista.querySelector('.ruta-aviso');
  const ancho = camino.clientWidth;
  const amplitud = Math.min(84, ancho / 2 - NODO / 2 - 8);

  const puntos = Array.from({ length: TOTAL_DIAS }, (_, dia) => ({
    x: ancho / 2 + amplitud * Math.sin(dia * 1.15),
    y: ARRIBA + dia * PASO,
  }));
  camino.style.height = `${ARRIBA + (TOTAL_DIAS - 1) * PASO + NODO + 40}px`;

  // Línea del camino: curva suave por el centro de cada parada; en azul el tramo ya recorrido
  const curva = (hasta) => {
    let d = `M${puntos[0].x},${puntos[0].y}`;
    for (let i = 1; i <= hasta; i++) {
      const a = puntos[i - 1], b = puntos[i], mitad = (a.y + b.y) / 2;
      d += ` C${a.x},${mitad} ${b.x},${mitad} ${b.x},${b.y}`;
    }
    return d;
  };
  let recorrido = 0;
  while (recorrido < TOTAL_DIAS - 1 && situacion(recorrido) === 'hecha') recorrido++;
  camino.innerHTML = `
    <svg class="ruta-linea" width="${ancho}" height="${parseInt(camino.style.height)}" aria-hidden="true">
      <path d="${curva(TOTAL_DIAS - 1)}" class="ruta-linea-base"/>
      ${recorrido > 0 ? `<path d="${curva(recorrido)}" class="ruta-linea-hecha"/>` : ''}
    </svg>`;

  let nodoHoy = null;
  puntos.forEach(({ x, y }, dia) => {
    const mision = misiones.get(dia);
    const estado = mision ? situacion(dia) : 'pronto';
    const etiquetaIzq = x > ancho / 2;

    const parada = document.createElement('button');
    parada.type = 'button';
    parada.className = `parada ${estado}${etiquetaIzq ? ' izq' : ''}`;
    parada.style.left = `${x}px`;
    parada.style.top = `${y}px`;
    // La etiqueta ocupa el hueco hasta el borde, sin salirse de la pantalla
    const hueco = (etiquetaIzq ? x : ancho - x) - NODO / 2 - 14;
    parada.style.setProperty('--texto-max', `${Math.min(170, hueco)}px`);
    parada.innerHTML = `
      <span class="parada-nodo">${estado === 'hecha' ? CHECK : estado === 'bloqueada' || estado === 'pronto' ? CANDADO : dia}</span>
      ${estado === 'hoy' ? '<img class="parada-lobo" src="img/lobo-512.webp" alt="" width="44" height="45">' : ''}
      <span class="parada-texto">
        <small>${estado === 'hoy' ? 'Hoy · ' : ''}Misión ${dia}</small>
        <b>${mision ? esc(mision.titulo) : 'Muy pronto'}</b>
        ${mision && estado !== 'hecha' ? `<small>${mision.minutos} min</small>` : ''}
        ${diag?.mision_clave === dia ? '<small class="parada-clave">⭐ Tu misión clave</small>' : ''}
      </span>`;
    parada.setAttribute('aria-label', `Misión ${dia}: ${mision ? mision.titulo : 'muy pronto'} (${estado})`);

    parada.addEventListener('click', () => {
      if (estado === 'hecha' || estado === 'hoy' || estado === 'abierta') return ir(`mision/${dia}`);
      aviso.textContent = estado === 'pronto' ? 'Esta misión llega muy pronto. Te avisamos.' : cuandoAbre(dia);
      aviso.hidden = false;
      clearTimeout(aviso.t);
      aviso.t = setTimeout(() => (aviso.hidden = true), 3200);
    });

    camino.append(parada);
    if (estado === 'hoy') nodoHoy = parada;
  });

  if (nodoHoy && nodoHoy.getBoundingClientRect().top > innerHeight * 0.6) {
    requestAnimationFrame(() => nodoHoy.scrollIntoView({ block: 'center' }));
  }
}
