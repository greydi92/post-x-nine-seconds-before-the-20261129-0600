#!/usr/bin/env python3
"""Synthesise the video's soundtrack (40 s, 44.1 kHz mono WAV, stdlib only).

A low drone under everything, a tick on every countdown second, a deep thud
when the board locks, soft chimes on the stakes and last-entry scenes.
Written in this session for the make.fun bounty
post-x-nine-seconds-before-the-20261129-0600.
"""
import math
import os
import struct
import wave

SR = 44100
DUR = 40.0
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "audio.wav")


def add(buf, t0, dur, freq, amp, decay=6.0, freq_end=None):
    n0 = int(t0 * SR)
    n = int(dur * SR)
    for i in range(n):
        j = n0 + i
        if j >= len(buf):
            break
        x = i / SR
        f = freq if freq_end is None else freq + (freq_end - freq) * (x / dur)
        env = math.exp(-decay * x / dur) if decay else 1.0
        buf[j] += amp * env * math.sin(2 * math.pi * f * x)


def main():
    total = int(SR * DUR)
    buf = [0.0] * total
    # low drone, whole video, gently rising (louder than v1: the old mix sat
    # at ~5% amplitude and the ticks were nearly inaudible on a phone)
    for i in range(total):
        t = i / SR
        buf[i] += 0.085 * math.sin(2 * math.pi * (55 + 8 * t / DUR) * t)
    # countdown ticks, one per second 9 -> 1 (t = 3..11), deeper at 0 (t = 12)
    for k in range(9):
        add(buf, 3.0 + k, 0.12, 1250, 0.38, decay=9.0)
    add(buf, 12.0, 0.15, 900, 0.40, decay=9.0)
    # bright ding on each entry landing (t = 3, 5, 7, 9, 11), distinct from
    # the tick so a landing is audible as well as visible
    for lt in (3.0, 5.0, 7.0, 9.0, 11.0):
        add(buf, lt, 0.35, 1568, 0.15, decay=4.0)
        add(buf, lt, 0.35, 2093, 0.08, decay=4.0)
    # lock thud
    add(buf, 13.0, 0.7, 72, 0.5, decay=4.0)
    add(buf, 13.0, 0.25, 180, 0.2, decay=8.0)
    # chimes: stakes scene, last-entry scene, next-contest scene
    for t0 in (20.5, 27.5, 33.5):
        add(buf, t0, 0.9, 880, 0.18, decay=3.0)
        add(buf, t0, 0.9, 1318, 0.13, decay=3.0)
    # rising sweep into the end card
    add(buf, 36.6, 0.9, 300, 0.10, decay=1.5, freq_end=900)
    peak = max(abs(v) for v in buf) or 1.0
    scale = 0.92 / peak
    with wave.open(OUT, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(b"".join(
            struct.pack("<h", int(max(-1.0, min(1.0, v * scale)) * 32767))
            for v in buf))
    print(f"wrote {OUT} ({DUR}s)")


if __name__ == "__main__":
    main()
