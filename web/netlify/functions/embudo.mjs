// POST /api/embudo  { e: 'visita' | 'persona' | 'oferta' | 'comprar', p: '/pagina', s: 'origen' }  → suma uno
// GET  /api/embudo?dias=30  → los totales, cifrados: las cifras del negocio no son públicas
import { getStore } from '@netlify/blobs';
import { CERT } from '../data/embudo-cert.mjs';
import { cifrar, fila, hoy, leer, sumar } from '../lib/embudo.mjs';

const almacen = () => getStore({ name: 'embudo', consistency: 'strong' });
const vacio = (status) => new Response(null, { status, headers: { 'Cache-Control': 'no-store' } });

export default async (req) => {
  if (req.method === 'GET') {
    const dias = Math.min(Math.max(Number(new URL(req.url).searchParams.get('dias')) || 30, 1), 60);
    return new Response(cifrar(await leer(almacen(), dias), CERT), { headers: { 'Content-Type': 'text/plain', 'Cache-Control': 'no-store' } });
  }
  if (req.method !== 'POST') return vacio(405);
  const texto = await req.text();
  let clave = null;
  try { clave = texto.length <= 300 ? fila(JSON.parse(texto) || {}) : null; } catch { /* no es un aviso válido */ }
  if (!clave) return vacio(400);
  await sumar(almacen(), hoy(), clave);
  return vacio(204);
};

export const config = { path: '/api/embudo' };
