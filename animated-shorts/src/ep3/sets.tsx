// Episode 02 (The Tomorrow Vending Machine) — Ultra-Detailed 3D Sets + Real GLB Models + Macro Inserts
import React, { useMemo } from "react";
import * as THREE from "three";
import { interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { Box, Cyl, Ground, House, Lamp, Window } from "../engine/kit";
import { bricks, painted, planks, signTex } from "../engine/tex";
import type { Look } from "../engine/Stage";
import { GltfProp } from "../engine/gltf";
import { Bookshelf, ParkedCar, StreetPuddle, USMailbox, VolumetricLightShaft } from "../engine/detail_kit";
import { DustMotes, RainStreaks, StylizedTree } from "../engine/fx";

// --- Lighting Looks ---
export const basementLook = (mood: "cyan" | "red" | "blackout" = "cyan"): Look => ({
  sky: mood === "blackout" ? "#050a0c" : mood === "red" ? "#1c090e" : "#0e1726",
  fog: mood === "blackout" ? "#060e10" : mood === "red" ? "#240d14" : "#141f34",
  fogNear: 6,
  fogFar: 22,
  sun: {
    pos: [3, 8, 5],
    color: mood === "blackout" ? "#36ff8c" : mood === "red" ? "#ff7a7a" : "#9ed8ff",
    intensity: mood === "blackout" ? 0.55 : 1.15,
    shadow: 10,
  },
  hemi: {
    sky: mood === "blackout" ? "#1e6e44" : mood === "red" ? "#9e3848" : "#5a8ec8",
    ground: "#1d1a34",
    intensity: mood === "blackout" ? 0.42 : 0.68,
  },
  exposure: mood === "blackout" ? 1.12 : 1.26,
  aperture: 0.44,
  ink: 0.72,
  saturation: 1.02,
  warm: mood === "red" ? "#ff5252" : "#58f0b8",
  cool: "#222e64",
});

export const stormStreetLook = (): Look => ({
  sky: "#1c2a44",
  fog: "#253756",
  fogNear: 10,
  fogFar: 42,
  sun: { pos: [-8, 16, 12], color: "#8fb6e8", intensity: 1.0, shadow: 16 },
  hemi: { sky: "#6890c8", ground: "#2a2b4c", intensity: 0.75 },
  exposure: 1.24,
  aperture: 0.36,
  ink: 0.68,
  saturation: 0.96,
  warm: "#ffc468",
  cool: "#324480",
});

export const richBedroomLook = (): Look => ({
  sky: "#1d1a30",
  fog: "#241f38",
  fogNear: 8,
  fogFar: 26,
  sun: { pos: [4, 7, 5], color: "#ffe2b4", intensity: 1.4, shadow: 9 },
  hemi: { sky: "#ffd8b0", ground: "#3c325a", intensity: 0.78 },
  exposure: 1.28,
  aperture: 0.45,
  ink: 0.74,
  saturation: 1.0,
  warm: "#ffc66e",
  cool: "#3e3678",
});

// --- Canvas Textures for Custom Newspapers & Future Metal Note ---
function usePaperTex(variant: "storm" | "lottery" | "vanish") {
  return useMemo(() => {
    const c = document.createElement("canvas");
    c.width = 512; c.height = 680;
    const g = c.getContext("2d")!;
    g.fillStyle = "#f2ead6"; g.fillRect(0, 0, 512, 680);
    g.strokeStyle = "#1c1816"; g.lineWidth = 10; g.strokeRect(14, 14, 484, 652);
    // Masthead
    g.fillStyle = "#1c1816"; g.fillRect(28, 28, 456, 76);
    g.fillStyle = "#f5efe0"; g.font = "900 38px Georgia"; g.textAlign = "center";
    g.fillText("TOMORROW'S TIMES", 256, 80);
    // Date bar
    g.fillStyle = variant === "vanish" ? "#b81c1c" : "#224a7a";
    g.fillRect(28, 114, 456, 36);
    g.fillStyle = "#ffffff"; g.font = "900 22px monospace";
    g.fillText(variant === "vanish" ? "BREAKING NEWS  •  12:00 AM" : "TOMORROW EDITION  •  $1.00", 256, 139);

    g.fillStyle = "#161212"; g.textAlign = "center";
    if (variant === "storm") {
      g.font = "900 46px sans-serif";
      g.fillText("MASSIVE STORM", 256, 212);
      g.fillText("FLOODS STREET!", 256, 264);
      // Graphic rain cloud
      g.fillStyle = "#2b4d78"; g.fillRect(58, 294, 396, 210);
      g.fillStyle = "#a8d4ff";
      for (let i = 0; i < 12; i++) g.fillRect(88 + i * 30, 390 + (i % 2) * 20, 6, 80);
      g.fillStyle = "#d8e6f4";
      g.beginPath(); g.arc(210, 355, 42, 0, Math.PI * 2); g.arc(260, 345, 50, 0, Math.PI * 2); g.arc(312, 358, 38, 0, Math.PI * 2); g.fill();
    } else if (variant === "lottery") {
      g.font = "900 42px sans-serif";
      g.fillText("JACKPOT WINNERS!", 256, 212);
      g.fillStyle = "#1c6b36"; g.fillRect(46, 248, 420, 120);
      g.fillStyle = "#ffe066"; g.font = "900 58px monospace";
      g.fillText("07  19  42  88", 256, 326);
      g.fillStyle = "#161212"; g.font = "700 26px sans-serif";
      g.fillText("PRIZE POOL: $250,000 CASH", 256, 425);
    } else {
      g.fillStyle = "#a81414"; g.font = "900 36px sans-serif";
      g.fillText("LOCAL KID VANISHES", 256, 206);
      g.fillText("IN OWN BASEMENT!", 256, 252);
      // Photo of Midnight Hoodie Kid (blue hoodie + yellow headphones + eyes!)
      g.fillStyle = "#182234"; g.fillRect(76, 276, 360, 250);
      // Blue hoodie silhouette + yellow headphones
      g.fillStyle = "#2658c8"; g.beginPath(); g.roundRect(196, 400, 120, 120, 30); g.fill();
      g.fillStyle = "#fbfaf6"; g.beginPath(); g.arc(256, 352, 54, 0, Math.PI * 2); g.fill();
      g.fillStyle = "#1c1824"; g.beginPath(); g.arc(256, 346, 56, Math.PI, 0); g.fill();
      g.fillStyle = "#161212";
      g.beginPath(); g.arc(236, 364, 6, 0, Math.PI * 2); g.arc(276, 364, 6, 0, Math.PI * 2); g.fill();
      g.fillStyle = "#ffbe2e"; g.beginPath(); g.arc(204, 412, 16, 0, Math.PI * 2); g.arc(308, 412, 16, 0, Math.PI * 2); g.fill();
      g.strokeStyle = "#ffbe2e"; g.lineWidth = 8; g.beginPath(); g.arc(256, 404, 48, 0.2, Math.PI - 0.2); g.stroke();
      g.fillStyle = "#ff4444"; g.font = "900 24px monospace";
      g.fillText("LAST SEEN: 11:59 PM", 256, 564);
    }
    // Article filler bars
    g.fillStyle = "rgba(28,24,22,0.55)";
    for (let i = 0; i < 3; i++) g.fillRect(46, 588 + i * 24, i === 2 ? 260 : 420, 10);
    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    return t;
  }, [variant]);
}

function useMetalNoteTex() {
  return useMemo(() => {
    const c = document.createElement("canvas");
    c.width = 512; c.height = 380;
    const g = c.getContext("2d")!;
    g.fillStyle = "#2a323e"; g.fillRect(0, 0, 512, 380);
    g.strokeStyle = "#8ca4bc"; g.lineWidth = 10; g.strokeRect(14, 14, 484, 352);
    // 4 corner bolts
    g.fillStyle = "#cfd8e4";
    for (const [bx, by] of [[38, 38], [474, 38], [38, 342], [474, 342]]) {
      g.beginPath(); g.arc(bx, by, 12, 0, Math.PI * 2); g.fill();
    }
    g.fillStyle = "#5effa8"; g.font = "900 32px monospace"; g.textAlign = "center";
    g.fillText("FROM: FUTURE YOU", 256, 92);
    g.fillStyle = "#ffffff"; g.font = "800 26px sans-serif";
    g.fillText("This machine isn't predicting", 256, 158);
    g.fillText("your fate — it's WARNING you.", 256, 198);
    g.fillStyle = "#ff5858"; g.font = "900 32px sans-serif";
    g.fillText("DON'T TURN AROUND.", 256, 268);
    g.fillText("LOCK THE DOOR NOW!", 256, 312);
    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    return t;
  }, []);
}

// --- HERO PROP: Retro Glowing Basement Vending Machine ---
export const TomorrowVendingMachine: React.FC<{
  pos?: [number, number, number];
  screenMode?: "cyan" | "red" | "green";
  unplugged?: boolean;
}> = ({ pos = [0, 0, -3.4], screenMode = "cyan", unplugged = false }) => {
  const marquee = useMemo(() => signTex(["TOMORROW'S", "NEWS — $1"], "#0e3b46", "#64ffd4"), []);
  const glowCol = screenMode === "red" ? "#ff2e2e" : screenMode === "green" ? "#32ff88" : "#44e2ff";

  return (
    <group position={pos}>
      {/* Main retro steel body */}
      <Box size={[1.75, 2.75, 1.05]} pos={[0, 1.38, 0]} color="#254252" />
      <Box size={[1.82, 0.16, 1.12]} pos={[0, 2.78, 0]} color="#1b2c38" />
      {/* Glowing Top Marquee */}
      <mesh position={[0, 2.48, 0.54]}>
        <planeGeometry args={[1.55, 0.42]} />
        <meshStandardMaterial map={marquee} emissive="#ffffff" emissiveMap={marquee} emissiveIntensity={screenMode === "red" ? 0.5 : 0.9} />
      </mesh>
      {/* Glass Display Window with Glowing Interior & Stacked Papers */}
      <Box size={[1.05, 1.32, 0.08]} pos={[-0.22, 1.52, 0.50]} color={glowCol} emissive={glowCol} emissiveIntensity={1.6} />
      {[1.15, 1.52, 1.88].map((sy, i) => (
        <Box key={i} size={[0.82, 0.18, 0.12]} pos={[-0.22, sy, 0.54]} color="#efe6d0" />
      ))}
      {/* Right Control Panel: Screen + Coin Slot + Keypad */}
      <Box size={[0.42, 1.32, 0.08]} pos={[0.58, 1.52, 0.52]} color="#18222c" />
      <Box size={[0.32, 0.24, 0.09]} pos={[0.58, 1.98, 0.54]} color={glowCol} emissive={glowCol} emissiveIntensity={2.6} />
      <Box size={[0.10, 0.22, 0.10]} pos={[0.58, 1.58, 0.54]} color="#f5c438" />
      {/* Bottom Newspaper Delivery Chute */}
      <Box size={[1.38, 0.48, 0.12]} pos={[0, 0.42, 0.52]} color="#121a22" />
      {/* Power Cord on Right Side */}
      <Cyl r={0.035} h={1.2} pos={[1.25, unplugged ? 0.18 : 0.45, -0.15]} rot={[0, 0, Math.PI / 2]} color="#14161c" />
      <pointLight position={[0, 1.65, 1.25]} color={glowCol} intensity={screenMode === "green" ? 8.5 : 6.0} distance={9} />
    </group>
  );
};

// --- SET 1: Ultra-Detailed Basement (GLB Table, Barrel, Lantern + Stairs + Door + Volumetric Light!) ---
export const BasementSet: React.FC<{
  screenMode?: "cyan" | "red" | "green";
  unplugged?: boolean;
  blackout?: boolean;
  doorCrack?: number; // 0..1 basement door opening at top of stairs!
  children?: React.ReactNode;
}> = ({ screenMode = "cyan", unplugged = false, blackout = false, doorCrack = 0, children }) => {
  const floorTex = useMemo(() => painted("#3a3f4a", [6, 6]), []);
  const wallTex = useMemo(() => bricks("#484d5e", [6, 4]), []);
  return (
    <group>
      {/* Concrete Floor & Brick Basement Walls */}
      <Box size={[10, 0.2, 12]} pos={[0, -0.1, 0]} map={floorTex} />
      <Box size={[10, 4.8, 0.3]} pos={[0, 2.4, -4.4]} map={wallTex} />
      <Box size={[0.3, 4.8, 12]} pos={[-4.2, 2.4, 0]} map={wallTex} />
      <Box size={[0.3, 4.8, 12]} pos={[4.2, 2.4, 0]} map={wallTex} />
      {/* Exposed Wooden Ceiling Beams & Overhead Pipes */}
      {[-3.0, -0.6, 1.8].map((z, i) => (
        <Box key={i} size={[8.6, 0.24, 0.26]} pos={[0, 4.35, z]} color="#3a281c" />
      ))}
      <Cyl r={0.07} h={8.6} pos={[0, 4.05, -2.0]} rot={[0, 0, Math.PI / 2]} color="#687280" />

      {/* Hero Centerpiece: Tomorrow Vending Machine */}
      <TomorrowVendingMachine pos={[0, 0, -3.55]} screenMode={screenMode} unplugged={unplugged} />

      {/* Stylized Inked Basement Props: Wooden Crates, Barrel & Hanging Work Lamp! */}
      <group position={[-1.95, 0, -3.1]} rotation={[0, 0.25, 0]}>
        <Box size={[0.88, 0.88, 0.88]} pos={[0, 0.44, 0]} color="#6c4728" />
        <Box size={[0.92, 0.12, 0.92]} pos={[0, 0.82, 0]} color="#52341c" />
        <Box size={[0.92, 0.12, 0.92]} pos={[0, 0.08, 0]} color="#52341c" />
        <Box size={[0.58, 0.52, 0.58]} pos={[0.05, 1.14, 0]} rot={[0, -0.35, 0]} color="#7a5230" />
      </group>
      <group position={[2.15, 0, -3.0]}>
        <Cyl r={0.42} h={1.08} pos={[0, 0.54, 0]} color="#5a3822" seg={16} />
        <Cyl r={0.44} h={0.08} pos={[0, 0.86, 0]} color="#2c323c" seg={16} />
        <Cyl r={0.44} h={0.08} pos={[0, 0.22, 0]} color="#2c323c" seg={16} />
      </group>

      {/* Wooden Basement Stairs on Left-Back leading up to Basement Door */}
      {[0, 1, 2, 3, 4, 5].map((st) => (
        <Box key={st} size={[1.6, 0.28, 0.45]} pos={[-3.2, 0.14 + st * 0.32, 0.8 + st * 0.45]} color="#543824" />
      ))}
      {/* Top Basement Door (cracks open in finale!) */}
      <group position={[-3.2, 2.0, 3.6]}>
        <Box size={[1.7, 2.4, 0.14]} pos={[0, 1.2, 0]} rot={[0, doorCrack * 0.75, 0]} color="#4a281c" />
        <Cyl r={0.08} h={0.14} pos={[0.58, 1.08, -0.10]} rot={[Math.PI / 2, 0, 0]} color="#f0c442" />
        {doorCrack > 0.05 && <pointLight position={[0, 1.2, 0.5]} color="#ff3838" intensity={8.0} distance={9} />}
      </group>

      {/* Volumetric Light Shaft & Floating Dust Motes! */}
      {!blackout && (
        <VolumetricLightShaft pos={[-1.4, 2.8, -1.8]} rot={[0.15, 0, -0.45]} width={1.8} length={5.2} color={screenMode === "red" ? "#ff7878" : "#80d8ff"} opacity={0.12} />
      )}
      <DustMotes count={45} center={[0, 2.0, -1.8]} color={screenMode === "red" ? "#ff9898" : "#8cffdc"} />
      {children}
    </group>
  );
};

// --- SET 2: Flooded Suburban US Street (Parked Car, Mailbox, Puddles, Trees, Heavy Rain!) ---
export const FloodedUSStreet: React.FC<{ children?: React.ReactNode }> = ({ children }) => {
  const groundTex = useMemo(() => bricks("#445066", [22, 22]), []);
  return (
    <group>
      <Ground map={groundTex} size={140} />
      <Box size={[40, 0.22, 4.4]} pos={[0, 0.11, -3.5]} color="#7e889a" />
      <House pos={[-4.8, 0.22, -9.2]} w={7.6} h={9.5} d={7.5} brick="#884a38" seed={101} lit={0.7} />
      <House pos={[5.2, 0.22, -9.0]} w={7.2} h={10.2} d={7.5} brick="#48586e" seed={202} lit={0.5} />
      <Lamp pos={[-3.2, 0.22, -2.0]} />
      <Lamp pos={[7.8, 0.22, -2.0]} />
      <StylizedTree pos={[-8.8, 0.22, -3.4]} scale={1.15} />
      <StylizedTree pos={[2.2, 0.22, -4.4]} scale={0.95} />
      {/* High-Detail Street Props from detail_kit.tsx! */}
      <USMailbox pos={[-1.9, 0.22, -2.1]} rotY={0.25} />
      <ParkedCar pos={[3.4, 0.02, -0.4]} rotY={-0.12} color="#2c5c94" headlights={true} />
      <StreetPuddle pos={[-1.2, 0.02, 0.4]} rx={2.2} rz={1.2} />
      <StreetPuddle pos={[2.2, 0.02, 1.4]} rx={1.8} rz={0.95} />
      <StreetPuddle pos={[-3.8, 0.02, 1.0]} rx={1.5} rz={0.9} />
      <RainStreaks count={180} center={[0, 3.8, -1]} />
      {children}
    </group>
  );
};

// --- SET 3: Rich Bedroom (Bookshelf + GLB WoodenTable + Cash Stacks + Light Shaft!) ---
export const RichBedroomSet: React.FC<{ children?: React.ReactNode }> = ({ children }) => {
  const floorTex = useMemo(() => planks("#86603e", [6, 6]), []);
  const wallTex = useMemo(() => painted("#3f5072", [3, 2]), []);
  const cashBanner = useMemo(() => signTex(["JACKPOT!", "+$250,000"], "#1c6b36", "#ffe474"), []);
  return (
    <group>
      <Box size={[8.5, 0.2, 8.5]} pos={[0, -0.1, 0]} map={floorTex} />
      <Box size={[8.5, 4.6, 0.22]} pos={[0, 2.3, -3.4]} map={wallTex} />
      <Box size={[0.22, 4.6, 8.5]} pos={[-3.8, 2.3, 0]} map={wallTex} />
      <Window w={1.6} h={1.8} pos={[-1.6, 2.4, -3.25]} lit={false} />
      <VolumetricLightShaft pos={[-1.1, 1.8, -2.0]} rot={[0.1, 0, -0.5]} width={1.5} length={4.2} color="#ffd892" opacity={0.13} />
      {/* Colorful Packed Bookshelf + High-Detail Wooden Study Desk + Cash Stacks! */}
      <Bookshelf pos={[-2.2, 0, -2.7]} rotY={0.35} />
      {/* Solid 3D Wooden Desk with Drawers & Brass Handles (never floats!) */}
      <group position={[1.1, 0, -2.2]}>
        <Box size={[1.85, 0.12, 0.92]} pos={[0, 0.84, 0]} color="#6b4428" />
        <Box size={[0.12, 0.82, 0.82]} pos={[-0.82, 0.41, 0]} color="#54341e" />
        <Box size={[0.56, 0.82, 0.82]} pos={[0.58, 0.41, 0]} color="#54341e" />
        <Box size={[0.46, 0.22, 0.06]} pos={[0.58, 0.62, 0.41]} color="#784c2e" />
        <Box size={[0.46, 0.22, 0.06]} pos={[0.58, 0.34, 0.41]} color="#784c2e" />
        <Box size={[0.14, 0.04, 0.08]} pos={[0.58, 0.62, 0.45]} color="#f0c848" />
        <Box size={[0.14, 0.04, 0.08]} pos={[0.58, 0.34, 0.45]} color="#f0c848" />
        {/* Warm Brass Desk Lamp */}
        <Cyl r={0.14} h={0.05} pos={[-0.65, 0.92, -0.22]} color="#28303e" />
        <Cyl r={0.03} h={0.42} pos={[-0.65, 1.14, -0.22]} color="#d8ae42" />
        <Cyl r={0.18} h={0.18} pos={[-0.65, 1.38, -0.22]} color="#ffe28a" emissive="#ffd268" emissiveIntensity={1.8} />
      </group>
      {[-0.25, 0.12, 0.48].map((dx, i) => (
        <group key={i} position={[1.1 + dx, 0.95 + i * 0.05, -2.18]} rotation={[0, (i - 1) * 0.22, 0]}>
          <Box size={[0.42, 0.10, 0.22]} pos={[0, 0, 0]} color="#349c48" />
          <Box size={[0.12, 0.105, 0.23]} pos={[0, 0, 0]} color="#f0d45c" />
        </group>
      ))}
      <mesh position={[1.1, 2.55, -3.26]}>
        <planeGeometry args={[1.65, 0.56]} />
        <meshStandardMaterial map={cashBanner} />
      </mesh>
      <pointLight position={[1.2, 2.1, -1.6]} color="#ffd28a" intensity={6.0} distance={9} />
      <DustMotes count={30} center={[0.5, 1.8, -1.8]} />
      {children}
    </group>
  );
};

// --- MACRO 1: Golden $1 Coin Sliding into Glowing Vending Slot ---
export const MacroCoinDrop: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = f / fps;
  const zPos = interpolate(t, [0.15, 0.95], [0.55, -0.32], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <group>
      <Box size={[4.2, 4.8, 0.3]} pos={[0, 1.8, -0.5]} color="#1c2a36" />
      <Box size={[1.1, 1.6, 0.12]} pos={[0, 1.8, -0.32]} color="#283c4c" />
      {/* Glowing Coin Slot */}
      <Box size={[0.16, 0.52, 0.14]} pos={[0, 1.82, -0.26]} color="#080c10" />
      <Box size={[0.38, 0.68, 0.08]} pos={[0, 1.82, -0.29]} color="#52ffd4" emissive="#32f0c0" emissiveIntensity={2.0} />
      {/* Giant Shiny $1 Coin Sliding In! */}
      <Cyl r={0.28} h={0.055} pos={[0, 1.82, zPos]} rot={[0, Math.PI / 2, Math.PI / 2]} color="#ffd244" rough={0.2} />
      <pointLight position={[0, 2.1, 1.4]} color="#78ffe0" intensity={7.5} distance={9} />
    </group>
  );
};

