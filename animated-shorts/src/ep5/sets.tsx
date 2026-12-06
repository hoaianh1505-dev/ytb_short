// EPISODE 05 — "The Last Bus Seat" (Studio v5.6 — COLLISION-VERIFIED & 9:16 NATIVE LIVING WORLD)
// Features:
//  1. 100% Collision-Free Floor Plans (`BUS_STOP_WALLS`, `BUS_CABIN_WALLS`) verified by SpatialGuard.
//  2. Dynamic Midnight Bus Cabin with rushing exterior streetlights driven by `speedMph`, swaying grab straps,
//     slamming steel door bolt, crimson alarm shift, self-spinning steering wheel, and empty raincoat reveal.
//  3. Five Native 9:16 Vertical Macro Inserts (`width <= 0.92m`, padded canvas text, rushing background lights).

import React, { useMemo } from "react";
import * as THREE from "three";
import { useCurrentFrame, useVideoConfig } from "remotion";
import { Box, Cyl } from "../engine/kit";
import { bricks, painted } from "../engine/tex";
import { NeonSign, GroundMist } from "../engine/env_kit";
import { RainStreaks, DustMotes } from "../engine/fx";
import { VolumetricLightShaft, StreetPuddle, ParkedCar } from "../engine/detail_kit";
import {
  PuddleRipples,
  SteamVent,
  PassingTraffic,
  BlinkingCrosswalkPole,
  SwayingOverheadCables,
  WindDebris,
} from "../engine/living_world";
import { wallFromBox } from "../engine/spatial_guard";
import type { WallZone } from "../engine/spatial_guard";
import type { Look, V3 } from "../engine/Stage";

// --- Look Presets Matching Stage.tsx `Look` Schema ---
export const busLook = (mode: "cyan" | "red" | "dark" | "calm"): Look => {
  if (mode === "red") {
    return {
      sky: "#180408",
      fog: "#22070e",
      fogNear: 8,
      fogFar: 32,
      sun: { pos: [5, 11, 7], color: "#ff4848", intensity: 1.75 },
      hemi: { sky: "#5e1828", ground: "#18060a", intensity: 0.78 },
      ambient: 0.24,
      exposure: 1.24,
      aperture: 0.26,
      bloom: 0.56,
      skyPreset: "night",
    };
  }
  if (mode === "dark") {
    return {
      sky: "#050812",
      fog: "#090d1c",
      fogNear: 7,
      fogFar: 28,
      sun: { pos: [4, 11, 6], color: "#82aaff", intensity: 1.22 },
      hemi: { sky: "#22345c", ground: "#080b14", intensity: 0.62 },
      ambient: 0.22,
      exposure: 1.2,
      aperture: 0.26,
      bloom: 0.46,
      skyPreset: "night",
    };
  }
  if (mode === "calm") {
    return {
      sky: "#071624",
      fog: "#0c2236",
      fogNear: 9,
      fogFar: 36,
      sun: { pos: [6, 12, 8], color: "#76e4ff", intensity: 1.55 },
      hemi: { sky: "#2a5e82", ground: "#0a1622", intensity: 0.78 },
      ambient: 0.25,
      exposure: 1.22,
      aperture: 0.26,
      bloom: 0.46,
      skyPreset: "night",
    };
  }
  return {
    sky: "#081224",
    fog: "#0e1c34",
    fogNear: 9,
    fogFar: 36,
    sun: { pos: [6, 13, 8], color: "#9cd0ff", intensity: 1.58 },
    hemi: { sky: "#325894", ground: "#0c1424", intensity: 0.8 },
    ambient: 0.24,
    exposure: 1.22,
    aperture: 0.26,
    bloom: 0.48,
    skyPreset: "night",
  };
};

// --- SpatialGuard Solid Obstacle Zones ---
export const BUS_STOP_WALLS: WallZone[] = [
  wallFromBox("ShelterBack", [-3.2, 1.35, -1.8], [0.25, 2.7, 3.4]),
  wallFromBox("CityBuildingBack", [-6.2, 3.8, 0], [2.4, 7.6, 18.0]),
  wallFromBox("ParkedBusBody", [2.6, 1.55, -0.4], [2.4, 3.1, 9.2]),
];

