# Instalación de la plantilla

## Requisitos

- Node 18 o superior.
- `ffmpeg` y `ffprobe` en el PATH (para acelerar audio y verificar el MP4).
- Un proyecto Remotion 4. Si no existe: `npx create-video@latest --blank`.

## Pasos

1. Copia `assets/template/src/reel/` a `src/reel/` del proyecto y `assets/template/scripts/` a `scripts/`.
2. Registra la composición en `src/Root.tsx`, como en `assets/template/src/Root.example.tsx`:

   ```tsx
   <Composition
     id={meta.id}
     component={ReelComposition}
     durationInFrames={totalFrames}
     fps={meta.fps}
     width={meta.width}
     height={meta.height}
     defaultProps={{ showGuides: false }}
   />
   ```

3. Agrega `"resolveJsonModule": true` a `compilerOptions` en `tsconfig.json`.
4. Pon foto, logo, música y locución en `public/` y escribe sus rutas en `brand.assets` de `reel.json`. Los que queden en `null` simplemente no se usan: la plantilla renderiza sin ningún archivo externo.
5. Comprueba: `node scripts/check-reel.mjs` y luego `node scripts/qa.mjs stills`.

## Fuente

La plantilla usa la familia que diga `brand.font` y depende de que esté instalada en la máquina que renderiza. Para que el resultado sea igual en cualquier equipo, cárgala con `@remotion/google-fonts` (por ejemplo `loadFont()` de `@remotion/google-fonts/Inter`) y usa el `fontFamily` que devuelve.

## Varios reels en un proyecto

Cada reel es una carpeta con su propio `reel.json`. Duplica `src/reel/` con otro nombre (`src/reel-lanzamiento/`), cambia `meta.id` y registra otra `<Composition>`. Los scripts aceptan la ruta: `node scripts/check-reel.mjs src/reel-lanzamiento/reel.json`.
