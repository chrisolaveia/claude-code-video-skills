import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { brand, gradient } from "../reel";
import type { SceneData } from "../types";

// Diagrama "centro + satélites": una idea central conectada a hasta 6 nodos.
const CARD = { width: 216, height: 84, gap: 24 };
const AREA = { top: 540, height: 650 };
const CENTER = { width: 340, height: 130, top: 30 };
const LEFT = (1080 - (CARD.width * 3 + CARD.gap * 2)) / 2;
const ROWS = [250, 364];

const NodeCard: React.FC<{
  label: string;
  x: number;
  y: number;
  color: string;
  delayFrames: number;
}> = ({ label, x, y, color, delayFrames }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const localFrame = frame - delayFrames;
  const entry = spring({
    frame: localFrame,
    fps,
    config: { damping: 16, stiffness: 132, mass: 0.7 },
  });
  const opacity = interpolate(localFrame, [0, 12], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y,
        width: CARD.width,
        height: CARD.height,
        borderRadius: 8,
        border: `1px solid ${color}66`,
        background: "rgba(7,13,24,0.88)",
        boxShadow: `0 0 28px ${color}22`,
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        color,
        fontSize: 24,
        fontWeight: 930,
        textTransform: "uppercase",
        opacity,
        transform: `translateY(${(1 - entry) * 26}px) scale(${0.94 + entry * 0.06})`,
      }}
    >
      {label}
    </div>
  );
};

export const Hub: React.FC<{ hub: NonNullable<SceneData["hub"]> }> = ({
  hub,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const centerEntry = spring({
    frame,
    fps,
    config: { damping: 16, stiffness: 124, mass: 0.75 },
  });
  const lineProgress = interpolate(frame, [18, 56], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const palette = [
    brand.colors.primary,
    brand.colors.secondary,
    brand.colors.tertiary,
  ];
  const nodes = hub.nodes.slice(0, 6).map((label, index) => ({
    label,
    x: LEFT + (index % 3) * (CARD.width + CARD.gap),
    y: ROWS[Math.floor(index / 3)],
    color: palette[(index + Math.floor(index / 3)) % 3],
  }));
  const originX = 540;
  const originY = CENTER.top + CENTER.height;

  return (
    <div
      style={{
        position: "absolute",
        left: 0,
        top: AREA.top,
        width: "100%",
        height: AREA.height,
        fontFamily: brand.font,
      }}
    >
      <svg
        width="1080"
        height={AREA.height}
        viewBox={`0 0 1080 ${AREA.height}`}
        style={{ position: "absolute", inset: 0 }}
      >
        {nodes.map((node) => {
          const targetX = node.x + CARD.width / 2;

          return (
            <line
              key={`${node.label}-line`}
              x1={originX}
              y1={originY}
              x2={originX + (targetX - originX) * lineProgress}
              y2={originY + (node.y - originY) * lineProgress}
              stroke={node.color}
              strokeWidth="3"
              strokeLinecap="round"
              opacity="0.58"
            />
          );
        })}
      </svg>
      <div
        style={{
          position: "absolute",
          left: (1080 - CENTER.width) / 2,
          top: CENTER.top,
          width: CENTER.width,
          height: CENTER.height,
          borderRadius: 8,
          background: gradient(135),
          boxShadow: `0 0 42px ${brand.colors.secondary}55`,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          flexDirection: "column",
          color: brand.colors.ink,
          transform: `scale(${0.84 + centerEntry * 0.16})`,
          opacity: centerEntry,
          textTransform: "uppercase",
        }}
      >
        <div style={{ fontSize: 40, fontWeight: 950, lineHeight: 0.96 }}>
          {hub.center}
        </div>
        {hub.centerDetail ? (
          <div style={{ marginTop: 10, fontSize: 21, fontWeight: 850 }}>
            {hub.centerDetail}
          </div>
        ) : null}
      </div>
      {nodes.map((node, index) => (
        <NodeCard key={node.label} {...node} delayFrames={28 + index * 7} />
      ))}
      {hub.footer ? (
        <div
          style={{
            position: "absolute",
            left: 152,
            right: 152,
            top: 500,
            borderRadius: 8,
            border: `1px solid ${brand.colors.primary}6b`,
            background: "rgba(5,9,17,0.74)",
            padding: "20px 26px",
            color: brand.colors.text,
            fontSize: 24,
            fontWeight: 850,
            lineHeight: 1.08,
            textAlign: "center",
            textTransform: "uppercase",
          }}
        >
          {hub.footer}
        </div>
      ) : null}
    </div>
  );
};
