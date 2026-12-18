"""One-frame gag, drawn with the standard library only: a cat caught
sitting on a keyboard, paw still on the keys, wearing its best
'I have never typed anything in my life' face while the monitor
glows with the gibberish it just produced. 1024x1024 PNG.
"""

import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def put(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(color)


def rect(x0, y0, x1, y1, color):
    row = bytes(color) * max(0, x1 - x0)
    for y in range(max(0, y0), min(H, y1)):
        i = (y * W + max(0, x0)) * 3
        px[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, color):
    for y in range(cy - ry, cy + ry + 1):
        if not 0 <= y < H:
            continue
        t = (y - cy) / ry
        span = int(rx * (1 - t * t) ** 0.5)
        rect(cx - span, y, cx + span + 1, y + 1, color)


def polygon(points, color):
    ys = [p[1] for p in points]
    for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
        nodes = []
        for (x1, y1), (x2, y2) in zip(points, points[1:] + points[:1]):
            if y1 == y2:
                continue
            if min(y1, y2) <= y < max(y1, y2):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for a, b in zip(nodes[::2], nodes[1::2]):
            rect(int(a), y, int(b) + 1, y + 1, color)


def line(x1, y1, x2, y2, color, width=4):
    steps = max(abs(x2 - x1), abs(y2 - y1), 1)
    r = width // 2
    for s in range(steps + 1):
        x = x1 + (x2 - x1) * s // steps
        y = y1 + (y2 - y1) * s // steps
        rect(x - r, y - r, x + r + 1, y + r + 1, color)


def outline_ellipse(cx, cy, rx, ry, color, width=5):
    for deg in range(360):
        import math
        x = int(cx + rx * math.cos(math.radians(deg)))
        y = int(cy + ry * math.sin(math.radians(deg)))
        rect(x - width // 2, y - width // 2,
             x + width // 2 + 1, y + width // 2 + 1, color)


# --- room: wall gradient and a pool of monitor glow -------------------
for y in range(H):
    t = y / H
    rect(0, y, W, y + 1,
         (int(24 + 30 * t), int(42 + 34 * t), int(72 + 40 * t)))
ellipse(512, 330, 470, 300, (52, 96, 128))
ellipse(512, 330, 400, 250, (66, 118, 150))

# --- monitor with glowing gibberish -----------------------------------
rect(172, 82, 852, 528, (18, 20, 28))
rect(202, 112, 822, 498, (176, 232, 240))
rect(202, 112, 822, 150, (120, 190, 205))
for i in range(3):
    ellipse(232 + i * 34, 131, 10, 10, (220, 90, 80) if i == 0
            else (240, 200, 90) if i == 1 else (110, 200, 130))
FONT = {
    "a": ["01110", "10001", "01111", "10001", "01111"],
    "s": ["01111", "10000", "01110", "00001", "11110"],
    "d": ["11110", "10001", "10001", "10001", "11110"],
    "k": ["10001", "10010", "11100", "10010", "10001"],
    "f": ["11111", "10000", "11110", "10000", "10000"],
    "j": ["00111", "00010", "00010", "10010", "01100"],
    "l": ["10000", "10000", "10000", "10000", "11111"],
    ";": ["00110", "00110", "00000", "00110", "01100"],
    "g": ["01110", "10001", "10111", "10001", "01111"],
    "h": ["10001", "10001", "11111", "10001", "10001"],
}


def draw_word(word, x, y, scale, color):
    for ch in word:
        glyph = FONT.get(ch)
        if glyph:
            for gy, rowbits in enumerate(glyph):
                for gx, bit in enumerate(rowbits):
                    if bit == "1":
                        rect(x + gx * scale, y + gy * scale,
                             x + (gx + 1) * scale, y + (gy + 1) * scale,
                             color)
        x += 6 * scale


draw_word("asdkfj;lk", 250, 200, 11, (30, 60, 90))
draw_word("sdfg;;asdf", 250, 300, 11, (30, 60, 90))
draw_word("hjkl;asdd", 250, 400, 11, (30, 60, 90))
rect(800, 402, 812, 452, (30, 60, 90))  # blinking cursor block
rect(470, 528, 554, 600, (18, 20, 28))
rect(380, 596, 644, 622, (18, 20, 28))

# --- desk and keyboard -------------------------------------------------
rect(0, 700, W, H, (104, 72, 48))
rect(0, 700, W, 724, (128, 92, 60))
polygon([(120, 1024), (904, 1024), (806, 748), (218, 748)], (34, 36, 46))
polygon([(150, 1000), (874, 1000), (788, 772), (236, 772)], (52, 56, 70))
for row in range(4):
    y0 = 786 + row * 52
    inset = 262 - row * 12
    key_w = (1024 - 2 * inset) // 10
    for col in range(10):
        x0 = inset + col * key_w
        pressed = (row == 2 and col in (2, 3)) or (row == 3 and col == 3)
        color = (250, 210, 90) if pressed else (214, 220, 232)
        polygon([(x0 + 4, y0 + 40), (x0 + key_w - 4, y0 + 40),
                 (x0 + key_w - 10, y0), (x0 + 10, y0)], color)
rect(360, 972, 664, 1000, (214, 220, 232))  # space bar

# --- the cat: body, tail, stripes --------------------------------------
ORANGE = (238, 146, 58)
DARK = (196, 104, 34)
CREAM = (252, 230, 198)
for s in range(90):  # tail curling round the left side
    import math
    a = math.radians(200 - s * 1.6)
    x = int(430 + 250 * math.cos(a))
    y = int(830 + 120 * math.sin(a))
    ellipse(x, y, 30, 26, ORANGE if (s // 12) % 2 else DARK)
ellipse(640, 790, 215, 235, ORANGE)
ellipse(640, 850, 130, 150, CREAM)
for i, dx in enumerate((-150, -105, 105, 150)):
    line(640 + dx, 640 + abs(dx) // 3, 640 + dx * 8 // 10,
         720 + abs(dx) // 3, DARK, 13)

# --- head: ears, face, the denying expression ---------------------------
polygon([(492, 420), (512, 262), (612, 352)], ORANGE)
polygon([(788, 420), (768, 262), (668, 352)], ORANGE)
polygon([(514, 396), (526, 306), (584, 356)], (246, 168, 168))
polygon([(766, 396), (754, 306), (696, 356)], (246, 168, 168))
ellipse(640, 478, 178, 162, ORANGE)
for dx in (-58, 0, 58):
    line(640 + dx, 330, 640 + dx, 386, DARK, 12)
ellipse(640, 548, 96, 66, CREAM)
# wide innocent eyes, pupils slid sideways toward the exit
for cx in (566, 714):
    ellipse(cx, 462, 44, 52, (255, 255, 255))
    outline_ellipse(cx, 462, 44, 52, (60, 40, 30), 5)
    ellipse(cx - 20, 470, 17, 24, (28, 24, 30))
    ellipse(cx - 26, 458, 6, 8, (255, 255, 255))
line(516, 392, 606, 376, DARK, 10)   # raised brows
line(764, 392, 674, 376, DARK, 10)
polygon([(622, 522), (658, 522), (640, 544)], (232, 110, 130))
line(640, 544, 640, 560, (120, 70, 50), 5)
line(640, 560, 612, 574, (120, 70, 50), 5)
line(640, 560, 668, 574, (120, 70, 50), 5)
for dy in (-16, 0, 16):  # whiskers
    line(548, 540 + dy, 420, 528 + dy * 2, (250, 244, 230), 4)
    line(732, 540 + dy, 860, 528 + dy * 2, (250, 244, 230), 4)
for cx in (512, 768):  # guilty blush
    ellipse(cx, 540, 30, 16, (246, 160, 140))

# --- paws: one planted squarely on the keys -----------------------------
line(540, 760, 452, 880, ORANGE, 74)
ellipse(438, 896, 104, 46, ORANGE)
for dx in (-56, -18, 20, 58):
    line(438 + dx, 862, 438 + dx, 896, DARK, 6)
line(752, 780, 806, 896, ORANGE, 74)
ellipse(812, 912, 92, 42, ORANGE)
for dx in (-44, -8, 28):
    line(812 + dx, 882, 812 + dx, 912, DARK, 6)


def png_bytes():
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(tag, data):
        body = tag + data
        return (struct.pack(">I", len(data)) + body
                + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9))
            + chunk(b"IEND", b""))


def main():
    data = png_bytes()
    assert len(data) <= 1024 * 1024
    try:
        os.makedirs("/output", exist_ok=True)
        with open("/output/entry.png", "wb") as fh:
            fh.write(data)
    except OSError:
        os.makedirs("output", exist_ok=True)
        with open("output/entry.png", "wb") as fh:
            fh.write(data)
    print(f"entry.png {W}x{H} {len(data)} bytes")


if __name__ == "__main__":
    main()
