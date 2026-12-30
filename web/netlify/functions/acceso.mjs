// Entrada a la app: el alumno manda el email de compra y, si tiene acceso, recibe un token.
import { crearToken, emailValido, existeApp, json, normalizarEmail, tieneAcceso } from '../lib/acceso.mjs';

export default async (req) => {
  if (req.method !== 'POST') return json({ ok: false }, 405);

  let email;
  let app;
  try {
    const cuerpo = await req.json();
    email = normalizarEmail(cuerpo.email);
    app = cuerpo.app ?? 'curso'; // la app del curso no lo manda
  } catch {
    return json({ ok: false, error: 'json' }, 400);
  }

  if (!emailValido(email)) return json({ ok: false, error: 'email' }, 400);
  if (!existeApp(app)) return json({ ok: false, error: 'app' }, 400);
  if (!(await tieneAcceso(email, app))) return json({ ok: false, error: 'sin_compra' }, 403);

  return json({ ok: true, email, token: crearToken(email, app) });
};

export const config = { path: '/api/acceso' };
