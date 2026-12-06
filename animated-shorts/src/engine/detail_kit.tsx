// High-Detail 3D Set-Dressing & Atmospheric Props Kit for US Storytime Shorts
// Adds volumetric window light shafts, reflective street puddles, US mailboxes, parked cars,
// bookshelves with colorful books, curtained windows, and comic reaction badges (! / ?)

import React, { useMemo } from "react";
import * as THREE from "three";
import { interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { Box, Cyl } from "./kit";
import { LAYER_FX, V3 } from "./Stage";

// --- 1. Volumetric Angled Light Shaft (Window / Doorway Godray!) ---
export const VolumetricLightShaft: React.FC<{
  pos: V3;
  rot?: V3;
  width?: number;
  length?: number;
  color?: string;
  opacity?: number;
}> = ({ pos, rot = [0, 0, -0.45], width = 1.6, length = 5.0, color = "#ffd990", opacity = 0.14 }) => (
  <mesh position={pos} rotation={rot} layers={LAYER_FX}>
    <cylinderGeometry args={[width * 0.35, width * 0.85, length, 16, 1, true]} />
    <meshBasicMaterial color={color} transparent opacity={opacity} side={THREE.DoubleSide} depthWrite={false} blending={THREE.AdditiveBlending} />
  </mesh>
);

// --- 2. Reflective Rainwater Street Puddle ---
export const StreetPuddle: React.FC<{ pos: V3; rx?: number; rz?: number; color?: string }> = ({
  pos,
  rx = 1.1,
  rz = 0.65,
  color = "#6ea8dc",
}) => (
  <mesh position={[pos[0], pos[1] + 0.015, pos[2]]} rotation={[-Math.PI / 2, 0, 0]} scale={[rx, rz, 1]} receiveShadow>
    <circleGeometry args={[1, 24]} />
    <meshStandardMaterial color={color} roughness={0.08} metalness={0.65} transparent opacity={0.72} />
  </mesh>
);

// --- 3. Classic Suburban US Mailbox ---
export const USMailbox: React.FC<{ pos: V3; rotY?: number }> = ({ pos, rotY = 0 }) => (
  <group position={pos} rotation={[0, rotY, 0]}>
    <Box size={[0.12, 1.15, 0.12]} pos={[0, 0.57, 0]} color="#543826" />
    <Box size={[0.26, 0.24, 0.52]} pos={[0, 1.24, 0.06]} color="#263246" />
    <Cyl r={0.13} h={0.52} pos={[0, 1.35, 0.06]} rot={[Math.PI / 2, 0, 0]} color="#263246" seg={14} />
    {/* Little red mailbox flag */}
    <Box size={[0.03, 0.22, 0.04]} pos={[0.15, 1.36, 0.12]} color="#e02c28" />
    <Box size={[0.03, 0.08, 0.12]} pos={[0.15, 1.44, 0.16]} color="#e02c28" />
  </group>
);

// --- 4. Stylized Parked Sedan Car (instant suburban US neighborhood depth!) ---
export const ParkedCar: React.FC<{ pos: V3; rotY?: number; color?: string; headlights?: boolean }> = ({
  pos,
  rotY = 0,
  color = "#325894",
  headlights = false,
}) => (
  <group position={pos} rotation={[0, rotY, 0]}>
    {/* Lower body */}
    <Box size={[3.6, 0.72, 1.68]} pos={[0, 0.62, 0]} color={color} />
    {/* Cabin roof */}
    <Box size={[1.85, 0.58, 1.48]} pos={[-0.15, 1.22, 0]} color={color} />
    {/* Tinted windows */}
    <Box size={[1.65, 0.42, 1.52]} pos={[-0.15, 1.22, 0]} color="#1d2c44" />
    <Box size={[1.90, 0.42, 1.32]} pos={[-0.15, 1.22, 0]} color="#1d2c44" />
    {/* 4 Wheels with hubcaps */}
    {[[-1.1, 0.85], [1.1, 0.85], [-1.1, -0.85], [1.1, -0.85]].map(([wx, wz], i) => (
      <group key={i} position={[wx, 0.34, wz]}>
        <Cyl r={0.34} h={0.22} pos={[0, 0, 0]} rot={[Math.PI / 2, 0, 0]} color="#181a20" seg={18} />
        <Cyl r={0.18} h={0.24} pos={[0, 0, 0]} rot={[Math.PI / 2, 0, 0]} color="#cfd6e2" seg={14} />
      </group>
    ))}
    {/* Headlights & Taillights */}
    {[-0.55, 0.55].map((lz, i) => (
      <React.Fragment key={i}>
        <Box size={[0.08, 0.18, 0.28]} pos={[1.81, 0.68, lz]} color="#fff2c2" emissive={headlights ? "#ffdf88" : undefined} emissiveIntensity={headlights ? 2.8 : 0} />
        <Box size={[0.08, 0.16, 0.30]} pos={[-1.81, 0.68, lz]} color="#d62424" emissive={headlights ? "#ff2626" : undefined} emissiveIntensity={headlights ? 2.0 : 0} />
      </React.Fragment>
    ))}
  </group>
);

// --- 5. Multi-Shelf Bookshelf packed with colorful books ---
export const Bookshelf: React.FC<{ pos: V3; rotY?: number }> = ({ pos, rotY = 0 }) => {
  const bookColors = ["#b8322c", "#2d649c", "#d89c32", "#347a4c", "#6c3e82", "#c86228"];
  return (
    <group position={pos} rotation={[0, rotY, 0]}>
      <Box size={[1.55, 2.35, 0.42]} pos={[0, 1.17, 0]} color="#4c3120" />
      <Box size={[1.42, 2.22, 0.36]} pos={[0, 1.17, 0.05]} color="#2e1d14" />
      {[0.48, 1.02, 1.56, 2.08].map((sy, si) => (
        <React.Fragment key={si}>
          <Box size={[1.44, 0.06, 0.38]} pos={[0, sy, 0.04]} color="#5c3c28" />
          {/* Row of books on each shelf */}
          {Array.from({ length: 7 }).map((_, bi) => (
            <Box
              key={bi}
              size={[0.14, 0.32 + ((bi + si) % 3) * 0.05, 0.28]}
              pos={[-0.54 + bi * 0.18, sy + 0.19, 0.06]}
              color={bookColors[(bi + si * 2) % bookColors.length]}
            />
          ))}
        </React.Fragment>
      ))}
    </group>
  );
};

// --- 6. Pop-in Comic Reaction Badge (! / ?) floating above a character's head ---
export const ComicBadge: React.FC<{ pos: V3; symbol?: "!" | "?"; color?: string }> = ({
  pos,
  symbol = "!",
  color = "#ff3434",
}) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = interpolate(f, [0, 6, 10], [0.01, 1.18, 1.0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const bob = Math.sin((f / fps) * 8) * 0.05;

  const tex = useMemo(() => {
    const c = document.createElement("canvas");
    c.width = 256; c.height = 256;
    const g = c.getContext("2d")!;
    g.fillStyle = color; g.strokeStyle = "#161212"; g.lineWidth = 14;
    g.beginPath(); g.arc(128, 128, 104, 0, Math.PI * 2); g.fill(); g.stroke();
    g.fillStyle = "#ffffff"; g.font = "900 150px sans-serif"; g.textAlign = "center"; g.textBaseline = "middle";
    g.fillText(symbol, 128, 136);
    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    return t;
  }, [symbol, color]);

  return (
    <mesh position={[pos[0], pos[1] + bob, pos[2]]} scale={[pop, pop, pop]} layers={LAYER_FX}>
      <planeGeometry args={[0.52, 0.52]} />
      <meshBasicMaterial map={tex} transparent alphaTest={0.2} side={THREE.DoubleSide} />
    </mesh>
  );
};
