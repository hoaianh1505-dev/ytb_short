// Episode 01 (The $500 Red Door) — 5 Distinct 3D Sets:
// 1. SuburbanStreet (Arthur's Mansion + Hero's House at night/dusk)
// 2. MansionHallway (Wood-paneled corridor + Grandfather Clock 11:55 + The Heavy Red Door & Brass Lock)
// 3. HeroBedroom (Warm desk lamp + $500 cash stack)
// 4. SecurityRoom (Hidden dark room behind the red door with 9 glowing CCTV monitors!)
// 5. PhoneMessage (3D smartphone displaying Arthur's chilling final text)

import React, { useMemo } from "react";
import * as THREE from "three";
import { Box, Cyl, Ground, House, Lamp, Roof, Window } from "../engine/kit";
import { bricks, painted, planks, roofSlate, signTex } from "../engine/tex";
import type { Look } from "../engine/Stage";

// --- Lighting Looks (tuned to @RicksClips3000 blue-violet shadows + warm practicals) ---
export const streetNightLook = (): Look => ({
  sky: "#141d3d",
  fog: "#1b264e",
  fogNear: 12,
  fogFar: 46,
  sun: { pos: [-10, 18, 14], color: "#8ba6e8", intensity: 0.95, shadow: 18 },
  hemi: { sky: "#5670b8", ground: "#2a2248", intensity: 0.72 },
  exposure: 1.25,
  aperture: 0.35,
  ink: 0.65,
  saturation: 0.96,
  warm: "#ffb85c",
  cool: "#38428c",
});

export const hallwayLook = (): Look => ({
  sky: "#161224",
  fog: "#1d162c",
  fogNear: 7,
  fogFar: 26,
  sun: { pos: [2, 8, 6], color: "#ffd8a2", intensity: 1.35, shadow: 10 },
  hemi: { sky: "#a88cd4", ground: "#2c2246", intensity: 0.68 },
  exposure: 1.22,
  aperture: 0.45,
  ink: 0.75,
  saturation: 0.98,
  warm: "#ffae4c",
  cool: "#363070",
});

export const bedroomLook = (): Look => ({
  sky: "#1e1a2e",
  fog: "#241d34",
  fogNear: 8,
  fogFar: 28,
  sun: { pos: [4, 7, 5], color: "#ffe0b2", intensity: 1.45, shadow: 9 },
  hemi: { sky: "#ffd2a6", ground: "#3b3058", intensity: 0.78 },
  exposure: 1.3,
  aperture: 0.48,
  ink: 0.75,
  saturation: 1.0,
  warm: "#ffc470",
  cool: "#403878",
});

export const securityRoomLook = (): Look => ({
  sky: "#091020",
  fog: "#0c162b",
  fogNear: 6,
  fogFar: 22,
  sun: { pos: [0, 6, 4], color: "#7cc8ff", intensity: 1.15, shadow: 9 },
  hemi: { sky: "#4292d8", ground: "#182242", intensity: 0.72 },
  exposure: 1.28,
  aperture: 0.45,
  ink: 0.7,
  saturation: 1.05,
  warm: "#5cd8ff",
  cool: "#1d2c68",
});

