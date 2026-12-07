#!/usr/bin/env python3
"""Tiempos por palabra con WhisperX, sobre las voces ya limpias.

Uso: python alinear-palabras.py carpeta_de_voces palabras.json [idioma]
Cada WAV debe llamarse como su clip (toma1.wav para toma1.mp4) y cubrir el clip
completo, para que los tiempos coincidan con los del material original.
Salida: {"toma1": [[inicio, fin, "palabra"], ...]}
"""
import glob, json, os, sys
import whisperx

src, out = sys.argv[1], sys.argv[2]
lang = sys.argv[3] if len(sys.argv) > 3 else 'es'
model = whisperx.load_model('small', 'cpu', compute_type='int8', language=lang)
align_model, meta = whisperx.load_align_model(language_code=lang, device='cpu')
words = {}
for p in sorted(glob.glob(os.path.join(src, '*.wav'))):
    name = os.path.splitext(os.path.basename(p))[0]
    audio = whisperx.load_audio(p)
    r = model.transcribe(audio, batch_size=4, language=lang)
    r = whisperx.align(r['segments'], align_model, meta, audio, 'cpu', return_char_alignments=False)
    words[name] = [[round(w['start'], 3), round(w['end'], 3), w['word']]
                   for s in r['segments'] for w in s['words'] if 'start' in w]
    print(name, len(words[name]), 'palabras', flush=True)
json.dump(words, open(out, 'w', encoding='utf-8'), ensure_ascii=False)