// Bus cabin aisle is wide open: x in [-0.62, +0.62], z in [-3.4, +3.2]
export const BUS_CABIN_WALLS: WallZone[] = [
  wallFromBox("BusLeftWallSeats", [-1.42, 1.2, 0], [0.76, 2.4, 9.2]),
  wallFromBox("BusRightWallSeats", [1.42, 1.2, 0], [0.76, 2.4, 9.2]),
  wallFromBox("BusBackWall", [0, 1.25, -4.45], [3.4, 2.5, 0.3]),
  wallFromBox("BusFrontWindshield", [0, 1.25, 4.65], [3.4, 2.5, 0.3]),
];

// --- Canvas Texture Helpers (Padded Margins for Crisp 9:16 Readability) ---
const useCanvasTex = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, deps: React.DependencyList) =>
  useMemo(() => {
    const c = document.createElement("canvas");
    c.width = w;
    c.height = h;
    draw(c.getContext("2d")!);
    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    t.needsUpdate = true;
    return t;
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, deps);

// ============================================================================
// SET 1: MIDNIGHT RAINY BUS STOP (`RainyBusStopSet`)
// ============================================================================
export const RainyBusStopSet: React.FC<{
  busDoorsOpen?: boolean;
  cabinColor?: string;
  children?: React.ReactNode;
}> = ({ busDoorsOpen = true, cabinColor = "#38e8ff", children }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = f / fps;
  const wallTex = useMemo(() => bricks("#2a3142", [2, 2]), []);
  const marqueeTex = useCanvasTex(
    512,
    128,
    (g) => {
      g.fillStyle = "#080c14";
      g.fillRect(0, 0, 512, 128);
      g.fillStyle = "#ffb830";
      g.font = "900 72px Impact, sans-serif";
      g.textAlign = "center";
      g.textBaseline = "middle";
      g.fillText("ROUTE 44  •  12:04 AM", 256, 66);
    },
    []
  );

  const doorSlide = busDoorsOpen ? 0.42 : 0;

  return (
    <group>
      {/* Wet asphalt road & sidewalk */}
      <Box size={[14, 0.2, 26]} pos={[3.2, -0.1, 0]} color="#141924" />
      <Box size={[6.5, 0.16, 26]} pos={[-2.6, 0.08, 0]} color="#252c3b" />
      {/* Curb edge */}
      <Box size={[0.18, 0.17, 26]} pos={[0.62, 0.085, 0]} color="#3a4356" />
      {/* Yellow road dashed lines */}
      {[-9, -5, -1, 3, 7].map((z) => (
        <Box key={z} size={[0.14, 0.02, 2.2]} pos={[5.2, 0.01, z]} color="#e8b838" />
      ))}

      {/* Background city buildings */}
      <Box size={[2.4, 7.6, 18]} pos={[-6.2, 3.8, 0]} color="#262e40" map={wallTex} />
      {[-5.5, -2.5, 0.5, 3.5, 6.5].map((z, idx) => (
        <Box
          key={z}
          size={[0.12, 1.15, 1.35]}
          pos={[-4.96, 3.9 + (idx % 2) * 1.6, z]}
          color={idx % 2 === 0 ? "#ffd97d" : "#22344d"}
          emissive={idx % 2 === 0 ? "#ffae42" : "#18283e"}
          emissiveIntensity={idx % 2 === 0 ? 0.5 : 0.2}
        />
      ))}

      {/* Bus Stop Shelter */}
      <group position={[-2.4, 0.16, -1.8]}>
        <Box size={[0.14, 2.6, 3.4]} pos={[-0.8, 1.3, 0]} color="#233046" />
        <Box size={[1.7, 0.12, 3.6]} pos={[0, 2.62, 0]} color="#1b2333" />
        <Cyl r={0.055} h={2.6} pos={[0.75, 1.3, -1.6]} color="#3f4d66" />
        <Cyl r={0.055} h={2.6} pos={[0.75, 1.3, 1.6]} color="#3f4d66" />
        {/* Shelter Bench */}
        <Box size={[0.52, 0.08, 2.3]} pos={[-0.3, 0.46, 0]} color="#3c4961" />
        <Box size={[0.42, 0.42, 0.08]} pos={[-0.3, 0.22, -0.9]} color="#222a38" />
        <Box size={[0.42, 0.42, 0.08]} pos={[-0.3, 0.22, 0.9]} color="#222a38" />
        {/* Glowing Route 44 Neon Sign */}
        <NeonSign text="BUS 44" pos={[0.15, 2.88, 0]} color="#34f5ff" width={1.6} />
      </group>

      {/* Streetlight + Volumetric Cone */}
      <group position={[-0.2, 0.16, 2.8]}>
        <Cyl r={0.07} h={4.8} pos={[0, 2.4, 0]} color="#2f384a" />
        <Box size={[1.2, 0.08, 0.12]} pos={[0.55, 4.75, 0]} color="#2f384a" />
        <Box size={[0.38, 0.12, 0.24]} pos={[1.05, 4.68, 0]} color="#d8f4ff" emissive="#8ee8ff" emissiveIntensity={1.6} />
        <VolumetricLightShaft pos={[1.05, 2.4, 0]} color="#68ccff" opacity={0.14} height={4.6} radius={1.45} />
      </group>

      {/* Route 44 Midnight City Bus parked at curb */}
      <group position={[2.6, 0.18, -0.4]}>
        {/* Main hull */}
        <Box size={[2.35, 2.55, 8.8]} pos={[0, 1.48, 0]} color="#22324c" />
        <Box size={[2.42, 0.28, 8.9]} pos={[0, 0.82, 0]} color="#e8b838" />
        {/* Glowing cabin windows */}
        <Box size={[0.08, 1.05, 6.2]} pos={[-1.18, 1.72, -0.6]} color={cabinColor} emissive={cabinColor} emissiveIntensity={0.75} />
        {/* Front windshield & Route 44 amber marquee */}
        <Box size={[2.0, 1.05, 0.08]} pos={[0, 1.72, 4.42]} color="#102438" emissive={cabinColor} emissiveIntensity={0.4} />
        <mesh position={[0, 2.44, 4.43]}>
          <planeGeometry args={[1.7, 0.34]} />
          <meshBasicMaterial map={marqueeTex} />
        </mesh>
        {/* Sliding front doors on curb side (-X) */}
        <Box size={[0.09, 2.05, 0.56]} pos={[-1.2, 1.24, 3.0 - doorSlide]} color="#19283e" emissive={cabinColor} emissiveIntensity={0.35} />
        <Box size={[0.09, 2.05, 0.56]} pos={[-1.2, 1.24, 3.62 + doorSlide]} color="#19283e" emissive={cabinColor} emissiveIntensity={0.35} />
        {/* Doorway warm/cyan spill light */}
        {busDoorsOpen && (
          <pointLight position={[-1.4, 1.6, 3.3]} color={cabinColor} intensity={2.8} distance={5.5} />
        )}
        {/* Headlights */}
        <Box size={[0.36, 0.22, 0.1]} pos={[-0.78, 0.72, 4.44]} color="#fff7d6" emissive="#fff0b0" emissiveIntensity={2.2} />
        <Box size={[0.36, 0.22, 0.1]} pos={[0.78, 0.72, 4.44]} color="#fff7d6" emissive="#fff0b0" emissiveIntensity={2.2} />
        {/* Wheels */}
        {[-2.8, 2.6].map((wz) => (
          <React.Fragment key={wz}>
            <Cyl r={0.44} h={0.28} pos={[-1.12, 0.34, wz]} rot={[0, 0, Math.PI / 2]} color="#12151c" />
            <Cyl r={0.44} h={0.28} pos={[1.12, 0.34, wz]} rot={[0, 0, Math.PI / 2]} color="#12151c" />
          </React.Fragment>
        ))}
      </group>

      {/* Living World Ambient Motion */}
      <StreetPuddle pos={[-0.6, 0.165, 1.2]} radius={1.25} />
      <PuddleRipples pos={[-0.6, 0.17, 1.2]} radius={1.15} color="#76dcff" />
      <SteamVent pos={[0.8, 0.01, 4.8]} color="#8bb4dc" />
      <BlinkingCrosswalkPole pos={[-0.1, 0.16, -4.8]} />
      <PassingTraffic laneX={6.4} dir={-1} speed={11} bodyColor="#c43b4b" />
      <PassingTraffic laneX={8.2} dir={1} speed={13} bodyColor="#3c7ec4" />
      <SwayingOverheadCables from={[-5.0, 5.2, -3.5]} to={[6.0, 5.0, 2.5]} sag={0.42} />
      <WindDebris center={[0, 0.2, 0]} span={9} />
      <ParkedCar pos={[-0.8, 0.01, -9.2]} color="#2b3850" />
      <GroundMist y={0.22} color="#182a46" opacity={0.22 + 0.04 * Math.sin(t * 1.4)} />
      <RainStreaks count={95} />
      <DustMotes count={24} color="#76d8ff" />

      {children}
    </group>
  );
};

// ============================================================================
// SET 2: MIDNIGHT BUS CABIN INTERIOR (`MidnightBusCabinSet`)
// ============================================================================
export const MidnightBusCabinSet: React.FC<{
  alarm?: boolean;
  calm?: boolean;
  boltLocked?: boolean;
  speedMph?: number;
  wheelSpin?: boolean;
  driverMode?: "hunched" | "spun_empty" | "gone";
  frontDoorOpen?: boolean;
  children?: React.ReactNode;
}> = ({
  alarm = false,
  calm = false,
  boltLocked = false,
  speedMph = 35,
  wheelSpin = false,
  driverMode = "hunched",
  frontDoorOpen = false,
  children,
}) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = f / fps;

  const floorTex = useMemo(() => painted("#1b212e", [2, 4]), []);
  const lightColor = alarm ? "#ff2a3c" : calm ? "#64e8ff" : "#5ac8ff";
  const lightIntensity = alarm ? 1.85 + 0.35 * Math.sin(t * 11) : 1.15;

  // Bus body micro-vibration increases with speed
  const vibY = speedMph > 5 ? Math.sin(t * (14 + speedMph * 0.25)) * Math.min(0.025, speedMph * 0.00025) : 0;
  const strapSwing = Math.sin(t * 3.8) * (0.08 + Math.min(0.24, speedMph * 0.0022));
  const wheelRot = wheelSpin ? Math.sin(t * 3.4) * 1.15 + Math.cos(t * 1.7) * 0.45 : Math.sin(t * 1.2) * 0.1;

  // Scratched glass texture at the very back
  const scratchTex = useCanvasTex(
    512,
    256,
    (g) => {
      g.fillStyle = "#0a1424";
      g.fillRect(0, 0, 512, 256);
      g.strokeStyle = "rgba(255,255,255,0.85)";
      g.fillStyle = "rgba(255,255,255,0.9)";
      g.font = "900 72px 'Comic Sans MS', Impact, sans-serif";
      g.textAlign = "center";
      g.textBaseline = "middle";
      g.fillText("DON'T SIT", 256, 128);
    },
    []
  );

  // Exterior rushing streetlights (speedMph drives motion past windows!)
  const scrollDist = (t * Math.max(4, speedMph * 0.38)) % 8;

  return (
    <group position={[0, vibY, 0]}>
      {/* Floor & Ceiling */}
      <Box size={[3.2, 0.16, 9.6]} pos={[0, -0.08, 0]} color="#1b212e" map={floorTex} />
      {/* Center aisle yellow safety strips */}
      <Box size={[0.06, 0.015, 8.6]} pos={[-0.64, 0.008, 0]} color="#e5b832" />
      <Box size={[0.06, 0.015, 8.6]} pos={[0.64, 0.008, 0]} color="#e5b832" />
      <Box size={[3.3, 0.18, 9.6]} pos={[0, 2.62, 0]} color="#171d29" />

      {/* Ceiling Strip Lights */}
      {[-2.8, -0.8, 1.2, 3.0].map((lz) => (
        <group key={lz} position={[0, 2.52, lz]}>
          <Box size={[0.38, 0.06, 1.15]} pos={[0, 0, 0]} color={lightColor} emissive={lightColor} emissiveIntensity={lightIntensity} />
          <pointLight position={[0, -0.35, 0]} color={lightColor} intensity={alarm ? 2.2 : 1.35} distance={6.5} />
        </group>
      ))}

      {/* Lower Side Walls & Window Pillars (open glass slots so rushing lights shine through!) */}
      <Box size={[0.16, 0.95, 9.4]} pos={[-1.62, 0.48, 0]} color="#20293a" />
      <Box size={[0.16, 0.95, 9.4]} pos={[1.62, 0.48, 0]} color="#20293a" />
      {[-4.2, -2.4, -0.6, 1.2, 3.0, 4.4].map((pz) => (
        <React.Fragment key={pz}>
          <Box size={[0.16, 1.65, 0.22]} pos={[-1.62, 1.75, pz]} color="#242e42" />
          <Box size={[0.16, 1.65, 0.22]} pos={[1.62, 1.75, pz]} color="#242e42" />
        </React.Fragment>
      ))}

      {/* Back Wall + Scratched "DON'T SIT" Glass */}
      <Box size={[3.4, 2.65, 0.22]} pos={[0, 1.32, -4.45]} color="#1b2232" />
      <mesh position={[0, 1.78, -4.32]}>
        <planeGeometry args={[2.2, 0.95]} />
        <meshBasicMaterial map={scratchTex} />
      </mesh>

      {/* THE DRY RED BACK SEAT (hero prop!) */}
      <group position={[0, 0, -3.72]}>
        <Box size={[2.75, 0.46, 0.72]} pos={[0, 0.24, 0]} color="#b81d2c" emissive={alarm ? "#520810" : "#220408"} emissiveIntensity={0.45} />
        <Box size={[2.75, 0.72, 0.16]} pos={[0, 0.82, -0.32]} color="#cc2233" />
      </group>

      {/* Side Passenger Seats (Wet/Blue-Grey) */}
      {[-2.0, -0.6, 0.8, 2.2].map((sz) => (
        <React.Fragment key={sz}>
          <group position={[-1.22, 0, sz]}>
            <Box size={[0.62, 0.44, 0.56]} pos={[0, 0.22, 0]} color="#2c3e5e" />
            <Box size={[0.62, 0.58, 0.12]} pos={[0, 0.7, -0.24]} color="#354b70" />
          </group>
          {sz !== -2.0 && (
            <group position={[1.22, 0, sz]}>
              <Box size={[0.62, 0.44, 0.56]} pos={[0, 0.22, 0]} color="#2c3e5e" />
              <Box size={[0.62, 0.58, 0.12]} pos={[0, 0.7, -0.24]} color="#354b70" />
            </group>
          )}
        </React.Fragment>
      ))}

      {/* Heavy Steel Exit Door & Slamming Bolt (Right Rear, x = +1.52, z = -1.9) */}
      <group position={[1.52, 0, -1.9]}>
        <Box size={[0.12, 2.2, 1.05]} pos={[0, 1.1, 0]} color="#29354a" />
        {/* Emergency red handle */}
        <Box size={[0.14, 0.14, 0.42]} pos={[-0.08, 1.35, 0]} color="#ff2c3b" emissive="#ff1a2c" emissiveIntensity={0.8} />
        {/* Slamming Heavy Steel Lock Bolt */}
        <Box
          size={[0.14, 0.16, boltLocked ? 1.15 : 0.3]}
          pos={[-0.1, 1.08, boltLocked ? 0 : 0.45]}
          color="#8c9cb0"
          emissive={boltLocked ? "#ff3b3b" : "#000000"}
          emissiveIntensity={boltLocked ? 0.35 : 0}
        />
      </group>

      {/* Overhead Yellow Grab Rails & Swaying Hanging Straps */}
      {[-0.68, 0.68].map((rx) => (
        <group key={rx}>
          <Cyl r={0.025} h={7.8} pos={[rx, 2.25, -0.2]} rot={[Math.PI / 2, 0, 0]} color="#f0c432" />
          {[-2.4, -0.8, 0.8, 2.4].map((hz, i) => (
            <group key={hz} position={[rx, 2.25, hz]} rotation={[0, 0, strapSwing * (i % 2 === 0 ? 1 : -0.8)]}>
              <Box size={[0.03, 0.26, 0.03]} pos={[0, -0.14, 0]} color="#161b24" />
              <Box size={[0.11, 0.12, 0.03]} pos={[0, -0.3, 0]} color="#e8b830" />
            </group>
          ))}
        </group>
      ))}

      {/* Front Cockpit: Dashboard, Self-Spinning Steering Wheel, Rearview Mirror, Driver Seat */}
      <group position={[0, 0, 3.85]}>
        {/* Dashboard console */}
        <Box size={[2.9, 0.92, 0.72]} pos={[0, 0.46, 0.42]} color="#181e2c" />
        {/* Glowing Speedometer Panel */}
        <Box size={[0.58, 0.26, 0.06]} pos={[-0.78, 0.96, 0.22]} color="#08121e" emissive={alarm ? "#ff3040" : "#34f5ff"} emissiveIntensity={1.1} />
        {/* Glowing Red Toggle Switch */}
        <Box size={[0.12, 0.12, 0.12]} pos={[-0.22, 0.96, 0.16]} color="#ff2233" emissive="#ff1a2a" emissiveIntensity={1.5} />

        {/* Steering Column + Self-Spinning Wheel */}
        <group position={[-0.78, 1.08, 0.05]} rotation={[0.45, 0, wheelRot]}>
          <mesh>
            <torusGeometry args={[0.26, 0.035, 10, 24]} />
            <meshStandardMaterial color="#181c24" roughness={0.5} />
          </mesh>
          <Box size={[0.5, 0.04, 0.04]} pos={[0, 0, 0]} color="#252c3a" />
          {/* Yellow Sticky Note in center of steering wheel */}
          <Box size={[0.16, 0.16, 0.02]} pos={[0, 0, -0.025]} color="#ffe94d" emissive="#d4b400" emissiveIntensity={0.35} />
        </group>

        {/* Overhead Wide Rearview Mirror */}
        <Box size={[1.15, 0.24, 0.08]} pos={[0, 2.28, 0.25]} color="#111622" />
        <Box size={[1.05, 0.17, 0.03]} pos={[0, 2.28, 0.2]} color="#7aa4c8" emissive="#2a4a68" emissiveIntensity={0.45} />

        {/* Driver's Chair & Empty Dark Raincoat */}
        <group
          position={[-0.78, 0, -0.45]}
          rotation={[0, driverMode === "spun_empty" ? Math.PI : 0, 0]}
        >
          <Box size={[0.62, 0.48, 0.56]} pos={[0, 0.24, 0]} color="#222a38" />
          <Box size={[0.62, 0.96, 0.14]} pos={[0, 0.92, -0.24]} color="#283244" />
          {driverMode !== "gone" && (
            /* Empty dark hooded raincoat draped over chair */
            <group position={[0, 0.85, -0.08]}>
              <Box size={[0.56, 0.72, 0.24]} pos={[0, 0, 0]} color="#12161f" />
              <Box size={[0.34, 0.34, 0.28]} pos={[0, 0.48, 0.04]} color="#161c28" />
            </group>
          )}
        </group>

        {/* Front Sliding Doors (right front) */}
        <Box
          size={[0.1, 2.15, 0.95]}
          pos={[1.55, 1.08, frontDoorOpen ? -0.95 : -0.15]}
          color="#1e2a3e"
          emissive={frontDoorOpen ? "#52e4ff" : "#000000"}
          emissiveIntensity={0.35}
        />
      </group>

      {/* Rushing Exterior Streetlights & Neon Streaks Outside Windows */}
      {[-12, -4, 4, 12].map((baseZ, idx) => {
        const z = baseZ - scrollDist;
        const streakLen = Math.max(0.5, speedMph * 0.045);
        return (
          <React.Fragment key={idx}>
            <Box
              size={[0.18, 0.24, streakLen]}
              pos={[-4.8, 2.2, z]}
              color={idx % 2 === 0 ? "#ffae42" : "#34f5ff"}
              emissive={idx % 2 === 0 ? "#ff9224" : "#22e0ff"}
              emissiveIntensity={2.0}
            />
            <Box
              size={[0.18, 0.24, streakLen]}
              pos={[4.8, 2.2, z + 3]}
              color={idx % 2 === 0 ? "#ff3b5c" : "#ffd866"}
              emissive={idx % 2 === 0 ? "#ff2244" : "#ffb830"}
              emissiveIntensity={2.0}
            />
          </React.Fragment>
        );
      })}

      {/* Ambient Atmosphere */}
      <RainStreaks count={60} />
      <DustMotes count={22} color={lightColor} />

      {children}
    </group>
  );
};

