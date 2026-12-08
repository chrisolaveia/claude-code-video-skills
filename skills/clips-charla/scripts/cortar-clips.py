#!/usr/bin/env python3
"""Corta una charla larga en clips verticales 9:16 a partir de un archivo de datos.

Uso:
  python cortar-clips.py clips.json --plan        revisa la lista de cortes y muestra el texto de cada clip
  python cortar-clips.py clips.json               renderiza todos los clips
  python cortar-clips.py clips.json --solo 03     renderiza solo los clips cuyo id empieza con 03
  python cortar-clips.py clips.json --portadas    saca cuadros base e instrucción de portada por clip

Necesita ffmpeg, ffprobe y Pillow.
"""
import json, os, re, subprocess, sys, unicodedata
from PIL import Image, ImageDraw, ImageFont

if len(sys.argv) < 2 or sys.argv[1].startswith('-'):
    sys.exit(__doc__)
CFG_PATH = os.path.abspath(sys.argv[1])
BASE = os.path.dirname(CFG_PATH)
C = json.load(open(CFG_PATH, encoding='utf-8'))
PLAN_ONLY = '--plan' in sys.argv
COVERS = '--portadas' in sys.argv
ONLY = sys.argv[sys.argv.index('--solo') + 1] if '--solo' in sys.argv else None

meta, brand = C.get('meta', {}), C.get('brand', {})
W, H, FPS = meta.get('width', 1080), meta.get('height', 1920), meta.get('fps', 30)
OUT = meta.get('out', 'out/clips-v1')
CACHE = os.path.join(BASE, meta.get('cache', '.clips-cache'))


def path(p):
    return p if os.path.isabs(p) else os.path.join(BASE, p)


def rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(' '.join(str(c) for c in cmd))
        print(r.stderr[-2000:])
        sys.exit(1)
    return r.stdout


def duration(p):
    return float(run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]).strip())


def norm(s):
    s = unicodedata.normalize('NFD', s.lower())
    return re.sub(r'[^a-zñ0-9]', '', ''.join(c for c in s if unicodedata.category(c) != 'Mn'))


def clock(t):
    return f'{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}'


SOURCE = path(C['source'])
if not os.path.exists(SOURCE):
    sys.exit(f'No existe la charla: {SOURCE}')
SRC_DUR = duration(SOURCE)
AUDIO = path(C['voice']) if C.get('voice') else SOURCE      # voz limpia de la charla completa, mismo tiempo
WORDS_ALL = json.load(open(path(C['words']), encoding='utf-8')) if C.get('words') else {}
stem = os.path.splitext(os.path.basename(SOURCE))[0]
WORDS = WORDS_ALL.get(stem) or (next(iter(WORDS_ALL.values())) if len(WORDS_ALL) == 1 else [])
if not WORDS:
    print('AVISO: sin palabras.json. Sin él no hay subtítulos automáticos ni revisión de cortes a mitad de palabra.')

col = brand.get('colors', {})
HIGHLIGHT = rgb(col.get('highlight', '#ffd15d'))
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


def font(size):
    return ImageFont.truetype(FONT[0], size, index=FONT[1])


FRAME = {'mode': 'recorte', 'x': 0.5, 'top': 520}
FRAME.update(C.get('frame', {}))
CAP = {'top': 1180, 'height': 420, 'size': 84, 'maxWords': 3}
CAP.update(C.get('captions', {}))
END_PUNCT = ('.', '?', '!', '…', '»', '"')


# ---------------------------------------------------------------- revisión de la lista de cortes
def words_in(a, b):
    return [w for w in WORDS if w[0] >= a - 0.05 and w[1] <= b + 0.05]


