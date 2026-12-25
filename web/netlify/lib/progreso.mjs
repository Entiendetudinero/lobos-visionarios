// Mezcla de dos copias del progreso (la del móvil y la guardada): nunca se pierde una misión hecha.
// progreso = { inicio, hechas: { dia: fecha }, pasos: { dia: [índices] } } · diagnostico = { nivel, puntos, mision_clave, fecha }
const DIAS = 8;
const esFecha = (n) => Number.isFinite(n) && n > 1.6e12 && n < 4e12;

export function limpiarProgreso(p) {
  if (!p || typeof p !== 'object') return null;
  const hechas = {};
  const pasos = {};
  for (let d = 0; d < DIAS; d++) {
    const f = Number(p.hechas?.[d]);
    if (esFecha(f)) hechas[d] = f;
    const lista = Array.isArray(p.pasos?.[d]) ? p.pasos[d].map(Number).filter((i) => Number.isInteger(i) && i >= 0 && i < 50) : [];
    if (lista.length) pasos[d] = [...new Set(lista)];
  }
  const inicio = Number(p.inicio);
  return { inicio: esFecha(inicio) ? inicio : Date.now(), hechas, pasos };
}

export function limpiarDiagnostico(d) {
  if (!d || typeof d !== 'object' || typeof d.nivel !== 'string') return null;
  return {
    nivel: d.nivel.slice(0, 60),
    puntos: Number(d.puntos) || 0,
    mision_clave: Math.min(DIAS - 1, Math.max(0, Number(d.mision_clave) || 0)),
    fecha: esFecha(Number(d.fecha)) ? Number(d.fecha) : Date.now(),
  };
}

export function mezclarProgreso(a, b) {
  a = limpiarProgreso(a);
  b = limpiarProgreso(b);
  if (!a || !b) return a || b;
  const hechas = { ...a.hechas };
  for (const [d, f] of Object.entries(b.hechas)) hechas[d] = Math.min(f, hechas[d] ?? Infinity);
  const pasos = { ...a.pasos };
  for (const [d, l] of Object.entries(b.pasos)) pasos[d] = [...new Set([...(pasos[d] || []), ...l])];
  return { inicio: Math.min(a.inicio, b.inicio), hechas, pasos };
}

// Se queda con el primer diagnóstico que hizo la persona
export function mezclarDiagnostico(a, b) {
  a = limpiarDiagnostico(a);
  b = limpiarDiagnostico(b);
  if (!a || !b) return a || b;
  return a.fecha <= b.fecha ? a : b;
}
