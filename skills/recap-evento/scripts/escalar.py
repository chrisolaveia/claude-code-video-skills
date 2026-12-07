#!/usr/bin/env python3
"""Escala x2 los cuadros de un video de baja resolución con Real-ESRGAN.

Uso: python escalar.py RealESRGAN_x2plus.pth carpeta_entrada carpeta_salida
Primero extrae los cuadros (ffmpeg -i video.mp4 entrada/%04d.png) y después
vuelve a armar el video con los cuadros escalados. Necesita torch, spandrel,
opencv-python y numpy. Usa la GPU si hay (mps o cuda).
"""
import glob, os, sys
import cv2, numpy as np, torch
from spandrel import ModelLoader

weights, src, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
dev = 'mps' if torch.backends.mps.is_available() else ('cuda' if torch.cuda.is_available() else 'cpu')
model = ModelLoader().load_from_file(weights)
model.to(dev).eval()
for p in sorted(glob.glob(os.path.join(src, '*.png'))):
    im = cv2.imread(p)[:, :, ::-1].astype(np.float32) / 255
    x = torch.from_numpy(im.copy()).permute(2, 0, 1)[None].to(dev)
    with torch.no_grad():
        y = model(x).clamp(0, 1)[0].permute(1, 2, 0).cpu().numpy()
    cv2.imwrite(os.path.join(out, os.path.basename(p)), (y[:, :, ::-1] * 255).round().astype(np.uint8))
print('ok', len(glob.glob(os.path.join(out, '*.png'))), 'cuadros')
