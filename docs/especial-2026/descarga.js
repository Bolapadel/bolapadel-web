/* Descargar la revista a cambio de apuntarse a la newsletter.
   Lo usan la portada de la web y la propia revista: rellena cualquier caja con el atributo data-descarga. */
(function () {
  var base = document.currentScript.src.replace(/[^\/]*$/, '');
  var PDF = base + 'Especial-Bola-Padel-2026.pdf';
  var ALTA = 'https://assets.mailerlite.com/jsonp/1451964/forms/186985958894208872/subscribe'; // el mismo formulario de MailerLite que ya usa la web
  var enWeb = /(^|\.)bolapadel\.es$/.test(location.hostname);
  var guardado = function () { try { return localStorage.getItem('bp-suscrito') === '1'; } catch (e) { return false; } };
  var guarda = function () { try { localStorage.setItem('bp-suscrito', '1'); } catch (e) {} };

  function lista(caja, texto) { // ya está dentro: el botón de descarga
    caja.innerHTML = '<p class="descarga__titulo"></p><p class="descarga__texto"></p><a class="boton descarga__pdf">Descargar PDF (13 MB)</a>';
    caja.children[0].textContent = 'Aquí la tienes';
    caja.children[1].textContent = texto;
    var a = caja.lastChild;
    if (enWeb) { a.href = PDF; a.setAttribute('download', ''); }
    else { a.setAttribute('role', 'button'); a.onclick = function () { a.textContent = 'En la web, aquí baja el PDF'; }; }
    return a;
  }

  function pinta(caja) {
    if (guardado()) { lista(caja, 'Ya estás en la newsletter. La revista es tuya.'); return; }
    caja.innerHTML =
      '<p class="descarga__titulo">Llévatela en PDF</p>' +
      '<p class="descarga__texto">Apúntate a la newsletter de Bola Pádel y te la descargas. Un correo a la semana, gratis, y te das de baja cuando quieras.</p>' +
      '<form class="descarga__form"><label class="vh" for="descarga-correo">Tu correo</label>' +
      '<input id="descarga-correo" type="email" name="fields[email]" placeholder="Tu correo" required autocomplete="email">' +
      '<input type="hidden" name="ml-submit" value="1"><input type="hidden" name="anticsrf" value="true">' +
      '<button type="submit" class="boton">Apuntarme y descargar</button></form>' +
      '<p class="descarga__msg" role="status" hidden></p>';
    var f = caja.querySelector('form'), b = f.querySelector('button'), msg = caja.querySelector('.descarga__msg');
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var datos = new FormData(f), original = b.textContent;
      b.disabled = true; b.textContent = 'Apuntando…'; msg.hidden = true;
      var fin = function (ok) {
        b.disabled = false; b.textContent = original;
        if (!ok) { msg.textContent = 'No se ha podido completar. Revisa el correo y vuelve a intentarlo en un momento.'; msg.hidden = false; return; }
        if (enWeb) guarda();
        var a = lista(caja, enWeb ? 'La descarga empieza sola. Si es tu primera vez, te acabo de mandar un correo. Ábrelo y confirma: sin eso no entras en la lista.' : 'Esto es una prueba: no se ha apuntado a nadie.');
        if (enWeb) a.click(); else a.focus();
      };
      if (!enWeb) { setTimeout(function () { fin(true); }, 500); return; }
      fetch(ALTA, { method: 'POST', body: datos })
        .then(function (r) { return r.json(); })
        .then(function (j) { fin(!!(j && j.success)); })
        .catch(function () {
          // si el navegador no deja leer la respuesta, se envía igualmente sin leerla
          fetch(ALTA, { method: 'POST', body: datos, mode: 'no-cors' }).then(function () { fin(true); }, function () { fin(false); });
        });
    });
  }
  window.descargaRevista = pinta;
  var arranca = function () { document.querySelectorAll('[data-descarga]').forEach(pinta); };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', arranca); else arranca();
})();
