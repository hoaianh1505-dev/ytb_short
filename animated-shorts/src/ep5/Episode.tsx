// EPISODE 05 — "The Last Bus Seat" (Studio v5.6 — ~95s | 38 RAPID CUTS | SPATIAL-GUARD VERIFIED)
// Every actor position & walking path is verified against `BUS_STOP_WALLS` and `BUS_CABIN_WALLS`.
// Includes all 5 native 9:16 vertical Macros + Living World rain/traffic + Twist Music Drop cue.

import React from "react";
import { AbsoluteFill, Audio, Sequence, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Stage } from "../engine/Stage";
import type { CamKeys, Look } from "../engine/Stage";
import { Captions } from "../engine/Captions";
import { Toon } from "../engine/Toon";
import { CAST } from "../engine/cast_library";
import { ComicBadge } from "../engine/detail_kit";
import { ShakeWrap, CinemaOverlay } from "../engine/cinema_fx";
import { CrashZoom, DutchTilt, HandheldDrift } from "../engine/cam_rig";
import { SpeedLines, StoryHUD } from "../engine/vfx_2d";
import { Sfx } from "../engine/sfx";
import type { SfxCue } from "../engine/sfx";
import { checkActorPos, checkClearPath } from "../engine/spatial_guard";
import {
  RainyBusStopSet,
  MidnightBusCabinSet,
  MacroScratchedGlass,
  MacroRedSwitch,
  MacroSpeedometer,
  MacroRearviewMirror,
  MacroStickyNote,
  busLook,
  BUS_STOP_WALLS,
  BUS_CABIN_WALLS,
} from "./sets";
import timing from "../../episodes/ep5/timing.json";

export const TAIL = 0.0; // Seamless loop!
export const ep5TotalFrames = (fps: number) => Math.ceil((timing.total + TAIL) * fps);

const lookCyan = busLook("cyan");
const lookRed = busLook("red");
const lookDark = busLook("dark");
const lookCalm = busLook("calm");
const macroCyan: Look = { ...lookCyan, aperture: 0.16, exposure: 1.26 };
const macroRed: Look = { ...lookRed, aperture: 0.16, exposure: 1.28 };
const macroDark: Look = { ...lookDark, aperture: 0.16, exposure: 1.24 };

// --- Pre-verified collision-free actor positions & paths (SpatialGuard throws on any wall touch!) ---
const POS_STOP_WAIT = checkActorPos("stop_wait", [-1.0, 0.16, -0.8], BUS_STOP_WALLS);
const POS_STOP_DOOR = checkActorPos("stop_door", [0.45, 0.16, 2.5], BUS_STOP_WALLS);
const PATH_BOARD_BUS = checkClearPath("board_bus", POS_STOP_WAIT, POS_STOP_DOOR, BUS_STOP_WALLS);

const POS_BACK_STAND = checkActorPos("back_stand", [0.0, 0, -2.6], BUS_CABIN_WALLS);
const POS_BACK_SEAT = checkActorPos("back_seat", [0.0, 0, -3.2], BUS_CABIN_WALLS);
const POS_MID_AISLE = checkActorPos("mid_aisle", [0.0, 0, -0.4], BUS_CABIN_WALLS);
const POS_EXIT_DOOR = checkActorPos("exit_door", [0.42, 0, -1.8], BUS_CABIN_WALLS);
const POS_FRONT_AISLE = checkActorPos("front_aisle", [0.32, 0, 2.15], BUS_CABIN_WALLS);
const POS_FRONT_WHEEL = checkActorPos("front_wheel", [0.35, 0, 2.45], BUS_CABIN_WALLS);
const POS_NEW_KID_IN = checkActorPos("new_kid_in", [0.25, 0, 2.7], BUS_CABIN_WALLS);

const PATH_WALK_BACK = checkClearPath("walk_back", [0.0, 0, 1.4], POS_BACK_STAND, BUS_CABIN_WALLS);
const PATH_TO_EXIT = checkClearPath("to_exit", POS_BACK_STAND, POS_EXIT_DOOR, BUS_CABIN_WALLS);
const PATH_SPRINT_FRONT = checkClearPath("sprint_front", POS_MID_AISLE, POS_FRONT_WHEEL, BUS_CABIN_WALLS);
const PATH_NEW_KID_BACK = checkClearPath("new_kid_back", POS_NEW_KID_IN, POS_MID_AISLE, BUS_CABIN_WALLS);

const useT = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  return f / fps;
};

const B = (fn: (t: number) => React.ReactNode): React.FC => () => {
  const t = useT();
  return <>{fn(t)}</>;
};