// ============================================================================
// NATIVE 9:16 VERTICAL MACRO INSERTS (width <= 0.92m, fov 50..54, z >= 2.5)
// ============================================================================

// MACRO 1: Scratched "DON'T SIT" Glass Warning
export const MacroScratchedGlass: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = f / fps;
  const tex = useCanvasTex(
    512,
    640,
    (g) => {
      g.fillStyle = "#081424";
      g.fillRect(0, 0, 512, 640);
      g.strokeStyle = "#2b4264";
      g.lineWidth = 14;
      g.strokeRect(18, 18, 476, 604);
      // Rain streaks
      g.strokeStyle = "rgba(130,210,255,0.22)";
      g.lineWidth = 4;
      for (let i = 0; i < 24; i++) {
        const x = 40 + ((i * 53) % 432);
        const y = 40 + ((i * 79) % 520);
        g.beginPath();
        g.moveTo(x, y);
        g.lineTo(x - 10, y + 70);
        g.stroke();
      }
      // Scratched warning text (stacked vertically for 9:16)
      g.fillStyle = "#f2f7ff";
      g.font = "900 84px Impact, sans-serif";
      g.textAlign = "center";
      g.fillText("DON'T", 256, 265);
      g.fillStyle = "#ff4057";
      g.fillText("SIT HERE", 256, 375);
      g.fillStyle = "rgba(255,255,255,0.55)";
      g.font = "700 30px monospace";
      g.fillText("ROUTE 44 • BACK BENCH", 256, 475);
    },
    []
  );

  return (
    <group>
      <Box size={[0.88, 1.12, 0.08]} pos={[0, 1.25, 0]} color="#162234" />
      <mesh position={[0, 1.25, 0.045]}>
        <planeGeometry args={[0.82, 1.04]} />
        <meshBasicMaterial map={tex} />
      </mesh>
      {/* Passing neon glow behind glass */}
      <Box
        size={[0.3, 0.3, 1.2]}
        pos={[Math.sin(t * 3.5) * 1.6, 1.4, -1.6]}
        color="#34f5ff"
        emissive="#34f5ff"
        emissiveIntensity={1.8}
      />
      <RainStreaks count={55} />
    </group>
  );
};

