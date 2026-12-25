// Progreso del alumno guardado con su email, para no perderlo al cambiar de móvil o instalar la app.
// GET → { ok, progreso, diagnostico } · PUT { progreso, diagnostico } → mezcla con lo guardado y lo devuelve.
import { getStore } from '@netlify/blobs';
import { json, leerToken, tieneAcceso } from '../lib/acceso.mjs';
import { mezclarDiagnostico, mezclarProgreso } from '../lib/progreso.mjs';

const almacen = () => getStore({ name: 'progreso', consistency: 'strong' });

export default async (req) => {
  const token = (req.headers.get('authorization') || '').replace(/^Bearer\s+/i, '');
  const email = leerToken(token);
  if (!email || !(await tieneAcceso(email))) return json({ ok: false }, 401);

  const guardado = (await almacen().get(email, { type: 'json' })) || {};

  if (req.method === 'GET') {
    return json({ ok: true, progreso: guardado.progreso || null, diagnostico: guardado.diagnostico || null });
  }
  if (req.method !== 'PUT') return json({ ok: false }, 405);

  const texto = await req.text();
  if (texto.length > 20_000) return json({ ok: false, error: 'grande' }, 413);
  let cuerpo;
  try {
    cuerpo = JSON.parse(texto);
  } catch {
    return json({ ok: false, error: 'json' }, 400);
  }

  const nuevo = {
    progreso: mezclarProgreso(guardado.progreso, cuerpo.progreso),
    diagnostico: mezclarDiagnostico(guardado.diagnostico, cuerpo.diagnostico),
    actualizado: new Date().toISOString(),
  };
  await almacen().setJSON(email, nuevo);
  return json({ ok: true, progreso: nuevo.progreso, diagnostico: nuevo.diagnostico });
};

export const config = { path: '/api/progreso', method: ['GET', 'PUT'] };
