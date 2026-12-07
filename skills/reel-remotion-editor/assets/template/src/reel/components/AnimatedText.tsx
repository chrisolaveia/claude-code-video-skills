import React from "react";
import {
  Easing,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { brand } from "../reel";

type AnimatedTextProps = {
  title: string;
  subtitle?: string;
  emphasis?: readonly string[];
  accent?: string;
  size?: "hero" | "large" | "medium";
  maxWidth?: number;
};

const SIZES = {
  hero: { title: 118, subtitle: 42 },
  large: { title: 88, subtitle: 38 },
  medium: { title: 64, subtitle: 32 },
};

const escapeRegExp = (value: string) =>
  value.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");

// Compara sin tildes ni mayúsculas, para que "IA" o "opción" calcen siempre.
const normalize = (value: string) =>
  value
    .normalize("NFD")
    .replace(/[̀-ͯ]/g, "")
    .toLowerCase();

const Highlighted: React.FC<{
  text: string;
  emphasis: readonly string[];
  accent: string;
}> = ({ text, emphasis, accent }) => {
  if (emphasis.length === 0) {
    return <>{text}</>;
  }

  const sorted = [...emphasis].sort((a, b) => b.length - a.length);
  const pattern = new RegExp(`(${sorted.map(escapeRegExp).join("|")})`, "gi");

  return (
    <>
      {text.split(pattern).map((part, index) => {
        const isHit = sorted.some((item) => normalize(item) === normalize(part));

        return (
          <span
            key={`${part}-${index}`}
            style={{
              color: isHit ? accent : "inherit",
              filter: isHit ? `drop-shadow(0 0 18px ${accent}66)` : "none",
            }}
          >
            {part}
          </span>
        );
      })}
    </>
  );
};

export const AnimatedText: React.FC<AnimatedTextProps> = ({
  title,
  subtitle,
  emphasis = [],
  accent = brand.colors.primary,
  size = "large",
  maxWidth = 776,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const entry = spring({
    frame,
    fps,
    config: { damping: 18, stiffness: 118, mass: 0.7 },
  });
  const opacity = interpolate(frame, [0, 12], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  // Si una palabra no cabe en el marco a este tamaño, el titular se achica.
  const longest = Math.max(...title.split(/\s+/).map((word) => word.length));
  const titleSize = Math.min(
    SIZES[size].title,
    Math.floor(maxWidth / (longest * 0.72)),
  );
  const reveal = interpolate(frame, [10, 28], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.16, 1, 0.3, 1),
  });

  return (
    <div
      style={{
        width: "100%",
        maxWidth,
        margin: "0 auto",
        opacity,
        transform: `translateY(${(1 - entry) * 34}px) scale(${0.98 + entry * 0.02})`,
        textAlign: "center",
        fontFamily: brand.font,
      }}
    >
      <div
        style={{
          color: brand.colors.text,
          fontSize: titleSize,
          fontWeight: 950,
          lineHeight: 0.95,
          textTransform: "uppercase",
          textWrap: "balance",
          overflowWrap: "break-word",
          textShadow: "0 18px 48px rgba(0,0,0,0.68)",
        }}
      >
        <Highlighted text={title} emphasis={emphasis} accent={accent} />
      </div>
      {subtitle ? (
        <div
          style={{
            marginTop: 28,
            color: brand.colors.text,
            fontSize: SIZES[size].subtitle,
            fontWeight: 780,
            lineHeight: 1.14,
            textWrap: "balance",
            overflowWrap: "break-word",
            opacity: reveal * 0.84,
            transform: `translateY(${(1 - reveal) * 18}px)`,
            textShadow: "0 12px 32px rgba(0,0,0,0.62)",
          }}
        >
          <Highlighted text={subtitle} emphasis={emphasis} accent={accent} />
        </div>
      ) : null}
    </div>
  );
};
