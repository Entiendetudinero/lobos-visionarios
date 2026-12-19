// Webhook de Hotmart (versión 2.0.0). Configúralo en Hotmart → Herramientas → Webhook con la URL
// https://lobosvisionarios.es/api/hotmart y los eventos de compra aprobada, completa, reembolso,
// contracargo y cancelación. Opcional: HOTMART_PRODUCTOS = ids de producto separados por comas;
// si está puesto, se ignoran los demás productos (por ejemplo el Pack Lobo).
import { timingSafeEqual } from 'node:crypto';
import { compradores, emailValido, json, normalizarEmail } from '../lib/acceso.mjs';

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
  const filtro = (process.env.HOTMART_PRODUCTOS || '').split(',').map((s) => s.trim()).filter(Boolean);

  // Hotmart reintenta si no recibe 200: a lo que no nos interesa también le decimos que sí.
  if (!emailValido(email)) return json({ ok: true, ignorado: 'sin email' });
  if (filtro.length && !filtro.includes(producto)) return json({ ok: true, ignorado: 'producto' });

  let estado;
  if (DAN_ACCESO.includes(evento)) estado = 'activo';
  else if (QUITAN_ACCESO.includes(evento)) estado = 'revocado';
  else return json({ ok: true, ignorado: evento });

  await compradores().setJSON(email, {
    estado,
    evento,
    producto,
    transaccion: cuerpo.data?.purchase?.transaction ?? null,
    fecha: new Date().toISOString(),
  });

  return json({ ok: true, estado });
};

export const config = { path: '/api/hotmart' };
