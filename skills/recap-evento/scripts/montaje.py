#!/usr/bin/env python3
"""Monta un recap vertical 9:16 a partir de un archivo de datos.

Uso:
  python montaje.py recap.json --plan     solo calcula y muestra la línea de tiempo
  python montaje.py recap.json            renderiza el video
  python montaje.py recap.json --ligero   además deja una copia liviana para enviar

Necesita ffmpeg, ffprobe y Pillow. Los efectos de sonido necesitan además
numpy y soundfile; si faltan, el video sale sin efectos.
"""
import json, os, re, shutil, subprocess, sys, unicodedata
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFilter, ImageFont

if len(sys.argv) < 2:
    sys.exit(__doc__)
CFG_PATH = os.path.abspath(sys.argv[1])
BASE = os.path.dirname(CFG_PATH)
C = json.load(open(CFG_PATH, encoding='utf-8'))
PLAN_ONLY = '--plan' in sys.argv
LIGHT = '--ligero' in sys.argv
HERE = os.path.dirname(os.path.abspath(__file__))

meta, brand = C['meta'], C['brand']
W, H, FPS = meta.get('width', 1080), meta.get('height', 1920), meta.get('fps', 30)
BEAT = meta.get('beat', 0.5)                       # 0,5 s = 120 bpm
S = os.path.join(BASE, meta.get('cache', '.recap-cache'))
for d in ('shots', 'ov'):
    os.makedirs(os.path.join(S, d), exist_ok=True)


def path(p):
    return p if os.path.isabs(p) else os.path.join(BASE, p)


def media(name):
    p = os.path.join(path(C.get('media', '.')), name)
    if not os.path.exists(p):
        sys.exit(f'No existe el archivo de material: {p}')
    return p


def rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def q(x):                                           # cuantiza a cuadros
    return round(x * FPS) / FPS


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(' '.join(str(c) for c in cmd))
        print(r.stderr[-2000:])
        sys.exit(1)
    return r.stdout


def duration(p):
    return float(run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]).strip())


col = brand.get('colors', {})
HIGHLIGHT = rgb(col.get('highlight', '#ffd15d'))
BAR_A, BAR_B = rgb(col.get('barStart', '#39b8ff')), rgb(col.get('barEnd', '#9ee493'))
INK = rgb(col.get('ink', '#050712'))
WHITE = (255, 255, 255)

FONT_CANDIDATES = [
    ('/System/Library/Fonts/Avenir Next.ttc', 8),
    ('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 0),
    ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 0),
    ('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf', 0),
    ('C:/Windows/Fonts/arialbd.ttf', 0),
]
if brand.get('font'):
    FONT_CANDIDATES.insert(0, (path(brand['font']), brand.get('fontIndex', 0)))
FONT = next(((p, i) for p, i in FONT_CANDIDATES if os.path.exists(p)), None)
if FONT is None:
    sys.exit('No encontré una fuente gruesa. Indica una en brand.font (ruta a un .ttf o .ttc).')


def font(size):
    return ImageFont.truetype(FONT[0], size, index=FONT[1])


# ---------------------------------------------------------------- línea de tiempo
shots, subs, vos, flashes, rows = [], [], [], [], []
T_CLIMAX = CLIMAX_END = None
t = 0.0
for h in C.get('hook', []):
    d = BEAT * h.get('beats', 1)
    shots.append((d, 'v', h['clip'], h['at'], False))
    rows.append((t, d, f"gancho · {h['clip']} @{h['at']}"))
    t = q(t + d)
T_HOOK = t