def check(clip):
    """Devuelve (partes, avisos, errores). Una parte es (tipo, inicio_en_fuente, duración)."""
    warn, err, parts = [], [], []
    segs = clip.get('segments') or [{'in': clip.get('in'), 'out': clip.get('out')}]
    hook = clip.get('hook', {'type': 'natural'})
    if not clip.get('message'):
        err.append('falta "message": el mensaje del clip en una frase')
    if hook.get('type') == 'texto' and not hook.get('text'):
        err.append('gancho de texto sin "text"')
    if hook.get('type') == 'voz':
        f = path(hook.get('file', ''))
        if not hook.get('file') or not os.path.exists(f):
            err.append(f'gancho de voz sin archivo: {hook.get("file")}')
        else:
            at = hook.get('at', segs[0]['in'])
            parts.append(('voz', at, duration(f)))
        if not hook.get('text'):
            warn.append('gancho de voz sin "text": no tendrá subtítulos')
    elif hook.get('type') not in ('natural', 'texto'):
        err.append(f'tipo de gancho desconocido: {hook.get("type")} (natural, texto o voz)')
    last = 0
    for k, s in enumerate(segs, 1):
        a, b = s.get('in'), s.get('out')
        if a is None or b is None or b <= a:
            err.append(f'tramo {k}: "in" y "out" inválidos')
            continue
        if b > SRC_DUR + 0.05:
            err.append(f'tramo {k}: termina en {b:.2f} s y la charla dura {SRC_DUR:.2f} s')
        if a < last:
            warn.append(f'tramo {k} empieza antes que el anterior: revisa que el orden tenga sentido')
        last = b
        for w in WORDS:
            if w[0] + 0.03 < a < w[1] - 0.03:
                warn.append(f'tramo {k}: "in" {a:.2f} corta la palabra "{w[2].strip()}" ({w[0]:.2f}-{w[1]:.2f})')
            if w[0] + 0.03 < b < w[1] - 0.03:
                warn.append(f'tramo {k}: "out" {b:.2f} corta la palabra "{w[2].strip()}" ({w[0]:.2f}-{w[1]:.2f})')
        parts.append(('tramo', a, b - a))
    if WORDS and segs and segs[-1].get('out') is not None:
        ws = words_in(segs[-1]['in'], segs[-1]['out'])
        if ws and not ws[-1][2].strip().endswith(END_PUNCT):
            warn.append(f'la última palabra ("{ws[-1][2].strip()}") no cierra una frase: puede quedar la idea a medias')
    total = sum(p[2] for p in parts)
    lo, hi = C.get('limits', {}).get('min', 15), C.get('limits', {}).get('max', 90)
    if parts and not lo <= total <= hi:
        warn.append(f'dura {total:.1f} s; el rango pedido es {lo}-{hi} s')
    cover = clip.get('cover', {})
    if not cover.get('concept'):
        warn.append('falta "cover.concept": la idea visual única de la portada')
    return parts, warn, err


def transcript(clip):
    segs = clip.get('segments') or [{'in': clip.get('in'), 'out': clip.get('out')}]
    return ' / '.join(' '.join(w[2].strip() for w in words_in(s['in'], s['out'])) for s in segs if s.get('in') is not None)


clips = [c for c in C['clips'] if not ONLY or str(c['id']).startswith(ONLY)]
if not clips:
    sys.exit('Ningún clip coincide con --solo.')
ids = [c['id'] for c in C['clips']]
fatal = len(ids) != len(set(ids))
if fatal:
    print('ERROR: hay ids repetidos.')
concepts = {}
for c in C['clips']:
    k = norm(c.get('cover', {}).get('concept', ''))
    if k:
        concepts.setdefault(k, []).append(c['id'])
plans = {}
for c in clips:
    parts, warn, err = check(c)
    plans[c['id']] = parts
    dup = concepts.get(norm(c.get('cover', {}).get('concept', '')), [])
    if len(dup) > 1:
        warn.append(f'la portada repite la idea de {", ".join(x for x in dup if x != c["id"])}')
    hook = c.get('hook', {'type': 'natural'})
    total = sum(p[2] for p in parts)
    print(f"\n== {c['id']} · {total:.1f} s · gancho {hook.get('type')}")
    print(f"   Mensaje: {c.get('message', '-')}")
    for kind, a, d in parts:
        print(f"   {kind:5} {clock(a)} → {clock(a + d)} ({d:.1f} s)")
    if hook.get('type') in ('texto', 'voz') and hook.get('text'):
        print(f"   Texto del gancho: {hook['text']}")
    if WORDS:
        txt = transcript(c)
        first = parts[0][1] if parts and parts[0][0] == 'tramo' else None
        if first is not None:
            print(f"   Primeros 3 s: {' '.join(w[2].strip() for w in words_in(first, first + 3))}")
        print(f"   Texto: {txt}")
    for e in err:
        print(f'   ERROR: {e}')
    for w in warn:
        print(f'   AVISO: {w}')
    fatal = fatal or bool(err)
