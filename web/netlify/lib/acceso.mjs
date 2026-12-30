// Lógica compartida de acceso: compradores en Netlify Blobs y token firmado.
// Variables de entorno (Netlify → Site configuration → Environment variables):
//   APP_SECRET       clave larga y aleatoria para firmar tokens (obligatoria)
//   HOTMART_HOTTOK   el hottok del webhook de Hotmart (obligatoria para el webhook)
//   ACCESO_DEMO      emails separados por comas con acceso sin compra (opcional: pruebas)
import { createHmac, timingSafeEqual } from 'node:crypto';
import { getStore } from '@netlify/blobs';
import { APPS } from '../data/apps.mjs';
import { activo } from './compras.mjs';

const DIAS_TOKEN = 365;

export const normalizarEmail = (email) => String(email || '').trim().toLowerCase();

export const emailValido = (email) => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email) && email.length <= 254;

export const compradores = () => getStore({ name: 'compradores', consistency: 'strong' });

const emailsDemo = () =>
  (process.env.ACCESO_DEMO || '').split(',').map(normalizarEmail).filter(Boolean);

export const esDemo = (email) => emailsDemo().includes(email);

const idsCurso = () =>
  (process.env.HOTMART_PRODUCTOS || '').split(',').map((x) => x.trim()).filter(Boolean);

export const existeApp = (app) => Object.hasOwn(APPS, app);

// Apps que abre un producto de Hotmart. Sin HOTMART_PRODUCTOS, lo que no es de otra app abre el curso.
export function appsDe(producto) {
  const otras = Object.keys(APPS).filter((app) => app !== 'curso' && APPS[app].productos.map(String).includes(producto));
  const ids = [...idsCurso(), ...APPS.curso.productos.map(String)];
  const abreCurso = ids.length ? ids.includes(producto) : !otras.length;
  return abreCurso ? ['curso', ...otras] : otras;
}

export const claveCompra = (app, email) => `app/${app}/${email}`;

// Compras de un email en una app. Las del curso anteriores a este cambio están guardadas solo por email.
export async function leerCompras(app, email) {
  const registro = await compradores().get(claveCompra(app, email), { type: 'json' });
  if (registro) return registro;
  const anterior = app === 'curso' ? await compradores().get(email, { type: 'json' }) : null;
  if (!anterior) return null;
  const { estado, evento, producto, transaccion } = anterior;
  return { transacciones: { [transaccion || 'anterior']: { estado, evento, producto, fecha: Date.parse(anterior.fecha) || 0 } } };
}

// true si el email tiene una compra activa de esa app (o está en ACCESO_DEMO)
export async function tieneAcceso(email, app = 'curso') {
  if (!existeApp(app)) return false;
  if (emailsDemo().includes(email)) return true;
  return activo(await leerCompras(app, email));
}

const b64 = (buf) => Buffer.from(buf).toString('base64url');

function firmar(datos) {
  const secreto = process.env.APP_SECRET;
  if (!secreto) throw new Error('Falta APP_SECRET');
  return b64(createHmac('sha256', secreto).update(datos).digest());
}

export function crearToken(email, app = 'curso') {
  const exp = Date.now() + DIAS_TOKEN * 24 * 60 * 60 * 1000;
  const datos = b64(JSON.stringify({ e: email, a: app, exp }));
  return `${datos}.${firmar(datos)}`;
}

// Devuelve el email del token si la firma es buena, no ha caducado y es de esa app; si no, null.
// Los tokens anteriores a este cambio no dicen la app: son del curso.
export function leerToken(token, app = 'curso') {
  const [datos, firma] = String(token || '').split('.');
  if (!datos || !firma) return null;
  const esperada = Buffer.from(firmar(datos));
  const recibida = Buffer.from(firma);
  if (esperada.length !== recibida.length || !timingSafeEqual(esperada, recibida)) return null;
  try {
    const { e, a = 'curso', exp } = JSON.parse(Buffer.from(datos, 'base64url').toString());
    return exp > Date.now() && a === app ? e : null;
  } catch {
    return null;
  }
}

export const json = (cuerpo, status = 200) =>
  new Response(JSON.stringify(cuerpo), {
    status,
    headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'private, no-store' },
  });
