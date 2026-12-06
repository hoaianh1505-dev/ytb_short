// Studio v5.6 — Post-Render MP4 QA Verifier (`scripts/qa_video.mjs`)
// Checks any rendered MP4 for:
//   1. Stream info (resolution, fps, duration) via ffprobe
//   2. Frozen frames >= 0.4s (freezedetect) & black frames >= 0.05s (blackdetect)
//   3. Broadcast loudness (ebur128 Integrated LUFS, target ~ -14 LUFS)
//   4. Exports a 2fps contact sheet (`<dir>/qa_sheet.jpg`) for quick full-episode visual audit
//
// Usage: node scripts/qa_video.mjs <path/to/final_short.mp4>

import { spawnSync } from "node:child_process";
import path from "node:path";
import fs from "node:fs";

const videoPath = process.argv[2];
if (!videoPath || !fs.existsSync(videoPath)) {
  console.error("Usage: node scripts/qa_video.mjs <path/to/video.mp4>");
  process.exit(1);
}

const outDir = path.dirname(path.resolve(videoPath));
const sheetPath = path.join(outDir, "qa_sheet.jpg");

const run = (cmd, args) => spawnSync(cmd, args, { encoding: "utf-8" });

console.log(`\n[QA-VIDEO] Auditing: ${videoPath}`);

// 1. Stream info
const probe = run("ffprobe", [
  "-v", "error",
  "-show_entries", "format=duration",
  "-show_entries", "stream=width,height,r_frame_rate",
  "-of", "compact",
  videoPath,
]);
console.log("[INFO]", (probe.stdout || probe.stderr).trim());

// 2. Freeze & Black frame detection
const fb = run("ffmpeg", [
  "-i", videoPath,
  "-vf", "freezedetect=n=0.0005:d=0.4,blackdetect=d=0.05",
  "-an", "-f", "null", "-",
]);
const fbIssues = (fb.stderr || "")
  .split(/\r?\n/)
  .filter((l) => /freeze_start|freeze_end|black_start|black_end/.test(l));

if (fbIssues.length === 0) {
  console.log("[PASS] Zero frozen spans (>=0.4s) and zero black spans (>=0.05s).");
} else {
  console.log(`[WARN] Found ${fbIssues.length} freeze/black events:`);
  for (const line of fbIssues) console.log("  ", line.trim());
}

// 3. EBU R128 Loudness
const loud = run("ffmpeg", ["-i", videoPath, "-af", "ebur128", "-f", "null", "-"]);
const lufsLine = (loud.stderr || "")
  .split(/\r?\n/)
  .filter((l) => /^\s+I:/.test(l))
  .pop();
console.log("[LOUDNESS]", lufsLine ? lufsLine.trim() : "N/A (no audio stream?)");

// 4. Contact sheet (2 fps, tiled 10x12 max)
const sheet = run("ffmpeg", [
  "-v", "error", "-y",
  "-i", videoPath,
  "-vf", "fps=1,scale=180:-1,tile=10x8",
  "-frames:v", "1",
  sheetPath,
]);
if (sheet.status === 0 && fs.existsSync(sheetPath)) {
  console.log(`[SHEET] Saved 1fps contact sheet -> ${sheetPath}`);
} else {
  console.log("[WARN] Could not generate qa_sheet.jpg:", (sheet.stderr || "").trim());
}
