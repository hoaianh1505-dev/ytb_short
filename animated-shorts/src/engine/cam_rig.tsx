// Studio v4.0 — Pro Cinema Camera Motion Presets for Midnight Hoodie Shorts
// Adds Crash-Zoom, Dutch-Angle Tilt, and Handheld Breathing Drift wrappers!

import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";

// --- 1. Snappy 8-Frame Crash-Zoom (punch-in on shock reveals, 0:00 hooks, or twists!) ---
export const CrashZoom: React.FC<{ from?: number; to?: number; frames?: number; children: React.ReactNode }> = ({
  from = 1.0,
  to = 1.18,
  frames = 8,
  children,
}) => {
  const f = useCurrentFrame();
  const s = interpolate(f, [0, frames], [from, to], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.out(Easing.cubic),
  });
  return <AbsoluteFill style={{ transform: `scale(${s.toFixed(4)})` }}>{children}</AbsoluteFill>;
};

// --- 2. Creepy Dutch-Angle Tilt (subtle unsettling roll during horror/suspense beats!) ---
export const DutchTilt: React.FC<{ fromDeg?: number; toDeg?: number; children: React.ReactNode }> = ({
  fromDeg = -1.5,
  toDeg = 3.2,
  children,
}) => {
  const f = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const deg = interpolate(f, [0, Math.max(1, durationInFrames)], [fromDeg, toDeg], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  return <AbsoluteFill style={{ transform: `rotate(${deg.toFixed(2)}deg) scale(1.08)` }}>{children}</AbsoluteFill>;
};

// --- 3. Organic Handheld Breathing Drift (eliminates robotic static camera feel!) ---
export const HandheldDrift: React.FC<{ amount?: number; children: React.ReactNode }> = ({ amount = 6, children }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = f / fps;
  const dx = Math.sin(t * 1.9) * amount;
  const dy = Math.cos(t * 1.4) * amount * 0.7;
  const rot = Math.sin(t * 1.1) * 0.35;
  return (
    <AbsoluteFill style={{ transform: `translate(${dx.toFixed(1)}px, ${dy.toFixed(1)}px) rotate(${rot.toFixed(2)}deg) scale(1.025)` }}>
      {children}
    </AbsoluteFill>
  );
};
