// Entrada a la app: el alumno manda el email de compra y, si tiene acceso, recibe un token.
import { crearToken, emailValido, json, normalizarEmail, tieneAcceso } from '../lib/acceso.mjs';

export default async (req) => {
  if (req.method !== 'POST') return json({ ok: false }, 405);

  let email;
  try {
    email = normalizarEmail((await req.json()).email);
  } catch {
    return json({ ok: false, error: 'json' }, 400);
  }

  if (!emailValido(email)) return json({ ok: false, error: 'email' }, 400);
  if (!(await tieneAcceso(email))) return json({ ok: false, error: 'sin_compra' }, 403);

  return json({ ok: true, email, token: crearToken(email) });
};

export const config = { path: '/api/acceso' };
