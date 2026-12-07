#!/usr/bin/env python3
"""Efectos sintéticos (impactos, barridos y subidas) sin archivos externos.

Uso: python efectos-sonido.py tiempos.json salida.wav
tiempos.json: {"total": s, "impacts": [t], "whoosh": [t], "risers": [[t, duracion]]}
Necesita numpy y soundfile.
"""
import sys, json, numpy as np, soundfile as sf
c = json.load(open(sys.argv[1])); sr = 48000; n = int(c['total'] * sr) + sr
out = np.zeros(n); rng = np.random.default_rng(7)

def lp(x, fc):  # pasa bajos de un polo, fc puede ser arreglo
    a = 1 - np.exp(-2 * np.pi * np.broadcast_to(fc, x.shape) / sr); y = np.zeros_like(x); s = 0.0
    for i in range(len(x)): s += a[i] * (x[i] - s); y[i] = s
    return y

def add(sig, t, gain):
    i = int(t * sr)
    if i < 0: sig = sig[-i:]; i = 0
    j = min(n, i + len(sig)); out[i:j] += gain * sig[:j - i]

def impact():
    d = 1.3; t = np.arange(int(d * sr)) / sr
    f = 38 + 70 * np.exp(-t * 9); ph = 2 * np.pi * np.cumsum(f) / sr
    sub = np.sin(ph) * np.exp(-t * 3.2)
    nz = lp(rng.standard_normal(len(t)), 900 * np.exp(-t * 6) + 80) * np.exp(-t * 7) * 2.5
    return np.tanh(1.6 * (sub + nz))

def whoosh(d=0.42):
    t = np.arange(int(d * sr)) / sr; x = rng.standard_normal(len(t))
    fc = 500 + 5500 * (t / d) ** 2; y = lp(x, fc) - lp(x, fc * 0.35)
    env = (t / d) ** 2.2 * np.clip((d - t) / 0.04, 0, 1)
    return y * env * 3

def riser(d):
    t = np.arange(int(d * sr)) / sr; x = rng.standard_normal(len(t))
    fc = 300 + 7000 * (t / d) ** 2.5; y = (lp(x, fc) - lp(x, fc * 0.4)) * 2.5
    tone = 0.25 * np.sin(2 * np.pi * np.cumsum(220 * 2 ** (1.5 * t / d)) / sr)
    return (y + tone) * (t / d) ** 2.5 * np.clip((d - t) / 0.03, 0, 1)

for t in c['impacts']: add(impact(), t - 0.005, 0.55)
for t in c['whoosh']: w = whoosh(); add(w, t - len(w) / sr, 0.30)
for t, d in c['risers']: r = riser(d); add(r, t - d, 0.32)
out = np.clip(out, -0.95, 0.95)[:int(c['total'] * sr)]
sf.write(sys.argv[2], np.stack([out, out], 1), sr)
