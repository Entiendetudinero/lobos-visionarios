// Pantalla 6 · Reto completado: el lobo aúlla (animación + sonido) y se ofrece compartir
// una imagen de historia (1080×1920) ya hecha con la misión completada.
import { cuando, hecha, racha, situacion } from './progreso.js';
import { aullar } from './sonido.js';
import { esc } from './util.js';

function partirLineas(ctx, texto, ancho) {
  const lineas = [];
  let linea = '';
  for (const palabra of texto.split(' ')) {
    const prueba = linea ? `${linea} ${palabra}` : palabra;
    if (ctx.measureText(prueba).width > ancho && linea) {
      lineas.push(linea);
      linea = palabra;
    } else linea = prueba;
  }
  return [...lineas, linea];
}

// Plantilla de historia: fondo de marca, lobo, misión y la cuenta
async function crearHistoria(mision) {
  const lienzo = Object.assign(document.createElement('canvas'), { width: 1080, height: 1920 });
  const ctx = lienzo.getContext('2d');
  await document.fonts.load('900 80px Montserrat');

  const fondo = ctx.createRadialGradient(540, 760, 80, 540, 900, 1200);
  fondo.addColorStop(0, '#0f3354');
  fondo.addColorStop(1, '#05080b');
  ctx.fillStyle = fondo;
  ctx.fillRect(0, 0, 1080, 1920);

  const lobo = new Image();
  lobo.src = 'img/lobo-512.webp';
  await lobo.decode();
  ctx.shadowColor = 'rgba(46,168,255,.55)';
  ctx.shadowBlur = 90;
  ctx.drawImage(lobo, 220, 300, 640, 662);
  ctx.shadowBlur = 0;

  ctx.textAlign = 'center';
  ctx.fillStyle = '#2EA8FF';
  ctx.font = '800 50px Montserrat';
  ctx.fillText(`MISIÓN ${mision.dia} COMPLETADA`, 540, 1110);

  ctx.fillStyle = '#ffffff';
  ctx.font = '900 92px Montserrat';
  partirLineas(ctx, mision.titulo, 900).forEach((l, i) => ctx.fillText(l, 540, 1240 + i * 108));

  ctx.fillStyle = '#C9D3DD';
  ctx.font = '600 44px Montserrat';
  ctx.fillText('Domina la IA PRO · Edición Lobo', 540, 1650);
  ctx.fillStyle = '#2EA8FF';
  ctx.font = '800 48px Montserrat';
  ctx.fillText('@lobosvisionariosia', 540, 1730);

  const blob = await new Promise((ok) => lienzo.toBlob(ok, 'image/png'));
  return new File([blob], `mision-${mision.dia}-lobo.png`, { type: 'image/png' });
}

export function render(vista, { contenido, params, ir }) {
  const dia = Number(params[0]);
  const mision = contenido.misiones.find((m) => m.dia === dia);
  if (!mision || !hecha(dia)) return ir('ruta');
  const siguiente = contenido.misiones.find((m) => m.dia === dia + 1);
  const dias = racha();

  vista.innerHTML = `
    <section class="celebra">
      <div class="celebra-lobo">
        <span class="onda"></span><span class="onda"></span><span class="onda"></span>
        <img src="img/lobo-512.webp" alt="" width="200" height="207">
      </div>
      <p class="celebra-auu" aria-hidden="true">¡Auuuu!</p>
      <h1>Misión ${dia} completada</h1>
      <p class="celebra-titulo">${esc(mision.titulo)}</p>
      <p class="celebra-datos">🔥 ${dias} ${dias === 1 ? 'día' : 'días'} de racha${
        siguiente ? (situacion(siguiente.dia) === 'bloqueada' ? ` · La misión ${siguiente.dia} se abre ${cuando(siguiente.abre)}: <b>${esc(siguiente.titulo)}</b>` : ` · Ya tienes abierta la misión ${siguiente.dia}: <b>${esc(siguiente.titulo)}</b>`) : dia >= 7 ? ' · ¡Ruta completa, lobo! Tu premio del día 8 te espera.' : ''}</p>
      <div class="celebra-botones">
        <button class="boton" type="button" data-accion="compartir" disabled>Compártelo en tu historia</button>
        <button class="boton secundario" type="button" data-accion="ruta">Volver a la ruta</button>
      </div>
    </section>`;

  aullar();
  if (navigator.vibrate) navigator.vibrate([60, 40, 120]);

  const compartir = vista.querySelector('[data-accion=compartir]');
  let historia;
  // La imagen se prepara antes del toque: iOS solo deja compartir justo al tocar
  crearHistoria(mision).then((f) => {
    historia = f;
    compartir.disabled = false;
  });

  vista.querySelector('.celebra-botones').addEventListener('click', async (e) => {
    const accion = e.target.dataset.accion;
    if (accion === 'ruta') return ir('ruta');
    if (accion !== 'compartir' || !historia) return;
    if (navigator.canShare?.({ files: [historia] })) {
      try { await navigator.share({ files: [historia] }); } catch {}
    } else {
      // Sin «compartir» (ordenador): se descarga la imagen
      const a = Object.assign(document.createElement('a'), { href: URL.createObjectURL(historia), download: historia.name });
      a.click();
      setTimeout(() => URL.revokeObjectURL(a.href), 2000);
    }
  });
}
