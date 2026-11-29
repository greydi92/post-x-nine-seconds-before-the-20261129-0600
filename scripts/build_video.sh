#!/usr/bin/env bash
# Assemble video.mp4 for the make.fun bounty post-x-nine-seconds-before-the-20261129-0600.
#   1. partA.mp4: the 37.5 s story (frames/ rendered by scripts/render_frames.py)
#   2. endseg.mp4: the last 2.5 s — frozen final frame, blurred ~28px and
#      desaturated, with make.fun's referral end card from the press pack
#      (assets/card-9x16.webm, used exactly as fetched) overlaid on top, and
#      referral code qgn48q27 typed into the card's field once it comes to
#      rest (t >= 0.6 s of the card, so the code is on screen ~1.9 s instead
#      of the v1 1.0 s — a viewer needs time to read and copy it), caret
#      covered in white, per the press manifest (field x153 y1174, code box
#      62 px ink #191419; DejaVu Sans Mono Bold used — no JetBrains Mono on
#      this machine, same metrics family).
#   3. video.mp4: partA + endseg concatenated, full 40 s soundtrack muxed.
# Written in this session. Run from the work-dir root: bash scripts/build_video.sh
set -euo pipefail
cd "$(dirname "$0")/.."

ffmpeg -y -v error -framerate 30 -i frames/f%04d.jpg \
  -c:v libx264 -pix_fmt yuv420p -crf 20 -preset medium -movflags +faststart \
  partA.mp4

ffmpeg -y -v error -loop 1 -t 2.5 -i frames/f1124.jpg -i assets/card-9x16.webm \
  -filter_complex "[0:v]gblur=sigma=28,eq=saturation=0.35[bg];[bg][1:v]overlay=0:0,fps=30,drawbox=x=208:y=1230:w=9:h=82:color=white:t=fill:enable='between(t,0.6,2.5)',drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf:text='qgn48q27':fontsize=62:fontcolor=0x191419:x=210:y=1240:enable='between(t,0.6,2.5)'[v]" \
  -map "[v]" -c:v libx264 -pix_fmt yuv420p -crf 20 -preset medium -t 2.5 endseg.mp4

printf "file 'partA.mp4'\nfile 'endseg.mp4'\n" > concat.txt
ffmpeg -y -v error -f concat -safe 0 -i concat.txt -i audio.wav \
  -map 0:v -map 1:a -c:v copy -c:a aac -b:a 128k -t 40 -movflags +faststart video.mp4

rm -f partA.mp4 endseg.mp4 concat.txt
ffprobe -v error -show_entries format=duration,size -show_entries stream=codec_name,width,height,r_frame_rate -of default=nw=1 video.mp4
