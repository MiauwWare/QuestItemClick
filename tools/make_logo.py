"""Generate the QuestItemClick logo without any third-party packages.

Outputs (paths relative to the addon folder):
  media/logo.tga    64x64 32-bit TGA  - in-game icon (## IconTexture)
  art/logo.png      512x512 PNG       - the logo
  art/logo-400.png  400x400 PNG       - CurseForge project avatar (the size CurseForge asks for)
  art/logo-64.png   64x64 PNG         - preview of the in-game icon

Design: a gold quest mark with cat ears (the Miauwware signature) and a computer mouse with its right button
lit up, on the purple tile with a gold rim shared by the other Miauwware addons. All shapes are signed distance
fields in 0..1 coordinates, so the same design renders crisply at any size.
Original artwork (no Blizzard assets). Must stay readable at 64px: check art/logo-64.png.

Run:  python tools/make_logo.py
"""
import math
import os
import struct
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


# --------------------------------------------------------------------------- SDFs
def sd_circle(x, y, cx, cy, r):
    return math.hypot(x - cx, y - cy) - r


def sd_round_box(x, y, cx, cy, hw, hh, r):
    qx = abs(x - cx) - hw + r
    qy = abs(y - cy) - hh + r
    return math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0) - r


def sd_segment(x, y, ax, ay, bx, by):
    px, py, dx, dy = x - ax, y - ay, bx - ax, by - ay
    h = max(0.0, min(1.0, (px * dx + py * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - dx * h, py - dy * h)


def sd_polygon(x, y, pts):
    d = (x - pts[0][0]) ** 2 + (y - pts[0][1]) ** 2
    s = 1.0
    n = len(pts)
    j = n - 1
    for i in range(n):
        ex, ey = pts[j][0] - pts[i][0], pts[j][1] - pts[i][1]
        wx, wy = x - pts[i][0], y - pts[i][1]
        h = max(0.0, min(1.0, (wx * ex + wy * ey) / (ex * ex + ey * ey)))
        bx, by = wx - ex * h, wy - ey * h
        d = min(d, bx * bx + by * by)
        c1 = y >= pts[i][1]
        c2 = y < pts[j][1]
        c3 = ex * wy > ey * wx
        if (c1 and c2 and c3) or (not c1 and not c2 and not c3):
            s = -s
        j = i
    return s * math.sqrt(d)


# --------------------------------------------------------------------------- colors
def hexc(h, a=1.0):
    h = h.lstrip("#")
    return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)


def lerp(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(4))


def clamp01(t):
    return max(0.0, min(1.0, t))


BG_TOP, BG_BOT = hexc("#4b2a7a"), hexc("#1c0f30")
RIM = hexc("#d9ad45")
OUTLINE = hexc("#2a1503")
SHADOW = hexc("#000000", 0.35)
GOLD_LIGHT, GOLD_DARK = hexc("#ffe58a"), hexc("#c98512")
EAR_INNER = hexc("#f4a6b8")
SHINE = hexc("#ffffff", 0.55)
MOUSE_LIGHT, MOUSE_DARK = hexc("#ffffff"), hexc("#b9c4dc")
MOUSE_OUTLINE = hexc("#14203f")
LIT_LIGHT, LIT_DARK = hexc("#7fe0ff"), hexc("#1f8fe8")
SPARKLE = hexc("#fff4c4")

# ---- quest mark (screen frame): ears on top of a tapering bar, and a dot
BAR = [(0.195, 0.285), (0.445, 0.285), (0.375, 0.625), (0.265, 0.625)]
DOT = (0.32, 0.785, 0.068)
EAR_L = [(0.19, 0.31), (0.185, 0.145), (0.30, 0.27)]
EAR_R = [(0.34, 0.27), (0.455, 0.145), (0.45, 0.31)]
EAR_L_IN = [(0.213, 0.275), (0.21, 0.195), (0.267, 0.262)]
EAR_R_IN = [(0.373, 0.262), (0.43, 0.195), (0.427, 0.275)]
# ---- mouse
MOUSE = (0.70, 0.59, 0.135, 0.20, 0.13)              # cx, cy, half w, half h, corner
SPLIT_Y = 0.565                                      # lower edge of the two buttons
GAP = 0.011                                          # half the width of the lines between the buttons


def mark(x, y):
    return min(sd_polygon(x, y, BAR) - 0.022, sd_circle(x, y, *DOT),
               sd_polygon(x, y, EAR_L) - 0.010, sd_polygon(x, y, EAR_R) - 0.010)


def mark_color(x, y):
    return lerp(GOLD_LIGHT, GOLD_DARK, clamp01((x - 0.19) / 0.27 * 0.4 + (y - 0.2) / 0.65 * 0.7))


def mouse(x, y):
    return sd_round_box(x, y, *MOUSE)


def right_button(x, y):
    return max(mouse(x, y) + 0.012, MOUSE[0] + GAP - x, y - SPLIT_Y + GAP)


def lines(x, y):
    """The lines between the buttons, kept inside the mouse."""
    cx = MOUSE[0]
    across = abs(y - SPLIT_Y) - GAP
    down = max(abs(x - cx) - GAP, y - SPLIT_Y)
    return max(min(across, down), mouse(x, y))


def click_rays(x, y):
    """Three short rays above the right button."""
    return min(sd_segment(x, y, 0.775, 0.325, 0.785, 0.265), sd_segment(x, y, 0.835, 0.36, 0.875, 0.31),
               sd_segment(x, y, 0.868, 0.42, 0.915, 0.40)) - 0.013


LAYERS = [
    # tile + rim
    (lambda x, y: sd_round_box(x, y, 0.5, 0.5, 0.47, 0.47, 0.13),
     lambda x, y: lerp(BG_TOP, BG_BOT, y)),
    (lambda x, y: abs(sd_round_box(x, y, 0.5, 0.5, 0.47, 0.47, 0.13) + 0.012) - 0.012,
     lambda x, y: RIM),

    # quest mark: shadow, outline, gold, inner ears, shine
    (lambda x, y: mark(x - 0.014, y - 0.02) - 0.012, lambda x, y: SHADOW),
    (lambda x, y: mark(x, y) - 0.022, lambda x, y: OUTLINE),
    (mark, mark_color),
    (lambda x, y: min(sd_polygon(x, y, EAR_L_IN), sd_polygon(x, y, EAR_R_IN)), lambda x, y: EAR_INNER),
    (lambda x, y: sd_segment(x, y, 0.235, 0.36, 0.275, 0.56) - 0.012, lambda x, y: SHINE),

    # mouse: shadow, outline, body, lit right button, lines
    (lambda x, y: mouse(x - 0.014, y - 0.02) - 0.012, lambda x, y: SHADOW),
    (lambda x, y: mouse(x, y) - 0.022, lambda x, y: MOUSE_OUTLINE),
    (mouse, lambda x, y: lerp(MOUSE_LIGHT, MOUSE_DARK, clamp01((y - 0.39) / 0.4))),
    (right_button, lambda x, y: lerp(LIT_LIGHT, LIT_DARK, clamp01((y - 0.39) / 0.18))),
    (lines, lambda x, y: MOUSE_OUTLINE),

    # the click
    (click_rays, lambda x, y: SPARKLE),
]


# --------------------------------------------------------------------------- render
def render(size):
    """Returns rows of RGBA bytes (top row first), anti-aliased via the SDF."""
    px = 1.0 / size
    rows = []
    for j in range(size):
        y = (j + 0.5) * px
        row = bytearray()
        for i in range(size):
            x = (i + 0.5) * px
            r = g = b = a = 0.0
            for sdf, color in LAYERS:
                cov = 0.5 - sdf(x, y) / px
                if cov <= 0.0:
                    continue
                cov = min(cov, 1.0)
                cr, cg, cb, ca = color(x, y)
                sa = ca * cov
                # premultiplied "over"
                r = cr * sa + r * (1 - sa)
                g = cg * sa + g * (1 - sa)
                b = cb * sa + b * (1 - sa)
                a = sa + a * (1 - sa)
            if a > 0:
                row += bytes((round(r / a * 255), round(g / a * 255), round(b / a * 255), round(a * 255)))
            else:
                row += b"\0\0\0\0"
        rows.append(bytes(row))
    return rows


def downsample(rows, factor):
    """Box-filter downsample (premultiplied) for a crisp small icon."""
    size = len(rows) // factor
    out = []
    for j in range(size):
        row = bytearray()
        for i in range(size):
            acc = [0.0, 0.0, 0.0, 0.0]
            for dj in range(factor):
                src = rows[j * factor + dj]
                for di in range(factor):
                    k = (i * factor + di) * 4
                    al = src[k + 3] / 255
                    acc[0] += src[k] * al
                    acc[1] += src[k + 1] * al
                    acc[2] += src[k + 2] * al
                    acc[3] += al
            n = factor * factor
            al = acc[3] / n
            if al > 0:
                row += bytes((round(acc[0] / n / al), round(acc[1] / n / al), round(acc[2] / n / al), round(al * 255)))
            else:
                row += b"\0\0\0\0"
        out.append(bytes(row))
    return out


def write_png(path, rows):
    size = len(rows)
    raw = b"".join(b"\0" + r for r in rows)

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)


def write_tga(path, rows):
    size = len(rows)
    # uncompressed true-color, 32 bpp, 8 alpha bits, top-left origin (0x28)
    header = struct.pack("<BBBHHBHHHHBB", 0, 0, 2, 0, 0, 0, 0, 0, size, size, 32, 0x28)
    data = bytearray()
    for r in rows:
        for i in range(0, len(r), 4):
            data += bytes((r[i + 2], r[i + 1], r[i], r[i + 3]))  # BGRA
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(header + data)


if __name__ == "__main__":
    big = render(512)
    write_png(os.path.join(ROOT, "art", "logo.png"), big)
    write_png(os.path.join(ROOT, "art", "logo-400.png"), render(400))
    icon = downsample(render(256), 4)
    write_png(os.path.join(ROOT, "art", "logo-64.png"), icon)
    write_tga(os.path.join(ROOT, "media", "logo.tga"), icon)
    print("wrote art/logo.png, art/logo-400.png, art/logo-64.png, media/logo.tga")
