import React from "react";
import {
  AbsoluteFill,
  Audio,
  Sequence,
  staticFile,
  useCurrentFrame,
} from "remotion";
import { Scene } from "./components/Scene";
import { brand, gradient, scenes, starts, totalFrames } from "./reel";

export type ReelProps = { showGuides?: boolean };

export const ReelComposition: React.FC<ReelProps> = ({ showGuides = false }) => {
  const { music, voiceover, sfxImpact, sfxWhoosh } = brand.assets;

  return (
    <AbsoluteFill style={{ backgroundColor: brand.colors.background }}>
      {music ? (
        <Audio src={staticFile(music)} volume={brand.audio.musicVolume} loop />
      ) : null}
      {voiceover ? (
        <Audio src={staticFile(voiceover)} volume={brand.audio.voiceoverVolume} />
      ) : null}
      {sfxImpact ? <Audio src={staticFile(sfxImpact)} volume={0.18} /> : null}
      {sfxWhoosh
        ? starts.slice(1).map((frame) => (
            <Sequence key={`whoosh-${frame}`} from={frame}>
              <Audio src={staticFile(sfxWhoosh)} volume={0.05} />
            </Sequence>
          ))
        : null}
      {scenes.map((scene, index) => (
        <Sequence
          key={scene.id}
          from={starts[index]}
          durationInFrames={scene.duration}
        >
          <Scene scene={scene} showGuides={showGuides} />
        </Sequence>
      ))}
      <ProgressRail />
    </AbsoluteFill>
  );
};

const ProgressRail: React.FC = () => {
  const frame = useCurrentFrame();

  return (
    <AbsoluteFill style={{ justifyContent: "flex-end", pointerEvents: "none" }}>
      <div
        style={{
          height: 8,
          width: "100%",
          background: gradient(90),
          transformOrigin: "left center",
          transform: `scaleX(${Math.min(frame / totalFrames, 1)})`,
        }}
      />
    </AbsoluteFill>
  );
};
