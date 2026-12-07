# Escenas: `reel.json`

Todo el video sale de `src/reel/reel.json`. Tiene tres partes.

## `meta`

```json
{ "id": "MiReel", "fps": 30, "width": 1080, "height": 1920 }
```

`id` es el nombre de la composición en Remotion y el que usan los comandos de render. Solo letras, números y guiones.

## `brand`

| Campo | Qué es |
|---|---|
| `name` | Nombre de marca. Aparece en el cierre si no hay logo |
| `site` | Sitio o enlace del cierre, tal como se escribe |
| `ctaLine` | Texto de la píldora del cierre, por ejemplo `DM: GUIA` |
| `tagline` | Línea ética bajo la píldora. Opcional |
| `font` | Familia tipográfica CSS |
| `colors` | `background`, `text`, `ink` (texto sobre degradado), `primary`, `secondary`, `tertiary`. Siempre hex de 6 dígitos: el código les agrega transparencia concatenando dos dígitos |
| `assets` | Rutas relativas a `public/` o `null`: `photo`, `logo`, `music`, `voiceover`, `sfxImpact`, `sfxWhoosh` |
| `audio` | `musicVolume` (0.2 por defecto) y `voiceoverVolume` (1) |

## `scenes`

Cada escena:

| Campo | Obligatorio | Qué es |
|---|---|---|
| `id` | sí | Identificador interno, único. Nunca se muestra |
| `duration` | sí | Duración en frames. El inicio se calcula sumando las anteriores |
| `type` | sí | Tipo visual (tabla siguiente) |
| `title` | sí | Titular. Se muestra en mayúsculas |
| `subtitle` | no | Segunda línea, más chica |
| `emphasis` | no | Palabras o frases del título o subtítulo que van en color de acento. Calzan sin importar tildes ni mayúsculas |
| `accent` | no | `primary`, `secondary` o `tertiary`. Por defecto `primary` |
| `voiceover` | sí | Texto de la locución de esta escena |
| `broll` | no | Video de fondo en `public/`. Se oscurece y se le aplica zoom lento |
| `source` | con cifras | Fuente del dato, visible |

## Tipos visuales

| `type` | Para qué | Campos propios | Duración típica |
|---|---|---|---|
| `big-text` | Gancho. Titular de 118 px | — | 2,5–4 s |
| `quote` | Frase de giro o de cierre de idea. 88 px | — | 4–6 s |
| `compare` | Idea vieja tachada → idea nueva destacada | `compare: { before, after }` | 6–8 s |
| `stats` | Hasta 3 cifras con etiqueta y detalle | `stats: [{ value, label, detail }]`, `source` | 7–9 s |
| `list` | 3 a 5 ítems que entran uno a uno | `items: []`, `hotItem` (índice del destacado) | 7–9 s |
| `hub` | Centro conectado a hasta 6 nodos | `hub: { center, centerDetail, nodes, footer }` | 9–12 s |
| `disclaimer` | Aviso ético o legal, centrado | — | 4–6 s |
| `cta` | Cierre con foto, logo, sitio y acción. Usa `brand` | — | 6–8 s |

El primer tipo debe ser `big-text` y el último `cta`.

## Sincronía con la locución

1. Escribe las escenas con duraciones estimadas (palabras ÷ 2,7 × 30 frames).
2. Genera o graba la locución completa.
3. Mide dónde empieza cada frase: `ffmpeg -i voz.mp3 -af silencedetect=noise=-35dB:d=0.25 -f null -` lista los silencios; cada escena empieza donde termina el silencio anterior a su frase. Para precisión por palabra, transcribe con Whisper y marcas de tiempo.
4. Ajusta `duration` de cada escena para que su inicio caiga 3–5 frames antes de su frase. El texto entra un instante antes que la voz.
5. La suma de duraciones debe igualar la locución más 1–1,5 s de cola en el cierre.

## Agregar un tipo de escena

1. Agrega el nombre al tipo `VisualType` y sus campos a `SceneData` en `types.ts`.
2. Crea el componente. Usa `safeFrame()` para posicionarlo, colores desde `brand` y entradas con `spring` o `interpolate` con `clamp`.
3. Agrega la rama en `Scene.tsx` y el tipo en la lista `TYPES` de `scripts/check-reel.mjs`.
4. Ningún texto visible va escrito dentro del componente: todo llega desde `reel.json`.
