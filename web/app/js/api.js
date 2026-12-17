// Llamadas a las Netlify Functions: entrada con email y descarga del contenido del curso.
import { borrar, guardar, leer } from './almacen.js';

export const sesion = () => leer('sesion'); // { email, token }

export function cerrarSesion() {
  borrar('sesion');
  borrar('contenido');
}

// Devuelve { ok: true } o { ok: false, error: 'email' | 'sin_compra' | 'red' }
export async function entrar(email) {
  try {
    const res = await fetch('/api/acceso', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email }),
    });
    const datos = await res.json();
    if (!datos.ok) return datos;
    guardar('sesion', { email: datos.email, token: datos.token });
    return { ok: true };
  } catch {
    return { ok: false, error: 'red' };
  }
}

// Contenido del curso. Sin conexión usa la última copia guardada.
// Devuelve null si no hay sesión o el acceso ya no es válido.
export async function cargarContenido() {
  const s = sesion();
  if (!s) return null;
  try {
    const res = await fetch('/api/misiones', { headers: { Authorization: `Bearer ${s.token}` } });
    if (res.status === 401) {
      cerrarSesion();
      return null;
    }
    const datos = await res.json();
    guardar('contenido', datos);
    return datos;
  } catch {
    return leer('contenido');
  }
}