// --- Canvas Textures for In-World Storytelling Props ---
function useClockTex(timeText = "11:55") {
  return useMemo(() => {
    const c = document.createElement("canvas");
    c.width = 256; c.height = 256;
    const g = c.getContext("2d")!;
    g.fillStyle = "#f5efe0"; g.beginPath(); g.arc(128, 128, 118, 0, Math.PI * 2); g.fill();
    g.strokeStyle = "#221a14"; g.lineWidth = 10; g.stroke();
    for (let i = 0; i < 12; i++) {
      const a = (i * Math.PI) / 6;
      g.beginPath();
      g.moveTo(128 + Math.cos(a) * 90, 128 + Math.sin(a) * 90);
      g.lineTo(128 + Math.cos(a) * 108, 128 + Math.sin(a) * 108);
      g.lineWidth = i % 3 === 0 ? 7 : 3;
      g.stroke();
    }
    // 11:55 hands!
    g.strokeStyle = "#181414"; g.lineWidth = 9; g.lineCap = "round";
    g.beginPath(); g.moveTo(128, 128); g.lineTo(106, 56); g.stroke();
    g.strokeStyle = "#b82020"; g.lineWidth = 6;
    g.beginPath(); g.moveTo(128, 128); g.lineTo(94, 42); g.stroke();
    g.fillStyle = "#181414"; g.font = "900 28px sans-serif"; g.textAlign = "center";
    g.fillText(timeText, 128, 198);
    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    return t;
  }, [timeText]);
}

function useCctvTex(showNeighborLocking: boolean, label = "CAM 01 - MY FRONT DOOR") {
  return useMemo(() => {
    const c = document.createElement("canvas");
    c.width = 512; c.height = 320;
    const g = c.getContext("2d")!;
    // Dark greenish-blue security camera night vision background
    g.fillStyle = "#0e2230"; g.fillRect(0, 0, 512, 320);
    // Subtle scanlines
    g.fillStyle = "rgba(120,220,255,0.06)";
    for (let y = 0; y < 320; y += 6) g.fillRect(0, y, 512, 2);
    // House porch & front door in CCTV feed
    g.fillStyle = "#223b4e"; g.fillRect(70, 55, 372, 240);
    g.fillStyle = "#3c627a"; g.fillRect(200, 95, 112, 185);
    g.strokeStyle = "#7cd4ff"; g.lineWidth = 4; g.strokeRect(200, 95, 112, 185);
    // Doorknob
    g.fillStyle = "#ffd25a"; g.beginPath(); g.arc(294, 192, 7, 0, Math.PI * 2); g.fill();
    if (showNeighborLocking) {
      // Silhouette of neighbor Arthur in bowler hat + glasses holding brass key outside the door!
      g.fillStyle = "#121a28";
      g.beginPath(); g.ellipse(348, 228, 30, 52, 0, 0, Math.PI * 2); g.fill();
      g.fillStyle = "#eaf6ff"; g.strokeStyle = "#0b121c"; g.lineWidth = 5;
      g.beginPath(); g.arc(348, 148, 28, 0, Math.PI * 2); g.fill(); g.stroke();
      // Bowler hat
      g.fillStyle = "#161a24"; g.beginPath(); g.arc(348, 134, 24, Math.PI, 0); g.fill();
      g.fillRect(318, 130, 60, 8);
      // Creepy smile + eyes looking straight at camera!
      g.fillStyle = "#0b121c";
      g.beginPath(); g.arc(338, 147, 4, 0, Math.PI * 2); g.arc(358, 147, 4, 0, Math.PI * 2); g.fill();
      g.strokeStyle = "#0b121c"; g.lineWidth = 4;
      g.beginPath(); g.arc(348, 154, 12, 0.15, Math.PI - 0.15); g.stroke();
      // Shiny brass key held toward the lock
      g.strokeStyle = "#ffd64a"; g.lineWidth = 6;
      g.beginPath(); g.moveTo(322, 196); g.lineTo(296, 192); g.stroke();
      g.beginPath(); g.arc(328, 196, 8, 0, Math.PI * 2); g.stroke();
    }
    // Red REC dot + timestamp overlay
    g.fillStyle = "#ff3232"; g.beginPath(); g.arc(32, 30, 9, 0, Math.PI * 2); g.fill();
    g.fillStyle = "#ffffff"; g.font = "900 22px monospace"; g.textAlign = "left";
    g.fillText("REC  " + label, 50, 38);
    g.fillStyle = "#8ee8ff"; g.font = "700 18px monospace";
    g.fillText("11:59:42 PM  LIVE", 300, 304);
    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    return t;
  }, [showNeighborLocking, label]);
}

