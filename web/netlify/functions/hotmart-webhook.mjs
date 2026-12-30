// Webhook de Hotmart (versión 2.0.0). Configúralo en Hotmart → Herramientas → Webhook con la URL
// https://lobosvisionarios.es/api/hotmart y los eventos de compra aprobada, completa, reembolso,
// contracargo y cancelación. Qué producto abre cada app: netlify/data/apps.mjs (el curso usa la
// variable HOTMART_PRODUCTOS). Los productos que no abren ninguna app se ignoran (por ejemplo el Pack Lobo).
import { timingSafeEqual } from 'node:crypto';
import { appsDe, claveCompra, compradores, emailValido, json, leerCompras, normalizarEmail } from '../lib/acceso.mjs';
import { activo, anotar } from '../lib/compras.mjs';

const DAN_ACCESO = ['PURCHASE_APPROVED', 'PURCHASE_COMPLETE'];
const QUITAN_ACCESO = ['PURCHASE_REFUNDED', 'PURCHASE_CHARGEBACK', 'PURCHASE_CANCELED', 'PURCHASE_PROTEST'];

function hottokCorrecto(recibido) {
  const esperado = process.env.HOTMART_HOTTOK;
  if (!esperado || !recibido) return false;
  const a = Buffer.from(esperado);
  const b = Buffer.from(String(recibido));
  return a.length === b.length && timingSafeEqual(a, b);
}

export default async (req) => {
  if (req.method !== 'POST') return json({ ok: false }, 405);

  let cuerpo;
  try {
    cuerpo = await req.json();
  } catch {
    return json({ ok: false, error: 'json' }, 400);
  }

  if (!hottokCorrecto(req.headers.get('x-hotmart-hottok') || cuerpo.hottok)) {
    return json({ ok: false }, 401);
  }

  const evento = cuerpo.event;
  const email = normalizarEmail(cuerpo.data?.buyer?.email);
  const producto = String(cuerpo.data?.product?.id ?? '');
  const apps = appsDe(producto);

  // Hotmart reintenta si no recibe 200: a lo que no nos interesa también le decimos que sí.
  if (!emailValido(email)) return json({ ok: true, ignorado: 'sin email' });
  if (!apps.length) return json({ ok: true, ignorado: 'producto' });

  let estado;
  if (DAN_ACCESO.includes(evento)) estado = 'activo';
  else if (QUITAN_ACCESO.includes(evento)) estado = 'revocado';
  else return json({ ok: true, ignorado: evento });

  const compra = {
    estado,
    evento,
    producto,
    transaccion: cuerpo.data?.purchase?.transaction,
    fecha: Number(cuerpo.creation_date) || Date.now(),
  };
  const abiertas = {};
  for (const app of apps) {
    const registro = anotar(await leerCompras(app, email), compra);
    await compradores().setJSON(claveCompra(app, email), registro);
    abiertas[app] = activo(registro) ? 'activo' : 'revocado';
  }

  return json({ ok: true, apps: abiertas });
};

export const config = { path: '/api/hotmart' };
