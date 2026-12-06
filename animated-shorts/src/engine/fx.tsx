// High-Detail VFX, Atmosphere & Macro Hero 3D Props Kit (Rain, Dust Motes, $100 Bills, Ornate Brass Key, Ticking Clock, Deadbolt)
import React, { useMemo } from "react";
import * as THREE from "three";
import { interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { Box, Cyl } from "./kit";
import { LAYER_FX, V3 } from "./Stage";

// --- 1. Animated Diagonal Rain Streaks (just like @segmentzero!) ---
export const RainStreaks: React.FC<{ count?: number; center?: V3; area?: V3 }> = ({
  count = 140,
  center = [0, 3, 0],
  area = [16, 10, 14],
}) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = f / fps;
  const drops = useMemo(() => {
    const arr: { x: number; y: number; z: number; sp: number; len: number }[] = [];
    for (let i = 0; i < count; i++) {
      const s = (n: number) => {
        const v = Math.sin(i * 127.1 + n * 311.7) * 43758.5453;
        return v - Math.floor(v);
      };
      arr.push({
        x: (s(1) - 0.5) * area[0],
        y: s(2) * area[1],
        z: (s(3) - 0.5) * area[2],
        sp: 9 + s(4) * 5,
        len: 0.38 + s(5) * 0.28,
      });
    }
    return arr;
  }, [count, area[0], area[1], area[2]]);

  return (
    <group position={center}>
      {drops.map((d, i) => {
        const y = ((d.y - t * d.sp) % area[1] + area[1]) % area[1] - area[1] * 0.4;
        const x = d.x - (area[1] - y) * 0.14;
        return (
          <mesh key={i} position={[x, y, d.z]} rotation={[0, 0, -0.14]} layers={LAYER_FX}>
            <boxGeometry args={[0.018, d.len, 0.018]} />
            <meshBasicMaterial color="#b8dcff" transparent opacity={0.42} />
          </mesh>
        );
      })}
    </group>
  );
};

// --- 2. Floating Warm Dust Motes drifting through indoor light beams ---
export const DustMotes: React.FC<{ count?: number; center?: V3; area?: V3; color?: string }> = ({
  count = 45,
  center = [0, 2.0, -2.5],
  area = [4.2, 3.2, 7.0],
  color = "#ffe4a8",
}) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = f / fps;
  const pts = useMemo(() => {
    const arr: { x: number; y: number; z: number; ph: number; r: number }[] = [];
    for (let i = 0; i < count; i++) {
      const s = (n: number) => {
        const v = Math.sin(i * 91.7 + n * 213.3) * 19384.23;
        return v - Math.floor(v);
      };
      arr.push({
        x: (s(1) - 0.5) * area[0],
        y: (s(2) - 0.5) * area[1],
        z: (s(3) - 0.5) * area[2],
        ph: s(4) * 6.28,
        r: 0.016 + s(5) * 0.016,
      });
    }
    return arr;
  }, [count, area[0], area[1], area[2]]);

  return (
    <group position={center}>
      {pts.map((p, i) => (
        <mesh
          key={i}
          position={[p.x + Math.sin(t * 0.9 + p.ph) * 0.14, p.y + Math.cos(t * 0.7 + p.ph) * 0.12, p.z]}
          layers={LAYER_FX}
        >
          <sphereGeometry args={[p.r, 6, 6]} />
          <meshBasicMaterial color={color} transparent opacity={0.62} />
        </mesh>
      ))}
    </group>
  );
};

// --- 3. Stylized 3D Outdoor Tree ---
export const StylizedTree: React.FC<{ pos: V3; scale?: number }> = ({ pos, scale = 1 }) => (
  <group position={pos} scale={[scale, scale, scale]}>
    <Cyl r={0.22} r2={0.14} h={1.8} pos={[0, 0.9, 0]} color="#4e3424" seg={10} />
    <Cyl r={1.25} r2={0.18} h={1.8} pos={[0, 2.3, 0]} color="#1f4d36" seg={8} />
    <Cyl r={0.98} r2={0.12} h={1.6} pos={[0, 3.3, 0]} color="#286244" seg={8} />
    <Cyl r={0.65} r2={0.05} h={1.3} pos={[0, 4.1, 0]} color="#327852" seg={8} />
  </group>
);