for n, p in enumerate(C['phrases'], 1):
    a, b = p['in'], p['out']
    beats = sum(s.get('sync', s.get('beats', 0)) for s in p['shots'])
    d = beats * BEAT
    if d < b - a - 0.02:
        sys.exit(f"Frase {n} ({p['clip']}): dura {b - a:.2f} s y sus tomas suman {d:.2f} s. "
                 f"Agrega {int((b - a - d) / BEAT) + 1} pulso(s) o acorta la frase.")
    vos.append((t, p, b - a))
    tag = p.get('tag', '')
    if tag in ('open', 'section'):
        flashes.append(t)
    caps = p.get('captions', [])
    if tag == 'climax':
        T_CLIMAX = t + (caps[-1]['in'] - a if caps else 0)
        CLIMAX_END = t + d
        flashes.append(T_CLIMAX)
    for c in caps:
        subs.append((t + c['in'] - a, t + c['out'] - a, c['text'], p['clip'], c['in'], c['out']))
    rows.append((t, d, f"frase {n}{' [' + tag + ']' if tag else ''} · {p['clip']} {a}-{b} · "
                       + ' / '.join(c['text'].replace('|', ' ').replace('*', '') for c in caps)))
    off = 0.0
    for s in p['shots']:
        if 'sync' in s:
            dd = s['sync'] * BEAT
            shots.append((dd, 'v', p['clip'], a + off, False))
        elif 'photo' in s:
            dd = s['beats'] * BEAT
            shots.append((dd, 'f', s['photo'], 0, False))
        else:
            dd = s['beats'] * BEAT
            shots.append((dd, 'v', s['clip'], s['at'], bool(s.get('slow'))))
        off += dd
    t = q(t + d)

closing = C.get('closing', {})
T_PAN = T_END = None
pan_d = card_d = 0.0
if closing.get('pan'):
    T_PAN = t
    pan_d = closing['pan'].get('beats', 6) * BEAT
    rows.append((t, pan_d, f"paneo · {closing['pan']['photo']}"))
    t = q(t + pan_d)
    flashes.append(T_PAN)
if closing.get('card'):
    T_END = t
    card_d = closing['card'].get('beats', 10) * BEAT
    rows.append((t, card_d, f"tarjeta final · {closing['card']['photo']}"))
    t = q(t + card_d)
    flashes.append(T_END)
TOTAL = t

print(f'{len(shots)} tomas · {TOTAL:.2f} s · pulso {BEAT} s ({60 / BEAT:.0f} bpm)')
for t0, d, what in rows:
    print(f'  {t0:6.2f}  {d:5.2f}  {what}')
music = C.get('music')
if music:
    mlen = duration(path(music['file'])) - music.get('offset', 0)
    print(f"Música disponible: {mlen:.2f} s; el video usa {TOTAL:.2f} s"
          + ('' if mlen >= TOTAL else '  <-- LA MÚSICA NO ALCANZA'))
    if mlen - TOTAL > 1:
        print(f'  Sobran {mlen - TOTAL:.1f} s de canción: el final natural no coincide con el cierre.')
if PLAN_ONLY:
    sys.exit(0)
final = path(meta.get('out', 'out/recap-v1.mp4'))
os.makedirs(os.path.dirname(final), exist_ok=True)
if os.path.exists(final) and '--sobrescribir' not in sys.argv:   # una versión entregada no se pisa
    sys.exit(f'Ya existe {final}. Sube la versión en meta.out o usa --sobrescribir.')

# ---------------------------------------------------------------- tomas
GRADE = meta.get('grade', 'eq=contrast=1.09:saturation=1.14:gamma=0.98,vignette=PI/5.5')
ENC = ['-c:v', 'libx264', '-crf', '14', '-preset', 'veryfast', '-pix_fmt', 'yuv420p']
BW, BH2 = int(W * 1.5), int(H * 1.5)               # lienzo de trabajo para que el zoom no pixele
COVER = f'scale={BW}:{BH2}:force_original_aspect_ratio=increase:flags=bicubic,crop={BW}:{BH2}'


def as_jpeg(p):
    if p.lower().endswith(('.heic', '.heif')) and shutil.which('sips'):
        j = os.path.join(S, 'shots', os.path.basename(p) + '.jpg')
        if not os.path.exists(j):
            run(['sips', '-s', 'format', 'jpeg', p, '--out', j])
        return j
    return p


