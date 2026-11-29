import { MOTIONS } from "./motions";

// mulberry32: same seed, same frame, every render
function rng(seed: number) {
  return () => {
    seed |= 0; seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export function wordOffset(index: number, songSeed: number) {
  const r = rng(songSeed * 1000 + index);
  return { x: r() * 8 - 4, y: r() * 8 - 4 };
}

export function frameTime(frame: number, fps: number) {
  return frame / fps; // time comes from the frame number, not the clock
}

export function onBeat(word: string) {
  return MOTIONS[0];
}
