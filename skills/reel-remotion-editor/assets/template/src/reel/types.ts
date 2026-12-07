export type AccentKey = "primary" | "secondary" | "tertiary";

export type VisualType =
  | "big-text"
  | "quote"
  | "compare"
  | "stats"
  | "list"
  | "hub"
  | "disclaimer"
  | "cta";

export type StatData = { value: string; label: string; detail?: string };

export type SceneData = {
  /** Identificador interno. Nunca se muestra en pantalla. */
  id: string;
  /** Duración en frames. El inicio se calcula solo. */
  duration: number;
  type: VisualType;
  title: string;
  subtitle?: string;
  /** Palabras del título o subtítulo que se pintan con el color de acento. */
  emphasis?: string[];
  accent?: AccentKey;
  /** Texto de la locución de esta escena. */
  voiceover: string;
  /** Video de fondo, relativo a public/. */
  broll?: string;
  /** Fuente del dato, visible en chico. */
  source?: string;
  stats?: StatData[];
  items?: string[];
  /** Índice del ítem destacado en una lista. */
  hotItem?: number;
  compare?: { before: string; after: string };
  hub?: { center: string; centerDetail?: string; nodes: string[]; footer?: string };
};

export type Brand = {
  name: string;
  site: string;
  ctaLine: string;
  tagline?: string;
  font: string;
  colors: {
    background: string;
    text: string;
    ink: string;
    primary: string;
    secondary: string;
    tertiary: string;
  };
  assets: {
    photo: string | null;
    logo: string | null;
    music: string | null;
    voiceover: string | null;
    sfxImpact: string | null;
    sfxWhoosh: string | null;
  };
  audio: { musicVolume: number; voiceoverVolume: number };
};

export type ReelData = {
  meta: { id: string; fps: number; width: number; height: number };
  brand: Brand;
  scenes: SceneData[];
};