// MACRO 2: Glowing Red Dashboard Switch Flipping ON
export const MacroRedSwitch: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = f / fps;
  const flipped = t > 0.45;
  const labelTex = useCanvasTex(
    512,
    640,
    (g) => {
      g.fillStyle = "#10141e";
      g.fillRect(0, 0, 512, 640);
      g.strokeStyle = "#ff3044";
      g.lineWidth = 12;
      g.strokeRect(20, 20, 472, 600);
      g.fillStyle = "#ffffff";
      g.font = "900 54px Impact, sans-serif";
      g.textAlign = "center";
      g.fillText("CABIN LOCK", 256, 120);
      g.fillStyle = flipped ? "#ff2a3c" : "#445066";
      g.font = "900 66px Impact, sans-serif";
      g.fillText(flipped ? "ENGAGED" : "STANDBY", 256, 540);
    },
    [flipped]
  );

  return (
    <group>
      <Box size={[0.88, 1.12, 0.14]} pos={[0, 1.25, 0]} color="#161b26" />
      <mesh position={[0, 1.25, 0.075]}>
        <planeGeometry args={[0.82, 1.04]} />
        <meshBasicMaterial map={labelTex} />
      </mesh>
      {/* 3D Red Toggle Lever */}
      <group position={[0, 1.25, 0.12]} rotation={[flipped ? -0.58 : 0.58, 0, 0]}>
        <Box size={[0.24, 0.42, 0.16]} pos={[0, 0.1, 0.08]} color="#ff1e32" emissive="#ff1428" emissiveIntensity={flipped ? 1.8 : 0.5} />
      </group>
      <DustMotes count={20} color="#ff3b4e" />
    </group>
  );
};

