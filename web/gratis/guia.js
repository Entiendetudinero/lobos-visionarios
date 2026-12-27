/* Guía gratis: test, calculadora y copiar prompts */
(function () {
  var MINAS = {
    infoproductos: ['Infoproductos', 'Ya sabes algo que a otros les cuesta. Es la forma más barata y directa de aprender a vender.'],
    dropshipping: ['Dropshipping', 'Te gusta más vender que crear y puedes poner algo de dinero para probar. Haz bien las cuentas antes.'],
    inteligentes: ['Productos inteligentes', 'Te divierte trastear con la IA. Úsala para quitarle a alguien una tarea pesada.'],
    youtube: ['Canales de YouTube automatizados', 'Tienes paciencia y te gusta contar cosas. Es lento, pero cada video sigue trabajando después de publicado.']
  };
  var I = 'infoproductos', D = 'dropshipping', P = 'inteligentes', Y = 'youtube';
  // Cada opción suma puntos: {mina: puntos}
  var PREGUNTAS = [
    ['¿Cuánto dinero puedes arriesgar para probar?', [
      ['Nada, ahora mismo cero', [[I, 2], [P, 2], [Y, 1], [D, -5]]],
      ['Hasta unos 50 USD', [[I, 1], [P, 1], [Y, 1]]],
      ['Más de 200 USD, y si los pierdo no pasa nada', [[D, 3]]]]],
    ['¿Qué te sale mejor?', [
      ['Explicar o enseñar algo que sé hacer', [[I, 3]]],
      ['Vender y tratar con gente', [[D, 3], [I, 1]]],
      ['Trastear con apps y con la IA', [[P, 3]]],
      ['Contar historias', [[Y, 3]]]]],
    ['¿Cuánto puedes esperar para ver si funciona?', [
      ['Quiero una respuesta en semanas', [[I, 2], [D, 1], [P, 1]]],
      ['Unos meses', [[P, 1], [D, 1], [Y, 1]]],
      ['Un año, si voy viendo avances', [[Y, 3]]]]],
    ['¿Qué te daría más pereza?', [
      ['Atender paquetes y devoluciones', [[I, 1], [P, 1], [Y, 1], [D, -3]]],
      ['Publicar cada semana durante meses', [[Y, -3], [I, 1], [P, 1]]],
      ['Escribir o grabar lo que sé', [[I, -2], [D, 1], [P, 1]]],
      ['Probar herramientas nuevas', [[P, -3], [I, 1], [D, 1]]]]]
  ];
  var caja = document.getElementById('caja-test'), paso, puntos;

  function el(tag, clase, texto) {
    var e = document.createElement(tag);
    if (clase) e.className = clase;
    if (texto) e.textContent = texto;
    return e;
  }
  function empezar() { paso = 0; puntos = {}; Object.keys(MINAS).forEach(function (m) { puntos[m] = 0; }); pintar(false); }
  function pintar(enfocar) {
    caja.textContent = '';
    if (paso === PREGUNTAS.length) return resultado();
    var p = PREGUNTAS[paso], t = el('p', 'preg', p[0]);
    t.tabIndex = -1;
    caja.append(el('p', 'paso', 'Pregunta ' + (paso + 1) + ' de ' + PREGUNTAS.length), t);
    p[1].forEach(function (o) {
      var b = el('button', 'op', o[0]);
      b.type = 'button';
      b.onclick = function () { o[1].forEach(function (x) { puntos[x[0]] += x[1]; }); paso++; pintar(true); };
      caja.append(b);
    });
    if (enfocar) t.focus({ preventScroll: true });
  }
  function resultado() {
    var id = Object.keys(MINAS).reduce(function (a, b) { return puntos[b] > puntos[a] ? b : a; });
    var d = el('div', 'res'), a = el('a', 'btn', 'Ver mis primeros pasos'), g = el('b', 'g', MINAS[id][0]), r = el('button', 'otra', 'Repetir el test');
    g.tabIndex = -1;
    a.href = '#' + id;
    a.onclick = function () { document.getElementById(id).open = true; };
    r.type = 'button';
    r.onclick = empezar;
    d.append(el('p', 'paso', 'Tu mina para empezar'), g, el('p', '', MINAS[id][1]), a, r);
    caja.append(d);
    g.focus({ preventScroll: true });
  }
  empezar();

  // Enlaces directos (#dropshipping…) abren su bloque
  function abrir() { var d = document.getElementById(location.hash.slice(1)); if (d && d.tagName === 'DETAILS') { d.open = true; d.scrollIntoView(); } }
  addEventListener('hashchange', abrir);
  abrir();

  // Calculadora: comisión aproximada 9,9 % + 1 USD
  var precio = document.getElementById('precio'), meta = document.getElementById('meta');
  function cuentas() {
    var neto = precio.value * (1 - 0.099) - 1, n = Math.ceil(meta.value / neto);
    document.getElementById('v-precio').textContent = precio.value + ' USD';
    document.getElementById('v-meta').textContent = meta.value + ' USD';
    document.getElementById('v-ventas').textContent = n + (n === 1 ? ' venta' : ' ventas');
    document.getElementById('v-neto').textContent = 'Te quedan unos ' + neto.toFixed(2).replace('.', ',') + ' USD por venta.';
  }
  precio.oninput = meta.oninput = cuentas;
  cuentas();

  // Copiar prompts
  document.querySelectorAll('.pr').forEach(function (c) {
    var b = el('button', '', 'Copiar prompt');
    b.type = 'button';
    b.onclick = function () {
      var t = c.querySelector('pre').textContent;
      (navigator.clipboard ? navigator.clipboard.writeText(t) : Promise.reject()).catch(function () {
        var a = document.createElement('textarea');
        a.value = t; document.body.appendChild(a); a.select();
        var ok = document.execCommand('copy'); a.remove();
        if (!ok) throw 0;
      }).then(function () { b.textContent = '¡Copiado! Pégalo en tu IA'; b.className = 'ok'; },
        function () { b.textContent = 'Mantén pulsado el texto para copiarlo'; })
        .then(function () { setTimeout(function () { b.textContent = 'Copiar prompt'; b.className = ''; }, 2500); });
    };
    c.appendChild(b);
  });
})();
