import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { brand } from "../reel";

export const StatCard: React.FC<{
  value: string;
  label: string;
  detail?: string;
  color: string;
  delayFrames?: number;
}> = ({ value, label, detail, color, delayFrames = 0 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const localFrame = frame - delayFrames;
  const entry = spring({
    frame: localFrame,
    fps,
    config: { damping: 17, stiffness: 135, mass: 0.7 },
  });
  const opacity = interpolate(localFrame, [0, 10], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <div
      style={{
        width: 244,
        minHeight: 172,
        borderRadius: 8,
        border: `1px solid ${color}66`,
        background:
          "linear-gradient(180deg, rgba(8,14,24,0.88), rgba(8,14,24,0.58))",
        boxShadow: `0 0 34px ${color}22, inset 0 1px 0 rgba(255,255,255,0.08)`,
        padding: "24px 20px",
        opacity,
        transform: `translateY(${(1 - entry) * 40}px) scale(${0.96 + entry * 0.04})`,
        fontFamily: brand.font,
      }}
    >
      <div style={{ color, fontSize: 58, fontWeight: 950, lineHeight: 0.95 }}>
        {value}
      </div>
      <div
        style={{
          marginTop: 18,
          color: brand.colors.text,
          fontSize: 24,
          fontWeight: 900,
          lineHeight: 1.05,
          textTransform: "uppercase",
        }}
      >
        {label}
      </div>
      {detail ? (
        <div
          style={{
            marginTop: 10,
            color: brand.colors.text,
            opacity: 0.66,
            fontSize: 20,
            fontWeight: 650,
            lineHeight: 1.16,
          }}
        >
          {detail}
        </div>
      ) : null}
    </div>
  );
};
