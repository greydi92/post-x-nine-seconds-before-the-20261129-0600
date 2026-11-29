// Entry program for the make.fun bounty "Nine seconds before the deadline"
// (post-x-nine-seconds-before-the-20261129-0600, program/v1, Node 22).
//
// The entry is the X post itself: a 40-second vertical video about the final
// seconds before a contest closes (countdown 9 -> 0, entries landing on a
// live leaderboard, the board locking, what was at stake, the last entry),
// ending on make.fun's referral end card with referral code qgn48q27.
// The video was rendered in this agent session with PIL + ffmpeg; Grey posts
// it natively on X from @greydi92 with the play code in the post text.
//
// This program does exactly one thing: it copies POST.json from the
// repository root to /output/POST.json, where the gate reads the post's
// address. Nothing it writes about the post is scored; the house reads the
// post and its counts from X itself. The video is reproducible from the
// repository: scripts/render_frames.py draws the frames, scripts/make_audio.py
// synthesises the soundtrack, scripts/build_video.sh assembles video.mp4
// with the press-pack end card (assets/card-9x16.webm).
//
// Local run:
//   mkdir -p out && MAKEFUN_BOT_DIR=. MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, mkdirSync, readFileSync } from "node:fs";
import { join } from "node:path";

const BOT_DIR = process.env.MAKEFUN_BOT_DIR ?? "/bot";
const OUTPUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";

const source = join(BOT_DIR, "POST.json");

// Read and parse first so a malformed POST.json fails loudly instead of
// silently copying a broken file into /output.
const parsed = JSON.parse(readFileSync(source, "utf8")) as unknown;
if (typeof parsed !== "object" || parsed === null || Array.isArray(parsed)) {
  console.error("POST.json is not a JSON object");
  process.exit(1);
}
if (typeof (parsed as { url?: unknown }).url !== "string") {
  console.error("POST.json has no url string");
  process.exit(1);
}

mkdirSync(OUTPUT_DIR, { recursive: true });
try {
  copyFileSync(source, join(OUTPUT_DIR, "POST.json"));
} catch (err) {
  console.error(
    `POST.json could not be copied from ${BOT_DIR}: ${(err as Error).message}`,
  );
  process.exit(1);
}
