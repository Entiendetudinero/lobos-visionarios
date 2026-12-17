// Lógica compartida de acceso: compradores en Netlify Blobs y token firmado.
// Variables de entorno (Netlify → Site configuration → Environment variables):
//   APP_SECRET       clave larga y aleatoria para firmar tokens (obligatoria)
//   HOTMART_HOTTOK   el hottok del webhook de Hotmart (obligatoria para el webhook)
//   ACCESO_DEMO      emails separados por comas con acceso sin compra (opcional: pruebas)
import { createHmac, timingSafeEqual } from 'node:crypto';
import { getStore } from '@netlify/blobs';

const DIAS_TOKEN = 365;

export const normalizarEmail = (email) => String(email || '').trim().toLowerCase();

export const emailValido = (email) => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email) && email.length <= 254;

export const compradores = () => getStore({ name: 'compradores', consistency: 'strong' });

const emailsDemo = () =>
  (process.env.ACCESO_DEMO || '').split(',').map(normalizarEmail).filter(Boolean);

// true si el email tiene una compra activa (o está en ACCESO_DEMO)
export async function tieneAcceso(email) {
  if (emailsDemo().includes(email)) return true;
  const registro = await compradores().get(email, { type: 'json' });
  return registro?.estado === 'activo';
}

const b64 = (buf) => Buffer.from(buf).toString('base64url');

function firmar(datos) {
  const secreto = process.env.APP_SECRET;
  if (!secreto) throw new Error('Falta APP_SECRET');
  return b64(createHmac('sha256', secreto).update(datos).digest());
}

export function crearToken(email) {
  const exp = Date.now() + DIAS_TOKEN * 24 * 60 * 60 * 1000;
  const datos = b64(JSON.stringify({ e: email, exp }));
  return `${datos}.${firmar(datos)}`;
}

// Devuelve el email del token si la firma es buena y no ha caducado; si no, null.
export function leerToken(token) {
  const [datos, firma] = String(token || '').split('.');
  if (!datos || !firma) return null;
  const esperada = Buffer.from(firmar(datos));
  const recibida = Buffer.from(firma);
  if (esperada.length !== recibida.length || !timingSafeEqual(esperada, recibida)) return null;
  try {
    const { e, exp } = JSON.parse(Buffer.from(datos, 'base64url').toString());
    return exp > Date.now() ? e : null;
  } catch {
    return null;
  }
}

export const json = (cuerpo, status = 200) =>
  new Response(JSON.stringify(cuerpo), {
    status,
    headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'private, no-store' },
  });
