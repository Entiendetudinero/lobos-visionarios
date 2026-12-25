// Copia del progreso en el servidor, ligada al email: se recupera en cualquier móvil o en la app instalada.
// Al arrancar se descarga y se mezcla con lo del móvil; cada cambio se sube unos segundos después.
// Sin conexión todo sigue funcionando con la copia local y se sube en el siguiente cambio o arranque.
import { alGuardar, guardar, leer } from './almacen.js';
import { sesion } from './api.js';

const CLAVES = ['progreso', 'diagnostico'];
let pendiente = null;
let aplicando = false;

const cabeceras = () => ({ Authorization: `Bearer ${sesion()?.token}`, 'Content-Type': 'application/json' });

function aplicar(datos) {
  aplicando = true;
  if (datos.progreso) guardar('progreso', datos.progreso);
  if (datos.diagnostico) guardar('diagnostico', datos.diagnostico);
  aplicando = false;
}

async function subir() {
  pendiente = null;
  if (!sesion()) return;
  try {
    const res = await fetch('/api/progreso', {
      method: 'PUT',
      headers: cabeceras(),
      body: JSON.stringify({ progreso: leer('progreso'), diagnostico: leer('diagnostico') }),
      keepalive: true,
    });
    if (res.ok) aplicar(await res.json());
  } catch {}
}

// Arranque: el servidor mezcla su copia con la del móvil y devuelve la buena
export async function sincronizar() {
  if (!sesion()) return;
  const limite = new Promise((r) => setTimeout(r, 4000));
  await Promise.race([subir(), limite]);
}

alGuardar((clave) => {
  if (aplicando || !CLAVES.includes(clave)) return;
  clearTimeout(pendiente);
  pendiente = setTimeout(subir, 1500);
});

// Si cierran la app con un cambio sin subir, se intenta subir al salir
addEventListener('visibilitychange', () => {
  if (document.visibilityState === 'hidden' && pendiente) {
    clearTimeout(pendiente);
    subir();
  }
});
