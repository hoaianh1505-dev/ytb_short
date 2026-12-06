// Animated 3D Atmospheric Environment Kit for Midnight Hoodie US Shorts
// Features: Flickering NeonSign ("OPEN 24/7", "GAS", "FLOOR 13"), Swirling GroundMist,
// Sweeping FlashlightCone, and Rotating Red/Blue Police SirenLight!

import React, { useMemo } from "react";
import * as THREE from "three";
import { useCurrentFrame, useVideoConfig } from "remotion";
import { Box } from "./kit";
import { LAYER_FX, V3 } from "./Stage";

// --- 1. Flickering 3D Glowing Neon Sign ---
export const NeonSign: React.FC<{
  text: string;
  pos: V3;
  rotY?: number;
  color?: string;
  bg?: string;
  size?: [number, number];
  flicker?: boolean;
}> = ({ text, pos, rotY = 0, color = "#ff3864", bg = "#140812", size = [2.4, 0.75], flicker = true }) => {
  const f = useCurrentFrame();
  // Realistic deterministic electrical neon buzz flicker
  const buzz = flicker && (f % 47 === 0 || f % 47 === 2 || f % 83 === 0) ? 0.25 : 1.0;

  const tex = useMemo(() => {
    const c = document.createElement("canvas");
    c.width = 512; c.height = 160;
    const g = c.getContext("2d")!;
    g.fillStyle = bg; g.fillRect(0, 0, 512, 160);
    g.strokeStyle = color; g.lineWidth = 10; g.strokeRect(12, 12, 488, 136);
    g.shadowColor = color; g.shadowBlur = 24;
    g.fillStyle = "#ffffff"; g.font = "900 72px sans-serif"; g.textAlign = "center"; g.textBaseline = "middle";
    g.fillText(text, 256, 84);
    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    return t;
  }, [text, color, bg]);

  return (
    <group position={pos} rotation={[0, rotY, 0]}>
      <Box size={[size[0] + 0.14, size[1] + 0.14, 0.16]} pos={[0, 0, -0.09]} color="#161822" />
      <mesh position={[0, 0, 0.01]}>
        <planeGeometry args={size} />
        <meshStandardMaterial map={tex} emissive="#ffffff" emissiveMap={tex} emissiveIntensity={1.6 * buzz} />
      </mesh>
      <pointLight position={[0, 0, 0.7]} color={color} intensity={5.5 * buzz} distance={9} />
    </group>
  );
};

// --- 2. Slow-Drifting Translucent Midnight Ground Mist ---
export const GroundMist: React.FC<{
  y?: number;
  color?: string;
  opacity?: number;
}> = ({ y = 0.28, color = "#6c92c8", opacity = 0.14 }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = f / fps;
  return (
    <group layers={LAYER_FX}>
      {[0, 1, 2].map((i) => (
        <mesh
          key={i}
          position={[Math.sin(t * 0.4 + i * 2.1) * 1.4, y + i * 0.18, -2.5 + i * 1.4]}
          rotation={[-Math.PI / 2, 0, 0]}
          layers={LAYER_FX}
        >
          <planeGeometry args={[18, 10]} />
          <meshBasicMaterial color={color} transparent opacity={opacity * (1 - i * 0.22)} depthWrite={false} />
        </mesh>
      ))}
    </group>
  );
};

// --- 3. Sweeping Volumetric Flashlight Cone ---
export const FlashlightCone: React.FC<{
  pos: V3;
  sweepSpeed?: number;
  color?: string;
}> = ({ pos, sweepSpeed = 1.6, color = "#fff0a8" }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = f / fps;
  const yaw = Math.sin(t * sweepSpeed) * 0.42;
  return (
    <group position={pos} rotation={[0, yaw, 0]}>
      <mesh position={[0, 0, -2.4]} rotation={[Math.PI / 2, 0, 0]} layers={LAYER_FX}>
        <coneGeometry args={[1.35, 4.8, 18, 1, true]} />
        <meshBasicMaterial color={color} transparent opacity={0.18} side={THREE.DoubleSide} depthWrite={false} blending={THREE.AdditiveBlending} />
      </mesh>
      <pointLight position={[0, 0, -2.6]} color={color} intensity={5.0} distance={8} />
    </group>
  );
};

// --- 4. Rotating Red & Blue Police / Security Emergency Beacon ---
export const SirenLight: React.FC<{ pos: V3 }> = ({ pos }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = f / fps;
  const isRed = Math.sin(t * 14) > 0;
  return (
    <group position={pos}>
      <pointLight position={[-0.6, 0, 0]} color="#ff2424" intensity={isRed ? 12 : 0.8} distance={14} />
      <pointLight position={[0.6, 0, 0]} color="#2868ff" intensity={isRed ? 0.8 : 12} distance={14} />
    </group>
  );
};
