// localStorage con try/catch: en modo privado o sin espacio, la app sigue funcionando en memoria.
const memoria = new Map();
const PREFIJO = 'lobo:';
const oyentes = [];

// Avisa de cada guardado (lo usa la sincronización con el servidor)
export const alGuardar = (fn) => oyentes.push(fn);

export function leer(clave, porDefecto = null) {
  try {
    const valor = localStorage.getItem(PREFIJO + clave);
    return valor === null ? porDefecto : JSON.parse(valor);
  } catch {
    return memoria.has(clave) ? memoria.get(clave) : porDefecto;
  }
}

export function guardar(clave, valor) {
  memoria.set(clave, valor);
  try { localStorage.setItem(PREFIJO + clave, JSON.stringify(valor)); } catch {}
  oyentes.forEach((fn) => fn(clave));
}

export function borrar(clave) {
  memoria.delete(clave);
  try { localStorage.removeItem(PREFIJO + clave); } catch {}
}