def render(arg):
    i, (d, kind, name, at, slow) = arg
    o = f'{S}/shots/{i:03d}.mp4'
    n = round(d * FPS)
    key, kv = o + '.key', repr((d, kind, name, at, slow, GRADE, W, H, FPS))
    if os.path.exists(o) and os.path.exists(key) and open(key).read() == kv:
        return
    # alterna acercar y alejar para que dos tomas seguidas no se muevan igual
    z = f'1+0.06*on/{n}' if i % 3 != 2 else f'1.06-0.06*on/{n}'
    zoom = f"zoompan=z='{z}':d=1:s={W}x{H}:fps={FPS}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)',setsar=1,{GRADE}"
    if kind == 'v':
        if slow:
            pre = (f'fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},'
                   f'setpts=2.0*PTS,minterpolate=fps={FPS}:mi_mode=blend,{COVER}')
            take = d / 2 + 0.4
        else:
            pre, take = f'fps={FPS},{COVER}', d + 0.3
        run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{at:.3f}', '-i', media(name), '-t', f'{take:.3f}', '-an',
             '-vf', f'{pre},{zoom}', '-frames:v', str(n)] + ENC + [o])
    else:
        still = f"zoompan=z='1+0.07*on/{n}':d={n}:s={W}x{H}:fps={FPS}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)',setsar=1,{GRADE}"
        run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-i', as_jpeg(media(name)),
             '-vf', f'{COVER},{still}', '-frames:v', str(n)] + ENC + [o])
    open(key, 'w').write(kv)


with ThreadPoolExecutor(3) as ex:
    list(ex.map(render, enumerate(shots)))
parts = [f'{S}/shots/{i:03d}.mp4' for i in range(len(shots))]


# ---------------------------------------------------------------- textos (Pillow)
def parse(txt):
    """'LÍNEA UNO|*DESTACADO*' -> [[(texto, color)]]. | separa líneas, *...* destaca."""
    lines, hi = [], False
    for ln in txt.split('|'):
        segs = []
        for k, part in enumerate(ln.split('*')):
            if k > 0:
                hi = not hi
            if part:
                segs.append((part, HIGHLIGHT if hi else WHITE))
        lines.append(segs)
    return lines


def gradient_bar(width, height=8):
    bar = Image.new('RGBA', (width, height))
    px = bar.load()
    for x in range(width):
        k = x / (width - 1)
        c = tuple(int(BAR_A[i] + (BAR_B[i] - BAR_A[i]) * k) for i in range(3)) + (255,)
        for y in range(height):
            px[x, y] = c
    return bar


def spaced(d, y, s, f, fill, tracking):
    tw = sum(d.textlength(c, font=f) + tracking for c in s) - tracking
    x = (W - tw) / 2
    for c in s:
        d.text((x, y), c, font=f, fill=fill)
        x += d.textlength(c, font=f) + tracking


