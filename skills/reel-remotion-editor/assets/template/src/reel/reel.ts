import raw from "./reel.json";
import type { ReelData, SceneData } from "./types";

// reel.json es la única fuente de verdad: marca, escenas y tiempos.
const data = raw as unknown as ReelData;

export const meta = data.meta;
export const brand = data.brand;
export const scenes = data.scenes;

/** Frame de inicio de cada escena, calculado a partir de las duraciones. */
export const starts: number[] = [];
scenes.forEach((_, index) => {
  starts.push(index === 0 ? 0 : starts[index - 1] + scenes[index - 1].duration);
});

export const totalFrames = scenes.reduce((sum, s) => sum + s.duration, 0);

export const accentOf = (scene: SceneData) =>
  brand.colors[scene.accent ?? "primary"];

export const gradient = (angle = 90) =>
  `linear-gradient(${angle}deg, ${brand.colors.primary}, ${brand.colors.secondary})`;
