#!/usr/bin/env python3
"""Borra el logo que dibujó el modelo de imagen y pega el archivo oficial.

Uso:
  python reemplazar-logo.py portada.png logo.png salida.jpg --caja x0,y0,x1,y1 [--ancho 430] [--y 62] [--x centro]

--caja  zona del logo dibujado, en píxeles de la portada. Se rellena interpolando
        el fondo de sus bordes izquierdo y derecho (funciona sobre fondos suaves).
--ancho ancho final del logo oficial. --y y --x: dónde se pega (x centrado por defecto).
Además guarda un recorte ampliado (salida-recorte.jpg) para revisar el resultado.
Necesita Pillow.
"""
import argparse, os
from PIL import Image, ImageFilter

ap = argparse.ArgumentParser()
ap.add_argument('portada'); ap.add_argument('logo'); ap.add_argument('salida')
ap.add_argument('--caja', required=True)
ap.add_argument('--ancho', type=int, default=430)
ap.add_argument('--y', type=int)
ap.add_argument('--x', default='centro')
a = ap.parse_args()

im = Image.open(a.portada).convert('RGB')
W, H = im.size
x0, y0, x1, y1 = (int(v) for v in a.caja.split(','))
left = im.crop((max(0, x0 - 12), y0, x0, y1)).resize((1, y1 - y0))
right = im.crop((x1, y0, min(W, x1 + 12), y1)).resize((1, y1 - y0))
patch = Image.new('RGB', (x1 - x0, y1 - y0))
pp, lp, rp = patch.load(), left.load(), right.load()
for y in range(y1 - y0):
    c0, c1 = lp[0, y], rp[0, y]
    for x in range(x1 - x0):
        t = x / (x1 - x0 - 1)
        pp[x, y] = tuple(int(c0[i] + (c1[i] - c0[i]) * t) for i in range(3))
mask = Image.new('L', im.size, 0)
mask.paste(255, (x0, y0, x1, y1))
mask = mask.filter(ImageFilter.GaussianBlur(10))
base = im.copy()
base.paste(patch.filter(ImageFilter.GaussianBlur(6)), (x0, y0))
im = Image.composite(base, im, mask).convert('RGBA')

logo = Image.open(a.logo).convert('RGBA')
logo = logo.resize((a.ancho, int(logo.height * a.ancho / logo.width)), Image.LANCZOS)
px = (W - a.ancho) // 2 if a.x == 'centro' else int(a.x)
py = a.y if a.y is not None else y0 + ((y1 - y0) - logo.height) // 2
im.alpha_composite(logo, (px, py))
im.convert('RGB').save(a.salida, quality=94)
m = 80
crop = im.convert('RGB').crop((max(0, x0 - m), max(0, y0 - m), min(W, x1 + m), min(H, y1 + m)))
crop.resize((crop.width * 2, crop.height * 2), Image.LANCZOS).save(os.path.splitext(a.salida)[0] + '-recorte.jpg', quality=92)
print('OK', a.salida)
