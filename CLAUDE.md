# Web de Bola Pádel — instrucciones para Claude

Web de noticias de Bola Pádel (medio de pádel de Luis González). Estática, generada con Python y publicada con GitHub Pages desde la carpeta `docs/` de la rama `main`.

## Regla de oro
Nada se publica sin el OK de Luis. Primero se le enseña la noticia redactada; solo con su visto bueno se hace commit y push.

## Añadir una noticia
1. Luis pasa la noticia como le venga (texto, notas, enlace).
2. Verificar datos (resultados, fechas, rankings) con las herramientas de Padel Analyst o la web. Nunca inventar datos.
3. Crear `contenido/noticias/AAAA-MM-DD-palabras-clave.yml` siguiendo `contenido/_plantilla-noticia.yml`:
   - `es` y `en` completos (el inglés es traducción fiel).
   - Paquete SEO siempre: `slug`, `seo_titulo` (≤60), `seo_descripcion` (120-160), `palabra_clave`.
   - Sin foto propia o con derechos → portada gráfica (`rotulo` corto + `dato`). No usar fotos de terceros.
   - Portada: la última noticia publicada va siempre arriba y la anterior pasa a «Lo último» (decisión de Luis, 20/10). Es automático, no hay que marcar nada. Las opiniones (`seccion: opinion`) entran en ese mismo orden, con la etiqueta «Opinión»: no van en un bloque aparte (Luis, 10/11). Poner siempre `hora` (HH:MM, hora de publicación) para que las del mismo día se ordenen bien.
   - La `hora` también va, escondida, en los datos para Google: JSON-LD (`datePublished`), `article:published_time`, atributos `datetime`, `lastmod` del sitemap, `sitemap-noticias.xml` y RSS, con la zona de Madrid. **El lector nunca ve la hora** (Luis, 24/10): en la página solo sale el día.
   - **Actualizar una noticia ya publicada** (Luis, 30/10): añadir `actualizado: "AAAA-MM-DD HH:MM"` (hora de Madrid) y, si cambia el fondo, una nota al principio del `cuerpo` en los dos idiomas: `> **Actualización, 30 de octubre.** …` (en inglés `> **Update, 30 October.** …`), con enlace a la noticia nueva. En la firma sale «Actualizada el 30 de octubre de 2026» (sin hora) y la fecha va a `dateModified`, `article:modified_time` y al `lastmod` del sitemap. El texto original no se reescribe. Ejemplo: convocatoria de España (baja de Galán → Javi Leal).
4. `python3 construir.py` (avisa si el SEO se sale de rango).
5. Enseñar a Luis el texto. Con su OK: `git add -A && git commit && git push`.
6. Tras el push, pedir a Luis que solicite la indexación: Search Console (`https://search.google.com/search-console?resource_id=sc-domain%3Abolapadel.es`) → lupa de arriba («Inspeccionar cualquier URL») → pegar la URL de la noticia → «Solicitar indexación». Darle la URL de la noticia para copiarla. (El enlace directo `…/search-console/inspect?…` da 404: no usarlo.) Google tarda horas en recoger una noticia nueva; la web es nueva y aún no tiene fuerza en Google.

