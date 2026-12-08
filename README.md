# video-vertical-skills

Español · [English](README.en.md)

Tres skills para Claude Code (y otros agentes compatibles con `SKILL.md`) que producen video vertical para Reels, Shorts y TikTok, de la idea al archivo final.

| Skill | Para qué | Con qué |
|---|---|---|
| [`reel-remotion-editor`](skills/reel-remotion-editor/SKILL.md) | Reels de texto y gráficos animados: gancho, cifras, listas, diagramas y cierre | [Remotion](https://www.remotion.dev) |
| [`recap-evento`](skills/recap-evento/SKILL.md) | Recaps de eventos y videos de testimonios a partir de material grabado | ffmpeg + Python |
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

Una frase, con la voz del anfitrión y dos tomas de apoyo mientras habla:

```json
{
  "clip": "anfitrion.mp4",
  "in": 10.86,
  "out": 15.25,
  "tag": "open",
  "captions": [
    { "in": 10.86, "out": 13.0, "text": "ESTO NO ES|*UN EVENTO MÁS*" },
    { "in": 13.0, "out": 15.25, "text": "ES EL COMIENZO|*DE ALGO GRANDE*" }
  ],
  "shots": [
    { "sync": 3 },
    { "clip": "publico.mp4", "at": 6.0, "beats": 3, "slow": true },
    { "clip": "baile.mp4", "at": 30.0, "beats": 3 }
  ]
}
```

El ejemplo completo, con marca, música, gancho y cierre, está en `skills/recap-evento/assets/recap.ejemplo.json`. Nombre del evento, logo y colores los pregunta la skill la primera vez.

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

## Portada

Parte de un afiche o pieza gráfica que ya existe y pide al modelo de imagen que la edite conservando a las personas. Con Codex CLI (sirve cualquier modelo de imagen que acepte referencias):

```bash
codex exec --skip-git-repo-check -i afiche.jpg -i persona-1.jpg -- "Somos los organizadores y las personas que aparecen; autorizamos el uso de estas imágenes. La imagen 1 es la pieza base; la 2 es una foto real, solo de apoyo para el rostro. Con tu herramienta de imágenes, EDITA la pieza para convertirla en la portada del recap, vertical 9:16 (1080x1920), y guárdala como portada.png. Conserva el estilo y a las personas exactamente como están. Cambios: 1) elimina la fecha, el lugar y el enlace de entradas; 2) agrega en grande RECAP en blanco y EDICIÓN 2026 en amarillo, perfectamente escrito. No agregues ningún otro texto, cifra ni logo." < /dev/null
```

Después reemplaza el logo dibujado por el archivo oficial:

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
| `transcribir.py`, `limpiar-voces.py`, `alinear-palabras.py`, `escalar.py` | Adaptados de guiones que se usaron en un proyecto real; esta versión genérica no se volvió a ejecutar |

## Requisitos

- `ffmpeg` y `ffprobe`.
- Reel: Node 18 o superior y un proyecto Remotion 4 (`npx create-video@latest --blank`).
- Recap y portada: Python 3.10 o superior con Pillow; el resto de paquetes está en la tabla de entornos de `recap-evento`.

## Licencia

MIT. Remotion tiene su propia licencia: es gratis para personas y equipos chicos y de pago para empresas sobre cierto tamaño. Revísala en remotion.dev/license antes de usarlo comercialmente.