// --- 4. Crisp Canvas-Painted $100 Bill Texture ---
function useDollarTex() {
  return useMemo(() => {
    const c = document.createElement("canvas");
    c.width = 512; c.height = 240;
    const g = c.getContext("2d")!;
    g.fillStyle = "#cde4be"; g.fillRect(0, 0, 512, 240);
    g.strokeStyle = "#265c32"; g.lineWidth = 14; g.strokeRect(14, 14, 484, 212);
    g.lineWidth = 4; g.strokeRect(28, 28, 456, 184);
    // Center portrait medallion
    g.fillStyle = "#a8cfa0"; g.beginPath(); g.ellipse(256, 120, 62, 74, 0, 0, Math.PI * 2); g.fill();
    g.strokeStyle = "#265c32"; g.lineWidth = 6; g.stroke();
    g.fillStyle = "#1c4a26"; g.font = "900 72px Georgia"; g.textAlign = "center";
    g.fillText("$100", 256, 144);
    g.font = "900 34px sans-serif";
    g.fillText("100", 72, 72); g.fillText("100", 440, 72);
    g.fillText("100", 72, 196); g.fillText("100", 440, 196);
    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    return t;
  }, []);
}

// --- 5. MACRO HERO INSERT: Rotating $500 Cash Fan + Heavy Ornate Brass Key! ---
export const MacroCashAndKey: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = f / fps;
  const billTex = useDollarTex();
  return (
    <group>
      {/* Velvet dark table backdrop */}
      <Box size={[10, 0.2, 10]} pos={[0, -0.1, 0]} color="#1a1624" />
      <Box size={[10, 6, 0.2]} pos={[0, 2.8, -3.0]} color="#161426" />
      <pointLight position={[0.5, 2.8, 1.8]} color="#ffda8e" intensity={8.0} distance={10} />
      <pointLight position={[-2.0, 2.0, 0.5]} color="#68a8ff" intensity={3.5} distance={9} />
      <DustMotes count={35} center={[0, 1.2, 0]} area={[3.5, 2.5, 3.0]} />

      {/* 5 Crisp $100 Bills fanned out dynamically! */}
      <group position={[0, 0.75, -0.2]} rotation={[0.25, Math.sin(t * 1.6) * 0.22, 0]}>
        {[-2, -1, 0, 1, 2].map((idx) => (
          <group key={idx} position={[idx * 0.14, Math.abs(idx) * -0.02, idx * 0.04]} rotation={[0, 0, -idx * 0.14]}>
            <mesh castShadow receiveShadow>
              <boxGeometry args={[1.38, 0.64, 0.024]} />
              <meshStandardMaterial map={billTex} roughness={0.6} />
            </mesh>
          </group>
        ))}
      </group>

      {/* Giant Heavy Ornate 3D Brass Key floating & turning in foreground! */}
      <group position={[0.05, 1.68, 0.25]} rotation={[0.2, t * 1.4, -0.18]}>
        {/* Key bow (ornate ring) */}
        <mesh position={[-0.68, 0, 0]} castShadow>
          <torusGeometry args={[0.26, 0.065, 14, 28]} />
          <meshStandardMaterial color="#f5c642" metalness={0.85} roughness={0.22} />
        </mesh>
        {/* Collar */}
        <Cyl r={0.11} h={0.14} pos={[-0.36, 0, 0]} rot={[0, 0, Math.PI / 2]} color="#e5b02c" rough={0.25} />
        {/* Shaft */}
        <Cyl r={0.058} h={1.25} pos={[0.22, 0, 0]} rot={[0, 0, Math.PI / 2]} color="#f5c642" rough={0.22} />
        {/* Double notched key teeth */}
        <Box size={[0.10, 0.30, 0.06]} pos={[0.56, -0.16, 0]} color="#f5c642" rough={0.22} />
        <Box size={[0.09, 0.22, 0.06]} pos={[0.72, -0.12, 0]} color="#f5c642" rough={0.22} />
      </group>
    </group>
  );
};

