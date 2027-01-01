// Abre los totales cifrados de la web y pinta el embudo. Uso: node embudo.mjs FICHERO CLAVE.pem [dias]
import { constants, createDecipheriv, privateDecrypt } from 'node:crypto';
import { readFileSync } from 'node:fs';

const [, , fichero, clavePem, dias = 30] = process.argv;
const linea = readFileSync(fichero, 'utf8').split(/\s+/).find((x) => /^[\w+/=]{300,}\.[\w+/=]+\.[\w+/=]+$/.test(x));
if (!linea) throw new Error('No hay datos del embudo en ese fichero');
const [sobre, iv, cuerpo] = linea.split('.').map((x) => Buffer.from(x, 'base64'));
const clave = privateDecrypt({ key: readFileSync(clavePem), padding: constants.RSA_PKCS1_OAEP_PADDING, oaepHash: 'sha256' }, sobre);
const d = createDecipheriv('aes-256-gcm', clave, iv);
d.setAuthTag(cuerpo.subarray(-16));
const datos = JSON.parse(Buffer.concat([d.update(cuerpo.subarray(0, -16)), d.final()]));

const tabla = {};
for (const dia of Object.keys(datos).sort().slice(-dias)) {
  for (const [k, n] of Object.entries(datos[dia])) {
    const [pagina, origen, paso] = k.split('|');
    for (const nombre of [`${pagina} · TODO`, `${pagina} · ${origen}`]) {
      tabla[nombre] ??= { visita: 0, persona: 0, oferta: 0, comprar: 0 };
      tabla[nombre][paso] += n;
    }
  }
}
for (const f of Object.values(tabla)) {
  // Sobre personas (tocaron la página), no sobre visitas: ahí también hay robots
  f['% ve oferta'] = f.persona ? Math.round((100 * f.oferta) / f.persona) : null;
  f['% clic'] = f.persona ? Math.round((100 * f.comprar) / f.persona) : null;
}
console.table(tabla);
