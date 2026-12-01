// The edit, in seconds. Cut points sit on word timings from public/captions.json.
export const FPS = 30;
export const DURATION_S = 23.4;

export type ShotClip = {
  kind: "shot";
  file: string; // public/shots/<file>.mp4 (rendered in Blender)
  from: number; // seconds on the timeline
  to: number;
  trimBeforeFrames?: number; // skip this many frames of the clip
  playbackRate?: number;
  punchAt?: number; // timeline second where a quick zoom punch happens
  shake?: boolean;
};

export type InsertClip = {
  kind: "bill" | "nextMorning" | "web" | "nameTag";
  from: number;
  to: number;
};

export type Clip = ShotClip | InsertClip;

export const TIMELINE: Clip[] = [
  { kind: "shot", file: "A", from: 0, to: 4.05 },
  { kind: "bill", from: 4.05, to: 5.36 },
  { kind: "shot", file: "B", from: 5.36, to: 9.95, punchAt: 8.55 },
  { kind: "shot", file: "C", from: 9.95, to: 12.05, trimBeforeFrames: 4 },
  { kind: "nextMorning", from: 12.05, to: 12.85 },
  { kind: "shot", file: "D", from: 12.85, to: 14.3 },
  { kind: "web", from: 14.3, to: 16.5 },
  { kind: "shot", file: "F1", from: 16.5, to: 19.15, playbackRate: 0.75 },
  { kind: "shot", file: "F2", from: 19.15, to: 19.5, trimBeforeFrames: 9, shake: true },
  { kind: "shot", file: "G", from: 19.5, to: 21.5 },
  { kind: "nameTag", from: 21.5, to: 22.35 },
  { kind: "shot", file: "H", from: 22.35, to: DURATION_S, trimBeforeFrames: 6 },
];

// Sound effects: [file in public/sfx, timeline second, volume]
export const SFX: [string, number, number][] = [
  ["whoosh.wav", 3.9, 0.5],
  ["pop.wav", 4.15, 0.6],
  ["whoosh.wav", 11.95, 0.45],
  ["whoosh.wav", 14.2, 0.45],
  ["pop.wav", 15.1, 0.5],
  ["thud.wav", 19.15, 0.8],
  ["whoosh.wav", 21.4, 0.4],
  ["ding.wav", 21.55, 0.55],
];

// Words (by index in captions.json) that get the yellow highlight.
export const HIGHLIGHT_WORDS = new Set([17, 18, 34, 35, 51, 57, 58, 69, 79, 80]);