// --- 6. MACRO CLOCK TICK: Grandfather Clock snapping 11:54 -> 11:55! ---
export const MacroClockTick: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = f / fps;
  // Crisp mechanical snap from 11:54 to 11:55 at t=0.65s!
  const tickProg = interpolate(t, [0.55, 0.72], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const minAngle = -((54 + tickProg) / 60) * Math.PI * 2;
  return (
    <group>
      <Box size={[6, 6, 0.3]} pos={[0, 2, -1.6]} color="#221c30" />
      <pointLight position={[0.4, 2.6, 1.5]} color="#ffcf80" intensity={7.5} distance={10} />
      {/* Ornate wooden clock housing */}
      <Box size={[1.85, 3.6, 0.65]} pos={[0, 1.7, -0.8]} color="#4a2b1c" />
      <Box size={[2.08, 0.22, 0.78]} pos={[0, 3.5, -0.8]} color="#3a2014" />
      {/* Brass clock bezel */}
      <mesh position={[0, 2.35, -0.45]}>
        <torusGeometry args={[0.72, 0.07, 16, 36]} />
        <meshStandardMaterial color="#e8b838" metalness={0.85} roughness={0.25} />
      </mesh>
      {/* Cream dial */}
      <Cyl r={0.68} h={0.05} pos={[0, 2.35, -0.46]} rot={[Math.PI / 2, 0, 0]} color="#f7f0df" />
      {/* 12 hour markers */}
      {Array.from({ length: 12 }).map((_, i) => {
        const a = (i * Math.PI) / 6;
        return (
          <Box
            key={i}
            size={[i % 3 === 0 ? 0.05 : 0.028, i % 3 === 0 ? 0.14 : 0.08, 0.03]}
            pos={[Math.sin(a) * 0.56, 2.35 + Math.cos(a) * 0.56, -0.42]}
            rot={[0, 0, -a]}
            color="#1c1614"
          />
        );
      })}
      {/* Hour hand (pointing near 12) */}
      <group position={[0, 2.35, -0.40]} rotation={[0, 0, 0.14]}>
        <Box size={[0.055, 0.36, 0.03]} pos={[0, 0.15, 0]} color="#181414" />
      </group>
      {/* Red glowing minute hand snapping 11:54 -> 11:55! */}
      <group position={[0, 2.35, -0.38]} rotation={[0, 0, minAngle]}>
        <Box size={[0.042, 0.54, 0.03]} pos={[0, 0.24, 0]} color="#d82020" emissive="#ff2a2a" emissiveIntensity={1.6} />
      </group>
      <Cyl r={0.06} h={0.06} pos={[0, 2.35, -0.36]} rot={[Math.PI / 2, 0, 0]} color="#e8b838" />
    </group>
  );
};

// --- 7. MACRO DEADBOLT & SHUDDERING RED DOOR ---
export const MacroDeadboltLock: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = f / fps;
  const turn = interpolate(t, [0.3, 0.85], [0, Math.PI * 0.5], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const shake = t > 1.0 ? Math.sin(t * 58) * 0.045 : 0;
  return (
    <group position={[shake, shake * 0.5, 0]}>
      <pointLight position={[0.4, 2.2, 2.0]} color="#ffbf6a" intensity={7.0} distance={10} />
      <pointLight position={[-1.2, 1.5, 1.4]} color="#ff3838" intensity={t > 1.0 ? 5.5 : 1.0} distance={8} />
      {/* Heavy Red Door surface */}
      <Box size={[4.5, 5.5, 0.25]} pos={[0, 1.8, -0.5]} color="#b41a20" />
      <Box size={[2.8, 2.0, 0.32]} pos={[-0.7, 2.8, -0.5]} color="#8e1218" />
      {/* Brass backplate + 4 screws */}
      <Box size={[0.78, 1.45, 0.08]} pos={[0.25, 1.75, -0.34]} color="#dfae34" rough={0.28} />
      {[[-0.28, 0.58], [0.28, 0.58], [-0.28, -0.58], [0.28, -0.58]].map(([dx, dy], i) => (
        <Cyl key={i} r={0.038} h={0.05} pos={[0.25 + dx, 1.75 + dy, -0.29]} rot={[Math.PI / 2, 0, 0]} color="#7a5814" />
      ))}
      {/* Turning Deadbolt Thumb-turn */}
      <group position={[0.25, 2.05, -0.26]} rotation={[0, 0, turn]}>
        <Cyl r={0.20} h={0.10} pos={[0, 0, 0]} rot={[Math.PI / 2, 0, 0]} color="#f5c642" rough={0.22} />
        <Box size={[0.48, 0.11, 0.14]} pos={[0, 0, 0.06]} color="#ffe066" rough={0.22} />
      </group>
      {/* Heavy Brass Door Handle */}
      <Cyl r={0.14} h={0.24} pos={[0.25, 1.42, -0.22]} rot={[Math.PI / 2, 0, 0]} color="#f5c642" rough={0.22} />
      {/* Glowing Scratch Marks appearing when the door shudders! */}
      {t > 1.0 && (
        <group position={[-0.65, 1.85, -0.32]} rotation={[0, 0, -0.22]}>
          {[-0.18, 0, 0.18].map((sx, i) => (
            <Box key={i} size={[0.045, 1.15 - Math.abs(i - 1) * 0.18, 0.03]} pos={[sx, 0, 0]} color="#ffdfba" emissive="#ff9c54" emissiveIntensity={1.6} />
          ))}
        </group>
      )}
    </group>
  );
};
