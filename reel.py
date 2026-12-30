"""Reel de cada noticia para Instagram y TikTok: un vídeo vertical con el titular en español y después en inglés.

Norma de Luis (30/12/2026): lo que en redes lleve varias imágenes va en reel, no en carrusel, porque llega a más gente nueva.

Uso:  python3 reel.py                     la última noticia publicada
      python3 reel.py <slug-es> [carpeta] una en concreto; sale <carpeta>/<slug-es>.mp4 (por defecto, herramientas/prueba-redes/)
      python3 reel.py <slug-es> --mira    una hoja con fotogramas, sin hacer el vídeo

1080x1920, 30 fps, 10,8 s, H.264 + AAC. Mismo diseño que la tarjeta -tt de redes.py: la foto entera sobre la misma foto
desenfocada, sin bloque oscuro, y el texto donde no lo tapan ni Instagram ni TikTok. Vale para las dos redes.
Opcional en el YAML: portada.reel_imagen2 (+ reel_foco2), otra foto para la parte en inglés.
Necesita Pillow, numpy y ffmpeg. El sonido (herramientas/reel/sonido.m4a, lo hace sonido.py) es siempre el mismo: un peloteo.
"""
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import redes
from redes import (AZUL, BLANCO, LIMA, LIMA_CLARO, NOCHE, SOBRE_LIMA, _ajustar_titular, _degradado, _foco, _fondo_grafico,
                   _fuente, _recortar)

RAIZ = Path(__file__).resolve().parent
W, H, FPS = 1080, 1920, 30
T_EN, T_FIN, FIN = 4.7, 9.0, 10.8  # cuándo entra el inglés, cuándo el cierre y cuánto dura
LADO, DERECHA = 64, 150            # márgenes: a la derecha van los botones de la aplicación
Y_FOTO, Y_PIE = 286, 1500          # Instagram y TikTok tapan lo de arriba y lo de abajo


SUELTAS = set("a al con de del e el en la las lo los o por que se su sus un una y and at by for in of on or the to with".split())


def sal(x):
    return 1 - (1 - min(1, max(0, x))) ** 3


def rebote(x):
    x = min(1, max(0, x))
    return 0 if x == 0 else 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2


def _titular(texto, ancho, d):
    """El titular lo más grande que quepa y con las líneas parejas, para que no quede una palabra suelta abajo."""
    for lineas_max, grande, minimo in ((4, 116, 88), (5, 100, 76), (6, 84, 56)):
        f, lineas, tam = _ajustar_titular(texto, ancho, lineas_max, d, grande=grande, minimo=minimo)
        if " ".join(lineas) == " ".join(texto.split()) and all(d.textlength(l, font=f) <= ancho for l in lineas):
            break
    # reparto en el mismo número de líneas: lo más parejo posible y sin dejar un «de» o un «y» al final de línea
    pal, L = texto.split(), len(lineas)
    w = [[d.textlength(" ".join(pal[i:j]), font=f) for j in range(len(pal) + 1)] for i in range(len(pal))]
    tope = max(d.textlength(l, font=f) for l in lineas)

    @lru_cache(None)
    def reparte(i, quedan):
        if quedan == 0:
            return (0, ()) if i == len(pal) else (float("inf"), ())
        mejor = (float("inf"), ())
        for j in range(i + 1, len(pal) - quedan + 2):
            if w[i][j] > ancho:
                break
            resto = reparte(j, quedan - 1)
            coste = (tope - w[i][j]) ** 2 + (tope * tope * .06 if quedan > 1 and pal[j - 1].lower() in SUELTAS else 0) + resto[0]
            if coste < mejor[0]:
                mejor = (coste, (" ".join(pal[i:j]),) + resto[1])
        return mejor

    coste, reparto = reparte(0, L)
    return f, list(reparto) if reparto else lineas, tam


