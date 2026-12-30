// Una misión al día desde la compra: la misión 0 el día de la compra, la 1 a las 24 h… la 7 y el
// premio del día 8 a los 7 días. Lo bloqueado no sale del servidor: solo su título y cuándo se abre.
export const DIA_MS = 24 * 60 * 60 * 1000;
export const DIA_PREMIO = 7; // la misión 7 y el premio se abren el día 8

// Fecha de la primera compra activa (ms), o null si no hay
export function fechaCompra(registro) {
  const fechas = Object.values(registro?.transacciones || {})
    .filter((t) => t.estado === 'activo' && Number(t.fecha) > 0)
    .map((t) => Number(t.fecha));
  return fechas.length ? Math.min(...fechas) : null;
}

// inicio = null: todo abierto (emails de ACCESO_DEMO, para revisar el curso)
export function contenidoDelDia(contenido, inicio, ahora = Date.now()) {
  const abre = (dia) => (inicio == null ? 0 : inicio + dia * DIA_MS);
  const misiones = contenido.misiones.map((m) =>
    abre(m.dia) <= ahora ? { ...m, abre: abre(m.dia) } : { dia: m.dia, titulo: m.titulo, minutos: m.minutos, abre: abre(m.dia), bloqueada: true },
  );
  const { dia8, ...resto } = contenido;
  const abrePremio = abre(DIA_PREMIO);
  const premio = abrePremio <= ahora
    ? { ...dia8, abre: abrePremio }
    : { titulo: dia8.titulo, bloqueado: dia8.bloqueado, abre: abrePremio, bloqueada: true };
  return { ...resto, inicio: inicio ?? 0, ahora, misiones, dia8: premio };
}
