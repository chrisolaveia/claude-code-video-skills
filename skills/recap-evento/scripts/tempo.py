#!/usr/bin/env python3
"""Mide una pista de música: duración, energía por segundo, tempo y fase del pulso.

Uso: python tempo.py pista.wav [bpm_esperado]
El "desfase" que imprime es music.offset: los segundos que hay que saltar para
que el primer golpe caiga en t = 0. Necesita numpy y soundfile.
"""
import sys
import numpy as np
import soundfile as sf

x, sr = sf.read(sys.argv[1])
x = x.mean(1) if x.ndim > 1 else x
want = float(sys.argv[2]) if len(sys.argv) > 2 else 120.0
print(f'duración {len(x) / sr:.2f} s · pico {abs(x).max():.2f}')
e = np.array([np.sqrt((x[i * sr:(i + 1) * sr] ** 2).mean()) for i in range(len(x) // sr)])
print('energía por segundo (dB):', np.round(20 * np.log10(e + 1e-9)).astype(int).tolist())

# envolvente de ataques por flujo espectral
hop, win = 480, 2048
w = np.hanning(win)
frames = np.array([np.abs(np.fft.rfft(x[i * hop:i * hop + win] * w)) for i in range((len(x) - win) // hop)])
flux = np.maximum(0, np.diff(np.log1p(100 * frames), axis=0)).sum(1)
flux = np.maximum(flux - np.convolve(flux, np.ones(50) / 50, 'same'), 0)
fps = sr / hop

best = []
for bpm in np.arange(60, 181, 0.5):                  # puntaje de peine por tempo y fase
    per = 60 / bpm * fps
    sc = []
    for ph in np.linspace(0, per, 24, endpoint=False):
        idx = np.round(ph + per * np.arange(int((len(flux) - ph) / per))).astype(int)
        # el flujo del cuadro i mide el ataque al centro de la ventana siguiente
        sc.append((flux[idx[idx < len(flux)]].mean(), ((ph + 1) / fps + win / 2 / sr) % (60 / bpm)))
    m = max(sc)
    best.append((m[0], bpm, m[1]))
for score, bpm, phase in sorted(best, reverse=True)[:5]:
    print(f'  {bpm:5.1f} bpm · puntaje {score:.2f} · desfase {phase:.3f} s')
hit = min(best, key=lambda b: abs(b[1] - want))
print(f'a {hit[1]:.1f} bpm: puntaje {hit[0]:.2f} · desfase {hit[2]:.3f} s')
