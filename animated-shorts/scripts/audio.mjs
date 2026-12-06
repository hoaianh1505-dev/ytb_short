// Audio helpers. The example audio ships as MP3 (small download); the tools turn it back into WAV on first use.
// Uses ffmpeg if you have it, otherwise the copy that comes with Remotion (npx remotion ffmpeg), so nothing extra to install.
import { execFileSync } from "node:child_process";
import fs from "node:fs";

const has = (cmd) => { try { execFileSync(cmd, ["-version"], { stdio: "ignore" }); return true; } catch { return false; } };
const ffmpeg = (args) => has("ffmpeg")
  ? execFileSync("ffmpeg", ["-v", "error", "-y", ...args], { stdio: "inherit" })
  : execFileSync("npx", ["remotion", "ffmpeg", "-v", "error", "-y", ...args], { stdio: "inherit", shell: process.platform === "win32" });

// ensureWav("public/ep1/voice.wav", 24000, 1): if x.wav is missing and x.mp3 exists, decode it (16-bit PCM, given rate + channels).
export const ensureWav = (wav, sr, ch) => {
  const mp3 = wav.replace(/\.wav$/i, ".mp3");
  if (fs.existsSync(wav) || !fs.existsSync(mp3)) return;
  ffmpeg(["-i", mp3, "-c:a", "pcm_s16le", ...(sr ? ["-ar", String(sr)] : []), ...(ch ? ["-ac", String(ch)] : []), wav]);
  console.log("made", wav, "from", mp3);
};

// toMp3("public/ep1/mix.wav"): writes mix.mp3 next to it (the video plays the MP3). voice = 128k mono.
export const toMp3 = (wav, voice = false) => {
  const mp3 = wav.replace(/\.wav$/i, ".mp3");
  ffmpeg(["-i", wav, "-c:a", "libmp3lame", ...(voice ? ["-b:a", "128k", "-ac", "1"] : ["-q:a", "2"]), mp3]);
  console.log("wrote", mp3);
};
