#!/usr/bin/env python3
"""Procedural make.fun entry: "Me? Never." — 1024x1024 PNG, stdlib only.

A big orange cat sits on a keyboard, one paw still planted on glowing
pressed keys, the other raised palm-out in denial, halo tilted, eyes
sliding sideways, while the monitor behind it glows with gibberish.
Painted with filled shapes on a 2048x2048 canvas, box-downscaled to
1024x1024, PNG-encoded with zlib. Deterministic; no network/secrets.
Falls back to ./output/entry.png locally when /output is absent.
"""
import math, os, struct, zlib
from pathlib import Path

S = 2
W = H = 1024 * S
px = bytearray(W * H * 3)

def span(y, x0, x1, c, a=255):
    if y < 0 or y >= H: return
    x0 = max(0, x0); x1 = min(W - 1, x1)
    if x1 < x0: return
    i = (y * W + x0) * 3; n = x1 - x0 + 1
    if a == 255:
        px[i:i + n * 3] = bytes(c) * n
    else:
        ia = 255 - a
        for k in range(i, i + n * 3, 3):
            px[k] = (c[0] * a + px[k] * ia) // 255
            px[k + 1] = (c[1] * a + px[k + 1] * ia) // 255
            px[k + 2] = (c[2] * a + px[k + 2] * ia) // 255

def rect(x, y, w, h, c, a=255):
    for yy in range(int(y * S), int((y + h) * S)):
        span(yy, int(x * S), int((x + w) * S) - 1, c, a)

def ellipse(cx, cy, rx, ry, c, a=255):
    y0, y1 = int((cy - ry) * S), int((cy + ry) * S)
    for yy in range(y0, y1 + 1):
        t = ((yy / S) - cy) / ry
        if abs(t) > 1: continue
        dx = rx * math.sqrt(1 - t * t)
        span(yy, int((cx - dx) * S), int((cx + dx) * S), c, a)

def ring(cx, cy, rx, ry, thick, c):
    for i in range(181):
        a = i / 180 * 2 * math.pi
        ellipse(cx + rx * math.cos(a), cy + ry * math.sin(a), thick / 2, thick / 2, c)

def poly(pts, c, a=255):
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys) * S), int(max(ys) * S) + 1):
        y = yy / S; xs = []
        for i in range(len(pts)):
            x1, y1 = pts[i]; x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(yy, int(xs[i] * S), int(xs[i + 1] * S), c, a)

def line(x1, y1, x2, y2, w, c, a=255):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1)))
    for i in range(steps + 1):
        t = i / steps
        ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, w / 2, c, a)

def rrect(x, y, w, h, r, c, a=255):
    rect(x + r, y, w - 2 * r, h, c, a); rect(x, y + r, w, h - 2 * r, c, a)
    for cx, cy in [(x + r, y + r), (x + w - r, y + r), (x + r, y + h - r), (x + w - r, y + h - r)]:
        ellipse(cx, cy, r, r, c, a)

