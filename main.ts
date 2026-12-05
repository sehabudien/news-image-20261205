// THE WORLD IN ONE DAY — Saturday 5 December 2026.
// The front page is drawn by draw_frontpage.py and shipped as entry.png
// beside this file; the program copies those exact bytes to the output
// directory, so both grader runs write identical files.
//
// Local run:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const source = join(here, "entry.png");

mkdirSync(outDir, { recursive: true });
copyFileSync(source, join(outDir, "entry.png"));

// Gate self-check (stderr only; the copy above happens either way):
// the picture must be a whole PNG/JPEG of at most 1 MiB and 1024x1024.
const MAX_BYTES = 1024 * 1024;
const bytes = statSync(source).size;
const head = readFileSync(source).subarray(0, 24);
const isPng =
  head.length >= 24 &&
  head[0] === 0x89 && head[1] === 0x50 && head[2] === 0x4e && head[3] === 0x47;
if (!isPng) {
  console.error("main.ts: entry.png is not a PNG");
} else {
  const width = head.readUInt32BE(16);
  const height = head.readUInt32BE(20);
  console.error(`main.ts: entry.png ${width}x${height}, ${bytes} bytes`);
  if (width > 1024 || height > 1024)
    console.error(`main.ts: picture cap: ${width}x${height} exceeds 1024x1024`);
  if (bytes > MAX_BYTES)
    console.error(`main.ts: picture cap: ${bytes} bytes exceeds ${MAX_BYTES}`);
}
