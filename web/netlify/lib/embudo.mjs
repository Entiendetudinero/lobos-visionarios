// Contador de la web: cuántas visitas, cuánta gente ve la oferta y cuántos clics en comprar hay,
// por página y origen. Solo sumas por día: ni IP, ni cookies, ni nada que identifique a una persona.
import { constants, createCipheriv, publicEncrypt, randomBytes, randomInt } from 'node:crypto';

export const PASOS = ['visita', 'persona', 'oferta', 'comprar'];
const PARTES = 8;         // cada día se reparte en varias fichas para que no se pisen al llegar muchas visitas a la vez
const MAX_FILAS = 400;    // tope por ficha: nadie puede llenarla de orígenes inventados
const INTENTOS = 6;

export const hoy = (ahora = Date.now()) => new Intl.DateTimeFormat('en-CA', { timeZone: 'Europe/Madrid' }).format(ahora);

// Devuelve la fila "pagina|origen|paso", o null si el aviso no es válido
export function fila({ e, p, s } = {}) {
  if (!PASOS.includes(e)) return null;
  const pagina = String(p || '/').replace(/index\.html$/, '');
  const origen = String(s || 'directo');
  if (!/^\/[a-z0-9/_.-]{0,40}$/i.test(pagina) || !/^[a-z0-9_-]{1,40}$/i.test(origen)) return null;
  return `${pagina}|${origen}|${e}`;
}

export async function sumar(almacen, dia, clave) {
  for (let i = 0; i < INTENTOS; i++) {
    const ficha = `${dia}/${randomInt(PARTES)}`;
    const previa = await almacen.getWithMetadata(ficha, { type: 'json' });
    const cuentas = previa?.data || {};
    if (!Object.hasOwn(cuentas, clave) && Object.keys(cuentas).length >= MAX_FILAS) return false;
    cuentas[clave] = (cuentas[clave] || 0) + 1;
    // Solo guarda si nadie la ha cambiado entretanto; si no, vuelve a intentarlo
    const { modified } = await almacen.setJSON(ficha, cuentas, previa ? { onlyIfMatch: previa.etag } : { onlyIfNew: true });
    if (modified) return true;
  }
  return false;
}

// { "2027-01-01": { "/|ig_bio|visita": 12, … } }
export async function leer(almacen, dias, ahora = Date.now()) {
  const fechas = Array.from({ length: dias }, (_, i) => hoy(ahora - i * 864e5));
  const salida = {};
  await Promise.all(fechas.flatMap((dia) => Array.from({ length: PARTES }, async (_, n) => {
    const cuentas = await almacen.get(`${dia}/${n}`, { type: 'json' });
    for (const [clave, veces] of Object.entries(cuentas || {})) {
      salida[dia] ??= {};
      salida[dia][clave] = (salida[dia][clave] || 0) + veces;
    }
  })));
  return salida;
}

// AES-256-GCM con una clave de un solo uso, que va cifrada con el certificado
export function cifrar(datos, cert) {
  const clave = randomBytes(32), iv = randomBytes(12);
  const c = createCipheriv('aes-256-gcm', clave, iv);
  const cuerpo = Buffer.concat([c.update(JSON.stringify(datos), 'utf8'), c.final(), c.getAuthTag()]);
  const sobre = publicEncrypt({ key: cert, padding: constants.RSA_PKCS1_OAEP_PADDING, oaepHash: 'sha256' }, clave);
  return [sobre, iv, cuerpo].map((b) => b.toString('base64')).join('.');
}