function usePhoneTex() {
  return useMemo(() => {
    const c = document.createElement("canvas");
    c.width = 512; c.height = 860;
    const g = c.getContext("2d")!;
    g.fillStyle = "#0f1422"; g.fillRect(0, 0, 512, 860);
    // Top bar
    g.fillStyle = "#1c2438"; g.fillRect(0, 0, 512, 130);
    g.fillStyle = "#ffffff"; g.font = "900 40px sans-serif"; g.textAlign = "center";
    g.fillText("ARTHUR (NEIGHBOR)", 256, 84);
    // Timestamp
    g.fillStyle = "#8a98b8"; g.font = "700 26px sans-serif";
    g.fillText("11:59 PM", 256, 190);
    // Red-bordered notification bubble
    g.fillStyle = "#26324d";
    g.beginPath(); g.roundRect(36, 230, 440, 340, 34); g.fill();
    g.strokeStyle = "#ff4444"; g.lineWidth = 6; g.stroke();
    g.fillStyle = "#ffffff"; g.font = "900 38px sans-serif"; g.textAlign = "left";
    const lines = [
      "Thanks for locking",
      "yourself in.",
      "",
      "Your next $500 is",
      "under the mat. :)",
    ];
    lines.forEach((ln, i) => g.fillText(ln, 68, 308 + i * 54));
    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    return t;
  }, []);
}

// --- SET 1: Suburban Street (Arthur's Mansion + Hero's House) ---
export const SuburbanStreet: React.FC<{ children?: React.ReactNode }> = ({ children }) => {
  const groundTex = useMemo(() => bricks("#556078", [24, 24]), []);
  return (
    <group>
      <Ground map={groundTex} size={140} />
      {/* Sidewalk curb */}
      <Box size={[40, 0.22, 4.5]} pos={[0, 0.11, -3.6]} color="#8e94a4" />
      {/* Arthur's Dark Grand Mansion on Left */}
      <House pos={[-5.2, 0.22, -9.2]} w={8.5} h={12.5} d={8.0} brick="#48364a" seed={11} lit={0.35} door="#a81c22" />
      {/* Hero's Cozy Brick House on Right */}
      <House pos={[5.4, 0.22, -8.8]} w={6.4} h={8.5} d={7.2} brick="#9c523b" seed={22} lit={0.75} door="#2b5a8c" />
      {/* Distant Neighbor Houses */}
      <House pos={[-14.5, 0.22, -9.8]} w={7.0} h={9.5} d={7.5} brick="#6b564a" seed={33} lit={0.4} />
      <House pos={[14.0, 0.22, -9.6]} w={6.8} h={9.0} d={7.5} brick="#7c463a" seed={44} lit={0.5} />
      {/* Warm Glowing Streetlamps */}
      <Lamp pos={[-1.2, 0.22, -2.0]} />
      <Lamp pos={[7.8, 0.22, -2.0]} />
      <Lamp pos={[-9.5, 0.22, -2.0]} />
      {/* Iron Fence in front of Arthur's Mansion */}
      {[-9, -7.5, -6, -4.5, -3].map((x) => (
        <Cyl key={x} r={0.05} h={1.5} pos={[x, 0.95, -4.2]} color="#1f2430" />
      ))}
      <Box size={[6.6, 0.08, 0.08]} pos={[-6, 1.55, -4.2]} color="#1f2430" />
      {children}
    </group>
  );
};