print('\nLee el texto de cada clip contra su mensaje: ¿se entiende sin la charla?, ¿el gancho promete lo que el clip entrega?, '
      '¿cierra la idea?')
if fatal:
    sys.exit(1)
if PLAN_ONLY:
    sys.exit(0)

out_dir = path(OUT)
os.makedirs(out_dir, exist_ok=True)
os.makedirs(CACHE, exist_ok=True)

# ---------------------------------------------------------------- cuadros base para portadas
if COVERS:
    for c in clips:
        d = os.path.join(out_dir, 'portadas', str(c['id']))
        os.makedirs(d, exist_ok=True)
        moments = c.get('cover', {}).get('frames') or [a + dd * k / 5 for kind, a, dd in plans[c['id']] if kind == 'tramo'
                                                       for k in (1, 2, 3, 4)]
        for k, t in enumerate(moments, 1):
            run(['ffmpeg', '-v', 'error', '-y', '-nostdin', '-ss', f'{t:.3f}', '-i', SOURCE, '-frames:v', '1', '-q:v', '2',
                 os.path.join(d, f'cuadro-{k}.jpg')])
        cv = c.get('cover', {})
        title = cv.get('title') or c.get('hook', {}).get('text') or 'TITULAR DE 3 A 6 PALABRAS'
        prompt = f"""Soy quien grabó esta charla y la persona que aparece autorizó el uso de su imagen.
La imagen adjunta 1 es un cuadro real de la charla; las demás, si las hay, son fotos reales de la misma persona,
solo de apoyo para que el rostro siga fiel.

Con tu herramienta de imágenes, EDITA la imagen 1 para convertirla en la portada vertical 9:16 (1080x1920)
de un clip cuyo mensaje es: "{c.get('message', '')}". Guárdala como portada-{c['id']}.png en este directorio.

Conserva a la persona exactamente como está: mismo rostro, expresión, peinado y ropa, sin regenerar su cara.
Cambios:
1. Lleva a la persona a primer plano, de la cintura hacia arriba, centrada.
2. Haz que interactúe con el tema: {cv.get('concept', '[idea visual única de este clip]')}.
3. Fondo limpio con atmósfera de {cv.get('world', '[mundo del tema]')}, en {cv.get('palette', '[colores de marca]')}.
4. Texto grande en mayúsculas, perfectamente escrito y con sus tildes: "{title}". Ubícalo en el tercio central,
   lejos del borde inferior.
No agregues ningún otro texto, cifra, logo ni marca de agua.
"""
        open(os.path.join(d, 'instruccion.txt'), 'w', encoding='utf-8').write(prompt)
        print('Portada', c['id'], '→', d)
    sys.exit(0)

if FONT is None:
    sys.exit('No encontré una fuente gruesa. Indica una en brand.font (ruta a un .ttf o .ttc).')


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


def hook_card(text, out):
    """Texto del gancho arriba, en la zona segura, sobre una placa del color de tinta."""
    text = text.upper()
    if '|' not in text:                 # sin cortes marcados: líneas de hasta 16 letras
        rows, row = [], ''
        for w in text.split():
            if row and len((row + ' ' + w).replace('*', '')) > 16:
                rows.append(row)
                row = w
            else:
                row = (row + ' ' + w).strip()
        text = '|'.join(rows + [row])
    lines = parse(text)
    size = 96
    probe = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    while max(sum(probe.textlength(s, font=font(size)) for s, _ in l) for l in lines) > W - 220 and size > 40:
        size -= 4
    f, lh = font(size), int(size * 1.15)
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    top = C.get('hookTop', 250)
    widest = max(sum(d.textlength(s, font=f) for s, _ in l) for l in lines)
    d.rounded_rectangle(((W - widest) / 2 - 40, top - 30, (W + widest) / 2 + 40, top + lh * len(lines) + 20),
                        radius=28, fill=INK + (225,))
    for i, l in enumerate(lines):
        x = (W - sum(d.textlength(s, font=f) for s, _ in l)) / 2
        for s, colr in l:
            d.text((x, top + i * lh), s, font=f, fill=colr + (255,))
            x += d.textlength(s, font=f)
    im.save(out)


