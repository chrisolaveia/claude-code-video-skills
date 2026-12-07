---
name: recap-evento
description: Monta un recap vertical 9:16 de un evento (o un video parecido, como resumen de taller, aftermovie o testimonios con música) a partir de una carpeta de videos y fotos crudos, con ffmpeg y Python. Cubre inventario, transcripción, elección de frases, limpieza de voces, música al pulso, subtítulos palabra por palabra, cierre con foto grupal, mezcla y verificación. Usar cuando pidan un recap, resumen, aftermovie o reel de un evento, o un video de testimonios con música hecho con material grabado.
---

# Recap de evento

Convierte una carpeta de material crudo en un video vertical de 20 a 60 segundos donde la gente habla, la música empuja y cada corte cae en el pulso. Todo el montaje sale de un archivo de datos (`recap.json`) que lee `scripts/montaje.py`; no hay rutas ni tomas escritas dentro del código.

Para videos hechos solo con texto y gráficos, sin material grabado, usa `reel-remotion-editor`. Para la portada, `portada-vertical`.

## Lo primero: qué preguntar

Si existe `perfil-de-marca.md`, léelo. Lo que falte se pregunta una vez, en una sola tanda:

- Nombre del evento, lugar y fecha como deben aparecer en pantalla.
- Logo oficial en PNG transparente. El logo siempre es el archivo real; nunca se escribe su nombre como texto ni se redibuja.
- Colores de marca (destacado y dos colores para barras y fondos).
- Quiénes son los anfitriones. Tienen que hablar ellos, no solo los asistentes.
- Qué no se puede decir ni mostrar: promesas de resultados, montos, rangos, datos de venta vencidos.
- Si los nombres de las personas van en pantalla. Solo los confirmados; ante la duda, ninguno.
- De dónde sale la música y con qué licencia.

## Flujo de trabajo

1. **Inventario.** `python scripts/inventario.py material/` lista duración, resolución, fps, rotación y audio de cada archivo y deja una hoja de contacto por video. Míralas todas antes de decidir.
2. **Transcribe todo antes de elegir.** `python scripts/transcribir.py material/ transcripcion.txt`. Transcribir solo los testimonios deja fuera las mejores frases, que suelen estar en el escenario.
3. **Elige las frases.** De 4 a 14, de 1,5 a 4,5 segundos cada una: testimonios con buen micrófono más dos o tres de los anfitriones. Abre con una frase fuerte y cierra con otra. Aplica aquí los límites de lo que no se puede decir.
4. **Música.** Instrumental, sin voces ni coros, a 120 bpm, con golpe desde el primer segundo, crecimiento y cierre limpio, y algo más larga que el video. Mídela con `python scripts/tempo.py pista.wav`: confirma el tempo y entrega el desfase para `music.offset`. Pásale también el transcriptor para confirmar que no trae voces.
5. **Limpia las voces** con `scripts/limpiar-voces.py` (ClearerVoice-Studio, modelo `MossFormer2_SE_48K`). En un evento el fondo es gente y música de sala, no ruido parejo, así que los filtros de ruido de ffmpeg no sirven.
6. **Tiempos por palabra** con `scripts/alinear-palabras.py` (WhisperX) sobre las voces limpias. Produce `palabras.json`.
7. **Escribe `recap.json`** a partir de `assets/recap.ejemplo.json` (esquema más abajo) y revisa la línea de tiempo con `python scripts/montaje.py recap.json --plan`. El plan avisa si una frase no cabe en sus pulsos y si la música no alcanza o sobra.
8. **Monta.** `python scripts/montaje.py recap.json --ligero`. Las tomas se guardan en caché: cambiar un texto no vuelve a renderizar el video.
9. **Verifica.** `python scripts/verificar.py out/recap-v1.mp4` revisa formato y sonoridad y deja una hoja de cuadros. Ábrela: títulos y subtítulos no tapan caras. Vuelve a transcribir el audio final para confirmar que todas las frases se entienden.
10. **Entrega** la versión completa y la copia liviana (menos de 30 MB, la que se puede enviar por mensajería), y di con claridad qué no pudiste juzgar.

## Cómo se arma el montaje

- **Pulso de 0,5 s (120 bpm).** Cada toma dura un número entero de pulsos y cada frase ocupa un bloque de pulsos. Por eso todos los cortes caen en la música sin ajustar nada a mano.
- **Estructura:** gancho de movimiento de unos 3 s con el título encima → frase de apertura → testimonios con tomas de apoyo → frase de un anfitrión al medio → clímax → frase de cierre → paneo por la foto grupal → tarjeta final.
- **El cierre es la foto o el video del grupo completo**, no una foto de pocas personas.
- **La duración total se calza con el final natural de la canción.** Ajusta pulsos del cierre hasta que el plan no reporte sobrante; un fundido a mitad de canción se nota.
- **Subtítulos palabra por palabra**, en mayúsculas, con la palabra clave en el color destacado. Cada palabra entra con un golpe de escala en el instante en que se dice.
- **Música baja bajo las voces** (≈ 0,19), a volumen completo en el gancho y en el cierre, con un silencio de 0,4 s justo antes del clímax y entrada fuerte en la frase.
- **Efectos sintéticos** en los cambios de sección: impacto, barrido y subida. Se generan con `scripts/efectos-sonido.py`, sin archivos externos.
- **Cámara lenta en 2 o 3 tomas**, destello breve en los cambios de sección, zoom lento alternado (acercar, acercar, alejar) y una corrección de color pareja para todo el material.
- **Mezcla final** a unos −16 LUFS con limitador.

