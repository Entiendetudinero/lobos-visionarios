// Pantalla 1 · Entrada: logo, saludo y acceso con el email de compra.
import { entrar } from './api.js';
import { activarTarjeta, tarjetaInstalar } from './guia.js';

const ERRORES = {
  email: 'Revisa el email: parece que le falta algo.',
  sin_compra: 'No encontramos una compra con ese email. Usa el mismo con el que pagaste en Hotmart. Si acabas de comprar, espera un par de minutos y vuelve a intentarlo.',
  red: 'Parece que no hay conexión. Inténtalo de nuevo.',
};

export function render(vista, { ir }) {
  vista.innerHTML = `
    <section class="entrada">
      <img class="entrada-logo" src="img/lobo-512.webp" alt="Lobos Visionarios IA" width="180" height="186">
      <h1>¡Hola familia!</h1>
      <p class="entrada-sub">Domina la IA PRO · <strong>Edición Lobo</strong><br>7 misiones para vender con el celular y la IA.</p>
      ${tarjetaInstalar()}
      <form class="entrada-form" novalidate>
        <label for="email">Tu email de compra</label>
        <input id="email" name="email" type="email" inputmode="email" autocomplete="email"
               autocapitalize="off" spellcheck="false" placeholder="tucorreo@email.com" required>
        <p class="entrada-error" role="alert" hidden></p>
        <button class="boton" type="submit">Entrar a la manada</button>
      </form>
      <p class="entrada-ayuda">¿Problemas para entrar? <a href="https://instagram.com/lobosvisionariosia" target="_blank" rel="noopener">Escríbenos por Instagram</a></p>
    </section>`;

  activarTarjeta(vista);
  const form = vista.querySelector('form');
  const input = form.email;
  const error = form.querySelector('.entrada-error');
  const boton = form.querySelector('button');

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    error.hidden = true;
    boton.disabled = true;
    boton.textContent = 'Entrando…';

    const res = await entrar(input.value);
    if (res.ok) return ir('ruta');

    error.textContent = ERRORES[res.error] || ERRORES.red;
    error.hidden = false;
    boton.disabled = false;
    boton.textContent = 'Entrar a la manada';
    input.focus();
  });
}
