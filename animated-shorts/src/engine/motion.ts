/**
 * Studio v5.6 — Smooth & Alive Motion Helpers (`src/engine/motion.ts`)
 * Ported & typed from the cartoon-short-kit motion engine for Three.js + Remotion.
 *
 * Includes:
 * - `M`: smootherstep, easeOut, easeIn, back overshoot, anticipation wind-up, spring settle
 * - `spline`: centripetal-style Catmull-Rom curve through 3D points (no sharp camera corners)
 * - `camFromKeys`: keyframed camera rig with curved `path` via-points, automatic anti-freeze `creep`,
 *   dramatic `roll`, and 7-frame impact `kicks`
 * - `idle` / `blinkAt` / `walk`: deterministic per-seed character life helpers
 */

export type Vec3 = [number, number, number];

export const clamp = (x: number, a = 0, b = 1): number => Math.max(a, Math.min(b, x));
export const lerp = (a: number, b: number, t: number): number => a + (b - a) * t;
export const lerp3 = (a: Vec3, b: Vec3, t: number): Vec3 => [
  lerp(a[0], b[0], t),
  lerp(a[1], b[1], t),
  lerp(a[2], b[2], t),
];
export const ramp = (f: number, a: number, b: number): number => clamp((f - a) / (b - a));

export const M = {
  /** Smootherstep for cinematic camera glides */
  smooth: (t: number): number => {
    const u = clamp(t);
    return u * u * u * (u * (u * 6 - 15) + 10);
  },
  /** Fast start, soft land ("burst" reveals & whip-ins) */
  easeOut: (t: number): number => 1 - Math.pow(1 - clamp(t), 3),
  /** Slow start, accelerating out */
  easeIn: (t: number): number => Math.pow(clamp(t), 3),
  /** Overshoot then settle (pops, arrivals, badge snaps) */
  back: (t: number, s = 1.7): number => {
    const u = clamp(t) - 1;
    return u * u * ((s + 1) * u + s) + 1;
  },
  /** Wind-up anticipation then overshoot arrival */
  anticip: (t: number, s = 0.12): number => {
    const u = clamp(t);
    return u < 0.25 ? -s * Math.sin((u / 0.25) * Math.PI) : M.back((u - 0.25) / 0.75);
  },
  /** Spring settle wobble (`t` in seconds) */
  spring: (t: number, freq = 3, damp = 5): number => {
    const u = Math.max(0, t);
    return 1 - Math.exp(-damp * u) * Math.cos(freq * 2 * Math.PI * u);
  },
} as const;

export type EaseName = "smooth" | "easeOut" | "easeIn" | "back" | "anticip";

/** Catmull-Rom spline through 3D points; `u` in [0, 1] over the full path. */
export const spline = (pts: Vec3[], u: number): Vec3 => {
  const n = pts.length - 1;
  if (n <= 0) return pts[0];
  const x = clamp(u) * n;
  const i = Math.min(n - 1, Math.floor(x));
  const t = x - i;
  const p0 = pts[Math.max(0, i - 1)];
  const p1 = pts[i];
  const p2 = pts[i + 1];
  const p3 = pts[Math.min(n, i + 2)];
  const t2 = t * t;
  const t3 = t2 * t;
  return [0, 1, 2].map(
    (k) =>
      0.5 *
      (2 * p1[k] +
        (-p0[k] + p2[k]) * t +
        (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2 +
        (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3)
  ) as Vec3;
};

export interface CamKey {
  f: number;
  pos: Vec3;
  look: Vec3;
  fov: number;
  roll?: number;
  ease?: EaseName;
  /** Optional intermediate via-points for smooth curved camera travel */
  path?: Vec3[];
}

export interface CamKick {
  /** Frame when impact starts */
  f: number;
  /** Amplitude (typical 0.08 .. 0.25) */
  a: number;
}

export interface CamPose {
  pos: Vec3;
  look: Vec3;
  fov: number;
  roll: number;
}

/**
 * Evaluate a continuous camera pose from keyframes.
 * - Uses Catmull-Rom splines whenever `path` via-points are provided.
 * - Applies subtle `creep` push-in so held frames never feel frozen.
 * - Adds 7-frame alternating impact `kicks` (shake + roll jolt).
 */
export const camFromKeys = (
  keys: CamKey[],
  f: number,
  opts: { creep?: number; kicks?: CamKick[] } = {}
): CamPose => {
  const { creep = 0.0012, kicks = [] } = opts;
  let c: CamPose;

  if (f <= keys[0].f) {
    const k = keys[0];
    c = { pos: [...k.pos], look: [...k.look], fov: k.fov, roll: k.roll ?? 0 };
  } else if (f >= keys[keys.length - 1].f) {
    const k = keys[keys.length - 1];
    c = { pos: [...k.pos], look: [...k.look], fov: k.fov, roll: k.roll ?? 0 };
  } else {
    const i = keys.findIndex((k, j) => j < keys.length - 1 && f >= k.f && f <= keys[j + 1].f);
    const a = keys[Math.max(0, i)];
    const b = keys[Math.min(keys.length - 1, i + 1)];
    const easeFn = M[b.ease ?? "smooth"];
    const t = easeFn((f - a.f) / Math.max(1e-5, b.f - a.f));
    const pos = b.path ? spline([a.pos, ...b.path, b.pos], t) : lerp3(a.pos, b.pos, t);
    c = {
      pos,
      look: lerp3(a.look, b.look, t),
      fov: lerp(a.fov, b.fov, t),
      roll: lerp(a.roll ?? 0, b.roll ?? 0, t),
    };
  }

  // Gentle push-in creep during holds so frame is never static
  c.fov *= 1 - creep * Math.max(0, f - keys[0].f) * 0.15;

  // 7-frame alternating impact kicks (stamps, crashes, twist stings)
  for (const k of kicks) {
    const d = f - k.f;
    if (d >= 0 && d < 7) {
      const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 7);
      c.look = [c.look[0], c.look[1] + s * 3, c.look[2] + s * 2];
      c.roll += s * 20;
    }
  }
  return c;
};

/** Deterministic idle life (breathing bob + gentle body/head sway) for any character. */
export const idle = (f: number, seed = 1) => ({
  bob: 0.006 * Math.sin((f + seed * 11) * 0.11),
  tilt: 1.2 * Math.sin((f + seed * 7) * 0.05),
  headTilt: 1.5 * Math.sin((f + seed * 5) * 0.037 + 1),
});

/** Deterministic 4-frame eye blink every 0.5–2.3 s (returns lid closure 0 | 0.5 | 1). */
export const blinkAt = (f: number, seed = 1): number => {
  const per = 38 + ((seed * 17) % 31);
  const ph = (f + seed * 13) % per;
  return ph < 2 ? 0.5 : ph < 4 ? 1 : 0;
};

/** Planted walk cycle helper (`speed` m/s, `stride` m at 30 fps). */
export const walk = (f: number, f0: number, speed = 1.1, stride = 0.8) => {
  const t = Math.max(0, f - f0) / 30;
  return { dist: t * speed, phase: ((t * speed) / (2 * stride)) % 1 };
};

/** Quantize numeric pose values so dynamic canvas textures redraw only on visible change. */
export const q = (x: number, n = 2): number => {
  const p = Math.pow(10, n);
  return Math.round(x * p) / p;
};