// --- SET 2: Mansion Hallway + The Heavy Red Door + Grandfather Clock ---
export const MansionHallway: React.FC<{
  doorOpen?: number; // 0 = closed, 1 = wide open
  lockTurned?: number; // 0..1 brass deadbolt angle
  showCashOnTable?: boolean;
  children?: React.ReactNode;
}> = ({ doorOpen = 0, lockTurned = 0, showCashOnTable = true, children }) => {
  const floorTex = useMemo(() => planks("#4a3428", [4, 12]), []);
  const wallTex = useMemo(() => painted("#363d58", [4, 2]), []);
  const clockTex = useClockTex("11:55");
  const signRule = useMemo(() => signTex(["DO NOT OPEN"], "#8f181c", "#ffd88a"), []);

  return (
    <group>
      {/* Floor & Ceiling */}
      <Box size={[5.2, 0.2, 16]} pos={[0, -0.1, 0]} map={floorTex} />
      <Box size={[5.2, 0.2, 16]} pos={[0, 4.4, 0]} color="#25283a" />
      {/* Red runner rug down the center */}
      <Box size={[1.9, 0.04, 13.5]} pos={[0, 0.02, 0.5]} color="#7e1f26" />
      {/* Left & Right Hallway Walls with Wainscoting, Baseboards & Crown Molding */}
      <Box size={[0.25, 4.5, 16]} pos={[-2.6, 2.2, 0]} map={wallTex} />
      <Box size={[0.25, 4.5, 16]} pos={[2.6, 2.2, 0]} map={wallTex} />
      <Box size={[0.34, 1.25, 16]} pos={[-2.52, 0.62, 0]} color="#4e3528" />
      <Box size={[0.34, 1.25, 16]} pos={[2.52, 0.62, 0]} color="#4e3528" />
      <Box size={[0.40, 0.14, 16]} pos={[-2.48, 1.28, 0]} color="#684834" />
      <Box size={[0.40, 0.14, 16]} pos={[2.48, 1.28, 0]} color="#684834" />
      <Box size={[0.40, 0.18, 16]} pos={[-2.48, 4.22, 0]} color="#d8ceb8" />
      <Box size={[0.40, 0.18, 16]} pos={[2.48, 4.22, 0]} color="#d8ceb8" />
      {/* Foreground 3-Plane Depth Archway Columns + Overhead Brass Chandelier (frames the lens!) */}
      <Box size={[0.55, 4.4, 0.55]} pos={[-2.15, 2.2, 1.4]} color="#2a1d18" />
      <Box size={[0.55, 4.4, 0.55]} pos={[2.15, 2.2, 1.4]} color="#2a1d18" />
      <Box size={[5.2, 0.42, 0.58]} pos={[0, 4.05, 1.4]} color="#2a1d18" />
      {/* Hanging Brass Chandelier in upper foreground for vertical depth */}
      <group position={[0, 3.35, -0.4]}>
        <Cyl r={0.03} h={1.1} pos={[0, 0.55, 0]} color="#c99b32" />
        <Cyl r={0.55} r2={0.48} h={0.08} pos={[0, 0, 0]} color="#c99b32" />
        {[-0.45, 0.45, 0].map((cx, ci) => (
          <Cyl key={"ch" + ci} r={0.08} h={0.22} pos={[cx, 0.14, ci === 2 ? -0.42 : 0.25]} color="#fff0c0" emissive="#ffc048" emissiveIntensity={2.8} />
        ))}
      </group>
      {/* Dramatic Spotlight Pool shining onto the Hero & Red Door */}
      <pointLight position={[0, 3.2, -4.2]} color="#ffc872" intensity={7.5} distance={10} />
      <pointLight position={[0, 2.8, -0.4]} color="#ffb85a" intensity={5.0} distance={8} />
      {/* Floor Carpet Gold Trim Borders (Strong Vanishing-Point Leading Lines!) */}
      <Box size={[0.09, 0.045, 13.5]} pos={[-0.96, 0.025, 0.5]} color="#d8a83c" />
      <Box size={[0.09, 0.045, 13.5]} pos={[0.96, 0.025, 0.5]} color="#d8a83c" />
      {/* Framed Vintage Wall Portraits along Hallway */}
      {[-3.4, -0.4].map((z, idx) => (
        <group key={"art" + idx} position={[2.44, 2.35, z]} rotation={[0, -Math.PI / 2, 0]}>
          <Box size={[0.92, 1.18, 0.08]} pos={[0, 0, 0]} color="#c49a3a" />
          <Box size={[0.76, 1.02, 0.10]} pos={[0, 0, 0.01]} color={idx === 0 ? "#28364c" : "#3c2838"} />
        </group>
      ))}
      {/* Potted Plant in Corner for Rich Interior Detail */}
      <group position={[-1.95, 0, -4.45]}>
        <Cyl r={0.22} r2={0.28} h={0.45} pos={[0, 0.22, 0]} color="#8a4a32" />
        <Cyl r={0.34} r2={0.08} h={0.78} pos={[0, 0.78, 0]} color="#2d6e42" seg={7} />
        <Cyl r={0.28} r2={0.05} h={0.55} pos={[0.12, 0.98, 0.05]} rot={[0.2, 0, -0.3]} color="#388550" seg={7} />
      </group>
      {/* Back Wall surrounding the Red Door */}
      <Box size={[1.7, 4.5, 0.3]} pos={[-1.75, 2.2, -5.2]} map={wallTex} />
      <Box size={[1.7, 4.5, 0.3]} pos={[1.75, 2.2, -5.2]} map={wallTex} />
      <Box size={[2.0, 1.4, 0.3]} pos={[0, 3.75, -5.2]} map={wallTex} />

      {/* Warm Wall Sconces along hallway */}
      {[-3.0, 0.6, 4.0].map((z) => (
        <React.Fragment key={z}>
          <Box size={[0.18, 0.36, 0.18]} pos={[-2.38, 2.65, z]} color="#ffd280" emissive="#ffaa38" emissiveIntensity={2.0} />
          <Box size={[0.18, 0.36, 0.18]} pos={[2.38, 2.65, z]} color="#ffd280" emissive="#ffaa38" emissiveIntensity={2.0} />
        </React.Fragment>
      ))}
      <pointLight position={[0, 3.4, -3.5]} color="#ffbe68" intensity={4.5} distance={10} />
      <pointLight position={[0, 3.4, 1.5]} color="#ffbe68" intensity={3.8} distance={10} />

      {/* Grandfather Clock on Left Wall showing 11:55 */}
      <group position={[-2.1, 0, -2.4]} rotation={[0, Math.PI / 2, 0]}>
        <Box size={[0.85, 2.65, 0.45]} pos={[0, 1.32, 0]} color="#4c2c1c" />
        <mesh position={[0, 2.05, 0.24]}>
          <planeGeometry args={[0.62, 0.62]} />
          <meshStandardMaterial map={clockTex} roughness={0.6} />
        </mesh>
      </group>

      {/* Side Table on Right with $500 Cash Stack */}
      <group position={[2.0, 0, -1.5]}>
        <Box size={[0.75, 0.92, 1.25]} pos={[0, 0.46, 0]} color="#543624" />
        {showCashOnTable && (
          <group position={[0, 0.96, 0]}>
            <Box size={[0.38, 0.08, 0.22]} pos={[0, 0, 0]} color="#3a9a4e" />
            <Box size={[0.12, 0.085, 0.23]} pos={[0, 0, 0]} color="#e6c858" />
          </group>
        )}
      </group>

      {/* Door Frame around the Red Door */}
      <Box size={[0.18, 3.1, 0.36]} pos={[-0.95, 1.55, -5.18]} color="#e6dcc6" />
      <Box size={[0.18, 3.1, 0.36]} pos={[0.95, 1.55, -5.18]} color="#e6dcc6" />
      <Box size={[2.08, 0.2, 0.36]} pos={[0, 3.1, -5.18]} color="#e6dcc6" />

      {/* THE HEAVY RED DOOR (hinged on left at x=-0.86, z=-5.18) */}
      <group position={[-0.86, 0, -5.18]} rotation={[0, -doorOpen * 1.35, 0]}>
        <Box size={[1.72, 3.0, 0.14]} pos={[0.86, 1.5, 0]} color="#b81c22" />
        {/* Recessed door panels */}
        <Box size={[1.28, 1.05, 0.18]} pos={[0.86, 2.2, 0]} color="#94141a" />
        <Box size={[1.28, 1.05, 0.18]} pos={[0.86, 0.85, 0]} color="#94141a" />
        {/* Warning Plaque on Door */}
        <mesh position={[0.86, 2.22, 0.10]}>
          <planeGeometry args={[1.05, 0.32]} />
          <meshStandardMaterial map={signRule} />
        </mesh>
        {/* Heavy Brass Deadbolt & Handle */}
        <group position={[1.48, 1.38, 0.11]}>
          <Cyl r={0.11} h={0.05} pos={[0, 0, 0]} rot={[Math.PI / 2, 0, 0]} color="#e5b83b" />
          <group rotation={[0, 0, lockTurned * Math.PI * 0.5]}>
            <Box size={[0.24, 0.07, 0.08]} pos={[0, 0, 0.04]} color="#ffd454" />
          </group>
          <Cyl r={0.06} h={0.14} pos={[0, -0.24, 0.06]} rot={[Math.PI / 2, 0, 0]} color="#e5b83b" />
        </group>
      </group>

      {/* Dark glowing cyan hint behind the door when opened */}
      {doorOpen > 0.05 && (
        <group position={[0, 0, -7.2]}>
          <Box size={[4.5, 4.2, 0.2]} pos={[0, 2.1, -1.5]} color="#0a1628" />
          <pointLight position={[0, 2.0, 0.2]} color="#4ac8ff" intensity={6.0} distance={8} />
        </group>
      )}
      {children}
    </group>
  );
};

