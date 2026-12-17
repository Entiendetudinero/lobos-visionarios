// Progreso del alumno en localStorage: cuándo empezó y cuándo hizo el reto de cada misión.
// Una misión se abre al marcar el reto de la anterior o 24 h después de que se abriera la anterior.
import { guardar, leer } from './almacen.js';

export const TOTAL_DIAS = 8; // misiones 0 a 7
const DIA_MS = 24 * 60 * 60 * 1000;

function estado() {
  let e = leer('progreso');
  if (!e) {
    e = { inicio: Date.now(), hechas: {} };
    guardar('progreso', e);
  }
  return e;
}

export const hecha = (dia) => Boolean(estado().hechas[dia]);

export function marcarHecha(dia) {
  const e = estado();
  if (!e.hechas[dia]) e.hechas[dia] = Date.now();
  guardar('progreso', e);
}

// Momento en que se abre la misión `dia` (puede estar en el futuro).
export function apertura(dia) {
  const e = estado();
  if (dia === 0) return e.inicio;
  const anterior = apertura(dia - 1);
  const retoAnterior = e.hechas[dia - 1];
  return Math.min(retoAnterior ?? Infinity, anterior + DIA_MS);
}

// 'hecha' | 'hoy' | 'abierta' | 'bloqueada'. «Hoy» es la primera abierta sin hacer.
export function situacion(dia, ahora = Date.now()) {
  if (hecha(dia)) return 'hecha';
  if (apertura(dia) > ahora) return 'bloqueada';
  for (let d = 0; d < dia; d++) if (!hecha(d) && apertura(d) <= ahora) return 'abierta';
  return 'hoy';
}

export const completadas = () => Object.keys(estado().hechas).length;

// Días seguidos con al menos un reto hecho, contando hasta hoy (o hasta ayer si hoy aún no).
export function racha(ahora = new Date()) {
  const clave = (f) => `${f.getFullYear()}-${f.getMonth()}-${f.getDate()}`;
  const dias = new Set(Object.values(estado().hechas).map((t) => clave(new Date(t))));
  const f = new Date(ahora);
  if (!dias.has(clave(f))) f.setDate(f.getDate() - 1);
  let n = 0;
  while (dias.has(clave(f))) {
    n++;
    f.setDate(f.getDate() - 1);
  }
  return n;
}

// Casillas de «Hazlo ahora» marcadas en cada misión: { dia: [índices] }
export function pasosHechos(dia) {
  return estado().pasos?.[dia] || [];
}

export function marcarPaso(dia, indice, marcado) {
  const e = estado();
  e.pasos ??= {};
  const lista = new Set(e.pasos[dia] || []);
  marcado ? lista.add(indice) : lista.delete(indice);
  e.pasos[dia] = [...lista];
  guardar('progreso', e);
}
