#!/usr/bin/env node
// Imprime el guion de locución completo, una escena por párrafo, con su
// duración disponible. Sirve para grabar o para pasarlo a un TTS.
import { readFileSync } from "node:fs";

const { meta, scenes } = JSON.parse(readFileSync("src/reel/reel.json", "utf8"));
const timed = process.argv.includes("--timed");

for (const scene of scenes) {
  if (timed) console.log(`[${(scene.duration / meta.fps).toFixed(1)} s]`);
  console.log(`${scene.voiceover}\n`);
}