class Escena:
    """La noticia en un idioma: foto con zoom lento y texto que entra línea a línea."""

    def __init__(self, n, idioma, imagenes, segunda=False):
        p = dict(n["portada"])
        v = n[idioma]
        if p.get("redes_imagen"):
            p.update(imagen=p["redes_imagen"], credito=p.get("redes_credito") or p.get("credito"),
                     foco=p.get("redes_imagen_foco") or p.get("foco"))
        if segunda and p.get("reel_imagen2"):
            p.update(imagen=p["reel_imagen2"], foco=p.get("reel_foco2") or "50% 50%")
        self.foto = None
        if p.get("imagen") and not p["imagen"].startswith("http"):
            foto = Image.open(imagenes / p["imagen"]).convert("RGB")
            foco = p.get("foco") or "50% 50%"
            self.foco = _foco(foco)
            fondo = _recortar(foto, W, H, foco).resize((270, 480)).filter(ImageFilter.GaussianBlur(11)).resize((W, H), Image.BICUBIC)
            self.fondo = np.asarray(Image.blend(fondo, Image.new("RGB", (W, H), NOCHE), .35), np.float32)
            self.alto = min(round(W * foto.height / foto.width), Y_PIE + 120 - Y_FOTO)
            self.foto = _recortar(foto, round(W * 1.12), round(self.alto * 1.12), foco)
            borde = np.ones((self.alto, 1, 1), np.float32)
            a, b = min(70, self.alto // 4), min(200, self.alto // 3)
            borde[:a, 0, 0] = np.linspace(0, 1, a)
            borde[-b:, 0, 0] = np.linspace(1, 0, b)
            self.borde = borde
            velo = None
        else:
            self.fondo = np.asarray(_fondo_grafico(W, H).convert("RGB"), np.float32)
            velo = _degradado(W, H, 1, 2, NOCHE, 0)
        self.noche = np.array(NOCHE, np.float32)

        # ---- piezas de texto, ya dibujadas ----
        d = ImageDraw.Draw(Image.new("RGB", (8, 8)))
        ancho = W - LADO - DERECHA
        f, lineas, tam = _titular(v["titulo"], ancho, d)
        paso = round(tam * 1.02)
        self.y_linea = Y_PIE - 58
        y = self.y_linea - 40 - paso * len(lineas)
        self.piezas = []
        for i, t in enumerate(lineas):
            im = Image.new("RGBA", (ancho + 30, round(tam * 1.62)), (0, 0, 0, 0))
            ImageDraw.Draw(im).text((0, 0), t, font=f, fill=BLANCO)
            self.piezas.append((im, LADO, y + i * paso, .22 + i * .075))
        rot = ((p.get("rotulo") if idioma == "es" else p.get(f"rotulo_{idioma}")) or "").strip()
        sec = v["seccion_nombre"]
        eti = (sec if not rot or rot.lower() == sec.lower() else f"{sec} · {rot}").upper()
        fe = _fuente("SairaCondensed-Bold", 40)
        an = round(d.textlength(eti, font=fe)) + 44
        self.eti = Image.new("RGBA", (an, 62), (0, 0, 0, 0))
        de = ImageDraw.Draw(self.eti)
        de.rounded_rectangle([0, 0, an - 1, 61], radius=7, fill=LIMA)
        de.text((22, 6), eti, font=fe, fill=SOBRE_LIMA)
        self.y_eti = y - 40 - 62
        velo = velo or _degradado(W, H, self.y_eti - 190, y + 170, NOCHE, 212, curva=1.25)
        velo = np.array(velo.split()[3], np.float32)
        if self.foto is not None:  # sombra suave alrededor del logo, sin escalón
            u = np.clip(np.arange(H, dtype=np.float32) - (Y_FOTO + 80), -230, 230) / 230
            velo = np.maximum(velo, (92 * np.cos(u * np.pi / 2) ** 2)[:, None])
        self.velo = (velo / 255)[..., None]
        self.ancho = ancho
        self.pie = Image.new("RGBA", (ancho, 60), (0, 0, 0, 0))
        dp = ImageDraw.Draw(self.pie)
        dp.text((0, 0), "bolapadel.es" + ("" if idioma == "es" else "/en"), font=_fuente("Saira-SemiBold", 38), fill=LIMA_CLARO)
        if self.foto is not None and p.get("credito"):
            fc = _fuente("Saira-Medium", 23)
            c = ("Foto: " if idioma == "es" else "Photo: ") + p["credito"]
            dp.text((ancho - dp.textlength(c, font=fc), 16), c, font=fc, fill=(255, 255, 255, 200))
        dato = (p.get(f"dato_{idioma}") if idioma != "es" else None) or p.get("dato")
        self.dato = dato if self.foto is None else None

    def cuadro(self, t, t_foto, reloj):
        """t: segundos desde que entra este idioma; t_foto: para el zoom de la foto; reloj: 0 a 1, lo que lleva este idioma."""
        q = self.fondo.copy()
        if self.foto is not None:
            z = 1.12 / (1 + .010 * t_foto + .05 * (1 - sal(t_foto / .7)))  # lento hacia dentro, con un tirón al empezar
            fw, fh = self.foto.size
            cw, ch = W * z, self.alto * z
            x0, y0 = (fw - cw) * self.foco[0], (fh - ch) * self.foco[1]
            im = self.foto.transform((W, self.alto), Image.AFFINE, (z, 0, x0, 0, z, y0), Image.BICUBIC)
            zona = q[Y_FOTO:Y_FOTO + self.alto]
            zona += (np.asarray(im, np.float32) - zona) * self.borde
        q += (self.noche - q) * self.velo
        im = Image.fromarray(q.clip(0, 255).astype(np.uint8))
        # etiqueta: se abre de izquierda a derecha
        a = round(self.eti.width * sal((t - .06) / .34))
        if a > 2:
            r = self.eti.crop((0, 0, a, 62))
            im.paste(r, (LADO, self.y_eti), r)
        for pz, x, y, t0 in self.piezas:  # cada línea sube desde debajo de su renglón
            e = sal((t - t0) / .42)
            if e > 0:
                dy = round((1 - e) * pz.height)
                r = pz.crop((0, 0, pz.width, pz.height - dy))
                im.paste(r, (x, y + dy), r)
        d = ImageDraw.Draw(im)
        a = round(110 * sal((t - .55) / .5) + (self.ancho - 110) * min(1, max(0, reloj)))
        if a > 1:
            d.rectangle([LADO, self.y_linea, LADO + a, self.y_linea + 6], fill=LIMA)
        e = sal((t - .65) / .45)
        if e > 0:
            r = self.pie.copy()
            r.putalpha(r.split()[3].point(lambda x: round(x * e)))
            im.paste(r, (LADO, self.y_linea + 24), r)
        if self.dato:
            d.text((LADO, 560), self.dato, font=_fuente("SairaCondensed-ExtraBold", 78), fill=LIMA_CLARO)
        return im


class Cierre:
    def __init__(self, logo):
        self.fondo = _fondo_grafico(W, H).convert("RGB")
        self.logo = logo.resize((560, 560), Image.LANCZOS)

    def cuadro(self, t):
        im = self.fondo.copy()
        e = rebote((t - .10) / .5)
        if e > 0:
            m = max(4, round(400 * e))
            l = self.logo.resize((m, m), Image.LANCZOS)
            im.paste(l, (W // 2 - m // 2, 700 - m // 2), l)
        d = ImageDraw.Draw(im)
        for txt, y, f, col, t0 in (("La tienes entera en", 980, _fuente("Saira-SemiBold", 50), BLANCO, .30),
                                   ("Full story at bolapadel.es/en", 1262, _fuente("Saira-Medium", 40), (214, 227, 245), .55)):
            e = sal((t - t0) / .4)
            if e > 0:
                c = Image.new("RGBA", (W, 80), (0, 0, 0, 0))
                ImageDraw.Draw(c).text(((W - d.textlength(txt, font=f)) / 2, 4), txt, font=f, fill=tuple(col) + (round(255 * e),))
                im.paste(c, (0, y + round((1 - e) * 26)), c)
        e = rebote((t - .38) / .42)
        if e > 0:
            f = _fuente("SairaCondensed-ExtraBold", 104)
            an = round(d.textlength("bolapadel.es", font=f)) + 96
            b = Image.new("RGBA", (an, 156), (0, 0, 0, 0))
            db = ImageDraw.Draw(b)
            db.rounded_rectangle([0, 0, an - 1, 155], radius=16, fill=LIMA)
            db.text((an / 2, 74), "bolapadel.es", font=f, fill=SOBRE_LIMA, anchor="mm")
            b = b.resize((max(4, round(an * e)), max(4, round(156 * e))), Image.LANCZOS)
            im.paste(b, (W // 2 - b.width // 2, 1152 - b.height // 2), b)
        return im


INCL = 340  # inclinación de la cortinilla
D_CORT = .6


def _cortinilla():
    """Franja en diagonal, lima y azul, que tapa el cambio de idioma. Dibujada al doble para que el borde salga limpio."""
    an = 1500
    b = Image.new("RGBA", (an * 2, H * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(b)
    for x, g, c in ((0, 250, AZUL), (250, 470, LIMA), (720, 130, BLANCO), (850, 250, AZUL)):
        d.polygon([((x + INCL) * 2, 0), ((x + g + INCL) * 2, 0), ((x + g) * 2, H * 2), (x * 2, H * 2)], fill=c + (255,))
    return b.resize((an, H), Image.LANCZOS)


def pasa(viejo, nuevo, u, franja):
    """u de 0 a 1: la franja cruza de izquierda a derecha y deja detrás lo nuevo."""
    u = u * u * (3 - 2 * u)
    x = round(-1500 - 60 + u * (W + 1500 + 120))
    corte = x + 550  # el borde queda escondido detrás de la lima
    im = viejo.copy()
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).polygon([(-9, 0), (corte + INCL, 0), (corte, H), (-9, H)], fill=255)
    im.paste(nuevo, (0, 0), m)
    im.paste(franja, (x, 0), franja)
    return im


class Reel:
    def __init__(self, n, imagenes):
        self.es, self.en = Escena(n, "es", imagenes), Escena(n, "en", imagenes, segunda=True)
        self.misma = not n["portada"].get("reel_imagen2")
        logo = Image.open(imagenes / "img" / "logo.png").convert("RGBA")
        self.fin, self.cort = Cierre(logo), _cortinilla()
        l = logo.resize((150, 150), Image.LANCZOS)
        s = Image.new("RGBA", (200, 200), (0, 0, 0, 0))
        s.paste((0, 0, 0, 120), (25, 29), l.split()[3])
        self.logo = s.filter(ImageFilter.GaussianBlur(11))
        self.logo.alpha_composite(l, (25, 25))

    def _es(self, t):
        return self._marca(self.es.cuadro(t + 5, t, t / T_EN))  # ya puesto en el primer fotograma: es la miniatura

    def _en(self, t):
        return self._marca(self.en.cuadro(t - T_EN, t if self.misma else t - T_EN + .4, (t - T_EN - .6) / (T_FIN - T_EN - .6)))

    def _marca(self, im):
        im.paste(self.logo, (LADO - 25, Y_FOTO + 8), self.logo)
        return im

    def cuadro(self, t):
        for t0, a, b in ((T_EN, self._es, self._en), (T_FIN, self._en, lambda t: self.fin.cuadro(t - T_FIN))):
            if abs(t - t0) < D_CORT / 2:
                return pasa(a(t), b(t), (t - t0) / D_CORT + .5, self.cort)
        return self._es(t) if t < T_EN else self._en(t) if t < T_FIN else self.fin.cuadro(t - T_FIN)


def hoja(r, sale):
    ts = (0, .25, .6, 2.5, 4.55, 4.7, 4.85, 5.1, 7, 8.95, 9.2, 10.6)
    h = Image.new("RGB", (6 * 368, 2 * 648), (34, 34, 34))
    for k, t in enumerate(ts):
        h.paste(r.cuadro(t).resize((360, 640), Image.LANCZOS), ((k % 6) * 368 + 4, (k // 6) * 648 + 4))
    h.save(sale, quality=88)


def graba(r, sale):
    sonido = RAIZ / "herramientas" / "reel" / "sonido.m4a"
    tmp = sale.with_suffix(".tmp.mp4")
    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
         "-i", str(sonido), "-map", "0:v", "-map", "1:a", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
         "-c:v", "libx264", "-profile:v", "high", "-preset", "medium", "-crf", "18", "-colorspace", "bt709", "-color_primaries", "bt709",
         "-color_trc", "bt709", "-c:a", "copy", "-t", str(FIN), "-movflags", "+faststart", str(tmp)],
        stdin=subprocess.PIPE)
    for i in range(round(FIN * FPS)):
        ff.stdin.write(r.cuadro(i / FPS).tobytes())
    ff.stdin.close()
    if ff.wait():
        raise SystemExit("ffmpeg ha fallado")
    tmp.rename(sale)


if __name__ == "__main__":
    import construir
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    ns = sorted(construir.cargar_noticias([]), key=lambda n: (str(n["fecha"]), str(n.get("hora") or "")))
    n = next((x for x in ns if x["es"]["slug"] == args[0]), None) if args else ns[-1]
    if not n:
        raise SystemExit(f"No hay ninguna noticia con el slug {args[0]}")
    carpeta = Path(args[1]) if len(args) > 1 else RAIZ / "herramientas" / "prueba-redes"
    carpeta.mkdir(parents=True, exist_ok=True)
    r = Reel(n, RAIZ / "estaticos")
    if "--mira" in sys.argv:
        hoja(r, carpeta / f"{n['es']['slug']}-reel.jpg")
        print("Fotogramas:", carpeta / f"{n['es']['slug']}-reel.jpg")
    else:
        graba(r, carpeta / f"{n['es']['slug']}.mp4")
        print("Reel:", carpeta / f"{n['es']['slug']}.mp4")
