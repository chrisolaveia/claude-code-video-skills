#!/usr/bin/env node
// Valida src/reel/reel.json antes de renderizar. Sin dependencias.
// Uso: node scripts/check-reel.mjs [ruta/al/reel.json]
import { existsSync, readFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";

const file = resolve(process.argv[2] ?? "src/reel/reel.json");
const reel = JSON.parse(readFileSync(file, "utf8"));
const publicDir = join(dirname(file), "..", "..", "public");
const { meta, brand, scenes } = reel;
const errors = [];
const warnings = [];
const words = (text) => (text ?? "").trim().split(/\s+/).filter(Boolean);
const plain = (text) =>
  (text ?? "").normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();

// Marca
for (const [key, value] of Object.entries(brand.colors)) {
  if (!/^#[0-9a-f]{6}$/i.test(value)) {
    errors.push(`brand.colors.${key}: usa hex de 6 dígitos (#rrggbb), no "${value}"`);
  }
}
for (const [key, value] of Object.entries(brand.assets)) {
  if (value && !existsSync(join(publicDir, value))) {
    errors.push(`brand.assets.${key}: no existe public/${value}`);
  }
}
if (/tumarca\.com|tu marca/i.test(`${brand.site} ${brand.name}`)) {
  warnings.push("La marca sigue con los valores de ejemplo (Tu Marca / tumarca.com)");
}
if (!brand.assets.voiceover) warnings.push("Sin locución (brand.assets.voiceover)");

// Escenas
const TYPES = ["big-text", "quote", "compare", "stats", "list", "hub", "disclaimer", "cta"];
const NEEDS = { compare: "compare", stats: "stats", list: "items", hub: "hub" };
const TITLE_WORDS = { "big-text": 6, quote: 8, compare: 8, stats: 8, list: 8, hub: 8, disclaimer: 8 };
// Etiquetas de producción que no pueden aparecer en pantalla.
// TODO y TBD solo en mayúsculas: "todo" es una palabra común en español.
// "hook" y "scene" son palabras comunes en inglés: solo cuentan como etiqueta
// solas, con número, con dos puntos o entre corchetes ("HOOK", "Scene 3", "[hook]").
const LABELS =
  /\b(lorem|placeholder|cta|b-?roll)\b|\b(scene|escena) \d|^\s*(hook|scene|escena)\s*$|\b(hook|scene|escena)\s*:|\[\s*(hook|scene|escena)\b/i;
const MARKERS = /\b(TODO|TBD)\b/;
const ids = new Set();
let frame = 0;

if (!Array.isArray(scenes) || scenes.length === 0) errors.push("No hay escenas");

scenes.forEach((scene, index) => {
  const at = `escena ${index + 1} (${scene.id})`;
  const seconds = scene.duration / meta.fps;

  if (ids.has(scene.id)) errors.push(`${at}: id repetido`);
  ids.add(scene.id);
  if (!TYPES.includes(scene.type)) errors.push(`${at}: tipo desconocido "${scene.type}"`);
  if (!Number.isInteger(scene.duration) || scene.duration <= 0) {
    errors.push(`${at}: duration debe ser un entero de frames mayor que 0`);
  }
  if (NEEDS[scene.type] && !scene[NEEDS[scene.type]]) {
    errors.push(`${at}: el tipo "${scene.type}" necesita el campo "${NEEDS[scene.type]}"`);
  }
  if (scene.broll && !existsSync(join(publicDir, scene.broll))) {
    errors.push(`${at}: no existe public/${scene.broll}`);
  }

  const visible = [
    scene.title,
    scene.subtitle,
    scene.source,
    scene.compare?.before,
    scene.compare?.after,
    scene.hub?.center,
    scene.hub?.centerDetail,
    scene.hub?.footer,
    ...(scene.items ?? []),
    ...(scene.hub?.nodes ?? []),
    ...(scene.stats ?? []).flatMap((s) => [s.value, s.label, s.detail]),
  ].filter(Boolean);

  for (const text of visible) {
    if (LABELS.test(text) || MARKERS.test(text)) errors.push(`${at}: etiqueta interna visible en "${text}"`);
    if (text === scene.id) errors.push(`${at}: el id aparece como texto visible`);
    if (/^reemplaza|escribe aqu[ií]|^00%$|^dato (uno|dos|tres)$/i.test(text)) {
      warnings.push(`${at}: texto de ejemplo sin reemplazar: "${text}"`);
    }
  }
  for (const word of scene.emphasis ?? []) {
    if (!plain(`${scene.title} ${scene.subtitle ?? ""}`).includes(plain(word))) {
      warnings.push(`${at}: el énfasis "${word}" no está en el título ni en el subtítulo`);
    }
  }
  const maxWords = TITLE_WORDS[scene.type];
  if (maxWords && words(scene.title).length > maxWords) {
    warnings.push(`${at}: título de ${words(scene.title).length} palabras (máximo sugerido ${maxWords})`);
  }
  if (words(scene.title).some((w) => w.length > (scene.type === "big-text" ? 11 : 16))) {
    warnings.push(`${at}: palabra muy larga en el título; puede cortarse a ese tamaño`);
  }
  if ((scene.items ?? []).length > 5) warnings.push(`${at}: solo se muestran 5 ítems`);
  if ((scene.stats ?? []).length > 3) warnings.push(`${at}: solo se muestran 3 cifras`);
  if ((scene.hub?.nodes ?? []).length > 6) warnings.push(`${at}: solo se muestran 6 nodos`);
  if (scene.type === "stats" && !scene.source) {
    errors.push(`${at}: las cifras necesitan "source" (de dónde sale el dato)`);
  }
  if (!scene.voiceover) warnings.push(`${at}: sin texto de locución`);
  const pace = words(scene.voiceover).length / seconds;
  if (pace > 3) {
    warnings.push(`${at}: ${pace.toFixed(1)} palabras/s; sobre 3 la locución no cabe`);
  }
  if (seconds > 12) warnings.push(`${at}: dura ${seconds.toFixed(1)} s; divídela`);
  frame += scene.duration;
});

const first = scenes[0];
if (first) {
  if (first.duration / meta.fps > 4) warnings.push("El gancho dura más de 4 s");
  if (first.type !== "big-text") warnings.push("La primera escena debería ser big-text");
}
if (scenes.at(-1)?.type !== "cta") errors.push("La última escena debe ser de tipo cta");

const total = frame / meta.fps;
console.log(`${scenes.length} escenas · ${frame} frames · ${total.toFixed(1)} s`);
let start = 0;
for (const scene of scenes) {
  console.log(`  ${String(start).padStart(5)}  ${scene.id} (${scene.type})`);
  start += scene.duration;
}
for (const w of warnings) console.log(`AVISO  ${w}`);
for (const e of errors) console.log(`ERROR  ${e}`);
console.log(errors.length ? `\n${errors.length} error(es)` : "\nSin errores");
process.exit(errors.length ? 1 : 0);
