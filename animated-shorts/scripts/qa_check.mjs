// Studio v5.5 — MANDATORY PRE-RENDER QA VERIFIER (`scripts/qa_check.mjs`)
// Usage: node scripts/qa_check.mjs <CompId> <ThumbCompId|none> <OutThumbPath|none> <frame1> <frame2> ...
// 1. Bundles `src/index.ts` ONCE into `out/bundle` (catching TypeScript & SpatialGuard collision errors immediately).
// 2. Renders all requested QA frames in parallel into `out/qa/` using `--gl=angle` so the agent MUST visually
//    inspect 9:16 margins, text readability, character poses, wall clearance, and vehicle lanes BEFORE full render!

import { execSync, spawn } from "node:child_process";
import fs from "node:fs";

const [, , compId = "Ep4Short", thumbComp = "none", thumbOut = "none", ...frameArgs] = process.argv;
fs.mkdirSync("out/qa", { recursive: true });

console.log("[QA] Bundling src/index.ts -> out/bundle ...");
execSync("npx remotion bundle src/index.ts --out-dir=out/bundle --log=error", { stdio: "inherit" });

const runStill = (comp, outFile, frame) =>
  new Promise((resolve, reject) => {
    const args = [
      "remotion",
      "still",
      "out/bundle",
      comp,
      outFile,
      `--frame=${frame}`,
      "--gl=angle",
      "--image-format=jpeg",
      "--jpeg-quality=90",
      "--log=error",
    ];
    const p = spawn("npx", args, { stdio: "inherit", shell: process.platform === "win32" });
    p.on("close", (code) => (code === 0 ? resolve() : reject(new Error(`Still failed on ${comp} f=${frame}`))));
  });

if (thumbComp !== "none" && thumbOut !== "none") {
  await runStill(thumbComp, thumbOut, 12);
  console.log(`[QA] Rendered thumbnail -> ${thumbOut}`);
}

const frames = frameArgs.map(Number).filter((n) => Number.isFinite(n));
for (let i = 0; i < frames.length; i += 3) {
  const batch = frames.slice(i, i + 3);
  await Promise.all(
    batch.map((f) => runStill(compId, `out/qa/${compId}_f${String(f).padStart(4, "0")}.jpg`, f))
  );
}
console.log("[QA] DONE! Inspect all frames in out/qa/ before rendering full video.");
