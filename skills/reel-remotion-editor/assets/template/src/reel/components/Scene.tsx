import React from "react";
import {
  AbsoluteFill,
  OffthreadVideo,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { accentOf, brand, gradient } from "../reel";
import { CENTERED_SAFE_ZONE, SOCIAL_SAFE_ZONE } from "../safeZones";
import type { SceneData } from "../types";
import { AnimatedText } from "./AnimatedText";
import { CTAFinal } from "./CTAFinal";
import { Hub } from "./Hub";
import { StatCard } from "./StatCard";

const clamp = {
  extrapolateLeft: "clamp",
  extrapolateRight: "clamp",
} as const;

// Bloque centrado dentro del marco seguro.
const safeFrame = (top: number, height: number): React.CSSProperties => ({
  position: "absolute",
  left: CENTERED_SAFE_ZONE.left,
  top,
  width: CENTERED_SAFE_ZONE.width,
  height,
  display: "flex",
  flexDirection: "column",
  alignItems: "center",
  justifyContent: "center",
  fontFamily: brand.font,
});

const card: React.CSSProperties = {
  borderRadius: 8,
  textTransform: "uppercase",
  textAlign: "center",
  textWrap: "balance",
};

const Background: React.FC<{ scene: SceneData }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const zoom = interpolate(frame, [0, scene.duration], [1.03, 1.12], clamp);
  // Cada ~2 s el fondo cambia de dirección: nunca queda una imagen quieta.
  const beat = Math.floor(frame / 58) % 2;
  const lift = interpolate(frame % 58, [0, 18, 58], [0, beat ? 14 : -14, 0], clamp);
  const bg = brand.colors.background;

  return (
    <AbsoluteFill style={{ backgroundColor: bg, overflow: "hidden" }}>
      {scene.broll ? (
        <OffthreadVideo
          src={staticFile(scene.broll)}
          muted
          style={{
            width: "100%",
            height: "100%",
            objectFit: "cover",
            transform: `scale(${zoom}) translateY(${lift / 4}px)`,
            opacity: 0.62,
            filter: "saturate(0.9) contrast(1.1) brightness(0.64)",
          }}
        />
      ) : null}
      <AbsoluteFill
        style={{
          background: `linear-gradient(180deg, ${bg}ad 0%, ${bg}57 42%, ${bg}e0 100%)`,
        }}
      />
      <AbsoluteFill
        style={{
          background: `linear-gradient(135deg, ${brand.colors.primary}24 0%, ${bg}00 34%, ${brand.colors.secondary}29 100%)`,
          mixBlendMode: "screen",
        }}
      />
    </AbsoluteFill>
  );
};

const TechnicalGrid: React.FC = () => {
  const frame = useCurrentFrame();

  return (
    <AbsoluteFill
      style={{
        opacity: 0.14,
        backgroundImage:
          "linear-gradient(rgba(255,255,255,0.22) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.22) 1px, transparent 1px)",
        backgroundSize: "96px 96px",
        backgroundPosition: `0 ${frame % 96}px`,
      }}
    />
  );
};

const KineticAccents: React.FC<{ color: string }> = ({ color }) => {
  const frame = useCurrentFrame();
  const scan = interpolate(frame % 84, [0, 84], [-120, 1080], clamp);
  const pulse = 0.28 + Math.sin(frame / 11) * 0.12;

  return (
    <>
      <div
        style={{
          position: "absolute",
          left: CENTERED_SAFE_ZONE.left,
          top: CENTERED_SAFE_ZONE.maxY + 20,
          width: CENTERED_SAFE_ZONE.width,
          height: 2,
          background: `linear-gradient(90deg, transparent, ${color}, transparent)`,
          opacity: pulse,
        }}
      />
      <div
        style={{
          position: "absolute",
          left: scan,
          top: CENTERED_SAFE_ZONE.top,
          width: 120,
          height: CENTERED_SAFE_ZONE.height,
          background: `linear-gradient(90deg, transparent, ${color}26, transparent)`,
          transform: "skewX(-16deg)",
          opacity: 0.5,
        }}
      />
    </>
  );
};

const Title: React.FC<{
  scene: SceneData;
  size: "hero" | "large" | "medium";
}> = ({ scene, size }) => (
  <AnimatedText
    title={scene.title}
    subtitle={scene.subtitle}
    emphasis={scene.emphasis}
    accent={accentOf(scene)}
    size={size}
  />
);

// Idea vieja tachada → idea nueva destacada.
const Compare: React.FC<{ scene: SceneData }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const turn = Math.round(scene.duration * 0.38);
  const oldOpacity = interpolate(
    frame,
    [0, 18, turn + 40, turn + 60],
    [0, 1, 1, 0.5],
    clamp,
  );
  const newEntry = spring({
    frame: frame - turn,
    fps,
    config: { damping: 15, stiffness: 120, mass: 0.72 },
  });

  return (
    <div style={safeFrame(250, 920)}>
      <Title scene={scene} size="medium" />
      <div
        style={{
          ...card,
          marginTop: 70,
          width: "100%",
          border: "1px solid rgba(255,255,255,0.22)",
          background: "rgba(3,7,18,0.70)",
          padding: 34,
          opacity: oldOpacity,
          color: brand.colors.text,
          fontSize: 38,
          fontWeight: 850,
          textDecoration: "line-through",
          textDecorationColor: "rgba(255,255,255,0.5)",
        }}
      >
        <span style={{ opacity: 0.52 }}>{scene.compare?.before}</span>
      </div>
      <div
        style={{
          ...card,
          marginTop: 24,
          width: "100%",
          background: gradient(90),
          padding: "36px 34px",
          color: brand.colors.ink,
          fontSize: 50,
          fontWeight: 950,
          lineHeight: 1.04,
          boxShadow: `0 0 36px ${brand.colors.secondary}40`,
          transform: `translateY(${(1 - newEntry) * 28}px) scale(${0.96 + newEntry * 0.04})`,
          opacity: newEntry,
        }}
      >
        {scene.compare?.after}
      </div>
    </div>
  );
};

