import React from "react";
import { Composition } from "remotion";
import { ReelComposition } from "./reel/ReelComposition";
import { meta, totalFrames } from "./reel/reel";

// Copia este <Composition> dentro del Root.tsx de tu proyecto Remotion.
export const RemotionRoot: React.FC = () => (
  <Composition
    id={meta.id}
    component={ReelComposition}
    durationInFrames={totalFrames}
    fps={meta.fps}
    width={meta.width}
    height={meta.height}
    defaultProps={{ showGuides: false }}
  />
);
