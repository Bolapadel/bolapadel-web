/* Contador de visitas de bolapadel.es (GoatCounter): sin cookies.
   Lo cargan todas las páginas de la web y las dos revistas. construir.py pone aquí el código de la cuenta
   (sitio.yml → contador). Sin código, o fuera de bolapadel.es, no hace nada. */
(function () {
  var CODIGO = '%CONTADOR%';
  if (!/^[a-z0-9-]+$/.test(CODIGO) || !/^(www\.)?bolapadel\.es$/.test(location.hostname)) return;

  var s = document.createElement('script');
  s.async = true;
  s.src = '/cuenta.js'; // count.js de GoatCounter, copia propia (licencia ISC)
  s.setAttribute('data-goatcounter', 'https://' + CODIGO + '.goatcounter.com/count');
  var espera = [], listo = false;
  s.onload = function () { listo = true; espera.forEach(manda); espera = []; };
  document.head.appendChild(s); // la visita a la página la cuenta sola

  function manda(e) { try { window.goatcounter.count(e); } catch (x) {} }
  function suceso(nombre, titulo) {
    var e = { path: nombre, title: titulo, event: true };
    if (listo) manda(e); else espera.push(e);
  }

  var ruta = location.pathname;
  var revista = ruta.indexOf('/especial-2026') === 0 ? 'es' : ruta.indexOf('/en/2026-special') === 0 ? 'en' : '';
  var idioma = revista || (ruta.indexOf('/en') === 0 ? 'en' : 'es');

  // Descargas del PDF y pulsaciones en enlaces que salen de la web (marcas, redes…)
  function pulsa(ev) {
    var a = ev.target && ev.target.closest && ev.target.closest('a[href]');
    if (!a || (ev.type === 'auxclick' && ev.button !== 1)) return;
    if (/\.pdf$/i.test(a.pathname)) { suceso('pdf-' + idioma, 'Descarga del PDF (' + idioma.toUpperCase() + ')'); return; }
    if (!/^https?:$/.test(a.protocol) || /(^|\.)bolapadel\.es$/.test(a.hostname)) return;
    var sitio = a.hostname.replace(/^www\./, '');
    suceso((revista ? 'revista-' + revista : 'web-' + idioma) + '-sale-a-' + sitio, 'Clic hacia ' + sitio + (revista ? ' desde la revista' : ' desde la web'));
  }
  document.addEventListener('click', pulsa, true);
  document.addEventListener('auxclick', pulsa, true);

  // En la revista: cada página que alguien tiene delante 4 segundos seguidos (una vez por visita)
  if (!revista) return;
  var vistas = {}, reloj;
  function mira() {
    clearTimeout(reloj);
    if (document.visibilityState !== 'visible') return;
    reloj = setTimeout(function () {
      var b = document.querySelector('#num b');
      (b ? b.textContent.split('-') : []).forEach(function (n) {
        if (!/^\d+$/.test(n) || vistas[n]) return;
        vistas[n] = 1;
        suceso('revista-' + revista + '-pag-' + ('00' + n).slice(-3), 'Revista (' + revista.toUpperCase() + '), página ' + n);
      });
    }, 4000);
  }
  function empieza() {
    var num = document.getElementById('num');
    if (!num) return;
    new MutationObserver(mira).observe(num, { childList: true });
    document.addEventListener('visibilitychange', mira);
    mira();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', empieza); else empieza();
})();