const Stats: React.FC<{ scene: SceneData }> = ({ scene }) => {
  const palette = [
    brand.colors.primary,
    brand.colors.secondary,
    brand.colors.tertiary,
  ];

  return (
    <div style={{ ...safeFrame(240, 900), gap: 46 }}>
      <Title scene={scene} size="medium" />
      <div style={{ display: "flex", gap: 16, justifyContent: "center" }}>
        {(scene.stats ?? []).slice(0, 3).map((stat, index) => (
          <StatCard
            key={stat.label}
            {...stat}
            color={palette[index % 3]}
            delayFrames={index * 12 + 18}
          />
        ))}
      </div>
      {scene.source ? (
        <div
          style={{
            color: brand.colors.text,
            opacity: 0.54,
            fontSize: 20,
            fontWeight: 700,
            textAlign: "center",
          }}
        >
          {scene.source}
        </div>
      ) : null}
    </div>
  );
};

const List: React.FC<{ scene: SceneData }> = ({ scene }) => {
  const frame = useCurrentFrame();

  return (
    <div style={safeFrame(220, 930)}>
      <Title scene={scene} size="medium" />
      <div
        style={{
          marginTop: 56,
          display: "grid",
          gridTemplateColumns: "1fr",
          gap: 18,
          width: 700,
        }}
      >
        {(scene.items ?? []).slice(0, 5).map((item, index) => {
          const entry = interpolate(frame - 30 - index * 10, [0, 14], [0, 1], clamp);
          const isHot = index === scene.hotItem;

          return (
            <div
              key={item}
              style={{
                ...card,
                textAlign: "left",
                background: isHot ? gradient(90) : "rgba(8,14,24,0.82)",
                border: "1px solid rgba(255,255,255,0.16)",
                color: isHot ? brand.colors.ink : brand.colors.text,
                padding: "24px 32px",
                fontSize: 36,
                fontWeight: 930,
                lineHeight: 1,
                opacity: entry,
                transform: `translateX(${(1 - entry) * -34}px)`,
                boxShadow: isHot
                  ? `0 0 34px ${brand.colors.secondary}3d`
                  : "0 12px 30px rgba(0,0,0,0.20)",
              }}
            >
              {item}
            </div>
          );
        })}
      </div>
    </div>
  );
};

// Solo para QA: dibuja las zonas seguras encima del video.
const Guides: React.FC = () => (
  <>
    <div
      style={{
        position: "absolute",
        left: SOCIAL_SAFE_ZONE.left,
        top: SOCIAL_SAFE_ZONE.top,
        width: SOCIAL_SAFE_ZONE.width,
        height: SOCIAL_SAFE_ZONE.height,
        border: "3px dashed #ff3b6b",
      }}
    />
    <div
      style={{
        position: "absolute",
        left: CENTERED_SAFE_ZONE.left,
        top: CENTERED_SAFE_ZONE.top,
        width: CENTERED_SAFE_ZONE.width,
        height: CENTERED_SAFE_ZONE.height,
        border: "3px dashed #00e5ff",
      }}
    />
  </>
);

export const Scene: React.FC<{ scene: SceneData; showGuides?: boolean }> = ({
  scene,
  showGuides = false,
}) => (
  <AbsoluteFill style={{ backgroundColor: brand.colors.background }}>
    <Background scene={scene} />
    <TechnicalGrid />
    <KineticAccents color={accentOf(scene)} />
    {scene.type === "big-text" ? (
      <div style={safeFrame(230, 1020)}>
        <Title scene={scene} size="hero" />
      </div>
    ) : null}
    {scene.type === "quote" || scene.type === "disclaimer" ? (
      <div style={safeFrame(230, 1020)}>
        <Title scene={scene} size={scene.type === "quote" ? "large" : "medium"} />
      </div>
    ) : null}
    {scene.type === "compare" ? <Compare scene={scene} /> : null}
    {scene.type === "stats" ? <Stats scene={scene} /> : null}
    {scene.type === "list" ? <List scene={scene} /> : null}
    {scene.type === "hub" && scene.hub ? (
      <>
        <div style={{ ...safeFrame(260, 250), justifyContent: "flex-start" }}>
          <Title scene={scene} size="medium" />
        </div>
        <Hub hub={scene.hub} />
      </>
    ) : null}
    {scene.type === "cta" ? <CTAFinal /> : null}
    {showGuides ? <Guides /> : null}
  </AbsoluteFill>
);
