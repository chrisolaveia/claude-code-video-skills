#!/usr/bin/env python3
"""Verifica el video final: formato, sonoridad y una hoja de cuadros para revisar a ojo.

Uso: python verificar.py video.mp4 [hoja.jpg]
Necesita ffmpeg y ffprobe.
"""
import json, os, re, subprocess, sys

video = sys.argv[1]
sheet = sys.argv[2] if len(sys.argv) > 2 else os.path.splitext(video)[0] + '-hoja.jpg'
info = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-print_format', 'json', '-show_streams', '-show_format',
                                  video], capture_output=True, text=True).stdout)
v = next(s for s in info['streams'] if s['codec_type'] == 'video')
a = next((s for s in info['streams'] if s['codec_type'] == 'audio'), {})
dur = float(info['format']['duration'])
size = os.path.getsize(video) / 1e6
ok = True


def check(name, value, good):
    global ok
    ok = ok and good
    print(f"{'OK   ' if good else 'FALLA'} {name}: {value}")


check('Resolución', f"{v['width']}x{v['height']}", (v['width'], v['height']) == (1080, 1920))
check('Códec de video', v['codec_name'], v['codec_name'] == 'h264')
check('Códec de audio', a.get('codec_name', 'sin audio'), a.get('codec_name') == 'aac')
check('Canales', a.get('channels', '-'), a.get('channels') == 2)
print(f'      Duración: {dur:.2f} s · Tamaño: {size:.1f} MB')

r = subprocess.run(['ffmpeg', '-nostdin', '-i', video, '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                   capture_output=True, text=True).stderr
summary = r[r.rfind('Summary:'):]
lufs = float(re.search(r'I:\s+(-?[\d.]+) LUFS', summary).group(1))
peak = float(re.search(r'Peak:\s+(-?[\d.]+) dBFS', summary).group(1))
check('Sonoridad', f'{lufs:.1f} LUFS', -18.5 <= lufs <= -13)
check('Pico real', f'{peak:.1f} dBFS', peak <= -0.5)

cols = 8
step = dur / (cols * 2)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-nostdin', '-i', video, '-vf',
                f'fps=1/{step:.3f},scale=270:480,tile={cols}x2', '-frames:v', '1', sheet])
print('Hoja de cuadros:', sheet)
print('Revisa a ojo: títulos y subtítulos no tapan caras, nada cortado, cierre con el grupo completo.')
sys.exit(0 if ok else 1)
