// 1-Line Synced Sound Effect Helper for Remotion (<Sfx cue="boom_twist" volume={0.75} />)
import React from "react";
import { Audio, staticFile } from "remotion";

export type SfxCue =
  | "whoosh_fast"
  | "boom_twist"
  | "pop_badge"
  | "cash_chime"
  | "lock_click"
  | "door_creak"
  | "heartbeat"
  | "alarm_beep"
  | "glitch_zap"
  | "thunder_boom"
  | "clock_tick"
  | "ding_reveal";

export const Sfx: React.FC<{ cue: SfxCue; volume?: number }> = ({ cue, volume = 0.65 }) => (
  <Audio src={staticFile(`sfx/${cue}.mp3`)} volume={volume} />
);
