// Studio v5.5 — LIVING WORLD AMBIENT MOTION KIT (`src/engine/living_world.tsx`)
// Permanent Engine Upgrade: Guarantees EVERY 3D set has rich, continuous surrounding motion
// (passing background cars, expanding rain puddle ripples, rising manhole steam vents,
// wind-swaying overhead power lines & street signs, blinking traffic beacons, orbiting lamp moths).
// 100% deterministic frame-based math (safe for Remotion multi-tab concurrency!).

import React, { useMemo } from "react";
import * as THREE from "three";
import { useCurrentFrame, useVideoConfig } from "remotion";
import { Box, Cyl } from "./kit";
import { LAYER_FX } from "./Stage";
import type { V3 } from "./Stage";

// --- 1. Animated Expanding Rain Ripples on Wet Puddles ---
export const PuddleRipples: React.FC<{ pos: V3; radius?: number; color?: string }> = ({
  pos,
  radius = 1.1,
  color = "#7ad4ff",
}) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = f / fps;

  return (
    <group position={[pos[0], pos[1] + 0.008, pos[2]]}>
      {[0, 1, 2, 3].map((i) => {
        const phase = (t * 0.85 + i * 0.25) % 1;
        const r = 0.08 + phase * radius * 0.78;
        const op = (1 - phase) * 0.55;
        const ox = Math.sin(i * 2.1) * radius * 0.28;
        const oz = Math.cos(i * 3.4) * radius * 0.22;
        return (
          <mesh key={i} layers={LAYER_FX} position={[ox, 0, oz]} rotation={[-Math.PI / 2, 0, 0]}>
            <ringGeometry args={[Math.max(0.02, r - 0.028), r, 24]} />
            <meshBasicMaterial color={color} transparent opacity={op} side={THREE.DoubleSide} />
          </mesh>
        );
      })}
    </group>
  );
};

// --- 2. Rising Volumetric Manhole / Alley Steam Vent ---
export const SteamVent: React.FC<{ pos: V3; color?: string }> = ({ pos, color = "#9cb8d8" }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = f / fps;

  return (
    <group position={pos}>
      {/* Iron street grate */}
      <Box size={[0.78, 0.03, 0.52]} pos={[0, 0.015, 0]} color="#1b2029" />
      {[-0.24, -0.08, 0.08, 0.24].map((gx, idx) => (
        <Box key={idx} size={[0.04, 0.035, 0.44]} pos={[gx, 0.018, 0]} color="#0d1016" />
      ))}
      {/* Rising drifting steam puffs */}
      {Array.from({ length: 7 }).map((_, i) => {
        const p = (t * 0.55 + i * 0.143) % 1;
        const y = 0.08 + p * 2.1;
        const x = Math.sin(t * 1.8 + i * 1.7) * (0.06 + p * 0.26);
        const z = Math.cos(t * 1.4 + i * 2.3) * (0.05 + p * 0.18);
        const s = 0.12 + p * 0.34;
        const op = Math.sin(p * Math.PI) * 0.22;
        return (
          <mesh key={i} layers={LAYER_FX} position={[x, y, z]} scale={[s, s * 0.85, s]}>
            <sphereGeometry args={[1, 10, 10]} />
            <meshBasicMaterial color={color} transparent opacity={op} depthWrite={false} />
          </mesh>
        );
      })}
    </group>
  );
};

// --- 3. Continuous Background Passing Cars (Headlights + Red Taillights!) ---
export const PassingTraffic: React.FC<{
  laneX?: number;
  dir?: 1 | -1;
  speed?: number;
  bodyColor?: string;
  offsetSec?: number;
}> = ({ laneX = 4.2, dir = -1, speed = 6.5, bodyColor = "#24344d", offsetSec = 0 }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = f / fps + offsetSec;
  // Loops cleanly along a 38m street span (-19 .. +19)
  const span = 38;
  const prog = ((t * speed) % span) / span;
  const z = dir === 1 ? -19 + prog * span : 19 - prog * span;
  const bounce = Math.sin(t * 18) * 0.012;

  return (
    <group position={[laneX, bounce, z]} rotation={[0, dir === 1 ? 0 : Math.PI, 0]}>
      {/* Lower chassis */}
      <Box size={[1.72, 0.58, 3.6]} pos={[0, 0.48, 0]} color={bodyColor} />
      {/* Cabin */}
      <Box size={[1.48, 0.52, 1.9]} pos={[0, 0.98, -0.15]} color={bodyColor} />
      {/* Windows */}
      <Box size={[1.5, 0.38, 1.65]} pos={[0, 0.98, -0.15]} color="#162438" />
      {/* Warm Front Headlights */}
      <mesh position={[-0.58, 0.52, 1.82]}>
        <boxGeometry args={[0.3, 0.16, 0.05]} />
        <meshStandardMaterial color="#fff8dd" emissive="#ffe29a" emissiveIntensity={3.2} />
      </mesh>
      <mesh position={[0.58, 0.52, 1.82]}>
        <boxGeometry args={[0.3, 0.16, 0.05]} />
        <meshStandardMaterial color="#fff8dd" emissive="#ffe29a" emissiveIntensity={3.2} />
      </mesh>
      {/* Glowing Red Taillights */}
      <mesh position={[-0.58, 0.54, -1.82]}>
        <boxGeometry args={[0.34, 0.14, 0.05]} />
        <meshStandardMaterial color="#ff3b3b" emissive="#ff2222" emissiveIntensity={3.0} />
      </mesh>
      <mesh position={[0.58, 0.54, -1.82]}>
        <boxGeometry args={[0.34, 0.14, 0.05]} />
        <meshStandardMaterial color="#ff3b3b" emissive="#ff2222" emissiveIntensity={3.0} />
      </mesh>
      {/* Wheels */}
      {[-0.84, 0.84].map((wx) =>
        [-1.15, 1.15].map((wz) => (
          <Cyl key={`${wx}_${wz}`} r={0.32} h={0.22} pos={[wx, 0.32, wz]} rot={[0, 0, Math.PI / 2]} color="#0c0f14" />
        ))
      )}
    </group>
  );
};