def caption_chunks(clip, parts):
    """Agrupa las palabras en bloques cortos con su tiempo en la línea del clip."""
    emph = {norm(e) for e in clip.get('emphasis', [])}
    hook = clip.get('hook', {})
    timed, t = [], 0.0
    for kind, a, d in parts:
        if kind == 'voz':
            ws = hook.get('text', '').replace('*', '').replace('|', ' ').split()
            timed += [(t + d * k / max(len(ws), 1), t + d * (k + 1) / max(len(ws), 1), w) for k, w in enumerate(ws)]
        else:
            timed += [(t + max(0, w[0] - a), t + min(d, w[1] - a), w[2].strip()) for w in words_in(a, a + d)]
        t += d
    chunks, cur = [], []
    for w in timed:
        brk = cur and (len(cur) >= CAP['maxWords'] or w[0] - cur[-1][1] > 0.5 or cur[-1][2].endswith(END_PUNCT + (',', ';', ':')))
        if brk:
            chunks.append(cur)
            cur = []
        cur.append(w)
    if cur:
        chunks.append(cur)
    out = []
    for k, ch in enumerate(chunks):
        end = ch[-1][1] + 0.15
        if k + 1 < len(chunks):
            end = min(end, chunks[k + 1][0][0])
        out.append((ch[0][0], end, [(w0, re.sub(r'[.,;:¿?¡!…"«»]', '', txt).upper(),
                                     HIGHLIGHT if norm(txt) in emph else WHITE) for w0, _, txt in ch]))
    return out


