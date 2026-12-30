// Progreso del alumno en localStorage: cuándo empezó y cuándo hizo el reto de cada misión.
// Se abre una misión al día desde la compra. El calendario lo decide el servidor (/api/misiones):
// cada misión trae `abre` (ms) y las que aún no tocan llegan con `bloqueada` y sin contenido.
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

let calendario = { abre: new Map(), bloqueadas: new Set(), premio: { abre: 0, bloqueado: false } };

export function fijarCalendario(contenido) {
  calendario = {
    abre: new Map(contenido.misiones.map((m) => [m.dia, m.abre ?? 0])),
    bloqueadas: new Set(contenido.misiones.filter((m) => m.bloqueada).map((m) => m.dia)),
    premio: { abre: contenido.dia8?.abre ?? 0, bloqueado: Boolean(contenido.dia8?.bloqueada) },
  };
}

// Momento en que se abre la misión `dia` (puede estar en el futuro).
export const apertura = (dia) => calendario.abre.get(dia) ?? estado().inicio + dia * DIA_MS;
export const premio = () => calendario.premio;
const cerrada = (dia) => calendario.bloqueadas.has(dia);

// 'hecha' | 'hoy' | 'abierta' | 'bloqueada'. «Hoy» es la primera abierta sin hacer.
export function situacion(dia) {
  if (hecha(dia)) return 'hecha';
  if (cerrada(dia)) return 'bloqueada';
  for (let d = 0; d < dia; d++) if (!hecha(d) && !cerrada(d)) return 'abierta';
  return 'hoy';
}

// Texto de cuándo se abre algo: «en 5 h», «en 30 h», «en 3 días»
export function cuando(ms) {
  const horas = Math.ceil((ms - Date.now()) / 3_600_000);
  if (horas <= 1) return 'en menos de 1 h';
  if (horas < 48) return `en ${horas} h`;
  return `en ${Math.round(horas / 24)} días`;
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
