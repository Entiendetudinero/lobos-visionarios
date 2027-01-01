// node --test --experimental-test-module-mocks web/netlify/tests/*.mjs
import assert from 'node:assert/strict';
import { constants, createDecipheriv, generateKeyPairSync, privateDecrypt } from 'node:crypto';
import { beforeEach, mock, test } from 'node:test';
import { cifrar, fila, hoy, leer } from '../lib/embudo.mjs';

const datos = new Map();
let version = 0;
const espera = () => new Promise((r) => setTimeout(r, Math.random() * 3));
const almacen = {
  get: async (k) => structuredClone(datos.get(k)?.data ?? null),
  getWithMetadata: async (k) => { await espera(); return structuredClone(datos.get(k) ?? null); },
  setJSON: async (k, v, { onlyIfNew, onlyIfMatch } = {}) => {
    await espera();
    const actual = datos.get(k);
    if ((onlyIfNew && actual) || (onlyIfMatch && actual?.etag !== onlyIfMatch)) return { modified: false };
    datos.set(k, { data: structuredClone(v), etag: `v${++version}` });
    return { modified: true };
  },
};
mock.module('@netlify/blobs', { namedExports: { getStore: () => almacen } });
const { default: embudo } = await import('../functions/embudo.mjs');
const enviar = (cuerpo) => embudo(new Request('https://x/api/embudo', { method: 'POST', body: typeof cuerpo === 'string' ? cuerpo : JSON.stringify(cuerpo) }));
beforeEach(() => datos.clear());

test('suma visitas a la vez sin perder ninguna', async () => {
  const r = await Promise.all(Array.from({ length: 12 }, () => enviar({ e: 'visita', p: '/', s: 'ig_bio' })));
  assert.ok(r.every((x) => x.status === 204));
  assert.equal((await leer(almacen, 1))[hoy()]['/|ig_bio|visita'], 12);
});
test('rechaza lo que no reconoce y no lo guarda', async () => {
  for (const malo of ['no es json', 'null', { e: 'otro' }, { e: 'visita', p: 'https://x' }, { e: 'visita', p: '/', s: 'a@b.com' }, 'x'.repeat(400)]) {
    assert.equal((await enviar(malo)).status, 400);
  }
  assert.equal(datos.size, 0);
});
test('cuenta a las personas aparte de las visitas', () => assert.equal(fila({ e: 'persona', p: '/', s: 'ad_nota_es' }), '/|ad_nota_es|persona'));
test('sin origen cuenta como directo', () => assert.equal(fila({ e: 'comprar', p: '/index.html' }), '/|directo|comprar'));
test('los totales salen cifrados y solo los abre la clave', async () => {
  await enviar({ e: 'visita', p: '/' });
  const texto = await (await embudo(new Request('https://x/api/embudo'))).text();
  assert.ok(!texto.includes('visita'));
  const { publicKey, privateKey } = generateKeyPairSync('rsa', { modulusLength: 2048 });
  const [s, iv, c] = cifrar({ a: 1 }, publicKey).split('.').map((x) => Buffer.from(x, 'base64'));
  const d = createDecipheriv('aes-256-gcm', privateDecrypt({ key: privateKey, padding: constants.RSA_PKCS1_OAEP_PADDING, oaepHash: 'sha256' }, s), iv);
  d.setAuthTag(c.subarray(-16));
  assert.deepEqual(JSON.parse(d.update(c.subarray(0, -16)) + d.final()), { a: 1 });
});