// --- SET 3: Hero's Bedroom (Counting $500 Cash Stack!) ---
export const HeroBedroom: React.FC<{ children?: React.ReactNode }> = ({ children }) => {
  const floorTex = useMemo(() => planks("#886240", [6, 6]), []);
  const wallTex = useMemo(() => painted("#485b7c", [3, 2]), []);
  const cashSign = useMemo(() => signTex(["$500 / NIGHT"], "#216e38", "#e8ffda"), []);
  return (
    <group>
      <Box size={[8, 0.2, 8]} pos={[0, -0.1, 0]} map={floorTex} />
      <Box size={[8, 4.5, 0.2]} pos={[0, 2.2, -3.2]} map={wallTex} />
      <Box size={[0.2, 4.5, 8]} pos={[-3.6, 2.2, 0]} map={wallTex} />
      <Window w={1.6} h={1.8} pos={[-1.4, 2.3, -3.05]} lit={false} />
      {/* Desk + Lamp + Big Stack of Green Cash */}
      <Box size={[2.2, 0.95, 1.0]} pos={[0.8, 0.47, -2.2]} color="#68442a" />
      <Cyl r={0.16} r2={0.28} h={0.35} pos={[1.55, 1.38, -2.3]} color="#ffd478" emissive="#ffbe4a" emissiveIntensity={2.2} />
      <Cyl r={0.04} h={0.42} pos={[1.55, 1.12, -2.3]} color="#323846" />
      <pointLight position={[1.55, 1.7, -1.9]} color="#ffcf82" intensity={5.0} distance={9} />
      {/* Cash bundles */}
      {[-0.25, 0.0, 0.25].map((dx, i) => (
        <group key={i} position={[0.6 + dx, 1.0 + i * 0.04, -2.1]} rotation={[0, (i - 1) * 0.25, 0]}>
          <Box size={[0.42, 0.09, 0.22]} pos={[0, 0, 0]} color="#349c48" />
          <Box size={[0.12, 0.095, 0.23]} pos={[0, 0, 0]} color="#f0d45c" />
        </group>
      ))}
      <mesh position={[0.85, 2.45, -3.06]}>
        <planeGeometry args={[1.65, 0.52]} />
        <meshStandardMaterial map={cashSign} />
      </mesh>
      {children}
    </group>
  );
};

