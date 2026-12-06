// 10-Second, 6-Cut Rapid-Fire High-Detail Showcase (~1.6s/cut = 3x cut pace!)
// Features: Whip-Slide & Cross-Dissolve transitions, Rain Streaks, Dust Motes,
// Macro $500 Cash & Brass Key, Ticking 11:55 Clock, Shuddering Deadbolt, & Midnight Hoodie Kid!

import React from "react";
import { AbsoluteFill, Audio, Sequence, interpolate, staticFile, useCurrentFrame } from "remotion";
import { Stage } from "../engine/Stage";
import type { CamKeys, Look } from "../engine/Stage";
import { Toon } from "../engine/Toon";
import { Captions } from "../engine/Captions";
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
  streetNightLook,
  hallwayLook,
} from "./sets";
import { C } from "./cast";
import timing from "../../episodes/ep2/timing.json";

const street = streetNightLook();
const hall = hallwayLook();
const macroWarm: Look = {
  ...hall,
  fog: "#161224",
  fogNear: 5,
  fogFar: 18,
  exposure: 1.32,
  aperture: 0.55,
};

// Smooth 5-frame Whip-Slide or Cross-Dissolve Transition Wrapper!
const CutWrap: React.FC<{ dur: number; mode?: "dissolve" | "whipL" | "whipR" | "none"; children: React.ReactNode }> = ({
  dur,
  mode = "dissolve",
  children,
}) => {
  const f = useCurrentFrame();
  if (mode === "none") return <AbsoluteFill>{children}</AbsoluteFill>;
  const fadeIn = interpolate(f, [0, 5], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const slideX =
    mode === "whipL"
      ? interpolate(f, [0, 6], [140, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })
      : mode === "whipR"
      ? interpolate(f, [0, 6], [-140, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })
      : 0;
  return (
    <AbsoluteFill style={{ opacity: fadeIn, transform: slideX ? `translateX(${slideX}px)` : undefined }}>
      {children}
    </AbsoluteFill>
  );
};

type FastCut = {
  from: number;
  dur: number;
  mode: "none" | "dissolve" | "whipL" | "whipR";
  look: Look;
  focus: number;
  cam: CamKeys;
  body: React.ReactNode;
};

const CUTS: FastCut[] = [
  // CUT 1 (0.0s - 1.7s): Rainy Night Suburban Street — fast low push past trees & glowing lamps!
  {
    from: 0,
    dur: 51,
    mode: "none",
    look: street,
    focus: 5.5,
    cam: { from: [2.2, 2.4, 4.8], to: [-0.2, 1.75, 2.1], lookFrom: [-2.6, 1.55, -2.5], lookTo: [-2.5, 1.45, -2.5], fov: 54 },
    body: (
      <SuburbanStreet>
        <StylizedTree pos={[-8.2, 0.22, -3.5]} scale={1.1} />
        <StylizedTree pos={[2.2, 0.22, -4.5]} scale={0.95} />
        <RainStreaks count={140} center={[-1, 3.5, -1]} />
        <Toon spec={C.arthur} pose={{ armR: "point", prop: "coin", eyes: "half", mouth: "smile", look: 1, talk: true }} pos={[-3.3, 0.22, -2.5]} seed={1} />
        <Toon spec={C.hero} pose={{ armL: "hold", eyes: "wide", mouth: "grin", look: -1 }} pos={[-1.7, 0.22, -2.3]} seed={2} />
      </SuburbanStreet>
    ),
  },

  // CUT 2 (1.7s - 3.3s): MACRO INSERT — Rotating $500 Cash Fan + Heavy Ornate Brass Key!
  {
    from: 51,
    dur: 48,
    mode: "whipL",
    look: macroWarm,
    focus: 2.4,
    cam: { from: [-0.6, 1.6, 2.9], to: [0.35, 1.45, 2.25], lookFrom: [0, 1.2, 0.0], fov: 44 },
    body: <MacroCashAndKey />,
  },

  // CUT 3 (3.3s - 5.0s): TIGHT REACTION CLOSE-UP — Midnight Hoodie Kid grinning & talking!
  {
    from: 99,
    dur: 51,
    mode: "dissolve",
    look: { ...street, aperture: 0.58 },
    focus: 2.3,
    cam: { from: [-0.6, 1.62, 0.2], to: [-0.95, 1.65, -0.35], lookFrom: [-1.7, 1.58, -2.3], fov: 42 },
    body: (
      <SuburbanStreet>
        <StylizedTree pos={[2.2, 0.22, -4.5]} scale={0.95} />
        <RainStreaks count={120} center={[-1.5, 3.2, -1.5]} />
        <Toon spec={C.arthur} pose={{ armR: "point", eyes: "angry", mouth: "flat", look: 1 }} pos={[-3.2, 0.22, -2.6]} seed={1} />
        <Toon spec={C.hero} pose={{ armR: "up", prop: "coin", eyes: "happy", mouth: "grin", talk: true, look: -1 }} pos={[-1.7, 0.22, -2.3]} seed={2} />
      </SuburbanStreet>
    ),
  },

  // CUT 4 (5.0s - 6.7s): DEEP 3-PLANE MANSION HALLWAY — sweeping under brass chandelier toward Red Door!
  {
    from: 150,
    dur: 51,
    mode: "whipR",
    look: hall,
    focus: 4.5,
    cam: { from: [0.35, 2.1, 3.2], to: [0.0, 1.65, 0.6], lookFrom: [0, 1.55, -5.0], fov: 56 },
    body: (
      <MansionHallway doorOpen={0} lockTurned={0}>
        <DustMotes count={50} center={[0, 2.0, -2.0]} />
        <Toon spec={C.hero} pose={{ eyes: "dot", mouth: "flat", armR: "hold" }} pos={[0, 0, 0]} path={{ from: [0.0, 0, -0.6], to: [0.15, 0, -3.5], start: 0, end: 1.7 }} seed={4} />
      </MansionHallway>
    ),
  },

  // CUT 5 (6.7s - 8.3s): MACRO CLOCK INSERT — Grandfather clock snapping 11:54 -> 11:55!
  {
    from: 201,
    dur: 48,
    mode: "whipL",
    look: macroWarm,
    focus: 2.3,
    cam: { from: [0.45, 2.4, 2.1], to: [-0.15, 2.35, 1.45], lookFrom: [0, 2.35, -0.45], fov: 42 },
    body: <MacroClockTick />,
  },

  // CUT 6 (8.3s - 10.0s): MACRO DEADBOLT & SHUDDERING RED DOOR with scratch marks!
  {
    from: 249,
    dur: 51,
    mode: "dissolve",
    look: macroWarm,
    focus: 2.2,
    cam: { from: [-0.4, 1.85, 2.2], to: [0.15, 1.78, 1.55], lookFrom: [0.0, 1.78, -0.35], fov: 44 },
    body: <MacroDeadboltLock />,
  },
];

export const Ep2FastTest: React.FC = () => {
  const words = timing.shots.flatMap((s) => s.words).filter((w) => w.start < 10.0);
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      {CUTS.map((c, idx) => (
        <Sequence key={idx} from={c.from} durationInFrames={c.dur} name={"fast-cut-" + (idx + 1)}>
          <CutWrap dur={c.dur} mode={c.mode}>
            <Stage look={c.look} cam={c.cam} dur={c.dur} focus={c.focus}>
              {c.body}
            </Stage>
          </CutWrap>
        </Sequence>
      ))}
      <Captions words={words} />
      <Audio src={staticFile("ep2/mix.mp3")} endAt={300} />
    </AbsoluteFill>
  );
};