// MACRO 3: Glowing Speedometer Climbing to 90 MPH
export const MacroSpeedometer: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = f / fps;
  const mph = Math.min(94, Math.round(62 + t * 18));
  const dialTex = useCanvasTex(
    512,
    640,
    (g) => {
      g.fillStyle = "#080b12";
      g.fillRect(0, 0, 512, 640);
      g.strokeStyle = "#ff2e44";
      g.lineWidth = 14;
      g.strokeRect(18, 18, 476, 604);

      // Circular dial ring
      g.beginPath();
      g.arc(256, 270, 155, Math.PI * 0.8, Math.PI * 2.2);
      g.strokeStyle = "#263248";
      g.lineWidth = 22;
      g.stroke();

      // Red overdrive arc
      g.beginPath();
      g.arc(256, 270, 155, Math.PI * 1.65, Math.PI * 2.2);
      g.strokeStyle = "#ff2438";
      g.lineWidth = 22;
      g.stroke();

      // Big digital readout
      g.fillStyle = "#ff384c";
      g.font = "900 112px Impact, sans-serif";
      g.textAlign = "center";
      g.fillText(`${mph}`, 256, 300);
      g.fillStyle = "#ffffff";
      g.font = "900 44px Impact, sans-serif";
      g.fillText("MPH", 256, 360);

      g.fillStyle = "#ffb830";
      g.font = "900 48px Impact, sans-serif";
      g.fillText("NO BRAKES", 256, 540);
    },
    [mph]
  );

  return (
    <group>
      <Box size={[0.88, 1.12, 0.12]} pos={[0, 1.25, 0]} color="#101520" />
      <mesh position={[0, 1.25, 0.065]}>
        <planeGeometry args={[0.82, 1.04]} />
        <meshBasicMaterial map={dialTex} />
      </mesh>
      <RainStreaks count={55} />
      <DustMotes count={20} color="#ff3b4e" />
    </group>
  );
};

