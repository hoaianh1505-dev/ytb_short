// EPISODE 02 — FINAL 34-CUT ULTRA-DETAIL EDITION ("The Tomorrow Vending Machine")
// Features: Signature "Midnight Hoodie Kid" Mascot (thick limbs/sneakers/yellow headphones),
// Real Poly Haven .gltf 3D Models (<GltfProp /> Barrel, WoodenTable, Lantern),
// Volumetric Light Shafts, Street Puddles, Parked Car, US Mailbox, Bookshelf, Comic Badges (!/?),
// 34 rapid cuts (~1.8-2.0s/cut), Whip-Slide & Cross-Dissolve transitions, 5 Custom Macro 3D Inserts!

import React from "react";
import { AbsoluteFill, Audio, Sequence, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Stage } from "../engine/Stage";
import type { CamKeys, Look } from "../engine/Stage";
import { Captions } from "../engine/Captions";
import { Toon } from "../engine/Toon";
import { MacroCashAndKey } from "../engine/fx";
import { ComicBadge } from "../engine/detail_kit";
import { C } from "../ep2/cast";
import {
  BasementSet,
  FloodedUSStreet,
  RichBedroomSet,
  MacroCoinDrop,
  MacroNewspaper,
  MacroPowerPlug,
  MacroMetalNote,
  basementLook,
  stormStreetLook,
  richBedroomLook,
} from "./sets";
import timing from "../../episodes/ep3/timing.json";

export const TAIL = 0.8;
export const ep3TotalFrames = (fps: number) => Math.ceil((timing.total + TAIL) * fps);

const baseCyan = basementLook("cyan");
const baseRed = basementLook("red");
const baseBlackout = basementLook("blackout");
const streetStorm = stormStreetLook();
const bedroomRich = richBedroomLook();
const macroCyan: Look = { ...baseCyan, fog: "#0b1422", fogNear: 4, fogFar: 16, exposure: 1.32, aperture: 0.52 };
const macroRed: Look = { ...baseRed, fog: "#1a080c", fogNear: 4, fogFar: 16, exposure: 1.32, aperture: 0.52 };
const macroGreen: Look = { ...baseBlackout, fog: "#061012", fogNear: 4, fogFar: 16, exposure: 1.32, aperture: 0.50 };

const useT = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  return f / fps;
};

const B = (fn: (t: number) => React.ReactNode): React.FC => () => {
  const t = useT();
  return <>{fn(t)}</>;
};