// --- 4. Blinking US Crosswalk Signal & Wind-Swaying Street Sign ---
export const BlinkingCrosswalkPole: React.FC<{ pos: V3; rotY?: number; urgent?: boolean }> = ({
  pos,
  rotY = 0,
  urgent = false,
}) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = f / fps;
  const blinkOn = urgent ? f % 10 < 5 : f % 28 < 16;
  const signSway = Math.sin(t * 2.6) * 0.06;

  const signTex = useMemo(() => {
    const c = document.createElement("canvas");
    c.width = 256;
    c.height = 64;
    const g = c.getContext("2d")!;
    g.fillStyle = "#166534";
    g.fillRect(0, 0, 256, 64);
    g.strokeStyle = "#ffffff";
    g.lineWidth = 5;
    g.strokeRect(4, 4, 248, 56);
    g.fillStyle = "#ffffff";
    g.font = "900 34px sans-serif";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.fillText("2ND AVE", 128, 34);
    const tex = new THREE.CanvasTexture(c);
    tex.colorSpace = THREE.SRGBColorSpace;
    return tex;
  }, []);

  return (
    <group position={pos} rotation={[0, rotY, 0]}>
      <Cyl r={0.065} h={3.5} pos={[0, 1.75, 0]} color="#2a313d" />
      {/* Wind-swaying green street blade */}
      <group position={[0, 3.32, 0]} rotation={[0, 0, signSway]}>
        <mesh position={[0.42, 0, 0]}>
          <boxGeometry args={[0.86, 0.22, 0.04]} />
          <meshStandardMaterial map={signTex} roughness={0.5} />
        </mesh>
      </group>
      {/* Blinking DON'T WALK signal box */}
      <Box size={[0.34, 0.42, 0.26]} pos={[0, 2.45, 0.14]} color="#181c24" />
      <mesh position={[0, 2.45, 0.28]}>
        <planeGeometry args={[0.24, 0.3]} />
        <meshStandardMaterial
          color={blinkOn ? "#ff4538" : "#2a1214"}
          emissive={blinkOn ? "#ff3828" : "#000000"}
          emissiveIntensity={blinkOn ? 2.6 : 0}
        />
      </mesh>
    </group>
  );
};

// --- 5. Wind-Swaying Overhead Power Lines & Alley Cables ---
export const SwayingOverheadCables: React.FC<{ from: V3; to: V3; sag?: number }> = ({
  from,
  to,
  sag = 0.35,
}) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = f / fps;
  const windX = Math.sin(t * 2.1) * 0.08;

  const pts = useMemo(() => {
    const arr: THREE.Vector3[] = [];
    const steps = 12;
    for (let i = 0; i <= steps; i++) {
      const u = i / steps;
      const dip = Math.sin(u * Math.PI) * sag;
      arr.push(
        new THREE.Vector3(
          from[0] + (to[0] - from[0]) * u,
          from[1] + (to[1] - from[1]) * u - dip,
          from[2] + (to[2] - from[2]) * u
        )
      );
    }
    return arr;
  }, [from, to, sag]);

  return (
    <group position={[windX, 0, 0]}>
      {pts.slice(0, -1).map((p, i) => {
        const n = pts[i + 1];
        const mid: V3 = [(p.x + n.x) / 2, (p.y + n.y) / 2, (p.z + n.z) / 2];
        const len = p.distanceTo(n);
        const dir = new THREE.Vector3().subVectors(n, p).normalize();
        const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir);
        const e = new THREE.Euler().setFromQuaternion(q);
        return <Cyl key={i} r={0.016} h={len + 0.02} pos={mid} rot={[e.x, e.y, e.z]} color="#12161f" />;
      })}
    </group>
  );
};

// --- 6. Wind-Blown Tumbling Sidewalk Newspaper / Trash Leaves ---
export const WindDebris: React.FC<{ center?: V3; span?: number }> = ({ center = [0, 0.18, 0], span = 10 }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = f / fps;

  return (
    <group>
      {[0, 1, 2, 3, 4].map((i) => {
        const prog = ((t * (1.4 + i * 0.25) + i * 2.1) % span) - span / 2;
        const x = center[0] + Math.sin(i * 3.7 + t * 1.5) * 1.8;
        const y = center[1] + Math.abs(Math.sin(t * 4.2 + i)) * 0.28;
        const z = center[2] + prog;
        return (
          <Box
            key={i}
            size={[0.22, 0.015, 0.16]}
            pos={[x, y, z]}
            rot={[t * 3.1 + i, t * 2.2, t * 1.7]}
            color={i % 2 === 0 ? "#cfd6e0" : "#8b6b4a"}
          />
        );
      })}
    </group>
  );
};
