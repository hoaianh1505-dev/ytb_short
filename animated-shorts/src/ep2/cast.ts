import type { ToonSpec } from "../engine/draw";

export const C: Record<string, ToonSpec> = {
  // SIGNATURE CHANNEL MASCOT: "Midnight Hoodie Kid"
  // Royal cobalt streetwear hoodie + white drawstrings + kangaroo pocket + gold-yellow headphones + messy highlight hair!
  hero: {
    hat: "none",
    coat: "#2658c8",
    hoodie: true,
    headphones: "#ffbe2e",
    hair: "#1e1a24",
    hairStyle: "messy",
    height: 0.96,
  },
  // Rich eccentric neighbor Arthur (deep navy-plum coat, gold vest, silver hair, glasses, bowler)
  arthur: {
    hat: "bowler",
    hatColor: "#1b1a24",
    band: "#d4a63a",
    coat: "#2b2548",
    vest: "#d4a63a",
    hair: "#d4d0c8",
    glasses: true,
    moustache: true,
    height: 1.02,
  },
};
