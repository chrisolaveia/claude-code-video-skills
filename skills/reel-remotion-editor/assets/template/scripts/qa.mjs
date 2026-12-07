#!/usr/bin/env node
// QA del reel. Sin dependencias fuera de Remotion y ffprobe.
//   node scripts/qa.mjs stills            un cuadro por escena, con guías
//   node scripts/qa.mjs stills --clean    lo mismo, sin guías
//   node scripts/qa.mjs probe video.mp4   verifica el MP4 final
import { execFileSync } from "node:child_process";
import { existsSync, mkdirSync, readFileSync, rmSync } from "node:fs";

const [mode, ...rest] = process.argv.slice(2);
const reel = JSON.parse(readFileSync("src/reel/reel.json", "utf8"));
const { meta, scenes } = reel;
const total = scenes.reduce((sum, s) => sum + s.duration, 0);

if (mode === "stills") {
  const guides = !rest.includes("--clean");
  mkdirSync("out/qa", { recursive: true });
  let start = 0;
  // En serie: dos renders en paralelo chocan en la caché de Remotion.
  scenes.forEach((scene, index) => {
    // Al 70 % de la escena las animaciones de entrada ya terminaron.
    const frame = start + Math.min(scene.duration - 1, Math.round(scene.duration * 0.7));
    const file = `out/qa/${String(index + 1).padStart(2, "0")}-${scene.id}.png`;
    rmSync(file, { force: true });
    execFileSync(
      "npx",
      [
        "remotion", "still", meta.id, file,
        `--frame=${frame}`,
        `--props=${JSON.stringify({ showGuides: guides })}`,
        "--overwrite", "--log=error",
      ],
      { stdio: "inherit" },
    );
    if (!existsSync(file)) {
      console.error(`No se generó ${file}. Corre el comando de Remotion a mano para ver el error.`);
      process.exit(1);
    }
    console.log(`${file}  (frame ${frame})`);
    start += scene.duration;
  });
  console.log("\nAbre cada imagen y revisa: texto dentro de las guías, sin cortes ni solapes.");
} else if (mode === "probe" && rest[0]) {
  const probe = (stream, entries) =>
    Object.fromEntries(
      execFileSync(
        "ffprobe",
        ["-v", "error", "-select_streams", stream, "-show_entries", `stream=${entries}`, "-of", "default=nw=1", rest[0]],
        { encoding: "utf8" },
      )
        .trim()
        .split("\n")
        .filter(Boolean)
        .map((line) => line.split("=")),
    );
  const v = probe("v:0", "codec_name,width,height,r_frame_rate,duration");
  const a = probe("a:0", "codec_name,channels,sample_rate,duration");
  const expected = total / meta.fps;
  const checks = [
    ["Resolución", `${v.width}x${v.height}`, v.width == meta.width && v.height == meta.height],
    ["Códec de video", v.codec_name, v.codec_name === "h264"],
    ["FPS", v.r_frame_rate, v.r_frame_rate === `${meta.fps}/1`],
    ["Duración de video", `${Number(v.duration).toFixed(2)} s`, Math.abs(v.duration - expected) < 0.2],
    ["Códec de audio", a.codec_name ?? "sin audio", a.codec_name === "aac"],
    ["Canales", a.channels ?? "-", a.channels == 2],
    ["Duración de audio", `${Number(a.duration).toFixed(2)} s`, Math.abs(a.duration - v.duration) < 0.5],
  ];
  for (const [name, value, ok] of checks) console.log(`${ok ? "OK   " : "FALLA"} ${name}: ${value}`);
  process.exit(checks.every((c) => c[2]) ? 0 : 1);
} else {
  console.log("Uso: node scripts/qa.mjs stills [--clean] | probe <video.mp4>");
  process.exit(1);
}