FONT = {
'A':"01110 10001 10001 11111 10001 10001 10001",'B':"11110 10001 10001 11110 10001 10001 11110",
'C':"01110 10001 10000 10000 10000 10001 01110",'D':"11100 10010 10001 10001 10001 10010 11100",
'E':"11111 10000 10000 11110 10000 10000 11111",'F':"11111 10000 10000 11110 10000 10000 10000",
'G':"01110 10001 10000 10111 10001 10001 01111",'H':"10001 10001 10001 11111 10001 10001 10001",
'I':"01110 00100 00100 00100 00100 00100 01110",'J':"00111 00010 00010 00010 00010 10010 01100",
'K':"10001 10010 10100 11000 10100 10010 10001",'L':"10000 10000 10000 10000 10000 10000 11111",
'M':"10001 11011 10101 10101 10001 10001 10001",'N':"10001 11001 10101 10011 10001 10001 10001",
'O':"01110 10001 10001 10001 10001 10001 01110",'P':"11110 10001 10001 11110 10000 10000 10000",
'Q':"01110 10001 10001 10001 10101 10010 01101",'R':"11110 10001 10001 11110 10100 10010 10001",
'S':"01111 10000 10000 01110 00001 00001 11110",'T':"11111 00100 00100 00100 00100 00100 00100",
'U':"10001 10001 10001 10001 10001 10001 01110",'V':"10001 10001 10001 10001 10001 01010 00100",
'W':"10001 10001 10001 10101 10101 10101 01010",'X':"10001 01010 00100 00100 00100 01010 10001",
'Y':"10001 01010 00100 00100 00100 00100 00100",'Z':"11111 00001 00010 00100 01000 10000 11111",
'0':"01110 10001 10011 10101 11001 10001 01110",'1':"00100 01100 00100 00100 00100 00100 01110",
'2':"01110 10001 00001 00010 00100 01000 11111",'3':"11111 00010 00100 00010 00001 10001 01110",
'4':"00010 00110 01010 10010 11111 00010 00010",'5':"11111 10000 11110 00001 00001 10001 01110",
'6':"00110 01000 10000 11110 10001 10001 01110",'7':"11111 00001 00010 00100 01000 01000 01000",
'8':"01110 10001 10001 01110 10001 10001 01110",'9':"01110 10001 10001 01111 00001 00010 01100",
'?':"01110 10001 00001 00010 00100 00000 00100",'!':"00100 00100 00100 00100 00100 00000 00100",
'.':"00000 00000 00000 00000 00000 01100 01100",';':"00000 01100 01100 00000 01100 01100 01000",
'$':"00100 01111 10100 01110 00101 11110 00100",'#':"01010 01010 11111 01010 11111 01010 01010",
'@':"01110 10001 10111 10101 10110 10000 01110",'*':"00000 10101 01110 11111 01110 10101 00000",
' ':"00000 00000 00000 00000 00000 00000 00000",'-':"00000 00000 00000 01110 00000 00000 00000",
}
def text(x, y, s, scale, c):
    cx = x
    for ch in s.upper():
        glyph = FONT.get(ch, FONT[' ']).split()
        for r, row in enumerate(glyph):
            for col, bit in enumerate(row):
                if bit == '1':
                    rect(cx + col * scale, y + r * scale, scale, scale, c)
        cx += 6 * scale
    return cx - x

def text_w(s, scale): return len(s) * 6 * scale - scale

NAVY=(24,28,58); TEAL=(18,120,130); GLOW=(120,240,220); GREEN=(140,255,170)
ORANGE=(245,150,55); DARKOR=(205,105,30); CREAM=(255,238,205); PINK=(250,140,160)
INK=(38,30,45); WHITE=(255,255,252); GOLD=(255,205,60); RED=(235,80,80)