// --- MACRO 2: Front-Page Newspaper Reveal (Storm / Lottery / Vanish!) ---
export const MacroNewspaper: React.FC<{ variant: "storm" | "lottery" | "vanish" }> = ({ variant }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = f / fps;
  const tex = usePaperTex(variant);
  const shake = variant === "vanish" ? Math.sin(t * 42) * 0.025 : Math.sin(t * 2.5) * 0.02;
  return (
    <group>
      <Box size={[8, 8, 0.2]} pos={[0, 2, -1.8]} color={variant === "vanish" ? "#1e0c10" : "#121a28"} />
      <pointLight position={[0.3, 2.4, 2.2]} color={variant === "vanish" ? "#ff9898" : "#fff0d2"} intensity={7.5} distance={10} />
      <group position={[shake, 1.85, 0.1]} rotation={[-0.05, Math.sin(t * 1.4) * 0.08, shake * 0.8]}>
        <mesh castShadow>
          <boxGeometry args={[1.48, 1.96, 0.04]} />
          <meshStandardMaterial map={tex} roughness={0.65} />
        </mesh>
      </group>
    </group>
  );
};

// --- MACRO 3: Power Plug Yanked Out of Wall Outlet with Spark Flash! ---
export const MacroPowerPlug: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = f / fps;
  const yank = interpolate(t, [0.35, 0.72], [0, 0.85], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const sparking = t > 0.35 && t < 0.75;
  return (
    <group>
      <Box size={[6, 6, 0.3]} pos={[0, 1.8, -0.6]} color="#3e4454" />
      {/* Wall Outlet Plate */}
      <Box size={[0.72, 1.05, 0.08]} pos={[0, 1.8, -0.42]} color="#e6e2d8" />
      <Box size={[0.32, 0.28, 0.10]} pos={[0, 1.8, -0.39]} color="#1c1e24" />
      {/* Heavy Black Power Plug being yanked forward! */}
      <group position={[0, 1.8, -0.25 + yank]}>
        <Box size={[0.36, 0.36, 0.34]} pos={[0, 0, 0]} color="#161820" />
        <Box size={[0.04, 0.16, 0.22]} pos={[-0.08, 0, -0.22]} color="#d8dce4" />
        <Box size={[0.04, 0.16, 0.22]} pos={[0.08, 0, -0.22]} color="#d8dce4" />
        <Cyl r={0.055} h={1.2} pos={[0, -0.58, 0.16]} rot={[0.3, 0, 0]} color="#14161c" />
      </group>
      {sparking && <pointLight position={[0, 1.8, -0.15]} color="#4ce4ff" intensity={18.0} distance={8} />}
      <pointLight position={[0.8, 2.4, 1.6]} color="#ffda98" intensity={4.5} distance={9} />
    </group>
  );
};

// --- MACRO 4: Scratched Metal Note from Future You ---
export const MacroMetalNote: React.FC = () => {
  const tex = useMetalNoteTex();
  return (
    <group>
      <Box size={[8, 8, 0.2]} pos={[0, 2, -1.6]} color="#081214" />
      <pointLight position={[0, 2.2, 2.0]} color="#68ffbe" intensity={6.5} distance={9} />
      <mesh position={[0, 1.85, 0.25]} rotation={[-0.04, 0.04, 0]}>
        <boxGeometry args={[1.65, 1.24, 0.06]} />
        <meshStandardMaterial map={tex} emissive="#ffffff" emissiveMap={tex} emissiveIntensity={0.78} roughness={0.4} />
      </mesh>
    </group>
  );
};
