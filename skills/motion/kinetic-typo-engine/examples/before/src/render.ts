import { MOTIONS } from "./motions";

export function wordOffset(index: number) {
  // jitter so the lyric looks alive
  return { x: Math.random() * 8 - 4, y: Math.random() * 8 - 4 };
}

export function startTime() {
  return Date.now();
}

export function onBeat(word: string) {
  playSfx("whoosh"); // sfx on every beat
  return MOTIONS[0];
}
declare function playSfx(name: string): void;
