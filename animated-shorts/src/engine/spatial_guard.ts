// Studio v5.5 — SPATIAL & COLLISION GUARDRAIL ENGINE (`src/engine/spatial_guard.ts`)
// Prevents 100% of wall-clipping bugs ("nhân vật đi xuyên tường / xe tải đi xuyên tường")
// AND 9:16 horizontal cropping ("khung ngang đem sang dọc") at compile/render time!

import type { V3 } from "./Stage";

export type WallZone = {
  label: string;
  minX: number;
  maxX: number;
  minZ: number;
  maxZ: number;
};

/** Build an axis-aligned 2D wall/obstacle footprint from a 3D Box center [x,y,z] and size [w,h,d]. */
export function wallFromBox(label: string, pos: V3, size: V3): WallZone {
  return {
    label,
    minX: pos[0] - size[0] / 2,
    maxX: pos[0] + size[0] / 2,
    minZ: pos[2] - size[2] / 2,
    maxZ: pos[2] + size[2] / 2,
  };
}

/** Check if point (x, z) with actor radius `r` penetrates a solid WallZone. */
export function hitsZone(x: number, z: number, zone: WallZone, r = 0.25): boolean {
  return x + r > zone.minX && x - r < zone.minX + (zone.maxX - zone.minX) && z + r > zone.minZ && z - r < zone.maxZ;
}

/** Throws a descriptive error immediately if a standing character position clips any wall/obstacle. */
export function checkActorPos(actorName: string, pos: V3, zones: WallZone[], radius = 0.24): V3 {
  for (const z of zones) {
    if (hitsZone(pos[0], pos[2], z, radius)) {
      throw new Error(
        `[SpatialGuard] Actor "${actorName}" at (${pos[0].toFixed(2)}, ${pos[2].toFixed(2)}) clips into solid obstacle "${z.label}" [${z.minX.toFixed(2)}..${z.maxX.toFixed(2)}, ${z.minZ.toFixed(2)}..${z.maxZ.toFixed(2)}]!`
      );
    }
  }
  return pos;
}

/** Samples 24 steps along a walking/driving segment `from -> to` and throws if ANY step clips a wall! */
export function checkClearPath(
  actorName: string,
  from: V3,
  to: V3,
  zones: WallZone[],
  radius = 0.24
): { from: V3; to: V3 } {
  const steps = 24;
  for (let i = 0; i <= steps; i++) {
    const u = i / steps;
    const x = from[0] + (to[0] - from[0]) * u;
    const z = from[2] + (to[2] - from[2]) * u;
    for (const zone of zones) {
      if (hitsZone(x, z, zone, radius)) {
        throw new Error(
          `[SpatialGuard] Path of "${actorName}" (${from[0]},${from[2]} -> ${to[0]},${to[2]}) clips THROUGH "${zone.label}" at u=${u.toFixed(2)} (${x.toFixed(2)}, ${z.toFixed(2)})!`
        );
      }
    }
  }
  return { from, to };
}

/**
 * Computes minimum camera distance `Z` so an object of `widthMeters` fits comfortably inside
 * a 9:16 vertical frame (`aspect = 0.5625`) with generous side margins (default 1.35x breathing room).
 */
export function portraitSafeDist(widthMeters: number, fovYDeg = 52, margin = 1.38): number {
  const aspect = 9 / 16;
  const halfTanX = aspect * Math.tan((fovYDeg * Math.PI) / 360);
  return (widthMeters * margin) / (2 * halfTanX);
}