## `recap.json`

| Campo | Qué es |
|---|---|
| `meta` | `fps`, `width`, `height`, `beat` (segundos por pulso), `sfx`, `out` (ruta de salida, con versión) |
| `brand` | `logo`, `logoWidth`, `titleLines` (la primera va en el color destacado), `subtitle`, `endLine`, `font` (ruta a un `.ttf`; si es `null` busca una fuente gruesa del sistema), `colors` |
| `media` | Carpeta del material. Los nombres de clip son relativos a ella |
| `voices` | Carpeta de voces limpias. Si existe `<clip>.wav`, se usa en vez del audio original; debe cubrir el clip completo |
| `words` | `palabras.json` de la alineación. Sin él, las palabras se reparten parejo dentro de cada subtítulo |
| `music` | `file`, `offset` (segundos a saltar para que el primer golpe caiga en 0) y `low` (volumen bajo las voces) |
| `captions` | `top` y `height` de la banda de subtítulos, y `size` máximo |
| `hook` | Tomas del gancho: `clip`, `at` (segundo de inicio) y `beats` (1 por defecto) |
| `phrases` | Una por frase hablada (tabla siguiente) |
| `closing` | `pan` y `card`, cada uno con `photo` y `beats` |

Cada frase:

| Campo | Qué es |
|---|---|
| `clip`, `in`, `out` | De dónde sale la voz, en segundos del clip original |
| `tag` | `open` y `section` ponen destello y barrido; `climax` además corta la música un instante y la devuelve fuerte |
| `bright` | `true` si el micrófono estaba lejos y la voz suena opaca |
| `voice` | Opcional: `{ "file", "offset" }` cuando la voz limpia es un recorte y no el clip completo |
| `captions` | Lista de `{ in, out, text }`. En `text`, `|` separa líneas y `*…*` destaca |
| `shots` | Qué se ve mientras se oye la frase. `{ "sync": n }` muestra a quien habla durante n pulsos; `{ "clip", "at", "beats", "slow" }` es una toma de apoyo; `{ "photo", "beats" }` una foto |

La suma de pulsos de `shots` tiene que cubrir la duración de la frase; el plan lo comprueba.

## Material de baja resolución

Los videos que llegaron por mensajería se ven mal a pantalla completa. Escálalos ×2 con `scripts/escalar.py` (Real-ESRGAN) y úsalos dentro de una tarjeta, como en el cierre.

## Entornos

Cada herramienta pesada va en su propio entorno (`uv venv`), porque sus dependencias chocan:

| Entorno | Paquetes | Para |
|---|---|---|
| montaje | `pillow numpy soundfile` | `montaje.py`, `tempo.py`, `efectos-sonido.py`, `verificar.py` |
| transcripción | `faster-whisper numpy` | `transcribir.py` |
| voces | `clearvoice` (Python 3.11) | `limpiar-voces.py` |
| alineación | `whisperx` | `alinear-palabras.py` |
| escalado | `torch spandrel opencv-python numpy` | `escalar.py` |

## Trampas conocidas

- **Un modelo de lenguaje no puede escuchar.** Música, efectos y naturalidad de las voces los valida la persona. Dilo en cada entrega.
- Muchas instalaciones de ffmpeg no traen `drawtext`. Por eso todo el texto se dibuja con Pillow y se superpone.
- Un PNG superpuesto necesita `-loop 1 -framerate 30 -t <total>`; si no, aparece solo en el primer cuadro.
- Las fotos HEIC se convierten antes de usarlas (`sips` en macOS; el montaje lo hace solo).
- Para sacar cuadros de videos 4K largos, `-ss` va antes de `-i` y se agrega `-nostdin`. Con `-vf fps=` sobre un archivo grande ffmpeg parece colgado.
- Las descargas de modelos pueden quedar corruptas con el tamaño correcto. Compara el sha256 antes de usar un modelo; con Hugging Face, `HF_HUB_DISABLE_XET=1` evita cuelgues.
- En zsh una variable con varios argumentos no se separa sola en palabras: usa arreglos.
- WhisperX con el Python de python.org puede necesitar `SSL_CERT_FILE=$(python -c "import certifi; print(certifi.where())")`.
- Guarda dentro del proyecto todo archivo que la persona suba al chat. Las carpetas temporales se borran.

## Lo que nunca se hace

- Poner en pantalla o dejar en el audio promesas de resultados, montos o rangos.
- Mostrar nombres de personas sin confirmar.
- Pisar una versión entregada. Sube el número en `meta.out`.
- Decir que el audio "quedó bien" sin que alguien lo haya escuchado.
