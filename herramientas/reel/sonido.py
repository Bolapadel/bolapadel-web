"""Hace sonido.m4a, el sonido de los reels de noticias: un peloteo de pádel, sin música y sin muestras de nadie (sin derechos).
Solo hace falta repetirlo si cambian los tiempos de reel.py (T_EN, T_FIN, FIN).  python3 herramientas/reel/sonido.py   (numpy, scipy y ffmpeg)"""
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, sosfilt

AQUI = Path(__file__).resolve().parent
SR, T_EN, T_FIN, FIN = 48000, 4.7, 9.0, 10.8
N = int(SR * FIN)
rng = np.random.default_rng(30)
seco, sala = np.zeros((N + SR * 2, 2)), np.zeros((N + SR * 2, 2))


def banda(x, a, b, o=2):
    return sosfilt(butter(o, [a / (SR / 2), b / (SR / 2)], "band", output="sos"), x)


def bajo(x, b, o=2):
    return sosfilt(butter(o, b / (SR / 2), "low", output="sos"), x)


def pon(x, t, g, pan=0., env=.5):
    i = int(t * SR)
    p = np.broadcast_to(pan, x.shape)
    e = np.stack([x * np.cos((p + 1) * np.pi / 4), x * np.sin((p + 1) * np.pi / 4)], 1) * g
    seco[i:i + len(e)] += e
    sala[i:i + len(e)] += e * env


def pala(t, g=1., tono=1., pan=0.):
    k = np.arange(int(.22 * SR)) / SR
    x = sum(a * np.sin(2 * np.pi * f * tono * k + fase) * np.exp(-k / q) for f, a, q, fase in
            ((330, .75, .034, .1), (560, 1., .027, .3), (905, .75, .019, .2), (1390, .42, .012, .35), (2150, .2, .007, 0)))
    x = x + banda(rng.standard_normal(len(k)), 1200, 7000) * np.exp(-k / .0028) * .9
    pon(x * np.minimum(1, k / .0006), t, g * .5, pan, .55)


def bote(t, g=1., pan=0.):  # la bola en la moqueta: sordo y corto
    k = np.arange(int(.12 * SR)) / SR
    x = np.sin(2 * np.pi * (205 * k - 380 * k * k)) * np.exp(-k / .020) + bajo(rng.standard_normal(len(k)), 1500) * np.exp(-k / .008) * .8
    pon(x * np.minimum(1, k / .0008), t, g * .42, pan, .35)


def franja(t, d=.6, g=.5):  # la cortinilla que cruza de izquierda a derecha
    n = int(d * SR)
    u = np.linspace(0, 1, n)
    x = banda(rng.standard_normal(n), 260, 2600, 1) * np.sin(np.pi * u) ** 2
    pon(x, t - d / 2, g, np.linspace(-.8, .8, n), .2)


# peloteo: golpe, bote, golpe del otro lado… con los golpes fuertes donde entra cada texto
for t, g, tono, pan in ((.05, 1., 1., -.35), (1.22, .5, .95, .5), (2.36, .55, 1.05, -.5), (3.52, .5, .97, .45),
                        (4.72, 1., 1.03, -.3), (5.86, .5, .96, .5), (6.98, .55, 1.04, -.45), (8.02, .5, .98, .4), (9.06, 1., 1., 0.), (9.42, .8, 1.12, 0.)):
    pala(t, g, tono, pan)
for t, pan in ((.74, .3), (1.86, -.3), (3.0, .3), (4.14, -.2), (5.36, .3), (6.5, -.3), (7.56, .3)):
    bote(t, .8, pan)
franja(T_EN)
franja(T_FIN)
k = np.arange(int(1.4 * SR)) / SR  # la reverberación de un pabellón
ir = np.stack([bajo(banda(rng.standard_normal(len(k)), 160, 5200, 1) * np.exp(-k / .27), 3600, 1) for _ in (0, 1)], 1)
ir[:int(.018 * SR)] = 0
for ms, a in ((23, .9), (37, .6), (52, .5), (71, .35)):
    ir[int(ms / 1000 * SR)] += np.array([a, a * .8]) * 6
ir /= np.sqrt((ir ** 2).sum(0))
x = seco + .45 * np.stack([fftconvolve(sala[:, c], ir[:, c])[:len(sala)] for c in (0, 1)], 1)
x = sosfilt(butter(2, 38 / (SR / 2), "high", output="sos"), x[:N], axis=0)
x = np.tanh(x / np.abs(x).max() * 3) / np.tanh(3)
f = int(.3 * SR)
x[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5
x *= 10 ** (-2.5 / 20) / np.abs(x).max()
wavfile.write("/tmp/sonido-reel.wav", SR, (x * 32767).astype(np.int16))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "/tmp/sonido-reel.wav", "-c:a", "aac", "-b:a", "192k", str(AQUI / "sonido.m4a")], check=True)
sys.stdout.write("sonido.m4a hecho\n")
