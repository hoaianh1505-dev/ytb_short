// EPISODE 01 — FINAL 34-CUT RAPID-FIRE HIGH-DETAIL EDITION ("The $500 Red Door")
// Features: Thick-Limb "Midnight Hoodie Kid" Mascot, 34 rapid cuts (~2.0s/cut),
// Whip-Slide & Cross-Dissolve transitions, Rain Streaks, Dust Motes, Macro 3D Props,
// Deep 3-Plane Hallway, CCTV Reveal & Buzzing Smartphone Plot Twist!

import React from "react";
import { AbsoluteFill, Audio, Sequence, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Stage } from "../engine/Stage";
import type { CamKeys, Look } from "../engine/Stage";
import { Captions } from "../engine/Captions";
import { Toon } from "../engine/Toon";
import {
  DustMotes,
  MacroCashAndKey,
  MacroClockTick,
  MacroDeadboltLock,
  RainStreaks,
  StylizedTree,
} from "../engine/fx";
import {
  SuburbanStreet,
  MansionHallway,
  HeroBedroom,
  SecurityRoom,
  PhoneTwistView,
  streetNightLook,
  hallwayLook,
  bedroomLook,
  securityRoomLook,
} from "./sets";
import { C } from "./cast";
import { SHOTS } from "./shots";
import timing from "../../episodes/ep2/timing.json";

export const TAIL = 0.8;
export const ep2TotalFrames = (fps: number) => Math.ceil((timing.total + TAIL) * fps);

const street = streetNightLook();
const hall = hallwayLook();
const bed = bedroomLook();
const sec = securityRoomLook();
const macroWarm: Look = { ...hall, fog: "#161224", fogNear: 5, fogFar: 18, exposure: 1.32, aperture: 0.55 };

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
  split?: number; // fraction of the parent shot duration (sum to 1.0)
  mode: "none" | "dissolve" | "whipL" | "whipR";
  look: Look;
  focus: number;
  cam: CamKeys;
  Body: React.FC;
};

