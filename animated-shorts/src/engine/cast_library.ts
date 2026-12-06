// Studio v4.0 — Reusable 8-Character US Storytime Cast Library for "Midnight Hoodie" Channel
import type { ToonSpec } from "./draw";

export const CAST: Record<string, ToonSpec> = {
  // 1. CHANNEL SIGNATURE MASCOT: Midnight Hoodie Kid
  hero: {
    hat: "none",
    coat: "#2658c8",
    hoodie: true,
    headphones: "#ffbe2e",
    hair: "#1e1a24",
    hairStyle: "messy",
    height: 0.96,
  },
  // 2. Future / Alternate-Timeline Midnight Hoodie Kid (darker battle-worn cobalt + red headphones)
  futureHero: {
    hat: "none",
    coat: "#162d68",
    hoodie: true,
    headphones: "#ff3838",
    hair: "#16141c",
    hairStyle: "messy",
    height: 0.97,
  },
  // 3. Creepy Night-Shift Boss / Manager (dark charcoal suit, crimson tie, glasses)
  creepyBoss: {
    hat: "none",
    coat: "#222530",
    vest: "#9e2428",
    hair: "#2b2832",
    hairStyle: "neat",
    glasses: true,
    moustache: true,
    height: 1.04,
  },
  // 4. US Police Officer / Undercover Detective (navy uniform, gold badge band, cap)
  policeOfficer: {
    hat: "cabbie",
    hatColor: "#1b2c4c",
    band: "#f0c242",
    coat: "#21365e",
    buttons: "#f0c242",
    hair: "#32241a",
    height: 1.02,
  },
  // 5. Eccentric Billionaire / Rich Neighbor (plum coat, gold vest, bowler hat, silver hair)
  richBillionaire: {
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
  // 6. Best Friend / Roommate (bright emerald streetwear hoodie, warm brown messy hair)
  bestFriend: {
    hat: "none",
    coat: "#228b52",
    hoodie: true,
    hair: "#4c3220",
    hairStyle: "messy",
    height: 0.95,
  },
  // 7. Mysterious Trench-Coat Stranger (dark shadowy silhouette, flatcap/fedora, scarf)
  stranger: {
    hat: "top",
    hatColor: "#14161e",
    band: "#383e4e",
    coat: "#191c26",
    scarf: "#461a20",
    hair: "#121216",
    height: 1.06,
  },
  // 8. Breaking News TV Anchor (burgundy blazer, neat dark hair, glasses)
  newsAnchor: {
    hat: "none",
    coat: "#7a2232",
    vest: "#e8e4dc",
    hair: "#1f1c24",
    hairStyle: "neat",
    glasses: true,
    height: 0.98,
  },
};