// MACRO 4: Rearview Mirror — Zero Reflection!
export const MacroRearviewMirror: React.FC = () => {
  const tex = useCanvasTex(
    512,
    640,
    (g) => {
      g.fillStyle = "#0a0e18";
      g.fillRect(0, 0, 512, 640);
      g.strokeStyle = "#5a7ea6";
      g.lineWidth = 14;
      g.strokeRect(20, 20, 472, 600);
      // Mirror reflection: red cabin aisle + empty dark coat silhouette
      const grad = g.createLinearGradient(0, 40, 0, 600);
      grad.addColorStop(0, "#240810");
      grad.addColorStop(1, "#0d1626");
      g.fillStyle = grad;
      g.fillRect(36, 36, 440, 568);

      // Empty hooded coat outline with "?" void where face should be
      g.fillStyle = "#05070c";
      g.beginPath();
      g.roundRect(146, 260, 220, 240, 32);
      g.fill();
      g.beginPath();
      g.arc(256, 220, 74, 0, Math.PI * 2);
      g.fill();

      g.fillStyle = "#ff3b4e";
      g.font = "900 50px Impact, sans-serif";
      g.textAlign = "center";
      g.fillText("NO FACE", 256, 120);
      g.fillStyle = "#76dcff";
      g.font = "900 38px Impact, sans-serif";
      g.fillText("EMPTY MIRROR", 256, 560);
    },
    []
  );

  return (
    <group>
      <Box size={[0.88, 1.12, 0.1]} pos={[0, 1.25, 0]} color="#161d2b" />
      <mesh position={[0, 1.25, 0.055]}>
        <planeGeometry args={[0.82, 1.04]} />
        <meshBasicMaterial map={tex} />
      </mesh>
      <DustMotes count={20} color="#ff3b4e" />
    </group>
  );
};

