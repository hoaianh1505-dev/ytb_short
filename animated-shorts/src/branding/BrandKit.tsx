import React from "react";
import { AbsoluteFill } from "remotion";
import { Stage } from "../engine/Stage";
import { Toon } from "../engine/Toon";
import { ComicBadge } from "../engine/detail_kit";
import { C } from "../ep2/cast";
import { BasementSet, basementLook } from "../ep3/sets";

const brandLook = {
  ...basementLook("cyan"),
  exposure: 1.32,
  aperture: 0.42,
};

// 1080x1080 Official YouTube Avatar: Close-up hero portrait of Midnight Hoodie Kid in glowing cyan basement!
export const ChannelAvatar: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: "#0a101d" }}>
    <Stage
      look={brandLook}
      dur={30}
      focus={2.2}
      cam={{
        from: [0.55, 1.18, 0.15],
        to: [0.55, 1.18, 0.15],
        lookFrom: [0.72, 1.12, -2.0],
        fov: 42,
      }}
    >
      <BasementSet screenMode="cyan">
        <Toon
          spec={C.hero}
          pose={{ armL: "hips", armR: "wave", eyes: "wide", mouth: "grin", look: -1 }}
          pos={[0.72, 0, -2.0]}
          seed={42}
        />
        <ComicBadge pos={[1.38, 1.88, -2.0]} symbol="!" color="#ffbe2e" />
      </BasementSet>
    </Stage>
  </AbsoluteFill>
);

// 2560x1440 Official YouTube Banner — 100% fitted inside YouTube's 1546x423 "Visible on all devices" safe zone!
export const ChannelBanner: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: "#0a101d" }}>
    <Stage
      look={brandLook}
      dur={30}
      focus={4.0}
      cam={{
        from: [0.2, 1.35, 2.1],
        to: [0.2, 1.35, 2.1],
        lookFrom: [0.0, 1.28, -2.5],
        fov: 46,
      }}
    >
      <BasementSet screenMode="cyan">
        <Toon
          spec={C.hero}
          pose={{ armL: "hips", armR: "wave", eyes: "wide", mouth: "grin", look: -1 }}
          pos={[-1.08, 0.05, -1.45]}
          seed={77}
        />
        <ComicBadge pos={[-1.08, 2.15, -1.45]} symbol="?" color="#ffbe2e" />
      </BasementSet>
    </Stage>

    {/* Soft dark vignette + Safe-Zone centered title block (fits 1546x423 mobile/desktop/TV!) */}
    <AbsoluteFill
      style={{
        background:
          "linear-gradient(90deg, rgba(8,14,26,0.18) 0%, rgba(8,14,26,0.68) 42%, rgba(8,14,26,0.82) 100%)",
        display: "flex",
        flexDirection: "column",
        justifyContent: "center",
        alignItems: "center",
        paddingLeft: 260,
      }}
    >
      <div
        style={{
          fontFamily: "'Segoe UI', Impact, Arial Black, sans-serif",
          fontWeight: 900,
          fontSize: 94,
          letterSpacing: 3,
          color: "#ffffff",
          textShadow: "0 6px 0 #0a1428, 0 0 30px rgba(68,226,255,0.65)",
          lineHeight: 1.0,
          whiteSpace: "nowrap",
        }}
      >
        MIDNIGHT <span style={{ color: "#ffbe2e" }}>HOODIE</span>
      </div>
      <div
        style={{
          marginTop: 16,
          fontFamily: "'Segoe UI', sans-serif",
          fontWeight: 800,
          fontSize: 27,
          letterSpacing: 6,
          color: "#76f6ff",
          background: "rgba(10, 22, 42, 0.88)",
          border: "3px solid #44e2ff",
          borderRadius: 999,
          padding: "8px 28px",
          textShadow: "0 2px 8px rgba(0,0,0,0.8)",
          whiteSpace: "nowrap",
        }}
      >
        3D PLOT-TWIST STORIES  •  NEW SHORTS DAILY
      </div>
    </AbsoluteFill>
  </AbsoluteFill>
);


// Studio v5.0 Visual Verification Showcase (1080x1920)
import { InteriorRoom, KitProp } from "../engine/room_kit";
import { NeonSign } from "../engine/env_kit";
import { CAST } from "../engine/cast_library";
import { StoryHUD } from "../engine/vfx_2d";

export const V5Showcase: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: "#0a101d" }}>
    <Stage
      look={{
        ...brandLook,
        bloom: 0.42,
        exposure: 1.28,
        aperture: 0.38,
      }}
      dur={30}
      focus={3.6}
      cam={{
        from: [0.25, 2.05, 3.85],
        to: [0.25, 2.05, 3.85],
        lookFrom: [0.0, 1.35, -2.5],
        fov: 56,
        rollFrom: -1.0,
      }}
    >
      <InteriorRoom w={8.6} d={7.6} h={4.5} wallStyle="wallpaper" wallColor="#283552" wallAccent="#334366" windowX={-2.2}>
        {/* Real KayKit + Kenney + PolyHaven GLB Models auto-grounded & auto-scaled! */}
        <KitProp kit="kaykit" name="couch_pillows" pos={[-1.55, 0, -2.75]} rotY={0.22} fitHeight={0.95} />
        <KitProp kit="kaykit" name="lamp_standing" pos={[-2.95, 0, -2.95]} fitHeight={1.75} />
        <KitProp kit="kenney" name="kitchenFridge" pos={[2.55, 0, -2.85]} rotY={-0.28} fitHeight={2.05} />
        <KitProp kit="kaykit" name="cabinet_medium_decorated" pos={[0.55, 0, -3.15]} fitHeight={0.95} />
        <KitProp kit="glb" name="WetFloorSign_01" pos={[1.65, 0, -1.35]} rotY={-0.4} fitHeight={0.68} />
        <NeonSign text="RULE #1" pos={[0.55, 2.85, -3.55]} color="#ff3864" size={[2.1, 0.66]} flicker={false} />

        {/* 2.5D Cel-Shaded Characters with New Props & Sweatdrop! */}
        <Toon
          spec={CAST.creepyBoss}
          pose={{ armR: "point", eyes: "angry", mouth: "flat", look: 1 }}
          pos={[-0.75, 0, -1.55]}
          seed={11}
        />
        <Toon
          spec={CAST.hero}
          pose={{ armL: "hold", prop: "flashlight", propHand: "L", armR: "up", eyes: "wide", mouth: "o", sweat: true, shock: true, look: -1 }}
          pos={[0.82, 0, -1.35]}
          seed={22}
        />
      </InteriorRoom>
    </Stage>
    <StoryHUD label="NIGHT SHIFT" value="$10,000 / WEEK" accent="#ffe033" />
  </AbsoluteFill>
);
