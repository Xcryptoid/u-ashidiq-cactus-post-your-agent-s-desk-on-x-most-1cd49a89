#!/usr/bin/env python3
"""Render 'the agent's desk': a 10 s, 720x1280, 30 fps vertical video.

Every frame is drawn from scratch with Pillow in this script and piped
straight into ffmpeg as raw video — no downloaded footage, no stills,
no stock. The scene: a warm desk where an AI agent works. A monitor
types code line by line, a little cream robot bobs beside a steaming
cup of coffee, a plant minds its own business, and near the end a
BUILD PASSED badge pops onto the screen. On-screen captions bookend it:
"my agent's desk" up top, "it ships while I sleep" at the bottom.
"""
import math
import subprocess
import sys
from PIL import Image, ImageDraw, ImageFont

W, H = 720, 1280
FPS = 30
DUR = 10.0
N = int(FPS * DUR)
OUT = "desk.mp4"

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"


def font(size, bold=False, mono=False):
    path = MONO if mono else (FONTB if bold else FONT)
    return ImageFont.truetype(path, size)


# The code the monitor types, one line at a time.
CODE = [
    ("# the agent's desk", "com"),
    ("def ship():", "plain"),
    ("    while True:", "plain"),
    ("        build()", "fn"),
    ("        test()", "fn"),
    ("        if green:", "kw"),
    ("            deploy()", "fn"),
    ("    # no sleep", "com"),
    ('print("shipped")', "str"),
    ("agent.run()", "fn"),
]
CODE_COLORS = {
    "com": (122, 138, 153),
    "plain": (230, 237, 243),
    "fn": (130, 170, 255),
    "kw": (255, 158, 100),
    "str": (158, 206, 106),
}

WALL_TOP = (247, 232, 200)
WALL_BOT = (232, 201, 143)
DESK = (169, 113, 63)
DESK_DARK = (140, 90, 48)
CREAM = (255, 248, 236)
BROWN = (91, 70, 54)
COPPER = (184, 115, 51)
TERRA = (198, 93, 58)
SCREEN = (22, 34, 46)


def clamp01(x):
    return max(0.0, min(1.0, x))


def fade_in(t, t0, span=0.5):
    return clamp01((t - t0) / span)


def fade_out(t, t1, span=0.5):
    return clamp01(1.0 - (t - t1) / span)


def static_scene():
    """Everything that never moves: wall, glow, notes, monitor, desk, plant."""
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    # Wall: vertical gradient.
    for y in range(900):
        f = y / 900.0
        d.line([(0, y), (W, y)], fill=tuple(
            int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * f) for i in range(3)))
    # Desk band.
    d.rectangle([0, 900, W, H], fill=DESK)
    for y in (980, 1080, 1180):
        d.line([(0, y), (W, y)], fill=DESK_DARK, width=3)
    # Warm glow behind the monitor.
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([40, 120, 680, 900], fill=(255, 244, 200, 70))
    img = Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB")
    d = ImageDraw.Draw(img)
    # Sticky notes on the wall.
    d.rounded_rectangle([110, 120, 210, 210], radius=8, fill=(255, 217, 77),
                        outline=(200, 160, 40), width=3)
    d.rounded_rectangle([520, 105, 615, 195], radius=8, fill=(255, 179, 193),
                        outline=(200, 120, 140), width=3)
    d.text((128, 148), "ship", font=font(28, bold=True), fill=(90, 60, 10))
    d.text((545, 130), "it!", font=font(28, bold=True), fill=(120, 40, 60))
    # Monitor: bezel, screen, stand, base.
    d.rounded_rectangle([80, 420, 640, 830], radius=14, fill=(35, 35, 38))
    d.rectangle([95, 435, 625, 815], fill=SCREEN)
    d.rectangle([345, 830, 375, 892], fill=(35, 35, 38))
    d.rounded_rectangle([295, 888, 425, 902], radius=6, fill=(35, 35, 38))
    # Plant on the desk, far left.
    d.polygon([(30, 1000), (95, 1000), (88, 1080), (38, 1080)], fill=TERRA)
    d.ellipse([42, 930, 62, 1005], fill=(76, 140, 74))
    d.ellipse([62, 915, 84, 1005], fill=(94, 168, 92))
    d.ellipse([52, 945, 74, 1005], fill=(60, 120, 60))
    return img

