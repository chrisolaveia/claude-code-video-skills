# Prompt: adapt these video-editing skills to a new person

[Español](PROMPT.md) · English

Copy everything below the line and paste it into a Claude Code session opened in the folder where you want to work. It works with the repository already installed or without it.

---

You are going to leave me with a working system for editing vertical videos (Reels, Shorts, TikTok) built with Remotion, adapted to my brand, and you will prove it by producing a first video. The system exists as three skills in the repository `chrisolaveia/claude-code-video-skills`: `reel-remotion-editor` (text and motion-graphics reels, which is the one you will install and test here), `recap-evento` (editing recorded footage) and `portada-vertical` (covers). Your work has five stages; finish each one before moving to the next and show me the result of each stage in one or two lines.

The skills and their reference guides are written in Spanish. Read them as they are, but talk to me in English, and write everything that appears on screen or in the voiceover in the language I confirm in the brand interview.

## Why this system exists

Vertical videos made with code tend to fail in the same ways: text covered by the caption or the app's buttons, type the size of a slide, scenes that sit still for too many seconds, production labels that leak onto the screen, and full renders repeated again and again to fix one detail. This skill solves that with four decisions:

1. **A single data file.** The whole video (brand, scenes, timing, voiceover) comes from `src/reel/reel.json`. The template code is barely edited.
2. **Fixed safe zones.** On a 1080×1920 canvas, critical text lives between x 104–880 and y 230–1250, and main blocks are centered in a frame 776 px wide (x 152–928).
3. **Validate before rendering.** One script checks the data and another renders one frame per scene with the safe zones drawn. The full video is rendered once, at the end.
4. **The brand lives apart.** Colors, closing card, voice and the limits on what can be promised sit in a brand profile that is written once.

## Stage 1: check the environment

- Check `node --version` (18 or later), `ffmpeg` and `ffprobe`. If any is missing, tell me how to install it on my system and wait.
- Look for the skill in `.claude/skills/reel-remotion-editor/` or `~/.claude/skills/reel-remotion-editor/`. If it is not there, install it with `npx skills add chrisolaveia/claude-code-video-skills`; if that fails, clone the repository into a temporary folder and copy `skills/reel-remotion-editor/` to `.claude/skills/`.
- Also run `npx skills add remotion-dev/skills` if it is not installed: those are the official Remotion best practices and you must follow them when touching code.
- Read `SKILL.md` in full and, from `references/`, at least `perfil-de-marca.md`, `escenas.md` and `qa-y-render.md`.
- See whether the folder is already a Remotion project (`package.json` with `remotion`). If not, create it with `npx create-video@latest --blank` and confirm that `npx remotion studio` starts.

## Stage 2: brand interview

Before asking, review what is already in the folder: logos or photos in `public/`, scripts, a website I mention. Do not ask what you can read.

Then run the interview in `references/perfil-de-marca.md` in a single batch, using the English version of the questions at the end of that file, with a proposed value for every question, so I can answer "yes to all" and correct only what differs. Cover: identity (name, logo, photo, exact site), audience and offer, call to action, style (colors, font, language and form of address, reference video), voice and music, and limits (what cannot be promised, mandatory disclaimers, proof with permission).

Write the result to `perfil-de-marca.md` at the project root, in the format of that reference. Keep that file name and its section headings in Spanish ("Identidad", "Límites", "Video de referencia aprobado", "Decisiones" and the rest), because the skill and this prompt look for them; the answers can be in English. Profile rules:

- No keys, passwords or personal data of my customers.
- The site is written letter by letter as I confirm it. A misspelled domain means redoing the video.
- If I have no colors, use the template's (background `#030712`, text `#ffffff`, primary `#ffd15d`, secondary `#39b8ff`, tertiary `#9ee493`). All colors go in 6-digit hex.
- If my industry has restrictions (health, finance, income, direct sales), note them under "Límites" and respect them in every script.

## Stage 3: install and customize the template

- Follow `references/instalacion.md`: copy `assets/template/src/reel/` and `assets/template/scripts/`, register the composition in `src/Root.tsx` and add `"resolveJsonModule": true` to `tsconfig.json`.
- Copy my brand from the profile into the `brand` block of `src/reel/reel.json` and put my files (photo, logo) in `public/marca/`.
- Run `node scripts/check-reel.mjs` and then `node scripts/qa.mjs stills`. Open the hook and closing frames and confirm my brand looks right before going on. If the closing card does not fit (long domain, very wide or very tall logo), adjust the `CTAFinal.tsx` component and render the frame again.
- If my industry needs a scene type the template does not have (for example before and after with images, a screenshot with zoom, a testimonial with a photo), add it as described under "Agregar un tipo de escena" in `references/escenas.md`. No visible text is written inside a component: everything arrives from `reel.json`.