// MACRO 5: Yellow Sticky Note on Center of Steering Wheel (The Big Twist!)
export const MacroStickyNote: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = f / fps;
  const noteTex = useCanvasTex(
    512,
    640,
    (g) => {
      g.fillStyle = "#ffe952";
      g.fillRect(0, 0, 512, 640);
      // Tape strip at top
      g.fillStyle = "rgba(255,255,255,0.58)";
      g.fillRect(160, 14, 192, 52);
      // Dark handwritten marker text (padded safely inside 9:16 margins)
      g.fillStyle = "#161822";
      g.font = "900 54px 'Comic Sans MS', Impact, sans-serif";
      g.textAlign = "center";
      g.fillText("YOUR SHIFT", 256, 175);
      g.fillText("ENDS WHEN", 256, 265);
      g.fillStyle = "#c91428";
      g.fillText("SOMEONE ELSE", 256, 365);
      g.fillStyle = "#161822";
      g.fillText("TAKES THE", 256, 460);
      g.fillText("BACK SEAT.", 256, 545);
    },
    []
  );

  return (
    <group position={[0, 1.25, 0]}>
      {/* Steering wheel rim behind sticky note */}
      <mesh rotation={[0, 0, Math.sin(t * 2.2) * 0.18]} position={[0, 0, -0.18]}>
        <torusGeometry args={[0.62, 0.075, 12, 32]} />
        <meshStandardMaterial color="#181c26" roughness={0.45} />
      </mesh>
      <Box size={[1.15, 0.12, 0.08]} pos={[0, 0, -0.18]} color="#222938" />
      {/* Yellow sticky note */}
      <Box size={[0.84, 1.04, 0.04]} pos={[0, 0, 0]} color="#e6ce3a" />
      <mesh position={[0, 0, 0.025]}>
        <planeGeometry args={[0.8, 1.0]} />
        <meshBasicMaterial map={noteTex} />
      </mesh>
      <DustMotes count={18} color="#ffe952" />
    </group>
  );
};