## Google
- `sitemap.xml` (todas las páginas, con `lastmod`) y `sitemap-noticias.xml` (formato Google News: las noticias publicadas en las 48 h anteriores a la última, en los dos idiomas). Los dos salen en robots.txt. Los dos están enviados en Search Console (propiedad de dominio bolapadel.es; sitemap-noticias.xml desde el 24/10). Al añadir un sitemap, esa propiedad pide la dirección completa (https://bolapadel.es/…), no solo el nombre del archivo.
- Las noticias sin `hora` (las anteriores al 20/10) solo llevan el día; no se inventa la hora.

## Fotos
- Luis está autorizado a usar las fotos de prensa de Premier Padel en Greenfly (portal.greenfly.com, canal 2089 → Biblioteca → Galerías). Hay que iniciar sesión con su cuenta: eso lo hace él, nunca Claude.
- Elegir la foto mirando las etiquetas del archivo (nombres de jugadores) y enseñársela a Luis antes de usarla.
- Descarga: abrir `https://portal.greenfly.com/library/media/<ID>/download?galleryId=<galería>` en el navegador integrado (se guarda en ~/Downloads) y pasarla al espacio de trabajo.
- Gráficas oficiales de terceros (p. ej. las de la FEP) solo si Luis lo pide, con el crédito de la entidad. Si son verticales, para la portada se hace una versión 16:9 con la gráfica entera centrada sobre su propio fondo desenfocado y margen abajo para el crédito (ejemplo: noticia del Mundial, 21/10).
- Imágenes dentro del texto: en el `cuerpo`, una línea aparte con `<figure><img src="/img/noticias/archivo.jpg" alt="…" width="…" height="…" loading="lazy"><figcaption>Imagen: …</figcaption></figure>` (ruta desde la raíz, con línea en blanco antes y después).
- **Capturas de Instagram** (Luis, 2/12: «deberías limpiar la imagen»): recortar la foto de la captura, quitar los iconos de Instagram (p. ej. el de vídeo) rellenando ese hueco con lo que hay alrededor, y ampliarla con superresolución (EDSR x4 de OpenCV: `opencv-contrib-python-headless==4.10.0.84` instalado aparte con `pip --target`, porque OpenCV 5 no lee el modelo; modelo `EDSR_x4.pb` del repo de GitHub Saafke/EDSR_Tensorflow). Crédito: «Nombre / Instagram». Ejemplo: logo de Ale Galán. **Ojo (3/12):** el espacio de trabajo tiene 2 CPU y EDSR tarda muchísimo con fotos de más de ~0,3 MP (una de 1200x675 a x2 llevaba más de 5 min y casi 6 GB de memoria): para esas, FSRCNN (`FSRCNN_x2.pb` / `FSRCNN_x4.pb` del repo Saafke/FSRCNN_Tensorflow, `setModel("fsrcnn", n)`) tarda un segundo; después, reducir con Lanczos y un enfoque suave. Ejemplo: fotos de Galán y Lima en 2019.
- **Díptico** (2/12): si la noticia es de dos jugadores que no tienen foto juntos en Premier Padel (p. ej. una pareja de la época del WPT), se hace un díptico con dos fotos del repo: web 1600x900 (una a cada lado, línea clara en medio) y, aparte, `redes_imagen` 1080x1350 con las dos caras arriba y fundido oscuro abajo para el texto (que el logo no toque ninguna cara). Ejemplo: Salazar y Triay a las Finals.
- Web: lado largo 1600-1750 px, JPEG calidad 72-80, en `estaticos/img/noticias/`. Crédito: «Nombre del fotógrafo / Premier Padel» (sale en el título del archivo en Greenfly). En fotos verticales, ajustar `foco` para no cortar caras.

## Redes (Instagram y TikTok, vía Metricool)
- Decisión de Luis (21/10): cada noticia sale también en Instagram (@bola.padel) y TikTok (@bolapadel_) con una tarjeta (foto + etiqueta + titular + logo), a la mejor hora del día según Metricool.
- **Norma de Luis (30/10): redes siempre en español e inglés.** Cada post es un **carrusel de 2 tarjetas**: primero la española y, deslizando, la inglesa (mismo post: no gasta el doble en Metricool ni duplica el feed). El texto también en los dos idiomas (ver abajo).
- Las tarjetas las genera `redes.py` al construir, en los dos idiomas: `docs/img/redes/<slug-es>-ig.jpg` y `<slug-en>-ig.jpg` (1080x1350), y `-tt.jpg` (1080x1920, con margen abajo y a la derecha para los botones de TikTok). La inglesa usa el titular y la sección de `en` y «Photo:» en el crédito. El rótulo de la etiqueta verde se traduce en `portada.rotulo_en` (sin él, solo sale «News») y el dato de la portada gráfica en `portada.dato_en` (sin él, se usa el español). Por eso el slug en inglés tiene que ser distinto del español (construir.py lo comprueba). Fuentes en `herramientas/fuentes/`. Para verlas sin construir: `python3 redes.py` (salen en `herramientas/prueba-redes/`, no se sube).
- **Tarjeta de TikTok (Luis, 18/11: «Siempre pasa igual. Incluso el logo de Bola Pádel se corta arriba»).** En la app, TikTok tapa los ~280 px de arriba de la tarjeta (hora y buscador) y, desde ~1730 px, el texto del post; a la derecha, los botones. Por eso la -tt lleva el logo y la foto por debajo de `TT_TOPE` (redes.py), **la foto entera** (sin recortarla por arriba) sobre la misma foto desenfocada de fondo y el texto encima de la parte de abajo con un degradado suave. Nada de bloque oscuro debajo de la foto (a Luis no le gusta). Para comprobar cómo se ve: simular la pantalla de TikTok (tarjeta escalada ×1,097 y subida 38 px, con la barra del buscador arriba).
- **Si el titular o la etiqueta tapan una cara en la tarjeta de Instagram** (Luis, 15/11): en `portada`, `redes_zoom` (p. ej. 1.25) amplía la foto y `redes_foco` (p. ej. "65% 100%") la mueve; con el foco vertical al 100 % la foto sube y las caras quedan por encima del texto. Solo afecta a la tarjeta -ig (la web y TikTok usan `foco`). Ejemplo: final del Dubái P1.
- **Foto distinta para redes** (Luis, 23/11): en `portada`, `redes_imagen` (ruta como `imagen`), `redes_credito` y `redes_imagen_foco` hacen que las tarjetas -ig/-tt usen otra foto; la web sigue con `imagen`. Ejemplo: Lamperti en Acapulco (celebración en la web, foto de blanco en redes).
- Texto para redes: en la noticia, bloque `redes.texto` (ver plantilla). Corto, con la voz de Bola Pádel, sin clickbait. Primero en español, terminando en «La tienes entera en bolapadel.es»; debajo, tras una línea en blanco, la versión inglesa empezando por 🇬🇧 y terminando en «Full story at bolapadel.es/en»; al final, una sola vez, 3-5 hashtags.
- Se enseña a Luis junto con la noticia (texto web + las dos tarjetas + texto de redes). Publicar en redes necesita su OK, igual que la web.
- Con el OK y la web ya subida: como imágenes usar `https://raw.githubusercontent.com/Bolapadel/bolapadel-web/main/docs/img/redes/<slug-es>-ig.jpg` y `…/<slug-en>-ig.jpg` (disponibles nada más hacer push y comprobables con curl; bolapadel.es no se alcanza desde el espacio de trabajo; Metricool copia las imágenes a su servidor), pedir a Metricool `getBestTimeToPostByNetwork` (marca 5619697, Europe/Madrid) para instagram y tiktok desde ahora hasta fin del día (si es tarde, el día siguiente) y programar con `createScheduledPost` **dos publicaciones**: una de Instagram (POST, `media` = [tarjeta -ig española, tarjeta -ig inglesa]) y otra de TikTok (`media` = [tarjeta -tt española, tarjeta -tt inglesa], `photoCoverIndex` 0 y un `title`). Apuntar fecha y hora en `redes.instagram` / `redes.tiktok` del YAML.
- Carrusel especial (si Luis pide otras imágenes en el post, en vez de las tarjetas): preparar las diapositivas en `estaticos/img/redes/<slug>-1-ig.jpg`, `-2-ig.jpg`… (1080x1350) y `-1-tt.jpg`, `-2-tt.jpg`… (1080x1920, imagen con margen para la interfaz de TikTok); al construir se copian a `docs/img/redes/`. En Metricool se pasan todas en `media`, en el orden del carrusel (TikTok: `photoCoverIndex` 0 y un `title`). Preguntar a Luis si quiere añadir también la versión inglesa.

## Publicidad
- Decisión de Luis (22/10): en la **portada**, PadelPROShop fijo encima de la noticia principal y Samogrip fijo debajo de «Lo último». En **cada noticia**, PadelPROShop justo después del texto (tras la firma) y Samogrip después del recuadro de la newsletter. **Nunca publicidad en medio del texto** (Luis, 22/10).
- Todo se configura en `sitio.yml` → `publicidad` (`portada_arriba`, `portada_abajo`, `noticias_final`, `noticias_abajo` y la lista `banners` con marca, enlace, imagen 1200x300, imagen_movil 770x300 y alt). Imágenes en `estaticos/img/publicidad/`. Siempre con la etiqueta «Publicidad» y `rel="sponsored"`.
- **Campañas con fecha** (18/11): un banner con `desde` / `hasta` (AAAA-MM-DD, ambos incluidos) en `banners` sustituye al banner normal de su misma marca mientras está vigente y desaparece solo al acabar (`banners_vigentes` en construir.py; la construcción del podcast corre dos veces al día, así que el cambio sale en la siguiente). Primera: Black Week de PadelPROShop, 16-29/11/2026 (banner hecho a partir de la gráfica oficial que mandó la tienda; enlace de descuento con `utm_` que les dio PadelPROShop).
- Las versiones móviles son la parte del banner con el logo y el código, para que se lea.
- **Banner fijo de PadelPROShop** (Luis, 1/12: el anterior, negro con píldora azul y jugador, era «horroroso»; le gustaba el de la Black Week): lo hizo Claude con el estilo de la Black Week (negro con luz dorada, cupón en forma de ticket, «Tu próxima pala», «-10 % Código dto: BOLAPADEL»; en ordenador, círculo crema «Ir a la tienda»). Logo sacado del banner anterior. Sin fotos de palas de otras marcas (Acepad es colaboradora). Fuente: Plus Jakarta Sans. El banner de Samogrip lo rediseñó Claude a partir del de Luis (fondo kraft, cupón BOLAPADEL10).

## Podcast
- Los episodios salen solos: `.github/workflows/podcast.yml` ejecuta `podcast.py` dos veces al día, lee el RSS de Spotify for Creators y el de YouTube (datos en `sitio.yml`), los une por título/número/fecha y guarda `contenido/podcast/episodios.json`. Luego construye y publica.
- Los clips y shorts (< 20 min) no entran. Para ocultar un episodio: `"oculto": true` en el JSON.
- De las descripciones se quita la publicidad y los enlaces a redes (lista `CORTES` en `podcast.py`).
- El vídeo de YouTube solo se carga si el lector pulsa «Ver el episodio» (youtube-nocookie), para no meter cookies.

## Tono editorial
Frases cortas, directo, confesional, estilo Isra Bravo. Nada de clickbait ni lenguaje corporativo. Respeto total a jugadores, representantes y sus entornos. Sin párrafos-bloque. Bola Pádel y Padelkora son marcas separadas: no mezclarlas.

**Despedidas primero** (Luis, 28/11: «Enfoca más en Ale Salazar al ser su despedida del pádel profesional»): si en la noticia hay una despedida (el último torneo de una leyenda), el titular, la portada y las redes van de esa despedida, aunque haya noticia del cuadro masculino. Lo demás queda en un bloque aparte. Ejemplo: Ale Salazar a las Finals de Barcelona, con Libaak en segundo plano.

## Estructura
- `sitio.yml` — configuración (URL, dominio, redes, MailerLite, podcast, textos).
- `contenido/noticias/` — una noticia por archivo YAML.
- `plantillas/` — HTML (Jinja2). `estaticos/` — CSS, fuentes, imágenes.
- `construir.py` — genera `docs/`. `--preview` = vista previa con enlaces a index.html y aviso de prueba (no subir a GitHub en ese modo).
- Dependencias: `pip install jinja2 markdown pyyaml pillow`.