def title_card(out, top, scrim=True, extra=None):
    """Logo (o nada), título grande, barra con degradado y bajada. Fondo transparente."""
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    if scrim:                                       # franja oscura para que se lea sobre video
        sc = Image.new('L', (W, H), 0)
        ds = ImageDraw.Draw(sc)
        for yy in range(top - 160, top + 560):
            k = 1 - abs((yy - (top + 200)) / 360)
            ds.line((0, yy, W, yy), fill=int(max(0, min(1, k * 1.6)) * 150))
        lay = Image.composite(Image.new('RGBA', (W, H), INK + (255,)), lay, sc)
    y = top
    if brand.get('logo'):                           # siempre el archivo oficial, nunca texto que lo imite
        lg = Image.open(path(brand['logo'])).convert('RGBA')
        lw = brand.get('logoWidth', 360)
        lg = lg.resize((lw, int(lg.height * lw / lg.width)), Image.LANCZOS)
        lay.alpha_composite(lg, ((W - lw) // 2, y))
        y += lg.height + 30
    d = ImageDraw.Draw(lay)
    lines = brand.get('titleLines', [])
    size = 132
    while lines and max(d.textlength(s, font=font(size)) for s in lines) > W - 120:
        size -= 4
    f = font(size)
    for k, s in enumerate(lines):
        tw = d.textlength(s, font=f)
        fill = HIGHLIGHT if k == 0 else WHITE
        d.text(((W - tw) / 2 + 3, y + 6), s, font=f, fill=(0, 0, 0, 200), stroke_width=6, stroke_fill=(0, 0, 0, 200))
        d.text(((W - tw) / 2, y), s, font=f, fill=fill + (255,))
        y += int(size * 1.02)
    y += 24
    lay.alpha_composite(gradient_bar(420), ((W - 420) // 2, y))
    d = ImageDraw.Draw(lay)
    if brand.get('subtitle'):
        spaced(d, y + 28, brand['subtitle'], font(36), WHITE + (240,), 8)
    if extra:
        f3 = font(58)
        while d.textlength(extra, font=f3) > W - 120:
            f3 = font(f3.size - 4)
        tw = d.textlength(extra, font=f3)
        d.text(((W - tw) / 2, 1490), extra, font=f3, fill=WHITE + (255,), stroke_width=5, stroke_fill=INK + (255,))
    lay.save(out)


# ---------------------------------------------------------------- cierre
def tinted_background(photo):
    g = Image.open(as_jpeg(media(photo))).convert('RGB')
    bg = g.resize((max(W, int(g.width * H / g.height)), H))
    x0 = (bg.width - W) // 2
    bg = bg.crop((x0, 0, x0 + W, H)).filter(ImageFilter.GaussianBlur(30))
    colm = Image.new('RGB', (1, H))
    cp = colm.load()
    for yy in range(H):                             # degradado vertical: color A -> color B -> oscuro
        k = yy / (H - 1)
        if k < 0.5:
            cp[0, yy] = tuple(int(BAR_A[i] * 0.55 + (BAR_B[i] * 0.5 - BAR_A[i] * 0.55) * (k / 0.5)) for i in range(3))
        else:
            cp[0, yy] = tuple(int(BAR_B[i] * 0.5 + (INK[i] - BAR_B[i] * 0.5) * ((k - 0.5) / 0.5)) for i in range(3))
    return g, Image.blend(bg, colm.resize((W, H)), 0.72)


if T_PAN is not None:
    photo = as_jpeg(media(closing['pan']['photo']))
    g = Image.open(photo)
    o = f'{S}/shots/pan.mp4'
    n = round(pan_d * FPS)
    if g.width / g.height > 0.75:                   # foto apaisada: paneo de izquierda a derecha
        vf = f"scale=-2:{H}:flags=lanczos,crop={W}:{H}:'(iw-{W})*t/{pan_d}':0,unsharp=5:5:0.7,{GRADE},fps={FPS}"
    else:                                           # foto vertical: acercamiento lento
        vf = (f"{COVER},zoompan=z='1+0.07*on/{n}':d={n}:s={W}x{H}:fps={FPS}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)',"
              f'setsar=1,{GRADE}')
    run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-i', photo, '-vf', vf, '-frames:v', str(n)] + ENC + [o])
    parts.append(o)

if T_END is not None:
    g, bg = tinted_background(closing['card']['photo'])
    fw = W - 80
    fh = int(g.height * fw / g.width)
    if fh > 900:                                    # foto vertical: se limita el alto
        fh = 900
        fw = int(g.width * fh / g.height)
    fg = g.resize((fw, fh), Image.LANCZOS)
    mask = Image.new('L', (fw, fh), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, fw, fh), 30, fill=255)
    bg.paste(fg, ((W - fw) // 2, 700), mask)
    title_card(f'{S}/ov/end.png', 200, scrim=False, extra=brand.get('endLine'))
    card = Image.alpha_composite(bg.convert('RGBA'), Image.open(f'{S}/ov/end.png'))
    card.convert('RGB').save(f'{S}/ov/card.png')
    n = round(card_d * FPS)
    o = f'{S}/shots/card.mp4'
    run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-i', f'{S}/ov/card.png', '-vf',
         f"scale={W * 2}:{H * 2},zoompan=z='1+0.04*on/{n}':d={n}:s={W}x{H}:fps={FPS}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)',setsar=1",
         '-frames:v', str(n)] + ENC + [o])
    parts.append(o)

with open(f'{S}/list.txt', 'w') as f:
    for p in parts:
        f.write(f"file '{p}'\n")
run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{S}/list.txt', '-c', 'copy', f'{S}/base.mp4'])

# ---------------------------------------------------------------- subtítulos palabra por palabra
def norm(s):
    s = unicodedata.normalize('NFD', s.lower())
    return re.sub(r'[^a-zñ0-9]', '', ''.join(c for c in s if unicodedata.category(c) != 'Mn'))


capcfg = C.get('captions', {})
BY0, BAND = capcfg.get('top', 1100), capcfg.get('height', 460)     # banda transparente
WORDS = json.load(open(path(C['words']), encoding='utf-8')) if C.get('words') else {}
probe = ImageDraw.Draw(Image.new('RGB', (1, 1)))
caps = []
for (t0, t1, txt, clip, c0, c1) in subs:
    wl = [[(w, colr) for seg, colr in ln for w in seg.split()] for ln in parse(txt)]
    size = capcfg.get('size', 92)
    width = lambda l, f: sum(probe.textlength(w, font=f) for w, _ in l) + (len(l) - 1) * f.size * 0.36
    while max(width(l, font(size)) for l in wl) > W - 120:
        size -= 4
    f = font(size)
    lh, sp = int(size * 1.12), size * 0.36
    cand = [w for w in WORDS.get(os.path.splitext(clip)[0], WORDS.get(clip, [])) if c0 - 0.25 <= w[0] <= c1 + 0.1]
    flat = [w for l in wl for w in l]
    times, ci = [], 0
    for w, _ in flat:                               # busca cada palabra en la alineación
        tt = None
        for j in range(ci, len(cand)):
            if norm(cand[j][2]) == norm(w):
                tt, ci = cand[j][0], j + 1
                break
        times.append(tt)
    if all(x is None for x in times):               # sin alineación: reparte parejo
        times = [c0 + (c1 - c0) * k / len(flat) for k in range(len(flat))]
    for k in range(len(flat)):                      # huecos: interpola
        if times[k] is None:
            prev = max([times[j] for j in range(k) if times[j] is not None], default=c0)
            nxt = [times[j] for j in range(k + 1, len(flat)) if times[j] is not None]
            times[k] = prev + ((nxt[0] - prev) / 2 if nxt else 0.18)
    times[0] = min(times[0], c0 + 0.05)
    items, y, k = [], (BAND - lh * len(wl)) // 2, 0
    for l in wl:
        x = (W - width(l, f)) / 2
        for w, colr in l:
            ww = probe.textlength(w, font=f)
            items.append((w, colr, x, y, ww, t0 + max(0, times[k] - c0) - 0.04))
            x += ww + sp
            k += 1
        y += lh
    caps.append((t0, t1, size, items))

proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{BAND}',
                         '-r', str(FPS), '-i', '-', '-c:v', 'qtrle', f'{S}/subs.mov'], stdin=subprocess.PIPE)
blank = Image.new('RGBA', (W, BAND), (0, 0, 0, 0)).tobytes()
for fr in range(round(TOTAL * FPS)):
    tt = fr / FPS
    cur = [c for c in caps if c[0] - 0.04 <= tt < c[1]]
    if not cur:
        proc.stdin.write(blank)
        continue
    _, _, size, items = cur[-1]
    im = Image.new('RGBA', (W, BAND), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for w, colr, x, y, ww, tw in items:
        if tt < tw:
            continue
        s = 1 + 0.28 * max(0, 1 - (tt - tw) / 0.12)      # cada palabra entra con un golpe de escala
        f = font(int(size * s))
        if s > 1.001:
            xx, yy = x - (d.textlength(w, font=f) - ww) / 2, y - size * (s - 1) * 0.55
        else:
            xx, yy = x, y
        d.text((xx + 3, yy + 5), w, font=f, fill=(0, 0, 0, 150), stroke_width=9, stroke_fill=(0, 0, 0, 150))
        d.text((xx, yy), w, font=f, fill=colr + (255,), stroke_width=7, stroke_fill=INK + (255,))
    proc.stdin.write(im.tobytes())
proc.stdin.close()
assert proc.wait() == 0

# ---------------------------------------------------------------- audio
voices_dir = path(C['voices']) if C.get('voices') else None
ins, fc, labels = [], [], []
for k, (t0, p, d) in enumerate(vos):
    stem = os.path.splitext(p['clip'])[0]
    src, off = media(p['clip']), 0.0
    if p.get('voice'):                               # voz limpia recortada: archivo e inicio del recorte
        src, off = path(p['voice']['file']), p['voice'].get('offset', 0.0)
    elif voices_dir and os.path.exists(os.path.join(voices_dir, stem + '.wav')):
        src = os.path.join(voices_dir, stem + '.wav')
    ins += ['-ss', f"{p['in'] - off:.3f}", '-t', f'{d:.3f}', '-i', src]
    eq = 'equalizer=f=3000:t=q:w=1.2:g=2.5,equalizer=f=220:t=q:w=1:g=-2,'
    if p.get('bright'):                              # micrófono lejano u opaco: algo de aire
        eq += 'equalizer=f=6500:t=q:w=1.5:g=3,'
    fc.append(f'[{k}:a]aresample=48000,aformat=channel_layouts=mono,highpass=f=95,{eq}afade=t=in:d=0.04,'
              f'afade=t=out:st={d - 0.06:.3f}:d=0.06,dynaudnorm=f=150:g=15:p=0.9,'
              f'acompressor=threshold=-22dB:ratio=3:attack=6:release=120:makeup=3,adelay={int(t0 * 1000)}:all=1[a{k}]')
    labels.append(f'[a{k}]')
fc.append(''.join(labels) + f'amix=inputs={len(labels)}:normalize=0,loudnorm=I=-14:TP=-2:LRA=8,'
          f'apad=whole_dur={TOTAL},aresample=48000[vo]')
run(['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[vo]', '-t', f'{TOTAL}',
                                              '-ac', '2', f'{S}/vo.wav'])

mix_in, mix_fc, mix_labels = ['-i', f'{S}/vo.wav'], [], ['[0:a]']
if meta.get('sfx', True):
    marks = {'total': TOTAL,
             'impacts': [x for x in (0.0, BEAT, T_CLIMAX, T_PAN, T_END) if x is not None],
             'whoosh': [x for x in flashes if x != T_CLIMAX],
             'risers': [(x, dur) for x, dur in ((T_CLIMAX, 1.4), (T_PAN, 1.6)) if x is not None and x > dur]}
    json.dump(marks, open(f'{S}/sfx.json', 'w'))
    r = subprocess.run([sys.executable, os.path.join(HERE, 'efectos-sonido.py'), f'{S}/sfx.json', f'{S}/sfx.wav'],
                       capture_output=True, text=True)
    if r.returncode == 0:
        mix_in += ['-i', f'{S}/sfx.wav']
        mix_labels.append(f'[{len(mix_labels)}:a]')
    else:
        print('AVISO: sin efectos de sonido (faltan numpy o soundfile).')
if music:
    LOW = music.get('low', 0.19)                     # volumen de la música bajo las voces
    pts = [(0, 1.0), (max(0.01, T_HOOK - 0.45), 1.0), (max(0.02, T_HOOK - 0.02), LOW)]
    if T_CLIMAX is not None:                         # silencio breve y entrada fuerte en el clímax
        pts += [(T_CLIMAX - 0.55, LOW), (T_CLIMAX - 0.45, 0.02), (T_CLIMAX - 0.03, 0.02), (T_CLIMAX, 0.62),
                (CLIMAX_END - 0.2, 0.5), (CLIMAX_END + 0.2, LOW)]
    tail = T_PAN if T_PAN is not None else T_END
    if tail is not None:                             # la música vuelve a subir en el cierre
        pts += [(tail - 0.25, LOW), (tail + 0.2, 1.0)]
    pts.append((TOTAL, pts[-1][1]))
    expr = f'{pts[-1][1]}'
    for (ta, va), (tb, vb) in reversed(list(zip(pts, pts[1:]))):
        expr = f'if(lt(t,{tb:.3f}),{va}+({vb}-{va})*(t-{ta:.3f})/{max(tb - ta, 0.001):.3f},{expr})'
    idx = len(mix_labels)
    mix_in += ['-ss', f"{music.get('offset', 0):.3f}", '-i', path(music['file'])]
    mix_fc.append(f"[{idx}:a]aresample=48000,loudnorm=I=-14:TP=-2:LRA=11,aresample=48000,"
                  f"volume=eval=frame:volume='{expr}',afade=t=in:d=0.03,afade=t=out:st={TOTAL - 0.7:.3f}:d=0.7[m]")
    mix_labels.append('[m]')
mix_fc.append(''.join(mix_labels) + f'amix=inputs={len(mix_labels)}:normalize=0,volume=-2.5dB,alimiter=limit=0.8:level=0[out]')
run(['ffmpeg', '-v', 'error', '-y'] + mix_in + ['-filter_complex', ';'.join(mix_fc), '-map', '[out]', '-t', f'{TOTAL}',
                                                '-ac', '2', '-ar', '48000', f'{S}/audio.wav'])

# ---------------------------------------------------------------- composición final
title_card(f'{S}/ov/title.png', 430)
ta, tb = (BEAT, T_HOOK + 0.1) if T_HOOK > 1 else (0.2, 2.5)
flash = '+'.join(f'0.55*between(t,{x:.3f},{x + 0.13:.3f})*(1-(t-{x:.3f})/0.13)' for x in flashes) or '0'
fc = (f'[3:v]format=rgba,fade=t=in:st={ta:.3f}:d=0.25:alpha=1,fade=t=out:st={tb - 0.25:.3f}:d=0.25:alpha=1[ti];'
      f"[0:v][2:v]overlay=0:{BY0}[v1];[v1][ti]overlay=0:0:enable='between(t,{ta:.3f},{tb:.3f})'[v2];"
      f"[v2]eq=eval=frame:brightness='{flash}',fade=t=out:st={TOTAL - 0.4:.3f}:d=0.4,format=yuv420p[vout]")
# Un PNG superpuesto necesita -loop 1 -framerate y -t; si no, solo aparece en el primer cuadro.
run(['ffmpeg', '-v', 'error', '-y', '-i', f'{S}/base.mp4', '-i', f'{S}/audio.wav', '-i', f'{S}/subs.mov',
     '-loop', '1', '-framerate', str(FPS), '-t', f'{TOTAL}', '-i', f'{S}/ov/title.png',
     '-filter_complex', fc, '-map', '[vout]', '-map', '1:a', '-t', f'{TOTAL}', '-c:v', 'libx264', '-crf', '21',
     '-preset', 'medium', '-maxrate', '4800k', '-bufsize', '9600k', '-profile:v', 'high', '-r', str(FPS),
     '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', final])
print('OK', final)
if LIGHT:
    light = os.path.splitext(final)[0] + '-ligero.mp4'
    run(['ffmpeg', '-v', 'error', '-y', '-i', final, '-c:v', 'libx264', '-crf', '23', '-maxrate', '3400k',
         '-bufsize', '6800k', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', light])
    print('OK', light, f'({os.path.getsize(light) / 1e6:.1f} MB)')
