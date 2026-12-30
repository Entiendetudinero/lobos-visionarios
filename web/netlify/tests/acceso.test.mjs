// node --test --experimental-test-module-mocks web/netlify/tests/*.mjs
import assert from 'node:assert/strict';
import { beforeEach, mock, test } from 'node:test';

const datos = new Map();
const APPS = { curso: { productos: [] }, precios: { productos: [222] }, fotos: { productos: ['333', '999'] }, extra: { productos: ['999'] } };
mock.module('@netlify/blobs', { namedExports: { getStore: ({ name }) => ({
  get: async (k) => structuredClone(datos.get(`${name}:${k}`) ?? null),
  setJSON: async (k, v) => void datos.set(`${name}:${k}`, structuredClone(v)),
}) } });
mock.module(new URL('../data/apps.mjs', import.meta.url).href, { namedExports: { APPS } });

Object.assign(process.env, { APP_SECRET: 'x'.repeat(40), HOTMART_HOTTOK: 'tok', HOTMART_PRODUCTOS: '111', ACCESO_DEMO: '' });
const { default: webhook } = await import('../functions/hotmart-webhook.mjs');
const { default: acceso } = await import('../functions/acceso.mjs');
const { crearToken, leerToken } = await import('../lib/acceso.mjs');

let reloj = 1000;
const aviso = async (event, id, transaction, extra = {}) => (await webhook(new Request('https://x/api/hotmart', {
  method: 'POST', headers: { 'x-hotmart-hottok': extra.tok ?? 'tok' },
  body: JSON.stringify({ event, creation_date: extra.fecha ?? ++reloj, data: { buyer: { email: 'Ana@x.com' }, product: { id }, purchase: { transaction } } }),
}))).json();
const entrar = async (app) => (await acceso(new Request('https://x/api/acceso', { method: 'POST', body: JSON.stringify({ email: 'ana@x.com', app }) }))).status;
beforeEach(() => { datos.clear(); process.env.HOTMART_PRODUCTOS = '111'; });

test('cada compra abre solo su app', async () => {
  await aviso('PURCHASE_APPROVED', 111, 'A');
  assert.deepEqual([await entrar(), await entrar('precios')], [200, 403]);
  await aviso('PURCHASE_APPROVED', 222, 'B');
  assert.deepEqual([await entrar(), await entrar('precios'), await entrar('fotos')], [200, 200, 403]);
});
test('devolver una app no quita la otra', async () => {
  await aviso('PURCHASE_APPROVED', 111, 'A');
  await aviso('PURCHASE_APPROVED', 222, 'B');
  await aviso('PURCHASE_REFUNDED', 222, 'B');
  assert.deepEqual([await entrar(), await entrar('precios')], [200, 403]);
});
test('un segundo pago cancelado no quita el que sí se pagó', async () => {
  await aviso('PURCHASE_APPROVED', 111, 'A');
  await aviso('PURCHASE_CANCELED', 111, 'A2');
  assert.equal(await entrar(), 200);
});
test('un aviso atrasado no reabre una compra devuelta', async () => {
  await aviso('PURCHASE_REFUNDED', 111, 'A', { fecha: 500 });
  await aviso('PURCHASE_APPROVED', 111, 'A', { fecha: 400 });
  assert.equal(await entrar(), 403);
});
test('un pack abre varias apps', async () => {
  await aviso('PURCHASE_COMPLETE', 999, 'P');
  assert.deepEqual([await entrar('fotos'), await entrar('extra'), await entrar()], [200, 200, 403]);
});
test('los compradores de antes siguen entrando, y su devolución funciona', async () => {
  datos.set('compradores:ana@x.com', { estado: 'activo', evento: 'PURCHASE_APPROVED', producto: '111', transaccion: 'V', fecha: '2026-12-25T10:00:00.000Z' });
  assert.deepEqual([await entrar(), await entrar('precios')], [200, 403]);
  await aviso('PURCHASE_REFUNDED', 111, 'V', { fecha: Date.now() });
  assert.equal(await entrar(), 403);
});
test('devolución sin transacción', async () => {
  await aviso('PURCHASE_APPROVED', 111, 'A');
  await aviso('PURCHASE_REFUNDED', 111, undefined);
  assert.equal(await entrar(), 403);
});
test('producto ajeno, firma mala y app inventada', async () => {
  assert.equal((await aviso('PURCHASE_APPROVED', 555, 'Z')).ignorado, 'producto');
  assert.equal((await aviso('PURCHASE_APPROVED', 111, 'A', { tok: 'no' })).ok, false);
  assert.deepEqual([await entrar(), await entrar('nada'), await entrar('constructor')], [403, 400, 400]);
});
test('sin HOTMART_PRODUCTOS, el curso acepta lo que no es de otra app', async () => {
  process.env.HOTMART_PRODUCTOS = '';
  await aviso('PURCHASE_APPROVED', 222, 'B');
  assert.deepEqual([await entrar(), await entrar('precios')], [403, 200]);
  await aviso('PURCHASE_APPROVED', 777, 'C');
  assert.equal(await entrar(), 200);
});
test('el token de una app no vale en otra', () => {
  const t = crearToken('ana@x.com', 'precios');
  assert.equal(leerToken(t, 'precios'), 'ana@x.com');
  assert.equal(leerToken(t), null);
  assert.equal(leerToken(crearToken('ana@x.com')), 'ana@x.com');
});