// Map each of the 16 voiceover lines to 2–3 rapid visual beats (34 cuts total, ~2.0s/cut!)
const SHOT_BEATS: Record<number, BeatDef[]> = {
  // Line 1 (6.12s -> 3 cuts of ~2.0s): Rainy Street -> Macro $500 & Key -> Red Door Flash!
  1: [
    {
      split: 0.36,
      mode: "none",
      look: street,
      focus: 5.5,
      cam: { from: [2.4, 2.5, 4.8], to: [-0.2, 1.75, 2.1], lookFrom: [-2.6, 1.55, -2.5], lookTo: [-2.5, 1.45, -2.5], fov: 54 },
      Body: B(() => (
        <SuburbanStreet>
          <StylizedTree pos={[-8.2, 0.22, -3.5]} scale={1.1} />
          <StylizedTree pos={[2.2, 0.22, -4.5]} scale={0.95} />
          <RainStreaks count={140} center={[-1, 3.5, -1]} />
          <Toon spec={C.arthur} pose={{ armR: "point", prop: "coin", eyes: "half", mouth: "smile", look: 1, talk: true }} pos={[-3.3, 0.22, -2.5]} seed={1} />
          <Toon spec={C.hero} pose={{ armL: "hold", eyes: "wide", mouth: "grin", look: -1 }} pos={[-1.7, 0.22, -2.3]} seed={2} />
        </SuburbanStreet>
      )),
    },
    {
      split: 0.32,
      mode: "whipL",
      look: macroWarm,
      focus: 2.4,
      cam: { from: [-0.55, 1.6, 2.85], to: [0.35, 1.45, 2.25], lookFrom: [0, 1.2, 0.0], fov: 44 },
      Body: B(() => <MacroCashAndKey />),
    },
    {
      split: 0.32,
      mode: "whipR",
      look: hall,
      focus: 4.5,
      cam: { from: [0.25, 2.0, 2.8], to: [0.0, 1.65, 0.3], lookFrom: [0, 1.55, -5.1], fov: 56 },
      Body: B(() => (
        <MansionHallway doorOpen={0} lockTurned={0}>
          <DustMotes count={45} center={[0, 2.0, -2.2]} />
        </MansionHallway>
      )),
    },
  ],

  // Line 2 (6.83s -> 3 cuts): Arthur strict warning -> Macro Clock 11:55 -> Tight Hero reaction
  2: [
    {
      split: 0.34,
      mode: "dissolve",
      look: hall,
      focus: 3.2,
      cam: { from: [0.95, 1.65, 1.4], to: [0.45, 1.68, 0.5], lookFrom: [-0.35, 1.55, -2.5], fov: 48 },
      Body: B(() => (
        <MansionHallway doorOpen={0} lockTurned={0}>
          <DustMotes count={40} center={[0, 2.0, -2.2]} />
          <Toon spec={C.arthur} pose={{ armR: "point", eyes: "angry", mouth: "flat", talk: true, look: 1 }} pos={[-0.7, 0, -2.6]} seed={1} />
          <Toon spec={C.hero} pose={{ armL: "hips", eyes: "dot", mouth: "flat", look: -1 }} pos={[0.65, 0, -2.3]} seed={2} />
        </MansionHallway>
      )),
    },
    {
      split: 0.33,
      mode: "whipL",
      look: macroWarm,
      focus: 2.3,
      cam: { from: [0.45, 2.4, 2.1], to: [-0.15, 2.35, 1.45], lookFrom: [0, 2.35, -0.45], fov: 42 },
      Body: B(() => <MacroClockTick />),
    },
    {
      split: 0.33,
      mode: "dissolve",
      look: { ...hall, aperture: 0.58 },
      focus: 2.0,
      cam: { from: [-0.3, 1.65, -0.2], to: [0.05, 1.62, -0.6], lookFrom: [0.65, 1.58, -2.3], fov: 42 },
      Body: B(() => (
        <MansionHallway doorOpen={0} lockTurned={0}>
          <Toon spec={C.arthur} pose={{ armR: "point", eyes: "angry", mouth: "flat", look: 1 }} pos={[-0.7, 0, -2.6]} seed={1} />
          <Toon spec={C.hero} pose={{ armL: "shrug", eyes: "half", mouth: "smile", talk: true, look: -1 }} pos={[0.65, 0, -2.3]} seed={2} />
        </MansionHallway>
      )),
    },
  ],

  // Line 3 (2.76s -> 2 cuts): Bedroom happy hero -> Cash close-up!
  3: [
    {
      split: 0.58,
      mode: "whipR",
      look: bed,
      focus: 3.1,
      cam: { from: [-1.4, 1.85, 1.5], to: [-0.7, 1.72, 0.7], lookFrom: [0.5, 1.4, -1.5], fov: 50 },
      Body: B(() => (
        <HeroBedroom>
          <DustMotes count={30} center={[0.4, 1.6, -1.5]} />
          <Toon spec={C.hero} pose={{ armR: "up", prop: "coin", armL: "hips", eyes: "happy", mouth: "grin", talk: true }} pos={[0.2, 0, -1.2]} seed={3} />
        </HeroBedroom>
      )),
    },
    {
      split: 0.42,
      mode: "whipL",
      look: macroWarm,
      focus: 2.3,
      cam: { from: [0.5, 1.5, 2.5], to: [-0.25, 1.38, 2.0], lookFrom: [0, 1.1, 0.0], fov: 42 },
      Body: B(() => <MacroCashAndKey />),
    },
  ],

  // Line 4 (5.20s -> 2 cuts): Walking down deep hallway -> Macro Brass Deadbolt turning CLICK!
  4: [
    {
      split: 0.55,
      mode: "dissolve",
      look: hall,
      focus: 4.4,
      cam: { from: [0.3, 2.0, 3.3], to: [0.0, 1.65, 0.9], lookFrom: [0, 1.55, -4.9], fov: 54 },
      Body: B(() => (
        <MansionHallway doorOpen={0} lockTurned={0}>
          <DustMotes count={45} center={[0, 2.0, -2.2]} />
          <Toon spec={C.hero} pose={{ eyes: "dot", mouth: "smile", armR: "hold" }} pos={[0, 0, 0]} path={{ from: [0.0, 0, 0.2], to: [0.2, 0, -3.5], start: 0, end: 2.6 }} seed={4} />
        </MansionHallway>
      )),
    },
    {
      split: 0.45,
      mode: "whipL",
      look: macroWarm,
      focus: 2.1,
      cam: { from: [-0.35, 1.85, 2.1], to: [0.15, 1.8, 1.5], lookFrom: [0.15, 1.8, -0.35], fov: 44 },
      Body: B(() => <MacroDeadboltLock />),
    },
  ],

  // Line 5 (2.88s -> 2 cuts): Shuddering Red Door with scratches -> Hero wide-eyed reaction!
  5: [
    {
      split: 0.52,
      mode: "whipR",
      look: macroWarm,
      focus: 2.1,
      cam: { from: [0.4, 1.9, 2.0], to: [-0.2, 1.8, 1.55], lookFrom: [-0.2, 1.85, -0.35], fov: 44 },
      Body: B(() => <MacroDeadboltLock />),
    },
    {
      split: 0.48,
      mode: "dissolve",
      look: { ...hall, aperture: 0.58 },
      focus: 2.1,
      cam: { from: [0.4, 1.65, -2.1], to: [0.1, 1.62, -2.5], lookFrom: [-0.6, 1.58, -3.9], fov: 42 },
      Body: B(() => (
        <MansionHallway doorOpen={0} lockTurned={1}>
          <Toon spec={C.hero} pose={{ armL: "up", eyes: "wide", mouth: "o", shiver: true, look: -1 }} pos={[-0.65, 0, -3.9]} seed={5} />
        </MansionHallway>
      )),
    },
  ],

  // Line 6 (3.78s -> 2 cuts): Hero shrugging -> Red door looming behind
  6: [
    {
      split: 0.55,
      mode: "dissolve",
      look: hall,
      focus: 2.6,
      cam: { from: [0.85, 1.6, -1.7], to: [0.45, 1.68, -2.2], lookFrom: [-0.2, 1.58, -3.8], fov: 46 },
      Body: B(() => (
        <MansionHallway doorOpen={0} lockTurned={1}>
          <DustMotes count={35} center={[0, 2.0, -3.2]} />
          <Toon spec={C.hero} pose={{ armL: "shrug", armR: "shrug", eyes: "half", mouth: "smile", talk: true, look: 1 }} pos={[-0.25, 0, -3.8]} seed={6} />
        </MansionHallway>
      )),
    },
    {
      split: 0.45,
      mode: "whipL",
      look: { ...hall, exposure: 1.05 },
      focus: 3.0,
      cam: { from: [-0.7, 1.4, -2.1], to: [0.0, 1.55, -2.9], lookFrom: [0.0, 1.65, -5.1], fov: 48 },
      Body: B(() => (
        <MansionHallway doorOpen={0} lockTurned={1}>
          <DustMotes count={40} center={[0, 2.0, -3.8]} />
        </MansionHallway>
      )),
    },
  ],

  // Line 7 (3.56s -> 2 cuts): Walking home in rain happily -> Tight grin with cash
  7: [
    {
      split: 0.60,
      mode: "whipR",
      look: street,
      focus: 5.0,
      cam: { from: [-1.5, 1.9, 3.8], to: [2.4, 1.9, 3.2], lookFrom: [0.5, 1.4, -2.5], lookTo: [3.2, 1.4, -2.5], fov: 52 },
      Body: B(() => (
        <SuburbanStreet>
          <StylizedTree pos={[2.2, 0.22, -4.5]} scale={0.95} />
          <RainStreaks count={130} center={[1, 3.5, -1]} />
          <Toon spec={C.hero} pose={{ armR: "wave", prop: "coin", eyes: "happy", mouth: "grin" }} pos={[0, 0, 0]} path={{ from: [-1.6, 0.22, -2.5], to: [3.8, 0.22, -2.5], start: 0, end: 2.2 }} seed={7} />
        </SuburbanStreet>
      )),
    },
    {
      split: 0.40,
      mode: "dissolve",
      look: bed,
      focus: 2.4,
      cam: { from: [-0.6, 1.68, 0.7], to: [-0.2, 1.65, 0.2], lookFrom: [0.2, 1.55, -1.2], fov: 44 },
      Body: B(() => (
        <HeroBedroom>
          <Toon spec={C.hero} pose={{ armR: "up", prop: "coin", eyes: "happy", mouth: "grin", talk: true }} pos={[0.2, 0, -1.2]} seed={7} />
        </HeroBedroom>
      )),
    },
  ],

  // Line 8 (3.20s -> 2 cuts): PIVOT "You see, on night 22..." -> Low ominous hallway push + Clock 11:55!
  8: [
    {
      split: 0.55,
      mode: "dissolve",
      look: { ...hall, exposure: 1.05, fogNear: 5 },
      focus: 3.8,
      cam: { from: [-0.5, 1.2, 2.2], to: [0.0, 1.55, -1.2], lookFrom: [0.0, 1.6, -5.1], fov: 52 },
      Body: B(() => (
        <MansionHallway doorOpen={0} lockTurned={0}>
          <DustMotes count={50} center={[0, 2.0, -2.5]} color="#88ccff" />
          <Toon spec={C.hero} pose={{ eyes: "dot", mouth: "flat" }} pos={[0.2, 0, -3.6]} seed={8} />
        </MansionHallway>
      )),
    },
    {
      split: 0.45,
      mode: "whipL",
      look: macroWarm,
      focus: 2.2,
      cam: { from: [-0.35, 2.38, 1.9], to: [0.1, 2.35, 1.4], lookFrom: [0, 2.35, -0.45], fov: 40 },
      Body: B(() => <MacroClockTick />),
    },
  ],

  // Line 9 (3.84s -> 2 cuts): Whisper through keyhole -> Hero leaning shocked!
  9: [
    {
      split: 0.50,
      mode: "dissolve",
      look: { ...hall, aperture: 0.6 },
      focus: 1.9,
      cam: { from: [0.65, 1.55, -2.6], to: [0.35, 1.52, -3.2], lookFrom: [0.25, 1.5, -5.0], fov: 44 },
      Body: B(() => (
        <MansionHallway doorOpen={0} lockTurned={0}>
          <Toon spec={C.hero} pose={{ eyes: "wide", mouth: "o", shiver: true, armL: "up", look: 1 }} pos={[-0.35, 0, -4.1]} seed={9} />
        </MansionHallway>
      )),
    },
    {
      split: 0.50,
      mode: "whipR",
      look: macroWarm,
      focus: 1.9,
      cam: { from: [-0.2, 1.8, 1.85], to: [0.2, 1.8, 1.35], lookFrom: [0.2, 1.8, -0.35], fov: 40 },
      Body: B(() => <MacroDeadboltLock />),
    },
  ],

  // Line 10 (2.25s -> 1 tight suspense cut): Hand froze on brass handle
  10: [
    {
      split: 1.0,
      mode: "dissolve",
      look: { ...hall, aperture: 0.62 },
      focus: 1.6,
      cam: { from: [0.25, 1.5, -3.1], to: [0.5, 1.46, -3.65], lookFrom: [0.45, 1.42, -5.0], fov: 40 },
      Body: B(() => (
        <MansionHallway doorOpen={0} lockTurned={0}>
          <Toon spec={C.hero} pose={{ armR: "point", eyes: "wide", mouth: "wavy", shiver: true, talk: true }} pos={[-0.1, 0, -4.3]} seed={10} />
        </MansionHallway>
      )),
    },
  ],

  // Line 11 (4.32s -> 2 cuts): Macro Deadbolt Unlocking -> Red Door Swinging Open into Cyan Glow!
  11: [
    {
      split: 0.38,
      mode: "whipL",
      look: macroWarm,
      focus: 2.0,
      cam: { from: [0.35, 1.85, 1.8], to: [0.15, 1.85, 1.35], lookFrom: [0.25, 1.85, -0.32], fov: 40 },
      Body: B(() => <MacroDeadboltLock />),
    },
    {
      split: 0.62,
      mode: "dissolve",
      look: hall,
      focus: 3.0,
      cam: { from: [-0.3, 1.65, -1.6], to: [0.1, 1.65, -3.1], lookFrom: [0.0, 1.55, -5.6], fov: 50 },
      Body: B((t) => {
        const open = interpolate(t, [0.1, 1.8], [0, 0.95], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
        return (
          <MansionHallway doorOpen={open} lockTurned={1}>
            <DustMotes count={45} center={[0, 1.8, -4.5]} color="#68d4ff" />
            <Toon spec={C.hero} pose={{ armR: "point", eyes: "wide", mouth: "o" }} pos={[0.45, 0, -4.2]} seed={11} />
          </MansionHallway>
        );
      }),
    },
  ],

  // Line 12 (2.05s -> 1 tense cut): Stepping into eerie blue Security Room!
  12: [
    {
      split: 1.0,
      mode: "whipR",
      look: sec,
      focus: 3.4,
      cam: { from: [1.6, 1.6, 2.2], to: [0.7, 1.65, 1.1], lookFrom: [0.0, 1.7, -2.5], fov: 52 },
      Body: B(() => (
        <SecurityRoom showArthur={false}>
          <DustMotes count={40} center={[0, 2.0, -1.5]} color="#66d4ff" />
          <Toon spec={C.hero} pose={{ eyes: "wide", mouth: "o", armL: "up", armR: "up", talk: true }} pos={[0.2, 0, -0.3]} seed={12} />
        </SecurityRoom>
      )),
    },
  ],

  // Line 13 (6.20s -> 3 rapid cuts): Wide Monitor Wall -> Side Monitors Pan -> Hero Shocked Reaction!
  13: [
    {
      split: 0.36,
      mode: "dissolve",
      look: sec,
      focus: 4.0,
      cam: { from: [-1.5, 2.1, 1.9], to: [0.0, 2.05, 0.7], lookFrom: [0.0, 2.05, -3.2], fov: 54 },
      Body: B(() => (
        <SecurityRoom showArthur={false}>
          <DustMotes count={40} center={[0, 2.0, -1.8]} color="#66d4ff" />
          <Toon spec={C.hero} pose={{ eyes: "wide", mouth: "o", shiver: true, armL: "up" }} pos={[-1.05, 0, -0.8]} seed={13} />
        </SecurityRoom>
      )),
    },
    {
      split: 0.32,
      mode: "whipL",
      look: sec,
      focus: 3.0,
      cam: { from: [1.8, 2.1, 0.6], to: [-1.2, 2.1, 0.4], lookFrom: [0.0, 2.1, -3.2], fov: 48 },
      Body: B(() => <SecurityRoom showArthur={false} />),
    },
    {
      split: 0.32,
      mode: "dissolve",
      look: { ...sec, aperture: 0.6 },
      focus: 1.9,
      cam: { from: [-0.2, 1.65, 0.9], to: [-0.55, 1.65, 0.4], lookFrom: [-1.05, 1.55, -0.8], fov: 40 },
      Body: B(() => (
        <SecurityRoom showArthur={false}>
          <Toon spec={C.hero} pose={{ eyes: "wide", mouth: "o", shiver: true, armL: "up", armR: "up" }} pos={[-1.05, 0, -0.8]} seed={13} />
        </SecurityRoom>
      )),
    },
  ],

  // Line 14 (6.17s -> 3 cuts): Center CCTV Monitor -> Tight zoom on Arthur & Key -> Hero frozen!
  14: [
    {
      split: 0.40,
      mode: "whipR",
      look: { ...sec, aperture: 0.4 },
      focus: 3.4,
      cam: { from: [0.35, 2.15, 0.9], to: [0.0, 2.15, 0.25], lookFrom: [0.0, 2.15, -3.2], fov: 50 },
      Body: B(() => <SecurityRoom showArthur={true} />),
    },
    {
      split: 0.32,
      mode: "dissolve",
      look: { ...sec, aperture: 0.35 },
      focus: 2.8,
      cam: { from: [0.15, 2.15, 0.2], to: [0.22, 2.15, -0.35], lookFrom: [0.22, 2.15, -3.2], fov: 44 },
      Body: B(() => <SecurityRoom showArthur={true} />),
    },
    {
      split: 0.28,
      mode: "whipL",
      look: { ...sec, aperture: 0.58 },
      focus: 2.0,
      cam: { from: [0.7, 1.62, 1.0], to: [0.35, 1.62, 0.45], lookFrom: [-0.2, 1.55, -0.8], fov: 40 },
      Body: B(() => (
        <SecurityRoom showArthur={true}>
          <Toon spec={C.hero} pose={{ eyes: "wide", mouth: "wavy", shiver: true, armL: "up", armR: "up" }} pos={[-0.2, 0, -0.8]} seed={14} />
        </SecurityRoom>
      )),
    },
  ],

  // Line 15 (3.33s -> 2 cuts): Arthur outside Hero's real house -> Arthur walking away waving!
  15: [
    {
      split: 0.50,
      mode: "whipR",
      look: street,
      focus: 3.4,
      cam: { from: [4.2, 1.65, -0.8], to: [4.9, 1.68, -1.5], lookFrom: [5.2, 1.55, -4.6], fov: 44 },
      Body: B(() => (
        <SuburbanStreet>
          <RainStreaks count={120} center={[5, 3.2, -3]} />
          <Toon spec={C.arthur} pose={{ armR: "point", prop: "coin", eyes: "happy", mouth: "grin", look: -1 }} pos={[5.2, 0.22, -4.6]} seed={15} />
        </SuburbanStreet>
      )),
    },
    {
      split: 0.50,
      mode: "dissolve",
      look: street,
      focus: 4.0,
      cam: { from: [5.4, 1.75, -1.4], to: [3.2, 1.85, -0.6], lookFrom: [3.6, 1.5, -3.2], fov: 48 },
      Body: B(() => (
        <SuburbanStreet>
          <RainStreaks count={120} center={[3.5, 3.2, -2]} />
          <Toon spec={C.arthur} pose={{ armR: "wave", eyes: "happy", mouth: "grin" }} pos={[0, 0, 0]} path={{ from: [4.8, 0.22, -4.2], to: [1.8, 0.22, -2.3], start: 0, end: 1.6 }} seed={15} />
        </SuburbanStreet>
      )),
    },
  ],

  // Line 16 (6.19s -> 2 chilling cuts): Hero pulling out phone -> Giant Buzzing Smartphone Final Twist!
  16: [
    {
      split: 0.34,
      mode: "whipL",
      look: sec,
      focus: 2.2,
      cam: { from: [0.6, 1.65, 1.2], to: [0.15, 1.62, 0.55], lookFrom: [-0.1, 1.55, -0.8], fov: 44 },
      Body: B(() => (
        <SecurityRoom showArthur={true}>
          <Toon spec={C.hero} pose={{ eyes: "wide", mouth: "o", shiver: true, armR: "hold" }} pos={[-0.1, 0, -0.8]} seed={16} />
        </SecurityRoom>
      )),
    },
    {
      split: 0.66,
      mode: "dissolve",
      look: { ...sec, aperture: 0.52 },
      focus: 1.9,
      cam: { from: [-0.28, 1.80, 2.95], to: [0.0, 1.75, 2.35], lookFrom: [0.0, 1.75, 0.65], fov: 46 },
      Body: B(() => <PhoneTwistView />),
    },
  ],
};

export const ep2ShotSpans = (fps: number) =>
  timing.shots.map((s, i) => {
    const a = i === 0 ? 0 : Math.round(s.start * fps);
    const b = i + 1 < timing.shots.length ? Math.round(timing.shots[i + 1].start * fps) : ep2TotalFrames(fps);
    return { id: s.id, from: a, dur: b - a };
  });

export const Ep2Episode: React.FC<{ captions?: boolean; music?: boolean }> = ({ captions = true, music = true }) => {
  const { fps } = useVideoConfig();
  const words = timing.shots.flatMap((s) => s.words);

  // Expand all 16 voiceover spans into 34 rapid-fire camera beats!
  const sequences: { key: string; from: number; dur: number; beat: BeatDef }[] = [];
  for (const span of ep2ShotSpans(fps)) {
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
      <Audio src={staticFile(music ? "ep2/mix.mp3" : "ep2/voice.mp3")} />
    </AbsoluteFill>
  );
};

export const Ep2ShotStill: React.FC<{ id: number }> = ({ id }) => {
  const { fps } = useVideoConfig();
  const s = ep2ShotSpans(fps).find((x) => x.id === id)!;
  const S = SHOTS[id];
  return (
    <Stage look={S.look} cam={S.cam} dur={s.dur} focus={S.focus}>
      <S.Body dur={s.dur} />
    </Stage>
  );
};
