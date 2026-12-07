# reel-remotion-skill

Una skill para Claude Code (y otros agentes compatibles con `SKILL.md`) que edita videos verticales para Reels, Shorts y TikTok con [Remotion](https://www.remotion.dev): video hecho con código, a partir de un solo archivo de datos.

No trae la marca de nadie. Trae el sistema: dónde va el texto para que la interfaz de la aplicación no lo tape, de qué tamaño, cómo se mueve, cómo se mezcla el audio y cómo se revisa antes de exportar. La marca la pones tú en una entrevista de 17 preguntas.

## Qué incluye

| Ruta | Qué es |
|---|---|
| `skills/reel-remotion-editor/SKILL.md` | La skill: flujo de trabajo, reglas y firma visual |
| `skills/reel-remotion-editor/references/` | Ocho guías: perfil de marca, instalación, guion, escenas, sistema visual, audio, QA y portadas |
| `skills/reel-remotion-editor/assets/template/` | Plantilla Remotion: ocho tipos de escena, cierre, validador y QA automático |
| `PROMPT.md` | Instrucción completa para que otro Claude adapte la skill a una persona nueva |

## Instalación

Con el instalador de skills (funciona con Claude Code, Codex, Cursor y otros):

```bash
npx skills add chrisolaveia/reel-remotion-skill
```

Como plugin de Claude Code, dentro de una sesión:

```text
/plugin marketplace add chrisolaveia/reel-remotion-skill
/plugin install reel-remotion-editor@reel-remotion-skill
```

A mano: copia `skills/reel-remotion-editor/` a `.claude/skills/` de tu proyecto o a `~/.claude/skills/`.

Se recomienda instalar también las buenas prácticas oficiales de Remotion:

```bash
npx skills add remotion-dev/skills
```

## Primer video

1. Abre Claude Code en una carpeta vacía o en tu proyecto Remotion.
2. Pega el contenido de [`PROMPT.md`](PROMPT.md), o simplemente pide: "Usa la skill reel-remotion-editor y hazme un reel de 30 segundos sobre …".
3. Responde la entrevista de marca. Queda guardada en `perfil-de-marca.md` y no se vuelve a preguntar.
4. Revisa los cuadros de QA que el agente te muestre y aprueba el render.

## Cómo funciona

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

Tres comandos cubren el ciclo:

```bash
node scripts/check-reel.mjs
```

```bash
node scripts/qa.mjs stills
```

```bash
npx remotion render MiReel out/final/MiReel_V1.mp4 --codec=h264
```

El primero valida los datos (etiquetas internas visibles, cifras sin fuente, locución que no cabe en el tiempo). El segundo saca un cuadro por escena con las zonas seguras dibujadas. El tercero exporta.

## Zona segura

El texto crítico vive entre x 104–880 e y 230–1250 de un lienzo de 1080×1920, y los bloques principales se centran en un marco de 776 px. Así nada queda bajo la descripción ni bajo los botones de la derecha en Instagram, TikTok y YouTube Shorts.

## Qué no incluye

- Fotos, logos, música, voces ni videos de fondo. Usa los tuyos, con licencia.
- Método de guion completo. Trae lo mínimo en `references/guion-y-ritmo.md`; si tienes tu propio método, ese manda.
- Claves de ningún servicio. Van en variables de entorno de tu máquina.

## Requisitos

Node 18 o superior, `ffmpeg` y un proyecto Remotion 4 (`npx create-video@latest --blank`). La plantilla fue probada con Remotion 4.0.448 y React 19.

## Licencia

MIT. Remotion tiene su propia licencia: es gratis para personas y equipos chicos, y de pago para empresas sobre cierto tamaño. Revísala en remotion.dev/license antes de usarlo comercialmente.
