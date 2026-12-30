// Contenido del curso. Solo se entrega con un token válido de un email que sigue teniendo acceso
// (si Hotmart avisa de un reembolso, el acceso se corta aunque el token no haya caducado).
// Se abre una misión al día desde la compra (lib/calendario.mjs); lo bloqueado no se envía.
import { esDemo, json, leerCompras, leerToken, tieneAcceso } from '../lib/acceso.mjs';
import { contenidoDelDia, fechaCompra } from '../lib/calendario.mjs';
import contenido from '../data/misiones.json' with { type: 'json' };

export default async (req) => {
  const token = (req.headers.get('authorization') || '').replace(/^Bearer\s+/i, '');
  const email = leerToken(token);
  if (!email || !(await tieneAcceso(email))) return json({ ok: false }, 401);

  // Demo: todo abierto. Compra sin fecha (no debería pasar): desde hoy.
  const inicio = esDemo(email) ? null : fechaCompra(await leerCompras('curso', email)) ?? Date.now();
  return json({ ok: true, ...contenidoDelDia(contenido, inicio) });
};

export const config = { path: '/api/misiones' };
