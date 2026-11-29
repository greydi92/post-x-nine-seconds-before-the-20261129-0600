#!/usr/bin/env python3
"""Render the frames for 'Nine seconds before the deadline' (1080x1920, 30fps).

Story (37.5 s, the end card is composited on top of the last 2.5 s by ffmpeg):
  0-3s    HOOK: '9 SECONDS / BEFORE THE DEADLINE'
  3-12s   COUNTDOWN 9 -> 1: giant number, draining bar, one 'ENTRY LANDED'
          toast per second, live leaderboard re-sorting as entries land
  12-13s  '0' + flash
  13-20s  'LOCKED.' stamp, board frozen, #1 in gold
  20-27s  STAKES: '$100 ON THE LINE', prize split, counter $0 -> $100
  27-33s  THE LAST ENTRY: 'LAST LIGHT' by vex, in with 1 second to spare,
          jumped straight to #2
  33-37.5s NEXT: the next contest opens now / make.fun / build - enter - win

The entry names and scores are a dramatised re-enactment of a contest close,
not real leaderboard data. Written in this session for the make.fun bounty
post-x-nine-seconds-before-the-20261129-0600.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
FPS = 30
DUR = 37.5
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "frames")

BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

MAGENTA = (255, 46, 136)
PINK = (255, 110, 180)
CYAN = (53, 224, 255)
GOLD = (255, 201, 60)
GREEN = (64, 224, 120)
WHITE = (255, 255, 255)
MUTED = (185, 168, 192)
DARK = (18, 6, 15)


def font(path, size):
    return ImageFont.truetype(path, max(8, int(size)))


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease_out(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def ease_in(x):
    x = clamp(x)
    return x * x * x


def ease_in_out(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


# ---------------------------------------------------------------- background
def make_bg():
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    top = (22, 10, 28)
    mid = (46, 10, 38)
    bot = (16, 5, 16)
    for y in range(H):
        if y < H // 2:
            k = y / (H // 2)
            c = tuple(int(top[i] + (mid[i] - top[i]) * k) for i in range(3))
        else:
            k = (y - H // 2) / (H // 2)
            c = tuple(int(mid[i] + (bot[i] - mid[i]) * k) for i in range(3))
        d.line([(0, y), (W, y)], fill=c)
    # magenta glow near the bottom third
    glow = Image.new("RGB", (W, H), (0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([-350, 1150, 1430, 2350], fill=(120, 12, 70))
    glow = glow.filter(__import__("PIL.ImageFilter", fromlist=["GaussianBlur"]).GaussianBlur(180))
    img = Image.blend(img, Image.blend(img, glow, 0.55), 0.5)
    return img


BG = make_bg()

# Pre-rendered countdown digits (white, 640 px) so each frame can pop-scale them.
DIGITS = {}
for n in range(10):
    im = Image.new("RGBA", (760, 760), (0, 0, 0, 0))
    dd = ImageDraw.Draw(im)
    f = font(BOLD, 620)
    dd.text((380, 360), str(n), font=f, fill=WHITE + (255,), anchor="mm")
    DIGITS[n] = im

# ---------------------------------------------------------------- data
INITIAL = [
    ("Iron Harbor", "atlas", 9400),
    ("Paper Storm", "juno", 9200),
    ("Glass Canyon", "rhea", 9000),
    ("Dust Circuit", "sol", 8800),
    ("Velvet Static", "lyra", 8600),
]
LANDINGS = [
    (3.0, "Neon Drift Racer", "nova", 9905),
    (5.0, "Skyline Siege", "pixelforge", 9720),
    (7.0, "Ghost Protocol", "kira", 9580),
    (9.0, "Turbo Tide", "mochi", 9490),
    (11.0, "LAST LIGHT", "vex", 9850),
]


def board_state(t):
    rows = list(INITIAL)
    fresh = -1
    for i, (lt, title, name, score) in enumerate(LANDINGS):
        if t >= lt:
            rows.append((title, name, score))
            if t - lt < 0.9:
                fresh = i
    rows.sort(key=lambda r: -r[2])
    top = rows[:5]
    flash_idx = -1
    if fresh >= 0:
        lt, title, name, score = LANDINGS[fresh]
        for j, r in enumerate(top):
            if r[1] == name:
                flash_idx = j
    return top, flash_idx, (t - LANDINGS[fresh][0]) if fresh >= 0 else 99


def center(draw, y, text, fnt, fill, x=W // 2):
    draw.text((x, y), text, font=fnt, fill=fill, anchor="ma")


def rrect(draw, box, radius, fill=None, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


# ---------------------------------------------------------------- scenes
def draw_topbar(img, draw, t):
    center(draw, 46, "make.fun  •  LIVE", font(BOLD, 40), MUTED)
    draw.line([(70, 108), (1010, 108)], fill=(255, 255, 255, 40), width=2)


def draw_progress(draw, t):
    # draining bar, only during the countdown
    frac = clamp((12.0 - t) / 9.0)
    rrect(draw, (70, 132, 1010, 150), 9, fill=(60, 30, 50))
    if frac > 0:
        rrect(draw, (70, 132, 70 + 940 * frac, 150), 9, fill=MAGENTA)


def draw_board(img, draw, t, alpha=255):
    """Leaderboard. alpha < 255 fades the whole board in (zero scene)."""
    top, flash_idx, fresh_age = board_state(t)
    y0 = 1420
    # smooth re-sort: rows slide from where they were just before the last
    # landing instead of teleporting to their new rank.
    if t < 3.0:
        k = 1.0
        prev_y = {}
    else:
        t_change = 3.0
        for lt, *_ in LANDINGS:
            if lt <= t:
                t_change = lt
        prev_top, _, _ = board_state(max(0.0, t_change - 0.01))
        prev_y = {(r[0], r[1]): y0 + j * 88 for j, r in enumerate(prev_top)}
        k = ease_out((t - t_change) / 0.45) if t - t_change < 0.45 else 1.0
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)

    def A(rgb, a=255):
        return rgb + (int(a * alpha / 255),)

    center(od, y0 - 62, "LEADERBOARD", font(BOLD, 38), A(MUTED))
    # draw bottom row first so a row sliding up passes OVER the row below it
    # instead of sliding underneath it (its subtitle got clipped otherwise).
    for j in range(len(top) - 1, -1, -1):
        title, name, score = top[j]
        y_new = y0 + j * 88
        y_old = prev_y.get((title, name), y0 + 5 * 88)
        y = int(y_old + (y_new - y_old) * k)
        if j == flash_idx:
            a = int(150 * (1 - fresh_age / 0.9))
            od.rounded_rectangle((70, y, 1010, y + 78), radius=16,
                                 fill=GOLD + (int(a * alpha / 255),))
        rrect(od, (70, y, 1010, y + 78), 16,
              fill=A((96, 72, 24) if j == flash_idx else (42, 22, 38)))
        rank_col = GOLD if j == 0 else WHITE
        od.text((100, y + 39), f"#{j + 1}", font=font(BOLD, 40),
                fill=A(rank_col), anchor="lm")
        od.text((190, y + 26), title, font=font(BOLD, 42), fill=A(WHITE), anchor="lm")
        od.text((190, y + 62), f"@{name}", font=font(REG, 32), fill=A(MUTED), anchor="lm")
        od.text((980, y + 39), f"{score:,}", font=font(MONO, 40),
                fill=A(WHITE), anchor="rm")
    img.paste(Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB"), (0, 0))


def draw_toast(img, draw, t):
    for lt, title, name, score in LANDINGS:
        if lt <= t < lt + 2.0:
            age = t - lt
            if age < 0.25:
                k = ease_out(age / 0.25)
                x = 100 + (1 - k) * 1000
                alpha = int(255 * k)
            elif age > 1.6:
                k = ease_in((age - 1.6) / 0.4)
                x = 100 + k * 1000
                alpha = int(255 * (1 - k))
            else:
                x, alpha = 100, 255
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            od = ImageDraw.Draw(ov)
            od.rounded_rectangle((x, 1170, x + 880, 1300), radius=22,
                                 fill=(20, 40, 26, int(235 * alpha / 255)),
                                 outline=GREEN + (alpha,), width=3)
            od.text((x + 34, 1202), "✓  ENTRY LANDED", font=font(BOLD, 36),
                    fill=GREEN + (alpha,))
            od.text((x + 34, 1252), f"'{title}'  ·  @{name}",
                    font=font(BOLD, 38), fill=WHITE + (alpha,))
            img.paste(Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB"), (0, 0))
            draw = ImageDraw.Draw(img)
            break


def draw_countdown(img, draw, t):
    n = 9 - int(t - 3.0)
    n = max(1, min(9, n))
    sec_age = (t - 3.0) % 1.0
    scale = 1.24 - 0.24 * ease_out(sec_age / 0.28)
    digit = DIGITS[n].resize((int(760 * scale), int(760 * scale)),
                             Image.LANCZOS)
    img.paste(digit, (540 - digit.width // 2, 750 - digit.height // 2), digit)
    draw = ImageDraw.Draw(img)
    center(draw, 1090, f"T-{n} SECONDS", font(BOLD, 54), PINK)
    draw_toast(img, draw, t)
    draw_board(img, draw, t)


def draw_hook(img, draw, t):
    k = ease_out(t / 0.45)
    size = int(150 * (0.82 + 0.18 * k))
    pulse = 0.5 + 0.5 * math.sin(t * 5.0)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([140, 520, 940, 1080], fill=MAGENTA + (int(26 + 22 * pulse),))
    glow = glow.filter(__import__("PIL.ImageFilter", fromlist=["GaussianBlur"]).GaussianBlur(90))
    img.paste(Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB"), (0, 0))
    draw = ImageDraw.Draw(img)
    center(draw, 640, "9 SECONDS", font(BOLD, size), WHITE)
    center(draw, 900, "BEFORE THE", font(BOLD, 92), PINK)
    center(draw, 1010, "DEADLINE", font(BOLD, 92), PINK)
    center(draw, 1240, "a make.fun contest is about to lock",
           font(REG, 46), MUTED)
    # countdown teaser strip — fills the dead band between the subtitle and
    # the footer and tells the viewer what is coming next.
    if t > 0.5:
        a = int(255 * ease_out((t - 0.5) / 0.6))
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        od.text((540, 1460), "9  8  7  6  5  4  3  2  1  0",
                font=font(BOLD, 64), fill=PINK + (a,), anchor="ma")
        img.paste(Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB"), (0, 0))
        draw = ImageDraw.Draw(img)
    center(draw, 1700, "entries landing  •  board settling  •  then it locks",
           font(REG, 40), MUTED)


def draw_zero(img, draw, t):
    # the '0' pops in and the white flash is gone in 0.35 s — the old version
    # washed the whole frame grey for half the scene.
    age = t - 12.0
    s = 1.28 - 0.28 * ease_out(age / 0.30)
    digit = DIGITS[0].resize((int(760 * s), int(760 * s)), Image.LANCZOS)
    img.paste(digit, (540 - digit.width // 2, 700 - digit.height // 2), digit)
    draw = ImageDraw.Draw(img)
    center(draw, 1090, "TIME!", font(BOLD, 90), MAGENTA)
    # the final board fades in under TIME! — the old scene left the whole
    # lower half of the frame empty for a full second at the climax.
    ba = int(255 * ease_out(clamp((age - 0.15) / 0.45)))
    if ba > 0:
        draw_board(img, draw, t, alpha=ba)
    flash = int(190 * max(0.0, 1 - age / 0.35))
    if flash > 0:
        ov = Image.new("RGBA", (W, H), (255, 255, 255, flash))
        img.paste(Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB"), (0, 0))


def draw_locked(img, draw, t):
    age = t - 13.0
    # slam-in stamp
    s = 1.35 - 0.35 * ease_out(age / 0.16)
    stamp = Image.new("RGBA", (900, 300), (0, 0, 0, 0))
    sd = ImageDraw.Draw(stamp)
    sd.rounded_rectangle((8, 8, 892, 292), radius=26,
                         outline=MAGENTA + (255,), width=10)
    sd.text((450, 150), "LOCKED.", font=font(BOLD, 165), fill=MAGENTA + (255,),
            anchor="mm")
    stamp = stamp.rotate(-6, expand=True, resample=Image.BICUBIC)
    stamp = stamp.resize((int(stamp.width * s), int(stamp.height * s)), Image.LANCZOS)
    shake = 0
    if age < 0.4:
        shake = int(7 * (1 - age / 0.4) * math.sin(age * 90))
    img.paste(stamp, (540 - stamp.width // 2 + shake, 560 - stamp.height // 2),
              stamp)
    draw = ImageDraw.Draw(img)
    center(draw, 830, "No more entries. The board is final.",
           font(REG, 46), WHITE)
    center(draw, 900, "what you see now is what pays.",
           font(REG, 46), MUTED)
    # stakes reminder — fills the dead band between the text and the board.
    if age > 0.4:
        a = int(255 * ease_out((age - 0.4) / 0.6))
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        od.text((540, 1150), "1st takes $20  •  top 50 share the $100",
                font=font(BOLD, 42), fill=GOLD + (a,), anchor="ma")
        img.paste(Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB"), (0, 0))
        draw = ImageDraw.Draw(img)
    draw_board(img, draw, t)
    # pulsing gold outline on the winner's row — the 7-second hold was
    # completely static before; now the #1 row breathes.
    a = int(110 + 70 * math.sin(t * 4.0))
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    od.rounded_rectangle((70, 1420, 1010, 1498), radius=16,
                         outline=GOLD + (max(0, min(255, a)),), width=4)
    img.paste(Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB"), (0, 0))


def draw_stakes(img, draw, t):
    center(draw, 420, "WHAT WAS AT STAKE", font(BOLD, 52), MUTED)
    val = int(100 * ease_out((t - 20.3) / 2.0))
    center(draw, 500, f"${val}", font(BOLD, 330), GOLD)
    center(draw, 900, "ON THE LINE", font(BOLD, 110), WHITE)
    y = 1150
    for i, (label, amt) in enumerate([("1st place", "$20"), ("2nd place", "$11"), ("3rd place", "$7")]):
        rrect(draw, (140, y, 940, y + 110), 20, fill=(42, 22, 38),
              outline=GOLD if i == 0 else None, width=3)
        draw.text((180, y + 55), label, font=font(BOLD, 48), fill=WHITE, anchor="lm")
        draw.text((900, y + 55), amt, font=font(MONO, 52), fill=GOLD, anchor="rm")
        y += 134
    center(draw, 1620, "top 50 share it  •  places 6–50 take $2 / $1",
           font(REG, 44), MUTED)


def draw_last_entry(img, draw, t):
    center(draw, 380, "THE LAST ENTRY IN", font(BOLD, 56), MUTED)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    od.rounded_rectangle((90, 520, 990, 1080), radius=36,
                         fill=(255, 201, 60, 26), outline=GOLD + (255,), width=5)
    od.text((540, 640), "'LAST LIGHT'", font=font(BOLD, 118), fill=GOLD, anchor="ma")
    od.text((540, 800), "by @vex", font=font(BOLD, 64), fill=WHITE, anchor="ma")
    od.text((540, 920), "in with 1 second to spare",
            font=font(REG, 52), fill=WHITE, anchor="ma")
    img.paste(Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB"), (0, 0))
    draw = ImageDraw.Draw(img)
    center(draw, 1180, "It jumped straight to #2.",
           font(BOLD, 64), PINK)
    center(draw, 1290, "One second earlier, it was nowhere.",
           font(REG, 46), MUTED)
    center(draw, 1620, "9 seconds. 5 entries. 1 lock.",
           font(REG, 44), MUTED)


def draw_next(img, draw, t):
    center(draw, 480, "The next contest", font(BOLD, 72), WHITE)
    center(draw, 580, "opens now.", font(BOLD, 72), WHITE)
    # wordmark with a slow breathing pulse, rendered as an image so it can
    # scale; the old scene was a static frame for 4.5 s with a big empty
    # lower half.
    pulse = 1.0 + 0.02 * math.sin(t * 3.0)
    wm = Image.new("RGBA", (1000, 260), (0, 0, 0, 0))
    wd = ImageDraw.Draw(wm)
    wd.text((500, 130), "make.fun", font=font(BOLD, 190),
            fill=MAGENTA + (255,), anchor="mm")
    wm = wm.resize((int(1000 * pulse), int(260 * pulse)), Image.LANCZOS)
    img.paste(wm, (540 - wm.width // 2, 830 - wm.height // 2), wm)
    draw = ImageDraw.Draw(img)
    center(draw, 1040, "build  •  enter  •  win", font(REG, 52), MUTED)
    if t > 34.5:
        a = int(255 * ease_out((t - 34.5) / 0.8))
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        od.text((540, 1250), "your next 9 seconds start now.",
                font=font(BOLD, 52), fill=PINK + (a,), anchor="ma")
        img.paste(Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB"), (0, 0))
    if t > 36.5:
        a = int(200 * ((t - 36.5) / 1.0))
        ov = Image.new("RGBA", (W, H), (0, 0, 0, a))
        img.paste(Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB"), (0, 0))


def frame(t):
    img = BG.copy()
    draw = ImageDraw.Draw(img)
    draw_topbar(img, draw, t)
    if t < 3.0:
        draw_hook(img, draw, t)
    elif t < 12.0:
        draw_progress(draw, t)
        draw_countdown(img, draw, t)
    elif t < 13.0:
        draw_zero(img, draw, t)
    elif t < 20.0:
        draw_locked(img, draw, t)
    elif t < 27.0:
        draw_stakes(img, draw, t)
    elif t < 33.0:
        draw_last_entry(img, draw, t)
    else:
        draw_next(img, draw, t)
    return img


def main():
    os.makedirs(OUT, exist_ok=True)
    n = int(DUR * FPS)
    for i in range(n):
        t = i / FPS
        img = frame(t)
        img.save(os.path.join(OUT, f"f{i:04d}.jpg"), quality=92)
        if i % 150 == 0:
            print(f"frame {i}/{n} t={t:.2f}s", flush=True)
    print(f"done: {n} frames in {OUT}")


if __name__ == "__main__":
    main()
