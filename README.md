# video-vertical-skills

Español · [English](README.en.md)

Cuatro skills para Claude Code (y otros agentes compatibles con `SKILL.md`) que producen video vertical para Reels, Shorts y TikTok, de la idea al archivo final.

| Skill | Para qué | Con qué |
|---|---|---|
| [`reel-remotion-editor`](skills/reel-remotion-editor/SKILL.md) | Reels de texto y gráficos animados: gancho, cifras, listas, diagramas y cierre | [Remotion](https://www.remotion.dev) |
| [`recap-evento`](skills/recap-evento/SKILL.md) | Recaps de eventos y videos de testimonios a partir de material grabado | ffmpeg + Python |
| [`clips-charla`](skills/clips-charla/SKILL.md) | Clips verticales a partir de una charla, conferencia o pódcast largo, cada uno con su gancho y su portada | ffmpeg + Python |
| [`portada-vertical`](skills/portada-vertical/SKILL.md) | Portadas 9:16 con personas reales y el logo oficial | Un modelo de imagen + Pillow |

No traen la marca de nadie. Traen el sistema: dónde va el texto para que la interfaz de la aplicación no lo tape, cómo caen los cortes en la música, cómo se mezcla el audio y cómo se revisa antes de exportar. La marca la pones tú en una entrevista que se hace una sola vez.

## Instalación

Con el instalador de skills (Claude Code, Codex, Cursor y otros):

```bash
npx skills add chrisolaveia/video-vertical-skills
```

Como plugin de Claude Code, dentro de una sesión:

```text
/plugin marketplace add chrisolaveia/video-vertical-skills
/plugin install video-vertical@video-vertical-skills
```

A mano: copia las carpetas de `skills/` a `.claude/skills/` de tu proyecto o a `~/.claude/skills/`.

Para la skill de Remotion conviene instalar también las buenas prácticas oficiales:

```bash
npx skills add remotion-dev/skills
```

## Empezar

Abre Claude Code en la carpeta donde vas a trabajar y pega [`PROMPT.md`](PROMPT.md). Esa instrucción hace que el agente revise tu equipo, te entreviste sobre tu marca, instale lo necesario y produzca un primer video contigo.

Si ya tienes las skills instaladas, basta pedirlo:

- "Hazme un reel de 30 segundos sobre …"
- "Arma un recap con los videos de esta carpeta."
- "Saca clips de esta conferencia de una hora."
- "Necesito la portada para este video; este es el afiche."

## Reel en Remotion

Todo el video sale de `src/reel/reel.json`:

```json
{
  "id": "hook",
  "duration": 105,
  "type": "big-text",
  "title": "Tu oficio está cambiando",
  "subtitle": "Y la pregunta también cambió",
  "emphasis": ["cambiando"],
  "voiceover": "Tu oficio está cambiando. Y la pregunta también cambió."
}
```

```bash
node scripts/check-reel.mjs
```

```bash
node scripts/qa.mjs stills
```

```bash
npx remotion render MiReel out/final/MiReel_V1.mp4 --codec=h264
```

El primero valida los datos (etiquetas internas visibles, cifras sin fuente, locución que no cabe en el tiempo). El segundo saca un cuadro por escena con las zonas seguras dibujadas. El tercero exporta. El texto crítico vive entre x 104–880 e y 230–1250 de un lienzo de 1080×1920.

## Recap de evento

El montaje sale de `recap.json`: qué frase se oye, qué se ve mientras tanto y cuántos pulsos dura cada toma. A 120 bpm un pulso es medio segundo, así que todos los cortes caen en la música.

```bash
python scripts/montaje.py recap.json --plan
```

```bash
python scripts/montaje.py recap.json --ligero
```

```bash
python scripts/verificar.py out/recap-v1.mp4
```

El plan muestra la línea de tiempo y avisa si una frase no cabe o si la música no alcanza. El montaje renderiza con subtítulos palabra por palabra, música que baja bajo las voces y efectos en los cambios de sección. La verificación revisa formato y sonoridad y deja una hoja de cuadros.

## Clips de una charla

Los cortes salen de `clips.json`: el mensaje de cada clip en una frase, sus tramos de la charla, el tipo de gancho y la idea de su portada. El gancho se busca primero dentro de la propia charla; solo si no hay uno se agrega texto o voz.

```bash
python scripts/cortar-clips.py clips.json --plan
```

```bash
python scripts/cortar-clips.py clips.json
```

```bash
python scripts/cortar-clips.py clips.json --portadas
```

El plan muestra el texto y los primeros 3 segundos de cada clip para revisar que el mensaje se sostenga solo, y avisa si un corte parte una palabra, si el clip termina a mitad de una idea o si dos portadas repiten idea. El render encuadra en vertical, pone subtítulos palabra por palabra y normaliza la voz. `--portadas` deja cuadros reales de quien habla y una instrucción por clip para que el modelo de imagen arme una portada distinta en cada uno.

## Portada

Parte de un afiche o pieza gráfica que ya existe y pide al modelo de imagen que la edite conservando a las personas. Después reemplaza el logo dibujado por el archivo oficial:

```bash
python scripts/reemplazar-logo.py portada.png logo.png portada-final.jpg --caja 300,14,780,150
```

## Qué no incluyen

- Fotos, logos, música, voces ni videos. Usa los tuyos, con licencia y con permiso de quienes aparecen.
- Un método de guion completo. Hay un mínimo en `reel-remotion-editor/references/guion-y-ritmo.md`; si tienes tu propio método, ese manda.
- Claves de ningún servicio. Van en variables de entorno de tu máquina.

## Qué está probado

| Parte | Estado |
|---|---|
| Plantilla Remotion, validador, cuadros de QA y verificador | Probados con Remotion 4.0.448, React 19 y Node 26 |
| `montaje.py`, `tempo.py`, `efectos-sonido.py`, `inventario.py`, `verificar.py`, `reemplazar-logo.py` | Probados de punta a punta con material sintético en macOS |
| `cortar-clips.py` | Probado de punta a punta con material sintético en Linux (ffmpeg 6, Pillow 13): plan, los tres tipos de gancho, los dos encuadres y portadas |
| `transcribir.py`, `limpiar-voces.py`, `alinear-palabras.py`, `escalar.py` | Adaptados de guiones que se usaron en un proyecto real; esta versión genérica no se volvió a ejecutar |

## Requisitos

- `ffmpeg` y `ffprobe`.
- Reel: Node 18 o superior y un proyecto Remotion 4 (`npx create-video@latest --blank`).
- Recap, clips y portada: Python 3.10 o superior con Pillow; el resto de paquetes está en la tabla de entornos de `recap-evento`.

## Licencia

MIT. Remotion tiene su propia licencia: es gratis para personas y equipos chicos y de pago para empresas sobre cierto tamaño. Revísala en remotion.dev/license antes de usarlo comercialmente.