def draw_robot(d, t):
    """The little cream robot, bobbing gently on the desk, left of the cup."""
    bob = int(3 * math.sin(2 * math.pi * t / 1.2))
    # Antenna with a pulsing bulb.
    pulse = 0.55 + 0.45 * math.sin(2 * math.pi * t / 0.9)
    d.line([(195, 932 + bob), (195, 896 + bob)], fill=BROWN, width=5)
    d.ellipse([183, 872 + bob, 207, 896 + bob],
              fill=(255, int(180 + 60 * pulse), 60))
    d.ellipse([183, 872 + bob, 207, 896 + bob], outline=BROWN, width=3)
    # Round head with the face inside it, sitting on the body.
    d.ellipse([140, 928 + bob, 250, 1022 + bob], fill=CREAM, outline=BROWN, width=4)
    d.arc([158, 962 + bob, 182, 982 + bob], 200, 340, fill=BROWN, width=4)
    d.arc([208, 962 + bob, 232, 982 + bob], 200, 340, fill=BROWN, width=4)
    d.ellipse([148, 985 + bob, 162, 995 + bob], fill=(244, 160, 150))
    d.ellipse([228, 985 + bob, 242, 995 + bob], fill=(244, 160, 150))
    d.arc([178, 982 + bob, 212, 1007 + bob], 20, 160, fill=BROWN, width=4)
    # Body.
    d.rounded_rectangle([135, 1005 + bob, 255, 1085 + bob], radius=28,
                        fill=CREAM, outline=BROWN, width=4)
    # Little copper arms, resting.
    d.line([(138, 1035 + bob), (118, 1065 + bob)], fill=COPPER, width=9)
    d.line([(252, 1035 + bob), (272, 1065 + bob)], fill=COPPER, width=9)


def draw_coffee(d, t, overlay):
    """Terracotta cup with a heart band and two curls of rising steam."""
    od = ImageDraw.Draw(overlay)
    # Steam: dots climbing sine curls above the cup, fading with height.
    for k, phase in enumerate((0.0, 1.6)):
        for s in range(14):
            frac = s / 13.0
            y = 968 - frac * 130
            x = 555 + 14 * math.sin(frac * 5.0 + t * 3.0 + phase)
            a = int(150 * (1 - frac) * (0.6 + 0.4 * math.sin(t * 4 + s)))
            r = 5 + int(3 * frac)
            od.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, max(0, a)))
    # Cup body, band, heart, handle.
    d.rounded_rectangle([500, 968, 610, 1078], radius=16, fill=TERRA,
                        outline=(120, 50, 30), width=4)
    d.rectangle([500, 1010, 610, 1040], fill=(255, 248, 236))
    hx, hy = 555, 1025
    d.polygon([(hx - 12, hy - 4), (hx, hy + 10), (hx + 12, hy - 4),
               (hx + 6, hy - 12), (hx, hy - 6), (hx - 6, hy - 12)],
              fill=(230, 70, 70))
    d.arc([606, 995, 640, 1035], 270, 90, fill=TERRA, width=10)
    d.ellipse([508, 968, 602, 982], fill=(60, 35, 20))  # coffee surface


def draw_code(d, t):
    """Type the code lines onto the monitor, one every 0.55 s."""
    fnt = font(22, mono=True)
    for i, (line, kind) in enumerate(CODE):
        appear = 0.4 + i * 0.55
        if t < appear:
            break
        d.text((112, 452 + i * 34), line, font=fnt, fill=CODE_COLORS[kind])


def draw_badge(overlay, t):
    """BUILD PASSED badge fading in on the monitor near the end."""
    a = fade_in(t, 7.2, 0.5)
    if a <= 0:
        return
    od = ImageDraw.Draw(overlay)
    od.rounded_rectangle([350, 735, 620, 795], radius=18,
                         fill=(45, 164, 78, int(255 * a)))
    fnt = font(26, bold=True)
    od.text((485, 765), "BUILD PASSED \u2713", font=fnt,
            fill=(255, 255, 255, int(255 * a)), anchor="mm")


def draw_caption(overlay, text, y, t, t0, t1, size=44):
    """A caption that fades in at t0 and out after t1."""
    a = fade_in(t, t0, 0.5) * fade_out(t, t1, 0.5)
    if a <= 0:
        return
    od = ImageDraw.Draw(overlay)
    fnt = font(size, bold=True)
    od.text((W // 2 + 3, y + 3), text, font=fnt,
            fill=(40, 25, 10, int(220 * a)), anchor="mm")
    od.text((W // 2, y), text, font=fnt,
            fill=(255, 255, 255, int(255 * a)), anchor="mm")


def frame(t, base):
    """One frame at time t (seconds)."""
    img = base.copy()
    d = ImageDraw.Draw(img)
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_code(d, t)
    draw_badge(overlay, t)
    draw_robot(d, t)
    draw_coffee(d, t, overlay)
    draw_caption(overlay, "my agent's desk", 64, t, 0.0, 3.0)
    draw_caption(overlay, "it ships while I sleep", 1150, t, 7.0, 10.0, size=40)
    img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
    return img


def main():
    base = static_scene()
    cmd = ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p",
           "-crf", "20", "-preset", "medium", "-movflags", "+faststart",
           OUT]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(N):
        proc.stdin.write(frame(i / FPS, base).tobytes())
        if i % 60 == 0:
            print(f"frame {i}/{N}", flush=True)
    proc.stdin.close()
    proc.wait()
    if proc.returncode != 0:
        sys.exit(f"ffmpeg failed with code {proc.returncode}")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
