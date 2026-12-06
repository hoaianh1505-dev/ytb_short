// Reusable High-CTR Viral Thumbnail Overlay Kit for Midnight Hoodie Shorts
// Wraps any 3D hero scene with bold yellow/red hook text, dark drop shadow, and subtle vignette!

import React from "react";
import { AbsoluteFill } from "remotion";

export const ViralThumbOverlay: React.FC<{
  topBadge?: string; // e.g. "RULE #1" or "$10,000 / WEEK"
  headline: string; // e.g. "DON'T LOOK AT PUMP 4!"
  accentColor?: string;
}> = ({ topBadge = "TRUE TWIST", headline, accentColor = "#ffbe2e" }) => (
  <AbsoluteFill
    style={{
      pointerEvents: "none",
      display: "flex",
      flexDirection: "column",
      justifyContent: "space-between",
      alignItems: "center",
      padding: "90px 56px 140px 56px",
      background:
        "linear-gradient(180deg, rgba(6,10,20,0.72) 0%, rgba(6,10,20,0) 28%, rgba(6,10,20,0) 68%, rgba(6,10,20,0.78) 100%)",
    }}
  >
    <div
      style={{
        background: "#e62424",
        color: "#ffffff",
        fontFamily: "'Segoe UI', Impact, Arial Black, sans-serif",
        fontWeight: 900,
        fontSize: 48,
        letterSpacing: 4,
        padding: "12px 42px",
        borderRadius: 18,
        border: "5px solid #ffffff",
        boxShadow: "0 10px 28px rgba(0,0,0,0.65)",
        textTransform: "uppercase",
      }}
    >
      {topBadge}
    </div>

    <div
      style={{
        fontFamily: "'Segoe UI', Impact, Arial Black, sans-serif",
        fontWeight: 900,
        fontSize: 102,
        lineHeight: 1.04,
        textAlign: "center",
        color: accentColor,
        WebkitTextStroke: "5px #0b0d14",
        textShadow: "0 10px 0 #0b0d14, 0 18px 40px rgba(0,0,0,0.85)",
        textTransform: "uppercase",
      }}
    >
      {headline}
    </div>
  </AbsoluteFill>
);
