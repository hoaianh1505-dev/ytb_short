// Episode 01 (The $500 Red Door) — 16 Dynamic 3D Shots with Smooth Camera Glides & Character Acting
import React from "react";
import { interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import type { CamKeys, Look } from "../engine/Stage";
import { Toon } from "../engine/Toon";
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

export type Shot = { look: Look; cam: CamKeys; focus: number; Body: React.FC<{ dur: number }> };

const useT = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  return f / fps;
};

const B = (fn: (t: number, dur: number) => React.ReactNode): React.FC<{ dur: number }> => ({ dur }) => {
  const t = useT();
  return <>{fn(t, dur)}</>;
};

const street = streetNightLook();
const hall = hallwayLook();
const bed = bedroomLook();
const sec = securityRoomLook();

export const SHOTS: Record<number, Shot> = {
  // 1. HOOK: Night street outside Arthur's dark mansion — Arthur handing cash to Hero!
  1: {
    look: street,
    focus: 6.2,
    cam: { from: [2.8, 3.2, 5.2], to: [0.4, 2.0, 2.6], lookFrom: [-3.0, 1.8, -3.5], lookTo: [-2.6, 1.5, -2.5], fov: 54 },
    Body: B(() => (
      <SuburbanStreet>
        <Toon spec={C.arthur} pose={{ armR: "point", prop: "coin", eyes: "half", mouth: "smile", look: 1 }} pos={[-3.4, 0.22, -2.5]} seed={1} />
        <Toon spec={C.hero} pose={{ armL: "hold", eyes: "wide", mouth: "grin", look: -1 }} pos={[-1.7, 0.22, -2.3]} seed={2} />
      </SuburbanStreet>
    )),
  },

  // 2. Arthur warning Hero strictly outside the red door with brass key
  2: {
    look: hall,
    focus: 3.4,
    cam: { from: [0.9, 1.65, 1.8], to: [0.4, 1.7, 0.9], lookFrom: [-0.2, 1.5, -2.5], fov: 50 },
    Body: B(() => (
      <MansionHallway doorOpen={0} lockTurned={0}>
        <Toon spec={C.arthur} pose={{ armR: "point", eyes: "angry", mouth: "flat", look: 1 }} pos={[-0.7, 0, -2.6]} seed={1} />
        <Toon spec={C.hero} pose={{ armL: "hips", eyes: "dot", mouth: "flat", look: -1 }} pos={[0.65, 0, -2.3]} seed={2} />
      </MansionHallway>
    )),
  },

  // 3. Easiest money of my life — Hero grinning in warm bedroom counting $500 stacks!
  3: {
    look: bed,
    focus: 3.2,
    cam: { from: [-1.4, 1.9, 1.6], to: [-0.6, 1.75, 0.6], lookFrom: [0.6, 1.35, -1.8], fov: 50 },
    Body: B(() => (
      <HeroBedroom>
        <Toon spec={C.hero} pose={{ armR: "up", prop: "coin", armL: "hips", eyes: "happy", mouth: "grin", look: -1 }} pos={[0.2, 0, -1.2]} seed={3} />
      </HeroBedroom>
    )),
  },

  // 4. Walking down the silent mansion hallway toward the red door at 11:55
  4: {
    look: hall,
    focus: 4.5,
    cam: { from: [0.2, 1.85, 3.8], to: [0.0, 1.65, 1.2], lookFrom: [0, 1.55, -4.8], fov: 54 },
    Body: B((t) => (
      <MansionHallway doorOpen={0} lockTurned={interpolate(t, [1.5, 2.2], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })}>
        <Toon spec={C.hero} pose={{ eyes: "dot", mouth: "smile", armR: "hold" }} pos={[0, 0, 0]} path={{ from: [0.0, 0, 0.5], to: [0.25, 0, -3.6], start: 0, end: 2.2 }} seed={4} />
      </MansionHallway>
    )),
  },

  // 5. Faint scratching behind the red paint — tense close-up on the heavy red door & deadbolt!
  5: {
    look: { ...hall, aperture: 0.55 },
    focus: 2.4,
    cam: { from: [-0.6, 1.65, -2.2], to: [0.35, 1.55, -2.7], lookFrom: [0.1, 1.55, -5.1], fov: 46 },
    Body: B(() => (
      <MansionHallway doorOpen={0} lockTurned={1}>
        <Toon spec={C.hero} pose={{ armL: "up", eyes: "wide", mouth: "flat", look: -1 }} pos={[-0.75, 0, -3.9]} seed={5} />
      </MansionHallway>
    )),
  },

  // 6. Hero shrugging it off ("just a stray cat")
  6: {
    look: hall,
    focus: 3.0,
    cam: { from: [0.9, 1.6, -1.6], to: [0.5, 1.68, -2.2], lookFrom: [-0.2, 1.55, -3.8], fov: 48 },
    Body: B(() => (
      <MansionHallway doorOpen={0} lockTurned={1}>
        <Toon spec={C.hero} pose={{ armL: "shrug", armR: "shrug", eyes: "half", mouth: "smile", look: 1 }} pos={[-0.25, 0, -3.8]} seed={6} />
      </MansionHallway>
    )),
  },

  // 7. Walking home happily down the moonlit street with $500 in pocket
  7: {
    look: street,
    focus: 5.0,
    cam: { from: [-1.5, 1.9, 3.8], to: [2.8, 1.9, 3.2], lookFrom: [0.5, 1.4, -2.5], lookTo: [3.2, 1.4, -2.5], fov: 52 },
    Body: B(() => (
      <SuburbanStreet>
        <Toon spec={C.hero} pose={{ armR: "wave", prop: "coin", eyes: "happy", mouth: "grin" }} pos={[0, 0, 0]} path={{ from: [-1.8, 0.22, -2.5], to: [4.2, 0.22, -2.5], start: 0, end: 3.0 }} seed={7} />
      </SuburbanStreet>
    )),
  },

  // 8. THE PIVOT ("You see, on night twenty-two..."): dramatic low push down the dark hallway
  8: {
    look: { ...hall, exposure: 1.08, fogNear: 5 },
    focus: 3.8,
    cam: { from: [-0.5, 1.25, 2.2], to: [0.0, 1.55, -1.2], lookFrom: [0.0, 1.6, -5.1], fov: 52 },
    Body: B(() => (
      <MansionHallway doorOpen={0} lockTurned={0}>
        <Toon spec={C.hero} pose={{ eyes: "dot", mouth: "flat" }} pos={[0.2, 0, -3.6]} seed={8} />
      </MansionHallway>
    )),
  },

  // 9. Quiet voice whispers through the keyhole: "Please... let me out."
  9: {
    look: { ...hall, aperture: 0.6 },
    focus: 1.9,
    cam: { from: [0.7, 1.52, -2.8], to: [0.45, 1.52, -3.3], lookFrom: [0.25, 1.5, -5.0], fov: 44 },
    Body: B(() => (
      <MansionHallway doorOpen={0} lockTurned={0}>
        <Toon spec={C.hero} pose={{ eyes: "wide", mouth: "o", shiver: true, armL: "up", look: 1 }} pos={[-0.35, 0, -4.1]} seed={9} />
      </MansionHallway>
    )),
  },

  // 10. Hand froze on the cold brass handle — tight suspense close-up!
  10: {
    look: { ...hall, aperture: 0.62 },
    focus: 1.6,
    cam: { from: [0.3, 1.48, -3.3], to: [0.55, 1.44, -3.75], lookFrom: [0.58, 1.38, -5.12], fov: 40 },
    Body: B(() => (
      <MansionHallway doorOpen={0} lockTurned={0}>
        <Toon spec={C.hero} pose={{ armR: "point", eyes: "wide", mouth: "wavy", shiver: true }} pos={[-0.1, 0, -4.3]} seed={10} />
      </MansionHallway>
    )),
  },

  // 11. Breaking the rule: turning the key & pushing the heavy red door open!
  11: {
    look: hall,
    focus: 3.0,
    cam: { from: [-0.3, 1.65, -1.6], to: [0.1, 1.65, -3.0], lookFrom: [0.0, 1.55, -5.5], fov: 50 },
    Body: B((t) => {
      const open = interpolate(t, [0.4, 2.0], [0, 0.92], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
      return (
        <MansionHallway doorOpen={open} lockTurned={1}>
          <Toon spec={C.hero} pose={{ armR: "point", eyes: "wide", mouth: "o" }} pos={[0.45, 0, -4.2]} seed={11} />
        </MansionHallway>
      );
    }),
  },

  // 12. Inside wasn't a prisoner or a monster... Hero stepping into eerie blue glow!
  12: {
    look: sec,
    focus: 3.6,
    cam: { from: [1.6, 1.6, 2.2], to: [0.8, 1.65, 1.2], lookFrom: [0.0, 1.7, -2.5], fov: 52 },
    Body: B(() => (
      <SecurityRoom showArthur={false}>
        <Toon spec={C.hero} pose={{ eyes: "wide", mouth: "o", armL: "up", armR: "up" }} pos={[0.2, 0, -0.3]} seed={12} />
      </SecurityRoom>
    )),
  },

  // 13. REVEAL: Wall of giant glowing security screens all pointing at MY OWN HOUSE live!
  13: {
    look: sec,
    focus: 4.0,
    cam: { from: [-1.4, 2.1, 1.8], to: [0.0, 2.05, 0.5], lookFrom: [0.0, 2.05, -3.2], fov: 54 },
    Body: B(() => (
      <SecurityRoom showArthur={false}>
        <Toon spec={C.hero} pose={{ eyes: "wide", mouth: "o", shiver: true, armL: "up" }} pos={[-1.05, 0, -0.8]} seed={13} />
      </SecurityRoom>
    )),
  },

  // 14. Center monitor close-up: Arthur standing outside MY front door holding a brass key!
  14: {
    look: { ...sec, aperture: 0.4 },
    focus: 3.4,
    cam: { from: [0.35, 2.15, 0.9], to: [0.0, 2.15, 0.25], lookFrom: [0.0, 2.15, -3.2], fov: 50 },
    Body: B(() => <SecurityRoom showArthur={true} />),
  },

  // 15. Arthur smiling into the camera outside Hero's real house, turning the lock & walking away!
  15: {
    look: street,
    focus: 3.6,
    cam: { from: [4.2, 1.65, -0.6], to: [5.5, 1.75, -1.6], lookFrom: [5.2, 1.55, -5.0], fov: 48 },
    Body: B((t) => (
      <SuburbanStreet>
        <Toon
          spec={C.arthur}
          pose={{ armR: t < 1.3 ? "point" : "wave", prop: "coin", eyes: "happy", mouth: "grin", look: -1 }}
          pos={[0, 0, 0]}
          path={{ from: [5.2, 0.22, -4.6], to: [2.2, 0.22, -2.5], start: 1.4, end: 3.2 }}
          seed={15}
        />
      </SuburbanStreet>
    )),
  },

  // 16. FINAL LOOPING TWIST: Smartphone buzzing with Arthur's chilling text!
  16: {
    look: { ...sec, aperture: 0.52 },
    focus: 1.9,
    cam: { from: [-0.25, 1.78, 2.85], to: [0.0, 1.75, 2.35], lookFrom: [0.0, 1.75, 0.65], fov: 46 },
    Body: B(() => <PhoneTwistView />),
  },
};
