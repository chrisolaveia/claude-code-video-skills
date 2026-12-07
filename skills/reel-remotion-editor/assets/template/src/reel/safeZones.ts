export const CANVAS = { width: 1080, height: 1920 };

// Zona segura conservadora para TikTok + Instagram Reels + YouTube Shorts.
// Deja libre la franja inferior (descripción, audio) y el riel derecho de
// botones. El texto crítico vive en x: 104-880, y: 230-1250.
export const SOCIAL_SAFE_ZONE = {
  left: 104,
  top: 230,
  right: 200,
  bottom: 670,
  get width() {
    return CANVAS.width - this.left - this.right;
  },
  get height() {
    return CANVAS.height - this.top - this.bottom;
  },
  get maxY() {
    return CANVAS.height - this.bottom;
  },
};

// Marco de composición: el mismo ancho (776 px) pero centrado en el lienzo,
// para que el contenido no se vea corrido a la izquierda.
const side = Math.round((CANVAS.width - SOCIAL_SAFE_ZONE.width) / 2);

export const CENTERED_SAFE_ZONE = {
  left: side,
  top: SOCIAL_SAFE_ZONE.top,
  right: side,
  bottom: SOCIAL_SAFE_ZONE.bottom,
  width: SOCIAL_SAFE_ZONE.width,
  height: SOCIAL_SAFE_ZONE.height,
  maxY: SOCIAL_SAFE_ZONE.maxY,
};