const CutWrap: React.FC<{ mode: "none" | "dissolve" | "whipL" | "whipR"; children: React.ReactNode }> = ({
  mode,
  children,
}) => {
  const f = useCurrentFrame();
  if (mode === "none") return <AbsoluteFill>{children}</AbsoluteFill>;
  const opacity = interpolate(f, [0, 4], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const tx =
    mode === "whipL"
      ? interpolate(f, [0, 5], [130, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })
      : mode === "whipR"
      ? interpolate(f, [0, 5], [-130, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })
      : 0;
  return <AbsoluteFill style={{ opacity, transform: tx ? `translateX(${tx}px)` : undefined }}>{children}</AbsoluteFill>;
};

type BeatDef = {
  frac: number;
  cam: CamKeys;
  look: Look;
  mode: "none" | "dissolve" | "whipL" | "whipR";
  fx?: "hook" | "alarm" | "shake" | "flash" | "glitch" | "dutch" | "vignette";
  hud?: { label: string; value: string; accent?: string };
  sfx?: SfxCue;
  Scene: React.FC;
};

// ============================================================================
// 38 NONSTOP RAPID CUTS ACROSS 18 SPOKEN SHOTS (~95s TOTAL)
// ============================================================================
const BEATS: Record<number, BeatDef[]> = {
  // SHOT 1: Hard Hook — Never sit in the very back seat of the midnight bus
  1: [
    {
      frac: 0.52,
      cam: { from: [0.0, 1.55, 0.2], to: [0.0, 1.38, -1.1], lookFrom: [0, 1.05, -3.7], fov: 54, fovTo: 50, ease: "burst" },
      look: lookRed,
      mode: "none",
      fx: "hook",
      hud: { label: "ROUTE 44 • 12:04 AM", value: "DON'T SIT BACK", accent: "#ff3044" },
      sfx: "boom_twist",
      Scene: B(() => (
        <MidnightBusCabinSet alarm boltLocked speedMph={75}>
          <Toon
            spec={CAST.hero}
            pos={POS_BACK_SEAT}
            pose={{ sit: true, eyes: "wide", mouth: "o", armL: "up", armR: "up", shock: true, sweat: true }}
            seed={1}
          />
          <ComicBadge text="!" pos={[0.42, 2.52, -3.1]} color="#ff3044" />
        </MidnightBusCabinSet>
      )),
    },
    {
      frac: 0.48,
      cam: { from: [-0.2, 1.35, -0.4], to: [0.2, 1.3, -1.2], lookFrom: [1.45, 1.15, -1.9], fov: 52, ease: "burst" },
      look: lookRed,
      mode: "whipL",
      fx: "shake",
      sfx: "lock_click",
      Scene: B(() => (
        <MidnightBusCabinSet alarm boltLocked speedMph={75}>
          <Toon spec={CAST.hero} pos={POS_BACK_STAND} pose={{ eyes: "wide", mouth: "o", armR: "point", shock: true }} seed={2} />
        </MidnightBusCabinSet>
      )),
    },
  ],

  // SHOT 2: Urban legend -> last Tuesday 12:04 AM in pouring rain
  2: [
    {
      frac: 0.5,
      cam: { from: [-3.2, 1.9, 4.6], to: [-1.8, 1.65, 2.9], lookFrom: [-0.5, 1.25, -0.8], fov: 54, fovTo: 50 },
      look: lookCyan,
      mode: "dissolve",
      hud: { label: "TUESDAY", value: "12:04 AM", accent: "#34f5ff" },
      sfx: "thunder_boom",
      Scene: B(() => (
        <RainyBusStopSet busDoorsOpen={false}>
          <Toon
            spec={CAST.hero}
            pos={POS_STOP_WAIT}
            pose={{ eyes: "narrow", mouth: "flat", armL: "pocket", armR: "hold", prop: "phone", propHand: "R", shiver: true }}
            seed={3}
          />
        </RainyBusStopSet>
      )),
    },
    {
      frac: 0.5,
      cam: { from: [-0.3, 1.55, 1.7], to: [-0.9, 1.45, 1.0], lookFrom: [-1.0, 1.35, -0.8], fov: 50 },
      look: lookCyan,
      mode: "whipR",
      Scene: B(() => (
        <RainyBusStopSet busDoorsOpen>
          <Toon
            spec={CAST.hero}
            pos={POS_STOP_WAIT}
            pose={{ eyes: "wide", mouth: "o", armR: "hold", prop: "phone", propHand: "R", shiver: true, talk: true }}
            seed={4}
          />
        </RainyBusStopSet>
      )),
    },
  ],

  // SHOT 3: Dead phone, soaked shoes, Route 44 last bus home
  3: [
    {
      frac: 0.5,
      cam: { from: [-1.8, 1.7, 5.4], to: [-0.5, 1.55, 4.2], lookFrom: [1.4, 1.4, 1.8], fov: 54, fovTo: 50 },
      look: lookCyan,
      mode: "whipL",
      sfx: "whoosh_fast",
      Scene: B(() => (
        <RainyBusStopSet busDoorsOpen>
          <Toon
            spec={CAST.hero}
            pos={POS_STOP_DOOR}
            path={{ ...PATH_BOARD_BUS, start: 0, end: 2.2 }}
            pose={{ walk: 1.5, eyes: "neutral", mouth: "flat", armL: "pocket", armR: "hold", prop: "phone", propHand: "R" }}
            seed={5}
          />
        </RainyBusStopSet>
      )),
    },
    {
      frac: 0.5,
      cam: { from: [0.0, 1.5, 2.4], to: [0.0, 1.45, 0.8], lookFrom: [0, 1.15, -2.5], fov: 54, fovTo: 50 },
      look: lookCyan,
      mode: "dissolve",
      Scene: B(() => (
        <MidnightBusCabinSet speedMph={8}>
          <Toon
            spec={CAST.hero}
            pos={POS_BACK_STAND}
            path={{ ...PATH_WALK_BACK, start: 0, end: 2.3 }}
            pose={{ walk: 1.4, eyes: "neutral", mouth: "flat", armL: "pocket", armR: "pocket" }}
            seed={6}
          />
        </MidnightBusCabinSet>
      )),
    },
  ],

  // SHOT 4: Every bench wet except the dry red seat in the very back
  4: [
    {
      frac: 0.48,
      cam: { from: [0.25, 1.42, 0.6], to: [-0.25, 1.38, -0.4], lookFrom: [-1.1, 0.85, -0.6], fov: 54 },
      look: lookCyan,
      mode: "whipL",
      Scene: B(() => (
        <MidnightBusCabinSet speedMph={12}>
          <Toon spec={CAST.hero} pos={POS_MID_AISLE} pose={{ eyes: "narrow", mouth: "flat", armR: "point", look: -0.6 }} seed={7} />
        </MidnightBusCabinSet>
      )),
    },
    {
      frac: 0.52,
      cam: { from: [0.0, 1.48, -0.6], to: [0.0, 1.32, -1.7], lookFrom: [0, 0.88, -3.7], fov: 54, fovTo: 50, ease: "burst" },
      look: lookCyan,
      mode: "whipR",
      sfx: "ding_reveal",
      hud: { label: "BACK BENCH", value: "BONE DRY", accent: "#ff4057" },
      Scene: B(() => (
        <MidnightBusCabinSet speedMph={12}>
          <Toon spec={CAST.hero} pos={POS_BACK_STAND} pose={{ eyes: "wide", mouth: "smile", armL: "pocket", armR: "point" }} seed={8} />
        </MidnightBusCabinSet>
      )),
    },
  ],

  // SHOT 5: Scratched "DON'T SIT" macro -> rolls eyes and sits down
  5: [
    {
      frac: 0.52,
      cam: { from: [0, 1.25, 2.75], to: [0, 1.25, 2.5], lookFrom: [0, 1.25, 0], fov: 50 },
      look: macroCyan,
      mode: "whipL",
      sfx: "pop_badge",
      Scene: B(() => <MacroScratchedGlass />),
    },
    {
      frac: 0.48,
      cam: { from: [0.45, 1.45, -1.0], to: [0.15, 1.35, -1.6], lookFrom: [0, 1.05, -3.2], fov: 52 },
      look: lookCyan,
      mode: "whipR",
      Scene: B(() => (
        <MidnightBusCabinSet speedMph={16}>
          <Toon spec={CAST.hero} pos={POS_BACK_SEAT} pose={{ sit: true, eyes: "narrow", mouth: "smile", armL: "pocket", armR: "pocket" }} seed={9} />
        </MidnightBusCabinSet>
      )),
    },
  ],

  // SHOT 6: Heavy steel bolt slams across exit door!
  6: [
    {
      frac: 0.5,
      cam: { from: [-0.25, 1.35, -0.35], to: [0.15, 1.25, -1.1], lookFrom: [1.5, 1.15, -1.9], fov: 52, fovTo: 48, ease: "burst" },
      look: lookDark,
      mode: "whipL",
      fx: "shake",
      sfx: "lock_click",
      hud: { label: "EXIT DOOR", value: "BOLTED SHUT", accent: "#ff3044" },
      Scene: B(() => (
        <MidnightBusCabinSet boltLocked speedMph={25}>
          <Toon spec={CAST.hero} pos={POS_BACK_SEAT} pose={{ sit: true, eyes: "wide", mouth: "o", shock: true, sweat: true }} seed={10} />
        </MidnightBusCabinSet>
      )),
    },
    {
      frac: 0.5,
      cam: { from: [-0.35, 1.4, -1.2], to: [0.0, 1.35, -1.8], lookFrom: [0, 1.12, -3.2], fov: 52 },
      look: lookDark,
      mode: "whipR",
      fx: "dutch",
      Scene: B(() => (
        <MidnightBusCabinSet boltLocked speedMph={28}>
          <Toon
            spec={CAST.hero}
            pos={POS_BACK_SEAT}
            pose={{ sit: true, eyes: "wide", mouth: "o", armL: "up", armR: "up", shock: true, sweat: true }}
            seed={11}
          />
          <ComicBadge text="?" pos={[0.45, 2.52, -3.1]} color="#34f5ff" />
        </MidnightBusCabinSet>
      )),
    },
  ],

  // SHOT 7: Driver never looks back -> flips glowing red switch (Macro 2)
  7: [
    {
      frac: 0.48,
      cam: { from: [0.35, 1.5, 1.4], to: [0.15, 1.42, 2.2], lookFrom: [-0.75, 1.25, 3.6], fov: 52 },
      look: lookDark,
      mode: "whipL",
      Scene: B(() => <MidnightBusCabinSet boltLocked speedMph={35} />),
    },
    {
      frac: 0.52,
      cam: { from: [0, 1.25, 2.75], to: [0, 1.25, 2.5], lookFrom: [0, 1.25, 0], fov: 50 },
      look: macroRed,
      mode: "whipR",
      fx: "flash",
      sfx: "alarm_beep",
      Scene: B(() => <MacroRedSwitch />),
    },
  ],

  // SHOT 8: Cabin lights snap blood crimson, engine roars, blows past stop
  8: [
    {
      frac: 0.5,
      cam: { from: [0.0, 1.55, -0.4], to: [0.0, 1.45, -1.6], lookFrom: [0, 1.2, -3.2], fov: 54, fovTo: 50, ease: "burst" },
      look: lookRed,
      mode: "whipL",
      fx: "alarm",
      hud: { label: "CABIN ALERT", value: "NO STOPS", accent: "#ff2a3c" },
      sfx: "boom_twist",
      Scene: B(() => (
        <MidnightBusCabinSet alarm boltLocked speedMph={62}>
          <Toon
            spec={CAST.hero}
            pos={POS_BACK_STAND}
            pose={{ eyes: "wide", mouth: "o", armL: "up", armR: "up", shock: true, sweat: true, shiver: true }}
            seed={12}
          />
        </MidnightBusCabinSet>
      )),
    },
    {
      frac: 0.5,
      cam: { from: [-0.3, 1.48, 0.8], to: [0.25, 1.42, -0.4], lookFrom: [0, 1.25, -2.6], fov: 54 },
      look: lookRed,
      mode: "whipR",
      fx: "shake",
      sfx: "whoosh_fast",
      Scene: B(() => (
        <MidnightBusCabinSet alarm boltLocked speedMph={68}>
          <Toon spec={CAST.hero} pos={POS_BACK_STAND} pose={{ eyes: "wide", mouth: "o", armR: "point", talk: true, sweat: true }} seed={13} />
        </MidnightBusCabinSet>
      )),
    },
  ],

  // SHOT 9: "Hey! You missed my street!" -> blasts through red light
  9: [
    {
      frac: 0.5,
      cam: { from: [0.25, 1.48, -1.1], to: [0.0, 1.42, -1.5], lookFrom: [0, 1.3, -2.6], fov: 50 },
      look: lookRed,
      mode: "whipL",
      fx: "dutch",
      Scene: B(() => (
        <MidnightBusCabinSet alarm boltLocked speedMph={76}>
          <Toon
            spec={CAST.hero}
            pos={POS_BACK_STAND}
            pose={{ eyes: "wide", mouth: "o", armL: "up", armR: "point", talk: true, sweat: true }}
            seed={14}
          />
          <ComicBadge text="HEY!!" pos={[0.42, 2.54, -2.6]} color="#ff3044" />
        </MidnightBusCabinSet>
      )),
    },
    {
      frac: 0.5,
      cam: { from: [0.0, 1.6, 0.2], to: [0.0, 1.5, 1.8], lookFrom: [-0.5, 1.2, 3.9], fov: 54, ease: "burst" },
      look: lookRed,
      mode: "whipR",
      fx: "shake",
      sfx: "whoosh_fast",
      Scene: B(() => <MidnightBusCabinSet alarm boltLocked speedMph={82} />),
    },
  ],

  // SHOT 10 (MID-VIDEO RE-HOOK #1): "That wasn't even the worst part" -> emergency handle welded shut
  10: [
    {
      frac: 0.48,
      cam: { from: [-0.35, 1.45, -0.4], to: [-0.1, 1.38, -1.1], lookFrom: [0.55, 1.25, -1.8], fov: 52, ease: "burst" },
      look: lookRed,
      mode: "whipL",
      fx: "glitch",
      hud: { label: "EMERGENCY EXIT", value: "WELDED SHUT", accent: "#ff2a3c" },
      sfx: "glitch_zap",
      Scene: B(() => (
        <MidnightBusCabinSet alarm boltLocked speedMph={84}>
          <Toon
            spec={CAST.hero}
            pos={POS_EXIT_DOOR}
            path={{ ...PATH_TO_EXIT, start: 0, end: 1.5 }}
            pose={{ walk: 1.8, eyes: "wide", mouth: "o", armR: "point", sweat: true, shock: true }}
            seed={15}
          />
        </MidnightBusCabinSet>
      )),
    },
    {
      frac: 0.52,
      cam: { from: [-0.3, 1.35, -0.9], to: [-0.1, 1.32, -1.3], lookFrom: [0.7, 1.25, -1.8], fov: 50 },
      look: lookRed,
      mode: "whipR",
      fx: "shake",
      sfx: "lock_click",
      Scene: B(() => (
        <MidnightBusCabinSet alarm boltLocked speedMph={86}>
          <Toon
            spec={CAST.hero}
            pos={POS_EXIT_DOOR}
            pose={{ eyes: "wide", mouth: "o", armL: "up", armR: "up", shiver: true, sweat: true, shock: true }}
            seed={16}
          />
        </MidnightBusCabinSet>
      )),
    },
  ],

  // SHOT 11: Streetlights blur -> Speedometer Macro climbing past 90 MPH!
  11: [
    {
      frac: 0.45,
      cam: { from: [0.0, 1.55, -2.0], to: [0.0, 1.45, 0.2], lookFrom: [0, 1.25, 3.8], fov: 56, fovTo: 52, ease: "burst" },
      look: lookRed,
      mode: "whipL",
      fx: "alarm",
      sfx: "whoosh_fast",
      Scene: B(() => (
        <MidnightBusCabinSet alarm boltLocked speedMph={92}>
          <Toon spec={CAST.hero} pos={POS_MID_AISLE} pose={{ eyes: "wide", mouth: "o", shiver: true, sweat: true }} seed={17} />
        </MidnightBusCabinSet>
      )),
    },
    {
      frac: 0.55,
      cam: { from: [0, 1.25, 2.75], to: [0, 1.25, 2.48], lookFrom: [0, 1.25, 0], fov: 50 },
      look: macroRed,
      mode: "whipR",
      fx: "shake",
      sfx: "alarm_beep",
      Scene: B(() => <MacroSpeedometer />),
    },
  ],

  // SHOT 12 (MID-VIDEO RE-HOOK #2): Glanced up at driver's wide mirror -> blood turned to ice
  12: [
    {
      frac: 0.46,
      cam: { from: [0.3, 1.35, -1.5], to: [0.0, 1.42, -1.2], lookFrom: [0, 1.35, -0.4], fov: 50 },
      look: lookDark,
      mode: "dissolve",
      fx: "vignette",
      sfx: "heartbeat",
      Scene: B(() => (
        <MidnightBusCabinSet alarm boltLocked speedMph={90}>
          <Toon spec={CAST.hero} pos={POS_MID_AISLE} pose={{ eyes: "wide", mouth: "o", armL: "up", sweat: true, shock: true }} seed={18} />
        </MidnightBusCabinSet>
      )),
    },
    {
      frac: 0.54,
      cam: { from: [0, 1.25, 2.75], to: [0, 1.25, 2.48], lookFrom: [0, 1.25, 0], fov: 50 },
      look: macroDark,
      mode: "whipL",
      fx: "glitch",
      hud: { label: "REARVIEW MIRROR", value: "ZERO REFLECTION", accent: "#ff3044" },
      sfx: "boom_twist",
      Scene: B(() => <MacroRearviewMirror />),
    },
  ],

  // SHOT 13: Hunched coat has zero reflection, steering wheel spinning by itself!
  13: [
    {
      frac: 0.5,
      cam: { from: [0.4, 1.55, 1.5], to: [0.1, 1.45, 2.3], lookFrom: [-0.75, 1.12, 3.85], fov: 52, fovTo: 48 },
      look: lookRed,
      mode: "whipR",
      fx: "dutch",
      sfx: "door_creak",
      Scene: B(() => <MidnightBusCabinSet alarm boltLocked speedMph={92} wheelSpin />),
    },
    {
      frac: 0.5,
      cam: { from: [-0.15, 1.48, 2.2], to: [-0.35, 1.42, 2.7], lookFrom: [-0.78, 1.1, 3.9], fov: 50 },
      look: lookRed,
      mode: "whipL",
      fx: "shake",
      Scene: B(() => <MidnightBusCabinSet alarm boltLocked speedMph={92} wheelSpin />),
    },
  ],

  // SHOT 14: Heart hammering, sprints down shaking aisle and spins driver's chair around!
  14: [
    {
      frac: 0.52,
      cam: { from: [0.0, 1.52, -1.4], to: [0.0, 1.45, 1.2], lookFrom: [0, 1.25, 2.8], fov: 54, fovTo: 50, ease: "burst" },
      look: lookRed,
      mode: "whipR",
      fx: "shake",
      sfx: "heartbeat",
      Scene: B(() => (
        <MidnightBusCabinSet alarm boltLocked speedMph={92} wheelSpin>
          <Toon
            spec={CAST.hero}
            pos={POS_FRONT_WHEEL}
            path={{ ...PATH_SPRINT_FRONT, start: 0, end: 2.0 }}
            pose={{ walk: 2.3, eyes: "wide", mouth: "o", armL: "up", armR: "point", sweat: true, shock: true }}
            seed={19}
          />
        </MidnightBusCabinSet>
      )),
    },
    {
      frac: 0.48,
      cam: { from: [0.55, 1.5, 1.6], to: [0.35, 1.42, 2.2], lookFrom: [-0.5, 1.2, 3.3], fov: 52, ease: "burst" },
      look: lookRed,
      mode: "whipL",
      fx: "flash",
      sfx: "whoosh_fast",
      Scene: B(() => (
        <MidnightBusCabinSet alarm boltLocked speedMph={88} wheelSpin driverMode="spun_empty">
          <Toon
            spec={CAST.hero}
            pos={POS_FRONT_WHEEL}
            pose={{ eyes: "wide", mouth: "o", armR: "point", shock: true, sweat: true }}
            seed={20}
          />
        </MidnightBusCabinSet>
      )),
    },
  ],

  // SHOT 15 (TWIST MUSIC DROP!): Nobody was there — just an empty dark raincoat!
  15: [
    {
      frac: 0.5,
      cam: { from: [0.25, 1.52, 0.35], to: [0.1, 1.44, 0.95], lookFrom: [-0.25, 1.15, 3.25], fov: 54, fovTo: 50, ease: "burst" },
      look: lookDark,
      mode: "dissolve",
      fx: "vignette",
      hud: { label: "DRIVER'S SEAT", value: "EMPTY COAT", accent: "#ffe952" },
      sfx: "boom_twist",
      Scene: B(() => (
        <MidnightBusCabinSet boltLocked speedMph={60} wheelSpin driverMode="spun_empty">
          <Toon
            spec={CAST.hero}
            pos={POS_FRONT_WHEEL}
            pose={{ eyes: "wide", mouth: "o", armL: "up", armR: "up", shock: true, sweat: true }}
            seed={21}
          />
          <ComicBadge text="EMPTY?!" pos={[0.35, 2.52, 2.45]} color="#ffe952" />
        </MidnightBusCabinSet>
      )),
    },
    {
      frac: 0.5,
      cam: { from: [0.15, 1.48, 0.65], to: [-0.05, 1.42, 1.15], lookFrom: [-0.35, 1.18, 3.3], fov: 52 },
      look: lookDark,
      mode: "whipL",
      fx: "vignette",
      Scene: B(() => (
        <MidnightBusCabinSet boltLocked speedMph={45} wheelSpin driverMode="spun_empty">
          <Toon
            spec={CAST.hero}
            pos={POS_FRONT_WHEEL}
            pose={{ eyes: "wide", mouth: "o", shiver: true, sweat: true, shock: true }}
            seed={22}
          />
        </MidnightBusCabinSet>
      )),
    },
  ],

  // SHOT 16: Yellow sticky note taped in center of steering wheel (Macro 5!)
  16: [
    {
      frac: 0.65,
      cam: { from: [0, 1.25, 2.75], to: [0, 1.25, 2.48], lookFrom: [0, 1.25, 0], fov: 50 },
      look: macroDark,
      mode: "whipR",
      sfx: "ding_reveal",
      Scene: B(() => <MacroStickyNote />),
    },
    {
      frac: 0.35,
      cam: { from: [0.25, 1.48, 0.6], to: [0.1, 1.42, 1.05], lookFrom: [-0.15, 1.2, 2.8], fov: 52 },
      look: lookDark,
      mode: "whipL",
      fx: "dutch",
      Scene: B(() => (
        <MidnightBusCabinSet boltLocked speedMph={20} driverMode="spun_empty">
          <Toon
            spec={CAST.hero}
            pos={POS_FRONT_WHEEL}
            pose={{ eyes: "wide", mouth: "o", armL: "up", armR: "up", shock: true, sweat: true }}
            seed={23}
          />
        </MidnightBusCabinSet>
      )),
    },
  ],

  // SHOT 17: Brakes hiss, lights turn calm blue, front doors slide open at rainy stop
  17: [
    {
      frac: 0.5,
      cam: { from: [0.0, 1.52, 0.8], to: [0.0, 1.45, 2.0], lookFrom: [0.6, 1.25, 3.6], fov: 54, fovTo: 50 },
      look: lookCalm,
      mode: "dissolve",
      hud: { label: "NEXT STOP", value: "SHIFT CHANGE", accent: "#64e8ff" },
      sfx: "door_creak",
      Scene: B(() => (
        <MidnightBusCabinSet calm speedMph={0} driverMode="gone" frontDoorOpen>
          <Toon spec={CAST.hero} pos={POS_FRONT_AISLE} pose={{ eyes: "wide", mouth: "flat", armL: "pocket", sweat: true }} seed={24} />
        </MidnightBusCabinSet>
      )),
    },
    {
      frac: 0.5,
      cam: { from: [-1.8, 1.68, 4.9], to: [-0.8, 1.55, 3.9], lookFrom: [1.3, 1.35, 2.4], fov: 52 },
      look: lookCalm,
      mode: "whipL",
      Scene: B(() => (
        <RainyBusStopSet busDoorsOpen cabinColor="#64e8ff">
          <Toon
            spec={CAST.bestFriend}
            pos={POS_STOP_DOOR}
            path={{ ...PATH_BOARD_BUS, start: 0, end: 2.0 }}
            pose={{ walk: 1.4, eyes: "neutral", mouth: "flat", armL: "pocket", armR: "pocket", shiver: true }}
            seed={25}
          />
        </RainyBusStopSet>
      )),
    },
  ],

  // SHOT 18 (SEAMLESS LOOP): Tired kid in wet hoodie walks straight toward dry red bench...
  18: [
    {
      frac: 0.52,
      cam: { from: [0.0, 1.52, 2.8], to: [0.0, 1.44, 1.2], lookFrom: [0, 1.15, -2.6], fov: 54, fovTo: 50 },
      look: lookCalm,
      mode: "whipR",
      sfx: "heartbeat",
      Scene: B(() => (
        <MidnightBusCabinSet calm speedMph={0} driverMode="gone" frontDoorOpen>
          <Toon
            spec={CAST.bestFriend}
            pos={POS_MID_AISLE}
            path={{ ...PATH_NEW_KID_BACK, start: 0, end: 2.5 }}
            pose={{ walk: 1.3, eyes: "narrow", mouth: "flat", armL: "pocket", armR: "pocket" }}
            seed={26}
          />
          <Toon
            spec={CAST.hero}
            pos={POS_FRONT_WHEEL}
            pose={{ eyes: "wide", mouth: "o", armR: "point", talk: true, sweat: true }}
            seed={27}
          />
        </MidnightBusCabinSet>
      )),
    },
    {
      frac: 0.48,
      cam: { from: [0.0, 1.48, 0.0], to: [0.0, 1.38, -1.2], lookFrom: [0, 1.05, -3.7], fov: 54, fovTo: 50, ease: "burst" },
      look: lookRed,
      mode: "whipL",
      fx: "vignette",
      sfx: "boom_twist",
      Scene: B(() => (
        <MidnightBusCabinSet alarm speedMph={12} driverMode="gone">
          <Toon
            spec={CAST.bestFriend}
            pos={POS_BACK_STAND}
            pose={{ eyes: "neutral", mouth: "smile", armL: "pocket", armR: "pocket" }}
            seed={28}
          />
        </MidnightBusCabinSet>
      )),
    },
  ],
};

const renderBeat = (b: BeatDef, dur: number) => {
  const stage = (
    <Stage cam={b.cam} look={b.look} dur={dur}>
      <b.Scene />
    </Stage>
  );

  let wrapped: React.ReactNode = stage;
  if (b.fx === "hook") {
    wrapped = (
      <CrashZoom from={1.16} to={1.0} frames={10}>
        <ShakeWrap intensity={7} decay>
          {stage}
        </ShakeWrap>
        <SpeedLines color="#ff3044" opacity={0.28} />
      </CrashZoom>
    );
  } else if (b.fx === "alarm") {
    wrapped = (
      <>
        <HandheldDrift amp={3.5}>{stage}</HandheldDrift>
        <CinemaOverlay mode="alarm" />
      </>
    );
  } else if (b.fx === "shake") {
    wrapped = (
      <ShakeWrap intensity={11} decay>
        {stage}
      </ShakeWrap>
    );
  } else if (b.fx === "flash") {
    wrapped = (
      <>
        {stage}
        <CinemaOverlay mode="flash" />
      </>
    );
  } else if (b.fx === "glitch") {
    wrapped = (
      <>
        <ShakeWrap intensity={8}>{stage}</ShakeWrap>
        <CinemaOverlay mode="glitch" />
      </>
    );
  } else if (b.fx === "dutch") {
    wrapped = <DutchTilt deg={-3.5}>{stage}</DutchTilt>;
  } else if (b.fx === "vignette") {
    wrapped = (
      <>
        <HandheldDrift amp={2.2}>{stage}</HandheldDrift>
        <CinemaOverlay mode="vignette" />
      </>
    );
  }

  return (
    <CutWrap mode={b.mode}>
      {wrapped}
      {b.hud && <StoryHUD label={b.hud.label} value={b.hud.value} accent={b.hud.accent} />}
      {b.sfx && <Sfx cue={b.sfx} volume={0.64} />}
    </CutWrap>
  );
};

export const Ep5Episode: React.FC<{ captions?: boolean; music?: boolean }> = ({ captions = true }) => {
  const { fps } = useVideoConfig();

  return (
    <AbsoluteFill style={{ backgroundColor: "#060912" }}>
      {timing.shots.map((s) => {
        const list = BEATS[s.id] || BEATS[1];
        const totalDur = Math.max(1, Math.round((s.end - s.start) * fps));
        const shotStart = Math.round(s.start * fps);
        let offset = 0;

        return list.map((b, idx) => {
          const isLast = idx === list.length - 1;
          const dur = isLast ? Math.max(1, totalDur - offset) : Math.max(1, Math.round(totalDur * b.frac));
          const from = shotStart + offset;
          offset += dur;
          return (
            <Sequence key={`${s.id}_${idx}`} from={from} durationInFrames={dur}>
              {renderBeat(b, dur)}
            </Sequence>
          );
        });
      })}

      <Audio src={staticFile("ep5/voice.mp3")} volume={1.0} />
      {captions && <Captions words={timing.shots.flatMap((s) => s.words)} />}
    </AbsoluteFill>
  );
};

export const Ep5ShotStill: React.FC<{ shot?: number; beat?: number }> = ({ shot = 1, beat = 0 }) => {
  const list = BEATS[shot] || BEATS[1];
  const b = list[Math.min(beat, list.length - 1)];
  return renderBeat(b, 60);
};

// High-CTR Custom Thumbnail (1080x1920) — Midnight Hoodie Kid in Crimson Bus + "DON'T SIT BACK"
export const Ep5Thumbnail: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: "#060912" }}>
    <Stage
      cam={{ from: [0.0, 1.48, -0.5], to: [0.0, 1.48, -0.5], lookFrom: [0, 1.15, -3.2], fov: 50 }}
      look={lookRed}
      dur={30}
    >
      <MidnightBusCabinSet alarm boltLocked speedMph={90}>
        <Toon
          spec={CAST.hero}
          pos={POS_BACK_SEAT}
          pose={{ sit: true, eyes: "wide", mouth: "o", armL: "up", armR: "up", shock: true, sweat: true }}
          seed={99}
        />
      </MidnightBusCabinSet>
    </Stage>
    <SpeedLines color="#ff3044" opacity={0.26} />
    <AbsoluteFill style={{ alignItems: "center", paddingTop: 135, pointerEvents: "none" }}>
      <div
        style={{
          background: "#ff2a3c",
          color: "#ffffff",
          fontFamily: "Impact, sans-serif",
          fontSize: 82,
          letterSpacing: 2,
          padding: "12px 34px",
          borderRadius: 18,
          border: "7px solid #12151e",
          boxShadow: "0 12px 0 #12151e",
          transform: "rotate(-2.5deg)",
        }}
      >
        DON'T SIT IN BACK
      </div>
      <div
        style={{
          marginTop: 18,
          background: "#101828",
          color: "#ffe952",
          fontFamily: "Impact, sans-serif",
          fontSize: 56,
          padding: "8px 28px",
          borderRadius: 14,
          border: "5px solid #ffe952",
        }}
      >
        MIDNIGHT BUS 44
      </div>
    </AbsoluteFill>
  </AbsoluteFill>
);
