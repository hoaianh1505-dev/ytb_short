// Studio v5.0 — Modular Architectural Room Builder & 231-Model Prop Placer (`src/engine/room_kit.tsx`)
// Inspired by @RicksClips3000 set design: baseboards, crown molding, wallpaper/brick/painted walls,
// hardwood/tile floors, glowing window + sun floor patch, and 1-line `<KitProp />` for Kenney, KayKit & PolyHaven!

import React, { useMemo } from "react";
import { Box, Cyl, Window } from "./kit";
import { bricks, painted, planks, wallpaper } from "./tex";
import { GltfProp } from "./gltf";
import { VolumetricLightShaft } from "./detail_kit";
import { DustMotes } from "./fx";
import type { V3 } from "./Stage";

export const KitProp: React.FC<{
  kit: "kenney" | "kaykit" | "glb";
  name: string; // e.g. "kitchenFridge", "bed_double_A", "Television_01"
  pos?: V3;
  rotY?: number;
  fitHeight?: number;
  scale?: number;
}> = ({ kit, name, pos = [0, 0, 0], rotY = 0, fitHeight, scale = 1 }) => {
  const file = name.endsWith(".glb") ? name : `${name}.glb`;
  return <GltfProp src={`models/${kit}/${file}`} pos={pos} rot={[0, rotY, 0]} fitHeight={fitHeight} scale={scale} />;
};

export const InteriorRoom: React.FC<{
  w?: number;
  d?: number;
  h?: number;
  wallStyle?: "painted" | "wallpaper" | "brick";
  wallColor?: string;
  wallAccent?: string;
  floorColor?: string;
  trimColor?: string;
  windowX?: number | null; // null = windowless room (basement / elevator / bunker)
  windowLit?: boolean;
  shaftColor?: string;
  children?: React.ReactNode;
}> = ({
  w = 9.0,
  d = 8.5,
  h = 4.6,
  wallStyle = "painted",
  wallColor = "#344463",
  wallAccent = "#3f5275",
  floorColor = "#7c5636",
  trimColor = "#e6dfd0",
  windowX = -1.8,
  windowLit = true,
  shaftColor = "#ffd896",
  children,
}) => {
  const floorTex = useMemo(() => planks(floorColor, [6, 6]), [floorColor]);
  const wallTex = useMemo(() => {
    if (wallStyle === "brick") return bricks(wallColor, [5, 3]);
    if (wallStyle === "wallpaper") return wallpaper(wallColor, wallAccent, [5, 2]);
    return painted(wallColor, [3, 2]);
  }, [wallStyle, wallColor, wallAccent]);

  const backZ = -d / 2;
  const sideX = w / 2;

  return (
    <group>
      {/* Hardwood / Plank Floor */}
      <Box size={[w, 0.2, d]} pos={[0, -0.1, 0]} map={floorTex} />

      {/* Back, Left, and Right Walls */}
      <Box size={[w, h, 0.24]} pos={[0, h / 2, backZ]} map={wallTex} />
      <Box size={[0.24, h, d]} pos={[-sideX, h / 2, 0]} map={wallTex} />
      <Box size={[0.24, h, d]} pos={[sideX, h / 2, 0]} map={wallTex} />

      {/* Architectural Baseboards & Crown Molding (gives instant 3D room depth + crisp ink lines!) */}
      <Box size={[w, 0.18, 0.08]} pos={[0, 0.09, backZ + 0.14]} color={trimColor} />
      <Box size={[0.08, 0.18, d]} pos={[-sideX + 0.14, 0.09, 0]} color={trimColor} />
      <Box size={[0.08, 0.18, d]} pos={[sideX - 0.14, 0.09, 0]} color={trimColor} />
      <Box size={[w, 0.16, 0.12]} pos={[0, h - 0.08, backZ + 0.15]} color={trimColor} />

      {/* Exposed Ceiling Beams + Warm Pendant Light */}
      {[-d * 0.28, 0, d * 0.28].map((bz, i) => (
        <Box key={i} size={[w, 0.2, 0.22]} pos={[0, h - 0.1, bz]} color="#3a281c" />
      ))}
      <Cyl r={0.03} h={0.65} pos={[0, h - 0.35, -0.8]} color="#1c1e26" />
      <Cyl r={0.28} r2={0.12} h={0.22} pos={[0, h - 0.72, -0.8]} color="#28303e" />
      <pointLight position={[0, h - 0.9, -0.8]} color="#ffd998" intensity={5.5} distance={11} />

      {/* Optional Window + Volumetric Sun/Moon Light Shaft + Floor Light Patch */}
      {windowX !== null && (
        <>
          <Window w={1.65} h={1.95} pos={[windowX, 2.35, backZ + 0.15]} lit={windowLit} frame={trimColor} />
          <VolumetricLightShaft
            pos={[windowX + 0.55, 1.75, backZ + 1.45]}
            rot={[0.16, 0, -0.46]}
            width={1.6}
            length={4.6}
            color={shaftColor}
            opacity={0.13}
          />
        </>
      )}

      <DustMotes count={36} center={[0, 1.9, -1.2]} />
      {children}
    </group>
  );
};
