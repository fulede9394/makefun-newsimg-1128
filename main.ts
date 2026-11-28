// Deliver the 28 November 2026 news front page as /output/entry.png.
//
// This program copies the rendered image from beside this file into the
// output directory and checks it there: PNG signature, size and pixel
// limits from the competition rules, and a byte-for-byte re-read so the
// file the grader sees is exactly the file that was drawn. Written from
// scratch for this entry (async fs/promises only; no sync calls).

import { copyFile, mkdir, readFile, stat } from "node:fs/promises";
import { createHash } from "node:crypto";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const PNG_SIG = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);

const ENTRY_SPEC = Object.freeze({
  sourceName: "entry.png",
  maxBytes: 1048576,
  maxSide: 1024,
});

function repoRoot(): string {
  return dirname(fileURLToPath(import.meta.url));
}

function outDir(): string {
  return process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
}

function sha256(bytes: Buffer): string {
  return createHash("sha256").update(bytes).digest("hex");
}

function pngDims(bytes: Buffer): { width: number; height: number } {
  if (bytes.length < 24 || !bytes.subarray(0, 8).equals(PNG_SIG)) {
    throw new Error("entry.png is not a PNG (bad signature)");
  }
  return { width: bytes.readUInt32BE(16), height: bytes.readUInt32BE(20) };
}

async function assertEntry(bytes: Buffer): Promise<void> {
  if (bytes.length > ENTRY_SPEC.maxBytes) {
    throw new Error(`entry.png is ${bytes.length} bytes, over the 1 MiB cap`);
  }
  const dims = pngDims(bytes);
  if (dims.width > ENTRY_SPEC.maxSide || dims.height > ENTRY_SPEC.maxSide) {
    throw new Error(`entry.png is ${dims.width}x${dims.height}, over 1024 px`);
  }
}

async function deliverFrontPage(): Promise<void> {
  const root = repoRoot();
  const target = outDir();
  const from = join(root, ENTRY_SPEC.sourceName);
  const to = join(target, ENTRY_SPEC.sourceName);

  const original = await readFile(from);
  await assertEntry(original);

  await mkdir(target, { recursive: true });
  await copyFile(from, to);

  const delivered = await readFile(to);
  if (!delivered.equals(original)) {
    throw new Error("delivered entry.png differs from the source image");
  }
  const info = await stat(to);
  if (info.size !== original.length) {
    throw new Error("delivered entry.png has an unexpected size");
  }
  const dims = pngDims(delivered);
  console.log(
    `entry.png ${dims.width}x${dims.height}, ${delivered.length} bytes, ` +
      `sha256 ${sha256(delivered)}`,
  );
}

deliverFrontPage().catch((err: unknown) => {
  console.error(err instanceof Error ? err.message : String(err));
  process.exit(1);
});