// Smooth 5-frame Whip-Slide or Cross-Dissolve Transition Wrapper
const CutWrap: React.FC<{ mode: "none" | "dissolve" | "whipL" | "whipR"; children: React.ReactNode }> = ({ mode, children }) => {
  const f = useCurrentFrame();
  if (mode === "none") return <AbsoluteFill>{children}</AbsoluteFill>;
  const opacity = interpolate(f, [0, 5], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const tx =
    mode === "whipL"
      ? interpolate(f, [0, 6], [130, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })
      : mode === "whipR"
      ? interpolate(f, [0, 6], [-130, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })
      : 0;
  return (
    <AbsoluteFill style={{ opacity, transform: tx ? `translateX(${tx}px)` : undefined }}>
      {children}
    </AbsoluteFill>
  );
};

type BeatDef = {
  split?: number;
  mode: "none" | "dissolve" | "whipL" | "whipR";
  look: Look;
  focus: number;
  cam: CamKeys;
  Body: React.FC;
};

// Map all 15 voiceover lines to 34 rapid visual beats (~1.8-2.0s/cut!)
export const SHOT_BEATS: Record<number, BeatDef[]> = {
  // Line 1: "I found a dusty vending machine in my basement that sells tomorrow's newspaper for $1." (3 cuts)
  1: [
    {
      split: 0.38,
      mode: "none",
      look: baseCyan,
      focus: 4.4,
      cam: { from: [2.2, 2.05, 1.8], to: [0.8, 1.75, 0.45], lookFrom: [-0.2, 1.48, -3.2], lookTo: [0.0, 1.52, -3.4], fov: 54 },
      Body: B(() => (
        <BasementSet screenMode="cyan">
          <Toon spec={C.hero} pose={{ armL: "hips", eyes: "wide", mouth: "o", look: -1, talk: true }} pos={[1.15, 0, -1.9]} seed={1} />
          <ComicBadge pos={[1.15, 2.55, -1.9]} symbol="?" color="#2684ff" />
        </BasementSet>
      )),
    },
    {
      split: 0.32,
      mode: "whipL",
      look: { ...baseCyan, aperture: 0.54 },
      focus: 2.3,
      cam: { from: [-0.25, 1.65, -0.2], to: [0.2, 1.62, -0.6], lookFrom: [1.15, 1.52, -1.9], fov: 44 },
      Body: B(() => (
        <BasementSet screenMode="cyan">
          <Toon spec={C.hero} pose={{ armR: "point", eyes: "wide", mouth: "o", talk: true, look: -1 }} pos={[1.15, 0, -1.9]} seed={2} />
        </BasementSet>
      )),
    },
    {
      split: 0.30,
      mode: "dissolve",
      look: baseCyan,
      focus: 3.1,
      cam: { from: [-0.55, 1.9, -0.35], to: [0.0, 1.85, -1.2], lookFrom: [0.0, 1.75, -3.55], fov: 48 },
      Body: B(() => <BasementSet screenMode="cyan" />),
    },
  ],

  // Line 2: "At first I thought it was a prank, until I dropped a coin in and it predicted a massive rainstorm." (3 cuts)
  2: [
    {
      split: 0.30,
      mode: "whipR",
      look: baseCyan,
      focus: 2.6,
      cam: { from: [-0.35, 1.65, -0.15], to: [0.1, 1.68, -0.45], lookFrom: [0.85, 1.52, -2.0], fov: 46 },
      Body: B(() => (
        <BasementSet screenMode="cyan">
          <Toon spec={C.hero} pose={{ armL: "shrug", armR: "shrug", eyes: "half", mouth: "smile", talk: true, look: -1 }} pos={[0.85, 0, -2.0]} seed={3} />
        </BasementSet>
      )),
    },
    {
      split: 0.34,
      mode: "whipL",
      look: macroCyan,
      focus: 2.0,
      cam: { from: [0.45, 1.95, 1.75], to: [-0.1, 1.85, 1.25], lookFrom: [0, 1.82, -0.25], fov: 44 },
      Body: B(() => <MacroCoinDrop />),
    },
    {
      split: 0.36,
      mode: "dissolve",
      look: macroCyan,
      focus: 3.1,
      cam: { from: [-0.25, 1.92, 3.65], to: [0.05, 1.86, 3.15], lookFrom: [0, 1.85, 0.1], fov: 46 },
      Body: B(() => <MacroNewspaper variant="storm" />),
    },
  ],

  // Line 3: "The next morning, that exact storm flooded my entire street right on schedule." (2 cuts)
  3: [
    {
      split: 0.58,
      mode: "whipR",
      look: streetStorm,
      focus: 5.5,
      cam: { from: [-3.4, 2.25, 4.4], to: [-0.8, 1.85, 2.6], lookFrom: [0.5, 1.35, -2.5], fov: 56 },
      Body: B(() => (
        <FloodedUSStreet>
          <Toon spec={C.hero} pose={{ armL: "up", eyes: "wide", mouth: "o", look: 1, talk: true }} pos={[-0.4, 0.22, -2.1]} seed={4} />
          <ComicBadge pos={[-0.4, 2.65, -2.1]} symbol="!" color="#ff3838" />
        </FloodedUSStreet>
      )),
    },
    {
      split: 0.42,
      mode: "dissolve",
      look: { ...streetStorm, aperture: 0.50 },
      focus: 2.5,
      cam: { from: [1.1, 1.65, 0.3], to: [0.6, 1.62, -0.2], lookFrom: [-0.4, 1.55, -2.1], fov: 44 },
      Body: B(() => (
        <FloodedUSStreet>
          <Toon spec={C.hero} pose={{ armL: "up", armR: "up", eyes: "wide", mouth: "o", shiver: true, look: 1 }} pos={[-0.4, 0.22, -2.1]} seed={4} />
        </FloodedUSStreet>
      )),
    },
  ],

  // Line 4: "So the next night, I copied the winning lottery numbers straight off page one." (2 cuts)
  4: [
    {
      split: 0.56,
      mode: "whipL",
      look: macroCyan,
      focus: 3.1,
      cam: { from: [0.25, 1.9, 3.65], to: [-0.05, 1.86, 3.15], lookFrom: [0, 1.85, 0.1], fov: 46 },
      Body: B(() => <MacroNewspaper variant="lottery" />),
    },
    {
      split: 0.44,
      mode: "dissolve",
      look: baseCyan,
      focus: 2.6,
      cam: { from: [-0.6, 1.68, 0.1], to: [-0.15, 1.65, -0.35], lookFrom: [0.85, 1.52, -2.0], fov: 46 },
      Body: B(() => (
        <BasementSet screenMode="cyan">
          <Toon spec={C.hero} pose={{ armR: "up", prop: "coin", eyes: "happy", mouth: "grin", talk: true, look: -1 }} pos={[0.85, 0, -2.0]} seed={5} />
        </BasementSet>
      )),
    },
  ],

  // Line 5: "By Friday, my bedroom desk was covered in stacks of cash, and I felt unstoppable." (3 cuts)
  5: [
    {
      split: 0.38,
      mode: "whipR",
      look: bedroomRich,
      focus: 3.4,
      cam: { from: [-1.7, 1.9, 1.8], to: [-0.6, 1.72, 0.85], lookFrom: [0.4, 1.38, -1.9], fov: 52 },
      Body: B(() => (
        <RichBedroomSet>
          <Toon spec={C.hero} pose={{ armL: "up", armR: "up", prop: "coin", eyes: "happy", mouth: "grin", talk: true }} pos={[-0.25, 0, -1.45]} seed={6} />
        </RichBedroomSet>
      )),
    },
    {
      split: 0.32,
      mode: "whipL",
      look: { ...bedroomRich, fogNear: 4, fogFar: 16, aperture: 0.52 },
      focus: 2.2,
      cam: { from: [-0.45, 1.55, 2.6], to: [0.3, 1.42, 2.05], lookFrom: [0, 1.15, 0.0], fov: 42 },
      Body: B(() => <MacroCashAndKey />),
    },
    {
      split: 0.30,
      mode: "dissolve",
      look: { ...bedroomRich, aperture: 0.55 },
      focus: 2.1,
      cam: { from: [0.8, 1.68, 0.4], to: [0.4, 1.65, -0.05], lookFrom: [-0.25, 1.55, -1.45], fov: 42 },
      Body: B(() => (
        <RichBedroomSet>
          <Toon spec={C.hero} pose={{ armL: "hips", armR: "wave", eyes: "happy", mouth: "grin", talk: true }} pos={[-0.25, 0, -1.45]} seed={6} />
        </RichBedroomSet>
      )),
    },
  ],

  // Line 6: "Every midnight, I walked down the stairs, dropped in one dollar, and cheated the future." (3 cuts)
  6: [
    {
      split: 0.38,
      mode: "whipR",
      look: baseCyan,
      focus: 4.0,
      cam: { from: [1.8, 2.1, 1.5], to: [0.6, 1.75, 0.4], lookFrom: [-1.4, 1.35, -0.8], lookTo: [0.2, 1.45, -2.6], fov: 54 },
      Body: B(() => (
        <BasementSet screenMode="cyan">
          <Toon spec={C.hero} pose={{ armR: "hold", prop: "coin", eyes: "happy", mouth: "smile" }} pos={[0, 0, 0]} path={{ from: [-1.9, 0.1, 0.8], to: [0.6, 0, -2.0], start: 0, end: 2.0 }} seed={7} />
        </BasementSet>
      )),
    },
    {
      split: 0.32,
      mode: "whipL",
      look: macroCyan,
      focus: 2.0,
      cam: { from: [-0.4, 1.9, 1.7], to: [0.1, 1.82, 1.2], lookFrom: [0, 1.82, -0.25], fov: 44 },
      Body: B(() => <MacroCoinDrop />),
    },
    {
      split: 0.30,
      mode: "dissolve",
      look: baseCyan,
      focus: 3.0,
      cam: { from: [-1.1, 1.35, 0.2], to: [-0.5, 1.5, -0.5], lookFrom: [0.4, 1.55, -2.6], fov: 48 },
      Body: B(() => (
        <BasementSet screenMode="cyan">
          <Toon spec={C.hero} pose={{ armL: "hips", armR: "up", prop: "coin", eyes: "happy", mouth: "grin", talk: true }} pos={[0.85, 0, -2.0]} seed={7} />
        </BasementSet>
      )),
    },
  ],

  // Line 7: "You see, on day ten, the screen flickered red and printed a paper all on its own." (2 cuts — RED ALARM SHIFT!)
  7: [
    {
      split: 0.54,
      mode: "whipL",
      look: baseRed,
      focus: 3.8,
      cam: { from: [2.0, 1.9, 1.4], to: [0.85, 1.72, 0.2], lookFrom: [0.0, 1.55, -3.2], fov: 52 },
      Body: B(() => (
        <BasementSet screenMode="red">
          <Toon spec={C.hero} pose={{ armL: "up", armR: "up", eyes: "wide", mouth: "o", shiver: true, look: -1 }} pos={[1.15, 0, -1.9]} seed={8} />
          <ComicBadge pos={[1.15, 2.55, -1.9]} symbol="!" color="#ff2424" />
        </BasementSet>
      )),
    },
    {
      split: 0.46,
      mode: "dissolve",
      look: baseRed,
      focus: 2.6,
      cam: { from: [-0.5, 1.4, -0.5], to: [0.0, 1.15, -1.35], lookFrom: [0.0, 1.15, -3.55], fov: 48 },
      Body: B(() => <BasementSet screenMode="red" />),
    },
  ],

  // Line 8: "My heart stopped at the giant headline: Local kid vanishes in his basement at midnight." (2 cuts)
  8: [
    {
      split: 0.60,
      mode: "whipR",
      look: macroRed,
      focus: 3.1,
      cam: { from: [-0.18, 1.92, 3.65], to: [0.0, 1.88, 3.10], lookFrom: [0, 1.86, 0.1], fov: 46 },
      Body: B(() => <MacroNewspaper variant="vanish" />),
    },
    {
      split: 0.40,
      mode: "dissolve",
      look: { ...baseRed, aperture: 0.58 },
      focus: 2.0,
      cam: { from: [-0.1, 1.65, -0.25], to: [0.25, 1.62, -0.65], lookFrom: [1.05, 1.55, -1.95], fov: 40 },
      Body: B(() => (
        <BasementSet screenMode="red">
          <Toon spec={C.hero} pose={{ armL: "up", eyes: "wide", mouth: "wavy", shiver: true, talk: true, look: -1 }} pos={[1.05, 0, -1.95]} seed={9} />
        </BasementSet>
      )),
    },
  ],

  // Line 9: "Right under it was a photo of my blue hoodie and yellow headphones." (2 cuts)
  9: [
    {
      split: 0.55,
      mode: "whipL",
      look: macroRed,
      focus: 2.6,
      cam: { from: [0.12, 1.72, 2.85], to: [0.0, 1.68, 2.40], lookFrom: [0, 1.68, 0.1], fov: 44 },
      Body: B(() => <MacroNewspaper variant="vanish" />),
    },
    {
      split: 0.45,
      mode: "dissolve",
      look: { ...baseRed, aperture: 0.56 },
      focus: 2.1,
      cam: { from: [-0.2, 1.62, -0.15], to: [0.15, 1.6, -0.55], lookFrom: [1.05, 1.52, -1.95], fov: 42 },
      Body: B(() => (
        <BasementSet screenMode="red">
          <Toon spec={C.hero} pose={{ armR: "point", armL: "up", eyes: "wide", mouth: "o", shiver: true, look: -1 }} pos={[1.05, 0, -1.95]} seed={10} />
          <ComicBadge pos={[1.05, 2.55, -1.95]} symbol="!" color="#ffbe2e" />
        </BasementSet>
      )),
    },
  ],

  // Line 10: "I dropped the paper and yanked the heavy power cord straight out of the wall." (2 cuts)
  10: [
    {
      split: 0.46,
      mode: "whipR",
      look: baseRed,
      focus: 3.1,
      cam: { from: [-0.9, 1.65, 0.25], to: [0.2, 1.5, -0.6], lookFrom: [1.1, 1.35, -2.9], fov: 50 },
      Body: B(() => (
        <BasementSet screenMode="red">
          <Toon spec={C.hero} pose={{ armR: "point", eyes: "angry", mouth: "o", look: 1 }} pos={[0, 0, 0]} path={{ from: [0.5, 0, -2.0], to: [1.35, 0, -3.0], start: 0, end: 1.5 }} seed={11} />
        </BasementSet>
      )),
    },
    {
      split: 0.54,
      mode: "whipL",
      look: macroRed,
      focus: 1.9,
      cam: { from: [0.45, 1.85, 1.75], to: [-0.15, 1.82, 1.25], lookFrom: [0, 1.8, -0.25], fov: 44 },
      Body: B(() => <MacroPowerPlug />),
    },
  ],

  // Line 11: "The basement went pitch black, except the machine's screen stayed glowing bright green." (2 cuts — BLACKOUT + NEON GREEN!)
  11: [
    {
      split: 0.56,
      mode: "dissolve",
      look: baseBlackout,
      focus: 3.8,
      cam: { from: [1.7, 1.85, 1.25], to: [0.6, 1.75, 0.1], lookFrom: [0.0, 1.58, -3.55], fov: 52 },
      Body: B(() => (
        <BasementSet screenMode="green" unplugged={true} blackout={true}>
          <Toon spec={C.hero} pose={{ armL: "up", eyes: "wide", mouth: "o", shiver: true, look: -1 }} pos={[1.15, 0, -2.1]} seed={12} />
        </BasementSet>
      )),
    },
    {
      split: 0.44,
      mode: "dissolve",
      look: { ...baseBlackout, aperture: 0.56 },
      focus: 2.0,
      cam: { from: [-0.15, 1.65, -0.35], to: [0.2, 1.62, -0.75], lookFrom: [1.15, 1.55, -2.1], fov: 40 },
      Body: B(() => (
        <BasementSet screenMode="green" unplugged={true} blackout={true}>
          <Toon spec={C.hero} pose={{ eyes: "wide", mouth: "wavy", shiver: true, talk: true, look: -1 }} pos={[1.15, 0, -2.1]} seed={12} />
        </BasementSet>
      )),
    },
  ],

  // Line 12: "Then I saw a scratched metal note bolted inside the coin slot." (2 cuts)
  12: [
    {
      split: 0.48,
      mode: "whipR",
      look: baseBlackout,
      focus: 2.4,
      cam: { from: [-0.6, 1.68, -0.45], to: [0.1, 1.62, -1.2], lookFrom: [0.55, 1.58, -3.2], fov: 46 },
      Body: B(() => (
        <BasementSet screenMode="green" unplugged={true} blackout={true}>
          <Toon spec={C.hero} pose={{ armR: "point", eyes: "wide", mouth: "o", look: -1 }} pos={[1.1, 0, -2.5]} seed={13} />
          <ComicBadge pos={[1.1, 2.55, -2.5]} symbol="?" color="#32ff88" />
        </BasementSet>
      )),
    },
    {
      split: 0.52,
      mode: "dissolve",
      look: macroGreen,
      focus: 3.1,
      cam: { from: [0.2, 1.88, 3.65], to: [0.0, 1.85, 3.20], lookFrom: [0, 1.85, 0.25], fov: 46 },
      Body: B(() => <MacroMetalNote />),
    },
  ],

  // Line 13: "It read: From Future You — this machine isn't predicting your fate, it's warning you." (2 cuts)
  13: [
    {
      split: 0.60,
      mode: "dissolve",
      look: macroGreen,
      focus: 2.9,
      cam: { from: [-0.15, 1.88, 3.35], to: [0.05, 1.85, 2.95], lookFrom: [0, 1.85, 0.25], fov: 44 },
      Body: B(() => <MacroMetalNote />),
    },
    {
      split: 0.40,
      mode: "whipL",
      look: { ...baseBlackout, aperture: 0.56 },
      focus: 2.0,
      cam: { from: [-0.1, 1.65, -0.4], to: [0.25, 1.62, -0.8], lookFrom: [1.1, 1.55, -2.3], fov: 40 },
      Body: B(() => (
        <BasementSet screenMode="green" unplugged={true} blackout={true}>
          <Toon spec={C.hero} pose={{ armL: "up", armR: "up", eyes: "wide", mouth: "o", shiver: true, look: -1 }} pos={[1.1, 0, -2.3]} seed={14} />
          <ComicBadge pos={[1.1, 2.55, -2.3]} symbol="!" color="#ff2e2e" />
        </BasementSet>
      )),
    },
  ],

  // Line 14: "Don't turn around, someone just unlocked the basement door." (2 cuts)
  14: [
    {
      split: 0.50,
      mode: "whipR",
      look: macroGreen,
      focus: 2.8,
      cam: { from: [0.0, 1.72, 3.15], to: [0.0, 1.66, 2.82], lookFrom: [0, 1.66, 0.25], fov: 44 },
      Body: B(() => <MacroMetalNote />),
    },
    {
      split: 0.50,
      mode: "dissolve",
      look: { ...baseBlackout, aperture: 0.56 },
      focus: 2.1,
      cam: { from: [0.2, 1.65, -0.5], to: [-0.1, 1.65, -0.8], lookFrom: [1.0, 1.55, -2.3], fov: 42 },
      Body: B(() => (
        <BasementSet screenMode="green" unplugged={true} blackout={true} doorCrack={0.08}>
          <Toon spec={C.hero} pose={{ eyes: "wide", mouth: "wavy", shiver: true, look: 1, talk: true }} pos={[1.0, 0, -2.3]} seed={15} />
        </BasementSet>
      )),
    },
  ],

  // Line 15: "And right behind me at the top of the stairs, the doorknob slowly started to turn." (2 CHILLING FINALE CUTS!)
  15: [
    {
      split: 0.62,
      mode: "whipL",
      look: baseBlackout,
      focus: 4.5,
      cam: { from: [-0.4, 1.35, -1.6], to: [-1.4, 1.85, -0.2], lookFrom: [-3.2, 2.9, 3.6], fov: 50 },
      Body: B((t) => {
        const crack = interpolate(t, [0.15, 2.1], [0.05, 0.92], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
        return <BasementSet screenMode="green" unplugged={true} blackout={true} doorCrack={crack} />;
      }),
    },
    {
      split: 0.38,
      mode: "dissolve",
      look: { ...baseRed, exposure: 1.05, aperture: 0.60 },
      focus: 1.8,
      cam: { from: [0.35, 1.62, -0.75], to: [0.15, 1.60, -1.05], lookFrom: [0.95, 1.55, -2.3], fov: 38 },
      Body: B(() => (
        <BasementSet screenMode="green" unplugged={true} blackout={true} doorCrack={0.95}>
          <Toon spec={C.hero} pose={{ armL: "up", armR: "up", eyes: "wide", mouth: "o", shiver: true, look: 1 }} pos={[0.95, 0, -2.3]} seed={16} />
          <ComicBadge pos={[0.95, 2.55, -2.3]} symbol="!" color="#ff2424" />
        </BasementSet>
      )),
    },
  ],
};

export const ep3ShotSpans = (fps: number) =>
  timing.shots.map((s, i) => {
    const a = i === 0 ? 0 : Math.round(s.start * fps);
    const b = i + 1 < timing.shots.length ? Math.round(timing.shots[i + 1].start * fps) : ep3TotalFrames(fps);
    return { id: s.id, from: a, dur: b - a };
  });

export const Ep3Episode: React.FC<{ captions?: boolean; music?: boolean }> = ({ captions = true, music = true }) => {
  const { fps } = useVideoConfig();
  const words = timing.shots.flatMap((s) => s.words);

  // Expand all 15 voiceover spans into 34 rapid-fire camera beats!
  const sequences: { key: string; from: number; dur: number; beat: BeatDef }[] = [];
  for (const span of ep3ShotSpans(fps)) {
    const beats = SHOT_BEATS[span.id] ?? [];
    let cursor = span.from;
    beats.forEach((beat, idx) => {
      const isLast = idx === beats.length - 1;
      const d = isLast ? span.from + span.dur - cursor : Math.max(15, Math.round(span.dur * (beat.split ?? 1 / beats.length)));
      sequences.push({ key: `${span.id}-${idx}`, from: cursor, dur: d, beat });
      cursor += d;
    });
  }

  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      {sequences.map((seq) => (
        <Sequence key={seq.key} from={seq.from} durationInFrames={seq.dur} name={"beat-" + seq.key}>
          <CutWrap mode={seq.beat.mode}>
            <Stage look={seq.beat.look} cam={seq.beat.cam} dur={seq.dur} focus={seq.beat.focus}>
              <seq.beat.Body />
            </Stage>
          </CutWrap>
        </Sequence>
      ))}
      {captions ? <Captions words={words} /> : null}
      <Audio src={staticFile(music ? "ep3/mix.mp3" : "ep3/voice.mp3")} />
    </AbsoluteFill>
  );
};

// Preview any specific (shot, beat) still with npx remotion still src/index.ts Ep3Shot
export const Ep3ShotStill: React.FC<{ shot?: number; beat?: number }> = ({ shot = 1, beat = 0 }) => {
  const list = SHOT_BEATS[shot] ?? SHOT_BEATS[1];
  const b = list[Math.min(beat, list.length - 1)];
  return (
    <Stage look={b.look} cam={b.cam} dur={60} focus={b.focus}>
      <b.Body />
    </Stage>
  );
};
