// Viral Cinematic Overlay & Camera Shake FX for Midnight Hoodie Shorts
// Adds deterministic trauma camera shake, red alarm flash, CRT glitch scanlines, and suspense vignette!

import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";

// Deterministic frame-based impact shake (never uses Math.random so Remotion renders identically!)
export const ShakeWrap: React.FC<{
  intensity?: number; // pixels (e.g. 10..26)
  decayFrames?: number; // how fast shake fades out
  children: React.ReactNode;
}> = ({ intensity = 16, decayFrames = 14, children }) => {
  const f = useCurrentFrame();
  const trauma = Math.max(0, 1 - f / Math.max(1, decayFrames));
  const power = trauma * trauma * intensity;
  const dx = Math.sin(f * 3.7) * power;
  const dy = Math.cos(f * 5.3) * power * 0.85;
  const rot = Math.sin(f * 4.1) * trauma * 0.8;
  return (
    <AbsoluteFill
      style={{
        transform: power > 0.2 ? `translate(${dx.toFixed(1)}px, ${dy.toFixed(1)}px) rotate(${rot.toFixed(2)}deg) scale(1.03)` : undefined,
      }}
    >
      {children}
    </AbsoluteFill>
  );
};

// Dramatic Red Alarm Pulse / Suspense Vignette / Glitch Scanline Overlay
export const CinemaOverlay: React.FC<{
  mode: "alarm" | "glitch" | "vignette" | "flash";
}> = ({ mode }) => {
  const f = useCurrentFrame();

  if (mode === "flash") {
    const op = interpolate(f, [0, 3, 12], [0.85, 0.35, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    return <AbsoluteFill style={{ backgroundColor: "#ffffff", opacity: op, pointerEvents: "none" }} />;
  }

  if (mode === "alarm") {
    const pulse = 0.14 + 0.18 * (0.5 + 0.5 * Math.sin(f * 0.55));
    return (
      <AbsoluteFill
        style={{
          pointerEvents: "none",
          background: `radial-gradient(circle at center, rgba(255,20,20,0) 42%, rgba(255,24,24,${pulse.toFixed(2)}) 100%)`,
        }}
      />
    );
  }

  if (mode === "glitch") {
    const bandY = (f * 37) % 100;
    return (
      <AbsoluteFill style={{ pointerEvents: "none" }}>
        <div
          style={{
            position: "absolute",
            inset: 0,
            backgroundImage: "repeating-linear-gradient(0deg, rgba(0,255,170,0.06) 0px, rgba(0,255,170,0.06) 2px, transparent 2px, transparent 6px)",
          }}
        />
        <div
          style={{
            position: "absolute",
            left: 0,
            right: 0,
            top: `${bandY}%`,
            height: 22,
            background: "rgba(90, 255, 180, 0.16)",
          }}
        />
      </AbsoluteFill>
    );
  }

  // Suspense dark vignette
  return (
    <AbsoluteFill
      style={{
        pointerEvents: "none",
        background: "radial-gradient(circle at center, rgba(0,0,0,0) 48%, rgba(0,0,0,0.52) 100%)",
      }}
    />
  );
};