# background + monitor glow
for i in range(1024):
    rect(0, i, 1024, 1, (24 + i // 28, 28 + i // 40, 58 + i // 22))
ellipse(512, 300, 560, 330, GLOW, 40)
rrect(48, 36, 928, 452, 34, (32,36,66))
rrect(78, 66, 868, 392, 22, (10,52,66))
rrect(78, 66, 868, 392, 22, TEAL, 90)
gib = ["ASDFGHJKL;;;;; QWERTYUIOP", "ZXCVBNM,,,, 1234567890 $$$$",
       "QWERTY ASDFGH JKL; ####", "MEOWMEOWMEOW @@@@ !!!!!",
       "ASDF ASDF ASDF ;;;; ****", "PPPP OOOO IIII UUUU YYYY"]
for i, g in enumerate(gib):
    text(112, 96 + i * 56, g, 5, GREEN if i % 2 == 0 else GLOW)
rect(112, 96 + 6 * 56, 26, 36, GREEN)  # cursor

# desk + keyboard base (cat sits on it)
rect(0, 742, 1024, 282, (74,52,84))
poly([(30,768),(994,768),(1024,1024),(0,1024)], (44,44,74))
rows = ["1234567890", "QWERTYUIOP", "ASDFGHJKL;", "ZXCVBNM,."]
for r, row in enumerate(rows):
    y = 800 + r * 52; kw = 86 + r * 4; x0 = 512 - len(row) * kw / 2
    for i, ch in enumerate(row):
        x = x0 + i * kw
        pressed = (r == 2 and i in (6, 7, 8)) or (r == 3 and i in (5, 6, 7))
        rrect(x + 4, y + (8 if pressed else 0), kw - 8, 46, 10,
              GOLD if pressed else (225,228,240))
        text(x + kw / 2 - 10, y + 10 + (8 if pressed else 0), ch, 4, INK)


# body + belly
ellipse(512, 665, 330, 235, ORANGE)
ellipse(512, 715, 195, 160, CREAM)

# raised denial paw (viewer left): arm + palm with beans
line(300, 680, 185, 545, 105, ORANGE)
ellipse(172, 505, 88, 96, CREAM)
ellipse(172, 530, 34, 28, PINK)
for dx, dy in [(-52,-38),(-18,-58),(18,-58),(52,-38)]:
    ellipse(172 + dx, 505 + dy, 17, 22, PINK)

# ears
poly([(268,360),(300,150),(452,268)], ORANGE)
poly([(756,360),(724,150),(572,268)], ORANGE)
poly([(305,330),(322,205),(420,278)], PINK)
poly([(719,330),(702,205),(604,278)], PINK)

# head
ellipse(512, 468, 302, 252, ORANGE)
ellipse(512, 560, 185, 128, CREAM)  # muzzle
for dx in (-70, 0, 70):  # forehead stripes
    line(512 + dx, 238, 512 + dx, 302, 24, DARKOR)
for sx in (-1, 1):  # cheek stripes
    line(512 + sx * 268, 500, 512 + sx * 205, 520, 20, DARKOR)
    line(512 + sx * 262, 552, 512 + sx * 205, 558, 20, DARKOR)

# tilted halo of innocence
ring(512, 196, 128, 34, 17, GOLD)

# huge sideways-glancing eyes (denial side-eye, up-left)
for cx in (392, 632):
    ellipse(cx, 448, 86, 98, WHITE)
    ellipse(cx - 34, 420, 40, 52, INK)
    ellipse(cx - 46, 398, 14, 18, WHITE)
    # raised, worried-innocent brows (inner ends up)
    if cx < 512: line(cx - 74, 326, cx + 62, 300, 17, INK)
    else: line(cx - 62, 300, cx + 74, 326, 17, INK)
# nose + small shocked 'o' mouth
poly([(478,548),(546,548),(512,586)], (235,105,130))
ellipse(512, 632, 27, 34, INK)
ellipse(512, 644, 15, 16, (190,80,95))
# whiskers
for sx in (-1, 1):
    for dy, tilt in [(-16,-26),(4,0),(24,26)]:
        line(512 + sx * 120, 566 + dy, 512 + sx * 330, 566 + dy + tilt, 7, WHITE)
# blush + sweat drop
ellipse(300, 565, 52, 28, PINK, 150); ellipse(724, 565, 52, 28, PINK, 150)
poly([(822,300),(862,378),(782,378)], (130,210,255))
ellipse(822, 378, 40, 34, (130,210,255))

# planted paw on the glowing keys (viewer right)
line(700, 700, 742, 852, 118, ORANGE)
ellipse(752, 892, 104, 66, ORANGE)
ellipse(752, 908, 82, 46, CREAM)
for dx in (-58, -20, 20, 58):
    line(752 + dx, 862, 752 + dx, 900, 9, DARKOR)
for dx, dy in [(-165,-45),(168,-35),(150,55)]:  # click sparkles
    cx, cy = 752 + dx, 892 + dy
    line(cx - 26, cy, cx + 26, cy, 11, GOLD); line(cx, cy - 26, cx, cy + 26, 11, GOLD)

# speech bubble
poly([(742,150),(820,238),(866,132)], WHITE)
ellipse(830, 104, 168, 78, WHITE)
msg = "ME? NEVER."
text(830 - text_w(msg, 5) / 2, 104 - 18, msg, 5, INK)

# downscale 2x and encode PNG
out = bytearray(1024 * 1024 * 3)
for y in range(1024):
    for x in range(1024):
        i = (y * 1024 + x) * 3
        for ch in range(3):
            out[i + ch] = (px[((2*y)*W + 2*x)*3+ch] + px[((2*y)*W + 2*x+1)*3+ch]
                           + px[((2*y+1)*W + 2*x)*3+ch] + px[((2*y+1)*W + 2*x+1)*3+ch]) // 4
raw = b"".join(b"\x00" + bytes(out[y*3072:(y+1)*3072]) for y in range(1024))
def chunk(tag, data):
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
png = (b"\x89PNG\r\n\x1a\n"
       + chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(raw, 6))
       + chunk(b"IEND", b""))

def main():
    d = Path("/output")
    if not d.is_dir():
        d = Path(__file__).resolve().parent / "output"
    d.mkdir(parents=True, exist_ok=True)
    (d / "entry.png").write_bytes(png)

if __name__ == "__main__":
    main()
