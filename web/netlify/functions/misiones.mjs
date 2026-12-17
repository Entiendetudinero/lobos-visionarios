// Contenido del curso. Solo se entrega con un token válido de un email que sigue teniendo acceso
// (si Hotmart avisa de un reembolso, el acceso se corta aunque el token no haya caducado).
import { json, leerToken, tieneAcceso } from '../lib/acceso.mjs';
import contenido from '../data/misiones.json' with { type: 'json' };

export default async (req) => {
  const token = (req.headers.get('authorization') || '').replace(/^Bearer\s+/i, '');
  const email = leerToken(token);
  if (!email || !(await tieneAcceso(email))) return json({ ok: false }, 401);

  return json({ ok: true, ...contenido });
};

export const config = { path: '/api/misiones' };
