// Compras de una persona en una app, una por transacción de Hotmart:
// { transacciones: { HP123: { estado: 'activo' | 'revocado', evento, producto, fecha } } }
// Tiene acceso si le queda al menos una compra activa: devolver una, o que falle un segundo
// intento de pago, no le quita otra que sí pagó.

export const activo = (registro) =>
  Object.values(registro?.transacciones || {}).some((t) => t.estado === 'activo');

export function anotar(registro, { estado, evento, producto, transaccion, fecha }) {
  const transacciones = { ...(registro?.transacciones || {}) };
  if (!transaccion && estado === 'revocado') {
    // Hotmart no dice qué compra es: se retiran todas las de ese producto
    for (const [id, t] of Object.entries(transacciones)) {
      if (String(t.producto) === producto) transacciones[id] = { ...t, estado, evento, fecha };
    }
    return { transacciones };
  }
  const id = transaccion || 'sin-transaccion';
  // Hotmart reintenta y los avisos pueden llegar desordenados: uno viejo no pisa a uno nuevo
  if ((transacciones[id]?.fecha ?? 0) <= fecha) transacciones[id] = { estado, evento, producto, fecha };
  return { transacciones };
}
