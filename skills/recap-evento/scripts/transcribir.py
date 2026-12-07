#!/usr/bin/env python3
"""Transcribe TODO el material antes de elegir frases.

Uso: python transcribir.py carpeta_de_material salida.txt [idioma]
Necesita ffmpeg, numpy y faster-whisper.
"""
import os, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel

src, out = sys.argv[1], sys.argv[2]
lang = sys.argv[3] if len(sys.argv) > 3 else 'es'
model = WhisperModel('small', device='cpu', compute_type='int8')
with open(out, 'w', encoding='utf-8') as f:
    for name in sorted(os.listdir(src)):
        if not name.lower().endswith(('.mp4', '.mov', '.m4v', '.mkv', '.wav', '.mp3', '.m4a')):
            continue
        # audio mono a 16 kHz leído directo desde ffmpeg, sin depender del decodificador de la librería
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-i', os.path.join(src, name), '-ac', '1',
                              '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
        a = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768
        if len(a) == 0:
            continue
        segs, _ = model.transcribe(a, language=lang, beam_size=3, vad_filter=True,
                                   condition_on_previous_text=False)
        f.write(f'=== {name} ({len(a) / 16000:.0f} s)\n')
        for s in segs:
            f.write(f'[{s.start:.1f}-{s.end:.1f}] {s.text.strip()}\n')
        f.flush()
        print('ok', name, flush=True)