// --- SET 4: Hidden Security Monitor Room (PLOT TWIST!) ---
export const SecurityRoom: React.FC<{ showArthur?: boolean; children?: React.ReactNode }> = ({ showArthur = true, children }) => {
  const floorTex = useMemo(() => planks("#222836", [5, 5]), []);
  const mainCctv = useCctvTex(showArthur, "CAM 01 - MY FRONT DOOR");
  const sideCctv1 = useCctvTex(false, "CAM 02 - BEDROOM");
  const sideCctv2 = useCctvTex(false, "CAM 03 - BACKYARD");

  return (
    <group>
      <Box size={[9, 0.2, 9]} pos={[0, -0.1, 0]} map={floorTex} />
      <Box size={[9, 4.8, 0.25]} pos={[0, 2.4, -3.6]} color="#141a28" />
      <Box size={[0.25, 4.8, 9]} pos={[-3.8, 2.4, 0]} color="#161d2e" />
      <Box size={[0.25, 4.8, 9]} pos={[3.8, 2.4, 0]} color="#161d2e" />
      {/* Control console desk */}
      <Box size={[5.4, 0.95, 1.1]} pos={[0, 0.47, -2.5]} color="#202838" />
      {/* Center Giant CCTV Monitor */}
      <group position={[0, 2.15, -3.2]}>
        <Box size={[2.75, 1.78, 0.18]} pos={[0, 0, -0.06]} color="#121620" />
        <mesh position={[0, 0, 0.05]}>
          <planeGeometry args={[2.55, 1.58]} />
          <meshStandardMaterial map={mainCctv} emissive="#ffffff" emissiveMap={mainCctv} emissiveIntensity={0.85} />
        </mesh>
      </group>
      {/* Left & Right Side Monitors */}
      <group position={[-2.25, 2.05, -2.75]} rotation={[0, 0.38, 0]}>
        <Box size={[1.55, 1.05, 0.14]} pos={[0, 0, -0.05]} color="#121620" />
        <mesh position={[0, 0, 0.04]}>
          <planeGeometry args={[1.4, 0.9]} />
          <meshStandardMaterial map={sideCctv1} emissive="#ffffff" emissiveMap={sideCctv1} emissiveIntensity={0.65} />
        </mesh>
      </group>
      <group position={[2.25, 2.05, -2.75]} rotation={[0, -0.38, 0]}>
        <Box size={[1.55, 1.05, 0.14]} pos={[0, 0, -0.05]} color="#121620" />
        <mesh position={[0, 0, 0.04]}>
          <planeGeometry args={[1.4, 0.9]} />
          <meshStandardMaterial map={sideCctv2} emissive="#ffffff" emissiveMap={sideCctv2} emissiveIntensity={0.65} />
        </mesh>
      </group>
      <pointLight position={[0, 2.2, -1.6]} color="#52c4ff" intensity={6.5} distance={10} />
      {children}
    </group>
  );
};

// --- SET 5: Buzzing Smartphone Final Twist ---
export const PhoneTwistView: React.FC = () => {
  const phoneTex = usePhoneTex();
  return (
    <group>
      <SecurityRoom showArthur={true} />
      {/* Large 3D Smartphone held up right in front of the camera */}
      <group position={[0, 1.75, 0.65]} rotation={[-0.08, 0.04, 0]}>
        <Box size={[1.18, 1.98, 0.10]} pos={[0, 0, -0.04]} color="#161a24" />
        <mesh position={[0, 0, 0.02]}>
          <planeGeometry args={[1.06, 1.80]} />
          <meshStandardMaterial map={phoneTex} emissive="#ffffff" emissiveMap={phoneTex} emissiveIntensity={0.95} />
        </mesh>
      </group>
    </group>
  );
};
