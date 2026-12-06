// Viral US Shorts Dynamic Captions — Power-Word Color Highlighting (Gold / Red / Crisp White) + Spring Pop!
import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig, interpolate } from "remotion";
import { loadFont } from "@remotion/google-fonts/Montserrat";

const { fontFamily } = loadFont("normal", { weights: ["800", "900"], subsets: ["latin"] });

export type Word = { w: string; start: number; end: number };

const DANGER_RE = /\b(never|don't|dont|rule|midnight|vanishes|vanished|blood|red|locked|unlocked|warning|dead|ghost|trap|run|stop|mistake|scream|shadow|basement|dark|alone|missing)\b/i;
const GOLD_RE = /(\$|one dollar|million|billion|jackpot|cash|money|lottery|tomorrow|future|secret|10,000|1,000|500|13|3\s*am|11:55|12:00)/i;

// Short words ride along with the next word so nothing flashes for 2 frames
export function groupWords(words: Word[], minDur = 0.22): Word[] {
  const out: Word[] = [];
  for (const w of words) {
    const last = out[out.length - 1];
    if (last && last.end - last.start < minDur && (last.w + " " + w.w).length <= 14 && !/[.?!]$/.test(last.w)) {
      last.w += " " + w.w;
      last.end = w.end;
    } else out.push({ ...w });
  }
  return out;
}

export const Captions: React.FC<{ words: Word[]; y?: number; size?: number }> = ({ words, y = 0.79, size = 74 }) => {
  const frame = useCurrentFrame();
  const { fps, height, width } = useVideoConfig();
  const t = frame / fps;
  const g = groupWords(words);
  const cur = g.find((w) => t >= w.start && t < w.end + 0.04);
  if (!cur) return null;

  const text = cur.w.replace(/[,]$/, "");
  const isDanger = DANGER_RE.test(text);
  const isGold = !isDanger && GOLD_RE.test(text);
  const color = isDanger ? "#ff3b3b" : isGold ? "#ffe033" : "#ffffff";
  const boost = isDanger || isGold ? 1.12 : 1.0;

  const k = interpolate(t - cur.start, [0, 0.06, 0.12], [0.76, 1.12 * boost, 1.0 * boost], { extrapolateRight: "clamp" });
  const scale = Math.min(width, height) / 1080;

  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <div
        style={{
          position: "absolute",
          top: height * y,
          left: 24,
          right: 24,
          textAlign: "center",
          transform: `translateY(-50%) scale(${k})`,
        }}
      >
        <span
          style={{
            fontFamily,
            fontWeight: 900,
            fontSize: size * scale,
            color,
            letterSpacing: -0.5,
            WebkitTextStroke: `${12 * scale}px #0d0c12`,
            paintOrder: "stroke fill",
            textShadow: `0 ${7 * scale}px ${14 * scale}px rgba(0,0,0,0.65)`,
            textTransform: isDanger ? "uppercase" : "none",
          }}
        >
          {text}
        </span>
      </div>
    </AbsoluteFill>
  );
};
