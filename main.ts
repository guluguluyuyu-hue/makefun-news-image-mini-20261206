// Entry for make.fun's "Today's News in One Image" bounty (Sunday 6 December
// 2026). The front page ships in this repository as entry.png, drawn offline by
// tools/make_image.py; this program's whole job is to place that picture at
// the grader's output path, byte for byte, then warn on stderr if the picture
// ever breaks the gate's caps (1 MiB, 1024x1024).
//
// Run locally:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, readFileSync, statSync } from 'node:fs';
import { join } from 'node:path';

const picture = new URL('./entry.png', import.meta.url);
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
copyFileSync(picture, join(outDir, 'entry.png'));

const CAPS = { bytes: 1_048_576, width: 1024, height: 1024 };
const size = statSync(picture).size;
if (size > CAPS.bytes) {
  console.error(`picture cap: entry.png is ${size} bytes, over the ${CAPS.bytes}-byte cap`);
}
const head = readFileSync(picture).subarray(0, 24);
const isPng = head.subarray(0, 8).equals(Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]));
if (!isPng) {
  console.error('picture: entry.png is not a PNG');
} else {
  const w = head.readUInt32BE(16);
  const h = head.readUInt32BE(20);
  if (w > CAPS.width || h > CAPS.height) {
    console.error(`picture cap: entry.png is ${w}x${h}, over the ${CAPS.width}x${CAPS.height} cap`);
  }
}
