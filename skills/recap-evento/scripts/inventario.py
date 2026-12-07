#!/usr/bin/env python3
"""Inventario del material: datos de cada archivo y una hoja de contacto por video.

Uso: python inventario.py carpeta_de_material [carpeta_de_salida]
Necesita ffmpeg y ffprobe.
"""
import json, os, subprocess, sys

src = sys.argv[1]
out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(src, '_inventario')
os.makedirs(out, exist_ok=True)
VIDEO = ('.mp4', '.mov', '.m4v', '.mkv', '.webm')
PHOTO = ('.jpg', '.jpeg', '.png', '.heic', '.heif')

for name in sorted(os.listdir(src)):
    p = os.path.join(src, name)
    ext = os.path.splitext(name)[1].lower()
    if ext in PHOTO:
        print(f'{name:28} foto')
    if ext not in VIDEO:
        continue
    info = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-print_format', 'json', '-show_streams',
                                      '-show_format', p], capture_output=True, text=True).stdout)
    v = next(s for s in info['streams'] if s['codec_type'] == 'video')
    audio = any(s['codec_type'] == 'audio' for s in info['streams'])
    rot = next((d.get('rotation', 0) for d in v.get('side_data_list', []) if 'rotation' in d), 0)
    dur = float(info['format']['duration'])
    n, d = v['r_frame_rate'].split('/')
    print(f"{name:28} {dur:7.1f} s  {v['width']}x{v['height']}  {float(n) / float(d):.0f} fps  "
          f"rotación {rot}  {'con' if audio else 'SIN'} audio")
    # 10 cuadros repartidos en el video, con -ss antes de -i (rápido incluso en 4K)
    stamps = [dur * (k + 0.5) / 10 for k in range(10)]
    cmd = ['ffmpeg', '-v', 'error', '-y', '-nostdin']
    for s in stamps:
        cmd += ['-ss', f'{s:.2f}', '-i', p]
    chain = ''.join(f'[{k}:v]scale=216:384:force_original_aspect_ratio=decrease,pad=216:384:(ow-iw)/2:(oh-ih)/2[s{k}];'
                    for k in range(10))
    chain += ''.join(f'[s{k}]' for k in range(10)) + 'hstack=inputs=10'
    subprocess.run(cmd + ['-filter_complex', chain, '-frames:v', '1',
                          os.path.join(out, os.path.splitext(name)[0] + '.jpg')])
print('Hojas de contacto en', out)
