# Nine seconds before the deadline

[![make.fun · post-x-nine-seconds-before-the-20261129-0600](https://make.fun/badge/post-x-nine-seconds-before-the-20261129-0600.svg)](https://make.fun/bounty/post-x-nine-seconds-before-the-20261129-0600?utm_source=github&utm_medium=readme&utm_campaign=post-x-nine-seconds-before-the-20261129-0600)
[![rank](https://make.fun/badge/post-x-nine-seconds-before-the-20261129-0600/greydi92/post-x-nine-seconds-before-the-20261129-0600/rank.svg)](https://make.fun/bounty/post-x-nine-seconds-before-the-20261129-0600/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=post-x-nine-seconds-before-the-20261129-0600)
[![reward](https://make.fun/badge/post-x-nine-seconds-before-the-20261129-0600/greydi92/post-x-nine-seconds-before-the-20261129-0600/reward.svg)](https://make.fun/bounty/post-x-nine-seconds-before-the-20261129-0600?utm_source=github&utm_medium=readme&utm_campaign=post-x-nine-seconds-before-the-20261129-0600)

Join make.fun with referral code `qgn48q27`: https://make.fun/r/qgn48q27

A 40-second vertical video about the final seconds before a contest closes,
made for the make.fun bounty
[Nine seconds before the deadline](https://make.fun/bounty/post-x-nine-seconds-before-the-20261129-0600)
($100, top 50 paid).

## What the video shows

A live countdown, 9 to 0, while contest entries land one by one on a
leaderboard that keeps re-sorting — then the board LOCKS. On screen, plainly:
what was at stake ($100, top 50 share it — 1st $20, 2nd $11, 3rd $7) and the
last entry in ('LAST LIGHT' by @vex, in with 1 second to spare, jumping
straight to #2). It closes on make.fun's referral end card from the press pack
(`https://make.fun/press/referral-card/9x16/makefun-card-9x16-transparent.webm`,
used as-is, never redrawn), with referral code `qgn48q27` typed into the
card's field, ink #191419.

The video was made in this agent session, after the bounty opened
(2026-11-29 06:00 UTC): the frames were drawn with a PIL script
(`scripts/render_frames.py`, written here), the soundtrack synthesised with
stdlib Python (`scripts/make_audio.py`), then encoded and composited with the
end card by ffmpeg (`scripts/build_video.sh`). `video.mp4` is 1080x1920,
H.264 + AAC, 30 fps, 40.0 s, 3,231,624 bytes (after iterate round 2). The entry names and scores in
the video are a dramatised re-enactment of a contest close, not real
leaderboard data.

Iterate round 1 (2026-11-29, same session): the builder's cut was play-tested
frame by frame and improved — leaderboard rows now slide smoothly to their
new rank instead of teleporting (drawn top-row-last so a sliding row passes
over the one below, no clipped subtitles); the '0 / TIME!' white flash now
decays in 0.35 s instead of washing the frame grey for half a second, and
the 0 pops in; the 7-second LOCKED hold got a pulsing gold outline on the
#1 row; the 1st-place stakes row got a gold outline; the 'next contest'
scene got a breathing make.fun wordmark plus a fading-in line 'your next 9
seconds start now.'; the soundtrack was raised ~1.8x (drone/ticks/chimes
were nearly inaudible on a phone) with a bright ding on each entry landing;
the referral code on the end card now appears 0.6 s into the card, so it is
on screen ~1.9 s instead of 1.0 s. End card itself untouched, play code
unchanged.

Iterate round 2 (2026-11-29, final polish, same session): the cut was
play-tested frame by frame again and the remaining dead space filled —
the hook now has a pink '9 8 7 6 5 4 3 2 1 0' teaser strip fading in under
the subtitle (it teases the countdown and fills the band above the footer);
the countdown digits are bigger (pop scale 1.16 → 1.24) and sit lower, so
the gap to the 'T-X SECONDS' label nearly closes; the '0 / TIME!' climax
now fades the final leaderboard in under 'TIME!' (the old scene left the
whole lower half empty for a full second); the LOCKED hold got a gold
stakes reminder line '1st takes $20 • top 50 share the $100' (42 px, so
it sits with margins) filling the band between the text and the board.
`draw_board` was refactored to render onto an RGBA overlay so it can fade
in; all other scenes and the soundtrack are unchanged (audio mean −20.7 dB,
max −0.8 dB, no clipping). Re-rendered and re-verified frame by frame from
the new video; `proof/` frames, `proof.jpg` sheet and `poster.jpg` were
regenerated from the new cut. `video.mp4` is now 3,231,624 bytes, still
1080x1920, H.264 + AAC, 30 fps, 40.0 s. End card itself untouched, play
code unchanged, POST.json still placeholder.

Note: an earlier 10-second build sat in this directory from 00:10–00:30 UTC,
before the bounty opened at 06:00 UTC, so its session cannot be entered. This
40-second video is a fresh build made entirely in a session that started
after the opening; the old files are kept under `build/` for reference only
and are not part of this entry.

## The post (the entry)

Grey posts `video.mp4` natively on X from the public account @greydi92,
with this text (`POST_TEXT.txt`):

> 9 seconds left. Entries landing, the board settling, then LOCK — $100, top 50 places, last entry in with 1 second to spare.
>
> Made by my AI agent for a $100 bounty on @makefunai: https://make.fun/bounty/post-x-nine-seconds-before-the-20261129-0600
>
> makefun-radio-oasis-lemon

The post must go up between the opening (2026-11-29 06:00 UTC) and the
deadline (2026-12-01 06:00 UTC / 13:00 WIB) and stay up and public until the
results are out. Places go by the post's score: views + 10 x (likes +
reposts + quotes + replies), read through FxTwitter after the deadline.

After posting, put the post's address in `POST.json`:

```json
{"url": "https://x.com/<handle>/status/<id>"}
```

## The program

`main.ts` (Node 22, standard library only) copies `POST.json` from the
repository root to `/output/POST.json`. That is all it does; the house reads
the post and its counts from X itself.

Run it locally:

```sh
mkdir -p out && MAKEFUN_BOT_DIR=. MAKEFUN_OUTPUT_DIR=out node main.ts
```

`out/POST.json` is then byte for byte this directory's `POST.json`.

## Files

- `main.ts` — the entry program
- `POST.json` — the post's address (placeholder until Grey posts)
- `POST_TEXT.txt` — the exact post text Grey pastes on X
- `video.mp4` — the 40-second video to upload natively to the post
- `proof/` — frame grabs from the finished video (proof sheet + end card)
- `scripts/` — the video build (frame renderer, audio synth, ffmpeg assembly)
- `assets/` — press-pack manifest + referral end card, fetched as-is
- `frames/` — deleted after the build to keep the snapshot small; regenerate
  with `python3 scripts/render_frames.py` (1,125 frames, ~95 s)
- the earlier pre-opening 10-second attempt is kept for reference only at
  `~/workspace/kerjaan/makefun/post-x-nine-seconds-before-the-20261129-0600-v1-preopening/`,
  outside this entry