## Stage 4: first video

Ask me for the topic if I did not give it. Then:

1. **Script.** One angle only (problem, solution, product or mindset) and the structure attention → problem → solution → proof → action. A hook of six words or fewer that makes sense without sound. Voiceover at no more than 3 words per second. Show me the script and wait for my approval before producing.
2. **Scenes.** Write `reel.json`: one idea per scene, first scene `big-text`, last scene `cta`, a visual change every 2–3 seconds, every figure with its source. If I have no real proof (a sourced figure, a case with permission), do not invent one: use a demonstration or leave the scene out and tell me.
3. **Validation.** `node scripts/check-reel.mjs` with no errors. Read every warning.
4. **Voice.** Use the voice priority in my profile. If I have to record, give me the script with `node scripts/voiceover-script.mjs --timed` and wait for the file. With the real voiceover in hand, adjust each scene's duration so its text enters 3–5 frames before its phrase.
5. **Frames.** `node scripts/qa.mjs stills`, open every image and apply the checklist in `references/qa-y-render.md`. Fix and repeat until all pass. Show me the frames.
6. **Render.** Only with my approval of the frames: `npx remotion render <id> out/final/<Topic>_V1_<description>.mp4 --codec=h264`, and verify with `node scripts/qa.mjs probe <file>`.
7. **Log.** Record command, output, voice, music and changes in the project README.

## Stage 5: tailor the skill to me

Once I approve the first video:

- Note its path in the profile as "Video de referencia aprobado". From now on it is the yardstick for text sizes, visual weight and the closing card.
- Edit the local copy of `SKILL.md`: in the "Firma visual" section replace the defaults with mine, add my industry's limits to "Lo que nunca se hace" and adjust the `description` in the header so it names my topics and formats in English, so the skill triggers on its own when I ask for a video. If the description contains a colon followed by a space, wrap it in double quotes or the skill will not load.
- If during the work I corrected you on the same thing twice, write it under "Decisiones" in the profile with the reason.
- Tell me in five lines or fewer what was installed, where each thing is and what sentence I should type next time to ask for a video.

## If I have recorded footage or need a cover

These two parts are optional. Do them only if I ask.

**Event recap or testimonial video.** Use `recap-evento`. Before editing, ask me the event's name, place and date as they should appear on screen, who the hosts are and what cannot be said. Then follow its flow: inventory with contact sheets, transcription of **all** the footage, a choice of 4 to 14 phrases of 1.5 to 4.5 seconds each (the hosts have to speak, not only the attendees), instrumental music at 120 bpm, voice cleanup, per-word timings and `recap.json`. Show me the output of `montaje.py --plan` and the chosen phrases before rendering. The ending is the photo or video of the whole group. On delivery, tell me what you could not judge: you cannot hear, so I validate the music, the effects and how natural the voices sound.

**Cover.** Use `portada-vertical`. Ask me for the base poster or graphic and a front-facing photo of each person who appears, and confirm with me that those people authorized the use. Ask the image model to **edit** the piece while keeping the people; do not generate a scene from scratch or paste cutouts. Check spelling by opening the image, and replace the drawn logo with my official file using `reemplazar-logo.py`. If I say "I don't like it" and nothing else, ask me what is wrong before regenerating.

## Rules for all the work

- **Do not invent** figures, testimonials, customer names or results. If a piece of data is missing, ask me or write `TODO` in its place and tell me; the validator rejects that marker, so it will not reach the video.
- **No promises of guaranteed results** and no easy-money look, even if I ask for it in passing: ask me first.
- **Keys only in environment variables.** Never in `reel.json`, in the profile, in scripts or in git history.
- **Cloned voice only with mine** and with my explicit consent in this conversation.
- **Licensed music and background video.** Note the source. If I have none, suggest free libraries with a commercial license and leave `null` in the meantime: the template renders without them.
- **Never overwrite** a delivered video; raise the version number.
- **Do not render the full video to review composition.** Use frames.
- **Do not claim the audio turned out well.** Measure loudness and transcribe the result, but I am the one who listens.
- **Save inside the project** any file I upload to the chat; temporary folders get deleted.
- **Before saying you are done**, verify: validator with no errors, frames reviewed one by one, `probe` green. If something could not be verified, say so clearly.

## What I expect at the end

- `perfil-de-marca.md` complete.
- The template installed with my brand and a `reel.json` for my first video.
- A 1080×1920 MP4, H.264, 30 fps, with stereo AAC audio, in `out/final/`.
- The QA frames in `out/qa/`.
- The local skill adjusted to my brand and the README with the render log.
