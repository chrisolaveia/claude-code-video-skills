import React from "react";
import {
  Img,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { brand, gradient } from "../reel";
import { CENTERED_SAFE_ZONE } from "../safeZones";

// Cierre: foto, logo (o nombre), sitio, llamada a la acción y línea ética.
// Todo centrado y por encima de la franja inferior de la interfaz.
export const CTAFinal: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const entry = spring({
    frame,
    fps,
    config: { damping: 18, stiffness: 126, mass: 0.74 },
  });
  const opacity = interpolate(frame, [0, 12], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  // El sitio se achica solo si el dominio es largo.
  const siteSize = Math.min(80, Math.floor(1250 / brand.site.length));

  return (
    <div
      style={{
        position: "absolute",
        left: CENTERED_SAFE_ZONE.left,
        top: CENTERED_SAFE_ZONE.top,
        width: CENTERED_SAFE_ZONE.width,
        height: CENTERED_SAFE_ZONE.height,
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        opacity,
        transform: `translateY(${(1 - entry) * 28}px)`,
        fontFamily: brand.font,
        textAlign: "center",
        textTransform: "uppercase",
      }}
    >
      {brand.assets.photo ? (
        <div
          style={{
            width: 250,
            height: 250,
            flexShrink: 0,
            borderRadius: "50%",
            border: `2px solid ${brand.colors.primary}c2`,
            boxShadow: `0 0 48px ${brand.colors.primary}38, 0 22px 54px rgba(0,0,0,0.48)`,
            overflow: "hidden",
            marginBottom: 34,
          }}
        >
          <Img
            src={staticFile(brand.assets.photo)}
            style={{
              width: "100%",
              height: "100%",
              objectFit: "cover",
              objectPosition: "50% 38%",
            }}
          />
        </div>
      ) : null}
      {brand.assets.logo ? (
        <div
          style={{
            width: 420,
            borderRadius: 8,
            border: "1px solid rgba(255,255,255,0.12)",
            background: "rgba(3,7,18,0.62)",
            padding: "18px 28px",
          }}
        >
          <Img
            src={staticFile(brand.assets.logo)}
            style={{ width: "100%", height: "auto", objectFit: "contain" }}
          />
        </div>
      ) : (
        <div
          style={{
            color: brand.colors.primary,
            fontSize: 40,
            fontWeight: 900,
            lineHeight: 1,
          }}
        >
          {brand.name}
        </div>
      )}
      <div
        style={{
          marginTop: 44,
          width: "100%",
          color: brand.colors.text,
          fontSize: siteSize,
          fontWeight: 950,
          lineHeight: 0.94,
          textShadow: "0 16px 42px rgba(0,0,0,0.62)",
        }}
      >
        {brand.site}
      </div>
      <div
        style={{
          marginTop: 32,
          borderRadius: 8,
          background: gradient(90),
          color: brand.colors.ink,
          padding: "22px 36px",
          fontSize: 46,
          fontWeight: 950,
          lineHeight: 1,
          boxShadow: `0 0 36px ${brand.colors.secondary}47`,
        }}
      >
        {brand.ctaLine}
      </div>
      {brand.tagline ? (
        <div
          style={{
            marginTop: 28,
            maxWidth: 650,
            color: brand.colors.text,
            opacity: 0.78,
            fontSize: 26,
            fontWeight: 820,
            lineHeight: 1.16,
            textWrap: "balance",
          }}
        >
          {brand.tagline}
        </div>
      ) : null}
    </div>
  );
};
