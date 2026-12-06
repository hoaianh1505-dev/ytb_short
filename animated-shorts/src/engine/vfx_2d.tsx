// Studio v4.0 — Viral 2D Animated VFX Overlays & Story HUD Counter for Midnight Hoodie Shorts
// Includes: Manga SpeedLines, CashRain ($ bills), and Animated StoryHUD Counter (DAY 1 -> DAY 10, $10,000, 3:00 AM)!

import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig } from "remotion";

// --- 1. Radial Manga Action SpeedLines (for 0:00 Hooks, Shock Reveals & Chases!) ---
export const SpeedLines: React.FC<{ color?: string; opacity?: number }> = ({ color = "#ffffff", opacity = 0.28 }) => {
  const f = useCurrentFrame();
  const rot = (f * 3.5) % 360;
  return (
    <AbsoluteFill style={{ pointerEvents: "none", overflow: "hidden" }}>
      <svg
        viewBox="-540 -960 1080 1920"
        style={{ width: "100%", height: "100%", opacity, transform: `rotate(${rot * 0.15}deg)` }}
      >
        {Array.from({ length: 36 }).map((_, i) => {
          const ang = (i * 10 + (f % 3) * 3.3) * (Math.PI / 180);
          const rIn = 460 + ((i * 73 + f * 19) % 140);
          const rOut = 1250;
          const x1 = Math.cos(ang) * rIn;
          const y1 = Math.sin(ang) * rIn;
          const x2 = Math.cos(ang) * rOut;
          const y2 = Math.sin(ang) * rOut;
          return <line key={i} x1={x1} y1={y1} x2={x2} y2={y2} stroke={color} strokeWidth={i % 3 === 0 ? 7 : 3} strokeLinecap="round" />;
        })}
      </svg>
    </AbsoluteFill>
  );
};

// --- 2. Animated Falling Dollar Bills (for Jackpot / Payday / Rich Scenes!) ---
export const CashRain: React.FC<{ count?: number }> = ({ count = 18 }) => {
  const f = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const t = f / fps;
  return (
    <AbsoluteFill style={{ pointerEvents: "none", overflow: "hidden" }}>
      {Array.from({ length: count }).map((_, i) => {
        const seed = (i + 1) * 137.5;
        const x = ((seed * 3.1) % (width - 120)) + 40 + Math.sin(t * 2.5 + i) * 35;
        const speed = 280 + (i % 5) * 75;
        const y = ((t * speed + seed * 9) % (height + 160)) - 100;
        const rot = Math.sin(t * 3.2 + i) * 35 + i * 18;
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: x,
              top: y,
              width: 96,
              height: 46,
              borderRadius: 6,
              background: "#36a84e",
              border: "4px solid #14181c",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              fontFamily: "Impact, sans-serif",
              fontWeight: 900,
              fontSize: 28,
              color: "#ffe066",
              transform: `rotate(${rot}deg)`,
              boxShadow: "0 4px 10px rgba(0,0,0,0.35)",
            }}
          >
            $
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

// --- 3. Crisp Top-Center Animated Story HUD Counter (e.g., "DAY 10", "$10,000", "3:00 AM", "RULE #1") ---
export const StoryHUD: React.FC<{
  label: string;
  value: string;
  accent?: string;
}> = ({ label, value, accent = "#ffbe2e" }) => {
  const f = useCurrentFrame();
  const scale = interpolate(f, [0, 6, 11], [0.4, 1.12, 1.0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const op = interpolate(f, [0, 5], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ pointerEvents: "none", alignItems: "center", paddingTop: 110 }}>
      <div
        style={{
          opacity: op,
          transform: `scale(${scale})`,
          background: "rgba(10, 14, 24, 0.88)",
          border: `5px solid ${accent}`,
          borderRadius: 22,
          padding: "14px 40px",
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          boxShadow: "0 12px 32px rgba(0,0,0,0.65)",
        }}
      >
        <span style={{ fontFamily: "'Segoe UI', sans-serif", fontWeight: 800, fontSize: 24, letterSpacing: 4, color: "#b8c8e0", textTransform: "uppercase" }}>
          {label}
        </span>
        <span style={{ fontFamily: "'Segoe UI', Impact, sans-serif", fontWeight: 900, fontSize: 58, color: accent, lineHeight: 1.05, textShadow: "0 4px 0 #090b10" }}>
          {value}
        </span>
      </div>
    </AbsoluteFill>
  );
};