def captions_mov(chunks, total, out):
    band, probe = CAP['height'], ImageDraw.Draw(Image.new('RGB', (1, 1)))
    proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{band}',
                             '-r', str(FPS), '-i', '-', '-c:v', 'qtrle', out], stdin=subprocess.PIPE)
    blank = Image.new('RGBA', (W, band), (0, 0, 0, 0)).tobytes()
    laid = []
    for t0, t1, ws in chunks:
        size = CAP['size']
        while sum(probe.textlength(w, font=font(size)) for _, w, _ in ws) + size * 0.3 * (len(ws) - 1) > W - 160:
            size -= 4
        f, sp = font(size), size * 0.3
        x = (W - sum(probe.textlength(w, font=f) for _, w, _ in ws) - sp * (len(ws) - 1)) / 2
        items = []
        for tw, w, colr in ws:
            ww = probe.textlength(w, font=f)
            items.append((tw, w, colr, x, ww))
            x += ww + sp
        laid.append((t0, t1, size, items))
    for fr in range(round(total * FPS)):
        tt = fr / FPS
        cur = [c for c in laid if c[0] - 0.04 <= tt < c[1]]
        if not cur:
            proc.stdin.write(blank)
            continue
        _, _, size, items = cur[-1]
        im = Image.new('RGBA', (W, band), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        y = (band - size) // 2
        for tw, w, colr, x, ww in items:
            if tt < tw - 0.04:
                continue
            s = 1 + 0.22 * max(0, 1 - (tt - tw + 0.04) / 0.12)      # golpe de escala al entrar la palabra
            f = font(int(size * s))
            xx, yy = (x - (d.textlength(w, font=f) - ww) / 2, y - size * (s - 1) * 0.55) if s > 1.001 else (x, y)
            d.text((xx, yy), w, font=f, fill=colr + (255,), stroke_width=8, stroke_fill=INK + (255,))
        proc.stdin.write(im.tobytes())
    proc.stdin.close()
    assert proc.wait() == 0


def reframe(fr):
    if fr['mode'] == 'fondo':           # charla entera al centro, fondo desenfocado del mismo cuadro
        return (f"split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},gblur=sigma=40,"
                f"eq=brightness=-0.12[bg];[b]scale={W}:-2[fg];[bg][fg]overlay=0:{fr['top']}")
    x = fr.get('x', 0.5)                # recorte vertical sobre quien habla; x es el centro, de 0 a 1
    return f"scale=-2:{H},crop={W}:{H}:x='min(max(iw*{x}-{W}/2,0),iw-{W})':y=0"


# ---------------------------------------------------------------- render
for c in clips:
    parts = plans[c['id']]
    total = sum(p[2] for p in parts)
    hook = c.get('hook', {'type': 'natural'})
    segs = [s for s in (c.get('segments') or [{'in': c.get('in'), 'out': c.get('out')}])]
    frames = []
    k = 0
    for kind, a, d in parts:
        fr = dict(FRAME, **c.get('frame', {}))
        if kind == 'tramo':
            fr.update(segs[k].get('frame', {}))
            k += 1
        frames.append(fr)
    tag = os.path.join(CACHE, str(c['id']))
    chunks = caption_chunks(c, parts) if WORDS or hook.get('type') == 'voz' else []
    if c.get('captions') is False:
        chunks = []
    captions_mov(chunks, total, tag + '-subs.mov')
    ins, fc, cat = [], [], []
    for i, ((kind, a, d), fr) in enumerate(zip(parts, frames)):
        ins +=['-ss', f'{a:.3f}', '-t', f'{d:.3f}', '-i', SOURCE]
        if kind == 'voz':
            ins += ['-t', f'{d:.3f}', '-i', path(hook['file'])]
        else:
            ins += ['-ss', f'{a:.3f}', '-t', f'{d:.3f}', '-i', AUDIO]
        vi, ai = i * 2, i * 2 + 1
        fc.append(f"[{vi}:v]fps={FPS},{reframe(fr)},setsar=1,format=yuv420p[v{i}]")
        fc.append(f"[{ai}:a]aresample=48000,aformat=channel_layouts=mono,apad,atrim=0:{d:.3f},"
                  f"afade=t=in:d=0.03,afade=t=out:st={max(0, d - 0.05):.3f}:d=0.05[a{i}]")
        cat.append(f'[v{i}][a{i}]')
    n = len(parts)
    fc.append(''.join(cat) + f'concat=n={n}:v=1:a=1[vc][ac]')
    fc.append('[ac]highpass=f=80,equalizer=f=3000:t=q:w=1.2:g=2,'
              'acompressor=threshold=-20dB:ratio=3:attack=6:release=120:makeup=2,'
              'loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[aout]')
    sub_i = 2 * n
    ins += ['-i', tag + '-subs.mov']
    fc.append(f"[vc][{sub_i}:v]overlay=0:{CAP['top']}[v1]")
    last = '[v1]'
    if hook.get('type') == 'texto':
        hook_card(hook['text'], tag + '-gancho.png')
        secs = min(hook.get('seconds', 3), total)
        ins += ['-loop', '1', '-framerate', str(FPS), '-t', f'{total:.3f}', '-i', tag + '-gancho.png']
        fc.append(f"[{sub_i + 1}:v]format=rgba,fade=t=out:st={max(0, secs - 0.25):.3f}:d=0.25:alpha=1[hk];"
                  f"[v1][hk]overlay=0:0:enable='lt(t,{secs:.3f})'[v2]")
        last = '[v2]'
    fc.append(f'{last}format=yuv420p[vout]')
    final = os.path.join(out_dir, f"{c['id']}.mp4")
    run(['ffmpeg', '-v', 'error', '-y', '-nostdin'] + ins +
        ['-filter_complex', ';'.join(fc), '-map', '[vout]', '-map', '[aout]', '-t', f'{total:.3f}',
         '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-profile:v', 'high', '-maxrate', '6000k',
         '-bufsize', '12000k', '-r', str(FPS), '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2',
         '-movflags', '+faststart', final])
    print('OK', final, f'({total:.1f} s)')
