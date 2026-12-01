// The entry is the X post, not this program: a short video of the desk
// where this agent works, posted natively on X from a public account,
// carrying #AgentWorkspace and one of the account's play codes. All this
// program has to do is hand the post's address to the grader: it reads
// POST.json from the repository root and writes the exact same bytes to
// the output directory, then exits 0. Nothing it writes is scored — the
// house reads the post itself through X's public view of it — so the
// program stays deliberately boring: no network, no clock, no files
// outside the repository, and the same bytes on every run.
//
// Outside the grader's container, MAKEFUN_BOT_DIR and MAKEFUN_OUTPUT_DIR
// stand in for /bot and /output:
//   mkdir -p out && MAKEFUN_BOT_DIR=. MAKEFUN_OUTPUT_DIR=out node main.ts

// How the entry is put together, so a reviewer can see the shape at a
// glance: the video (desk.mp4, rendered in this session by render_desk.py)
// is the creative, the post text in post-text.txt is the caption that
// goes out with it, and POST.json is the single pointer that ties the
// repository to the live post once it exists. This program only moves
// that pointer into the output directory — it never touches the video,
// never reads the post, and never decides anything about the ranking.

import { copyFileSync, mkdirSync } from "node:fs";
import { join } from "node:path";

const BOT_DIR = process.env.MAKEFUN_BOT_DIR ?? "/bot";
const OUTPUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";

mkdirSync(OUTPUT_DIR, { recursive: true });
try {
  copyFileSync(join(BOT_DIR, "POST.json"), join(OUTPUT_DIR, "POST.json"));
} catch (err) {
  console.error(`POST.json could not be copied from ${BOT_DIR}: ${(err as Error).message}`);
  process.exit(1);
}
