/* Descargar la revista a cambio de apuntarse a la newsletter.
   Lo usan la portada de la web y la propia revista: rellena cualquier caja con el atributo data-descarga. */
(function () {
  var base = document.currentScript.src.replace(/[^\/]*$/, '');
  var ingles = document.documentElement.lang === 'en';
  var PDF = base + (ingles ? 'Bola-Padel-2026-Special.pdf' : 'Especial-Bola-Padel-2026.pdf');
  var T = ingles ? {
    pdf: 'Download PDF (13 MB)', dentro: 'Here it is', ya: 'You\u2019re already on the newsletter. The magazine is yours.',
    titulo: 'Take it with you', texto: 'Join the Bola P\u00e1del newsletter and download the magazine as a PDF. One email a week, in Spanish. It\u2019s free, and you can unsubscribe any time.',
    correo: 'Your email', boton: 'Sign up and download', enviando: 'Signing up\u2026', error: 'Something went wrong. Check your email address and try again in a moment.',
    ok: 'Your download starts by itself. If it\u2019s your first time, I\u2019ve just sent you an email. Open it and confirm: without that, you\u2019re not on the list.', prueba: 'This is only a test: nobody has been signed up.', aqui: 'On the website, the PDF downloads here'
  } : {
    pdf: 'Descargar PDF (13 MB)', dentro: 'Aquí la tienes', ya: 'Ya estás en la newsletter. La revista es tuya.',
    titulo: 'Llévatela en PDF', texto: 'Apúntate a la newsletter de Bola Pádel y te la descargas. Un correo a la semana, gratis, y te das de baja cuando quieras.',
    correo: 'Tu correo', boton: 'Apuntarme y descargar', enviando: 'Apuntando…', error: 'No se ha podido completar. Revisa el correo y vuelve a intentarlo en un momento.',
    ok: 'La descarga empieza sola. Si es tu primera vez, te acabo de mandar un correo. Ábrelo y confirma: sin eso no entras en la lista.', prueba: 'Esto es una prueba: no se ha apuntado a nadie.', aqui: 'En la web, aquí baja el PDF'
  };
  var ALTA = 'https://assets.mailerlite.com/jsonp/1451964/forms/186985958894208872/subscribe'; // el mismo formulario de MailerLite que ya usa la web
  var enWeb = /(^|\.)bolapadel\.es$/.test(location.hostname);
  var guardado = function () { try { return localStorage.getItem('bp-suscrito') === '1'; } catch (e) { return false; } };
  var guarda = function () { try { localStorage.setItem('bp-suscrito', '1'); } catch (e) {} };

  function lista(caja, texto) { // ya está dentro: el botón de descarga
    caja.innerHTML = '<p class="descarga__titulo"></p><p class="descarga__texto"></p><a class="boton descarga__pdf">' + T.pdf + '</a>';
    caja.children[0].textContent = T.dentro;
    caja.children[1].textContent = texto;
    var a = caja.lastChild;
    if (enWeb) { a.href = PDF; a.setAttribute('download', ''); }
    else { a.setAttribute('role', 'button'); a.onclick = function () { a.textContent = T.aqui; }; }
    return a;
  }

  function pinta(caja) {
    if (guardado()) { lista(caja, T.ya); return; }
    caja.innerHTML =
      '<p class="descarga__titulo">' + T.titulo + '</p>' +
      '<p class="descarga__texto">' + T.texto + '</p>' +
      '<form class="descarga__form"><label class="vh" for="descarga-correo">' + T.correo + '</label>' +
      '<input id="descarga-correo" type="email" name="fields[email]" placeholder="' + T.correo + '" required autocomplete="email">' +
      '<input type="hidden" name="ml-submit" value="1"><input type="hidden" name="anticsrf" value="true">' +
      '<button type="submit" class="boton">' + T.boton + '</button></form>' +
      '<p class="descarga__msg" role="status" hidden></p>';
    var f = caja.querySelector('form'), b = f.querySelector('button'), msg = caja.querySelector('.descarga__msg');
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var datos = new FormData(f), original = b.textContent;
      b.disabled = true; b.textContent = T.enviando; msg.hidden = true;
      var fin = function (ok) {
        b.disabled = false; b.textContent = original;
        if (!ok) { msg.textContent = T.error; msg.hidden = false; return; }
        if (enWeb) guarda();
        var a = lista(caja, enWeb ? T.ok : T.prueba);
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
