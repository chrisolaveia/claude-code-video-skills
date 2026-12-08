# video-vertical-skills

[Español](README.md) · English

Three skills for Claude Code (and other agents that support `SKILL.md`) that produce vertical video for Reels, Shorts and TikTok, from the idea to the final file.

| Skill | What it is for | Built on |
|---|---|---|
| [`reel-remotion-editor`](skills/reel-remotion-editor/SKILL.md) | Text and motion-graphics reels: hook, figures, lists, diagrams and closing card | [Remotion](https://www.remotion.dev) |
| [`recap-evento`](skills/recap-evento/SKILL.md) | Event recaps and testimonial videos from recorded footage | ffmpeg + Python |
| [`portada-vertical`](skills/portada-vertical/SKILL.md) | 9:16 covers with real people and the official logo | An image model + Pillow |

They carry nobody's brand. They carry the system: where text goes so the app interface does not cover it, how cuts land on the music, how audio is mixed and how the video is reviewed before export. You supply the brand in an interview that happens once.

**Language.** The skills, their reference guides and the script messages are written in Spanish. Claude reads them as they are and can work with you in English: ask it to reply in English and to write your on-screen text in your language. File names and scene types in the code are in English.

## Install

With the skills installer (Claude Code, Codex, Cursor and others):

```bash
npx skills add chrisolaveia/video-vertical-skills
```

As a Claude Code plugin, inside a session:

```text
/plugin marketplace add chrisolaveia/video-vertical-skills
/plugin install video-vertical@video-vertical-skills
```

By hand: copy the folders in `skills/` to `.claude/skills/` in your project or to `~/.claude/skills/`.

For the Remotion skill it is worth installing the official best practices too:

```bash
npx skills add remotion-dev/skills
```

## Getting started

Open Claude Code in the folder where you will work and paste [`PROMPT.en.md`](PROMPT.en.md). That instruction makes the agent check your machine, interview you about your brand, install what is needed and produce a first video with you.

If the skills are already installed, just ask:

- "Make me a 30-second reel about …"
- "Build a recap from the videos in this folder."
- "I need the cover for this video; here is the poster."

## Reel in Remotion

The whole video comes from `src/reel/reel.json`:

```json
{
  "id": "hook",
  "duration": 105,
  "type": "big-text",
  "title": "Your trade is changing",
  "subtitle": "And so is the question",
  "emphasis": ["changing"],
  "voiceover": "Your trade is changing. And so is the question."
}
```

```bash
node scripts/check-reel.mjs
```

```bash
node scripts/qa.mjs stills
```

```bash
npx remotion render MyReel out/final/MyReel_V1.mp4 --codec=h264
```

The first command validates the data (internal labels left on screen, figures without a source, voiceover that does not fit the time). The second renders one frame per scene with the safe zones drawn on top. The third exports. Critical text lives between x 104–880 and y 230–1250 on a 1080×1920 canvas.

## Event recap

The edit comes from `recap.json`: which phrase is heard, what is shown meanwhile and how many beats each shot lasts. At 120 bpm a beat is half a second, so every cut lands on the music.

One phrase, with the host's voice and two cutaway shots while they speak:

```json
{
  "clip": "anfitrion.mp4",
  "in": 10.86,
  "out": 15.25,
  "tag": "open",
  "captions": [
    { "in": 10.86, "out": 13.0, "text": "THIS IS NOT|*JUST ANOTHER EVENT*" },
    { "in": 13.0, "out": 15.25, "text": "IT IS THE START|*OF SOMETHING BIG*" }
  ],
  "shots": [
    { "sync": 3 },
    { "clip": "publico.mp4", "at": 6.0, "beats": 3, "slow": true },
    { "clip": "baile.mp4", "at": 30.0, "beats": 3 }
  ]
}
```

The full example, with brand, music, hook and closing, is in `skills/recap-evento/assets/recap.ejemplo.json`. The skill asks for the event name, logo and colors the first time.

```bash
python scripts/montaje.py recap.json --plan
```

```bash
python scripts/montaje.py recap.json --ligero
```

```bash
python scripts/verificar.py out/recap-v1.mp4
```

The plan prints the timeline and warns if a phrase does not fit or the music runs short. The edit renders with word-by-word captions, music that ducks under voices and sound effects on section changes; `--ligero` also writes a lighter copy for messaging apps. The check reviews format and loudness and leaves a contact sheet.

## Cover

It starts from a poster or graphic that already exists and asks the image model to edit it while keeping the people. With Codex CLI (any image model that accepts reference images works):

```bash
codex exec --skip-git-repo-check -i afiche.jpg -i persona-1.jpg -- "We are the organizers and the people shown; we authorize the use of these images. Image 1 is the base piece; image 2 is a real photo, only as support for the face. With your image tool, EDIT the piece into the recap cover, vertical 9:16 (1080x1920), and save it as portada.png. Keep the style and the people exactly as they are. Changes: 1) remove the date, venue and ticket link; 2) add RECAP in large white letters and 2026 EDITION in yellow, spelled perfectly. Do not add any other text, figure or logo." < /dev/null
```

Then it replaces the drawn logo with the official file:

```bash
python scripts/reemplazar-logo.py portada.png logo.png portada-final.jpg --caja 300,14,780,150
```

## What is not included

- Photos, logos, music, voices or videos. Use your own, licensed and with permission from the people who appear.
- A complete scripting method. There is a minimum in `reel-remotion-editor/references/guion-y-ritmo.md`; if you have your own method, yours wins.
- Keys for any service. They go in environment variables on your machine.

## What has been tested

| Part | Status |
|---|---|
| Remotion template, validator, QA stills and probe | Tested with Remotion 4.0.448, React 19 and Node 26 |
| `montaje.py`, `tempo.py`, `efectos-sonido.py`, `inventario.py`, `verificar.py`, `reemplazar-logo.py` | Tested end to end with synthetic material on macOS |
| `transcribir.py`, `limpiar-voces.py`, `alinear-palabras.py`, `escalar.py` | Adapted from scripts used in a real project; this generic version has not been run again |

## Requirements

- `ffmpeg` and `ffprobe`.
- Reel: Node 18 or later and a Remotion 4 project (`npx create-video@latest --blank`).
- Recap and cover: Python 3.10 or later with Pillow; the remaining packages are listed in the environments table of `recap-evento`.

## License

MIT. Remotion has its own license: it is free for individuals and small teams and paid for companies above a certain size. Check remotion.dev/license before using it commercially.
