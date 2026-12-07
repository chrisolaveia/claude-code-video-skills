#!/usr/bin/env python3
"""Separa la voz del ruido de sala con ClearerVoice-Studio (modelo MossFormer2_SE_48K).

Uso: python limpiar-voces.py entrada1.wav salida1.wav [entrada2.wav salida2.wav ...]
Necesita el paquete clearvoice en su propio entorno (Python 3.11).
"""
import sys
from clearvoice import ClearVoice

cv = ClearVoice(task='speech_enhancement', model_names=['MossFormer2_SE_48K'])
for a, b in zip(sys.argv[1::2], sys.argv[2::2]):
    out = cv(input_path=a, online_write=False)
    cv.write(out, output_path=b)
    print('ok', b, flush=True)
