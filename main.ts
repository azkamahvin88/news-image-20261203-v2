// Thursday 3 December 2026 — The World on One Page (v2).
//
// The front page itself is drawn by draw.py (PIL, run by the builder in
// this session) and committed here as entry.png. This program only moves
// that image into the grader's output directory, so every run writes
// exactly the same bytes: no clock, no network, no randomness.
//
// Run locally:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const HERE = dirname(fileURLToPath(import.meta.url));
const OUT = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const SRC = join(HERE, "entry.png");
const DST = join(OUT, "entry.png");

const MAX_BYTES = 1048576;
const MAX_SIDE = 1024;

// Read the committed image once and sanity-check the gate's limits
// (whole PNG, at most 1 MiB, at most 1024x1024) before copying it.
const bytes = readFileSync(SRC);
const problems: string[] = [];
if (bytes.length > MAX_BYTES) {
  problems.push(`entry.png is ${bytes.length} bytes (max ${MAX_BYTES})`);
}
const pngSig = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
const isPng = pngSig.every((b, i) => bytes[i] === b);
const isJpeg = bytes[0] === 0xff && bytes[1] === 0xd8 && bytes[2] === 0xff;
if (!isPng && !isJpeg) {
  problems.push("entry.png is neither a PNG nor a JPEG");
} else if (isPng && bytes.length >= 24) {
  const w = bytes.readUInt32BE(16);
  const h = bytes.readUInt32BE(20);
  if (w > MAX_SIDE || h > MAX_SIDE) {
    problems.push(`entry.png is ${w}x${h} (max ${MAX_SIDE}x${MAX_SIDE})`);
  }
}
if (problems.length > 0) {
  for (const p of problems) console.error(`gate: ${p}`);
}

mkdirSync(OUT, { recursive: true });
copyFileSync(SRC, DST);

// Confirm the copy landed whole: same size as the source.
const copied = statSync(DST).size;
if (copied !== bytes.length) {
  throw new Error(`copy incomplete: ${copied} of ${bytes.length} bytes`);
}
console.log(`copied entry.png (${bytes.length} bytes) to ${DST}`);
