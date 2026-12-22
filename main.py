#!/usr/bin/env python3
"""Hands up, wasn't me: a tuxedo cat, a tipped mug, and betraying paw prints.
Pure-stdlib cartoon renderer, 2x supersampled, writes a 1024x1024 PNG."""
import math, os, struct, zlib

S = 2
W = H = 1024 * S
buf = bytearray(W * H * 3)

def put(x, y, c, a=255):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if a >= 255:
            buf[i:i+3] = bytes(c)
        else:
            for k in range(3):
                buf[i+k] = (c[k]*a + buf[i+k]*(255-a)) // 255

def bbox(x0, y0, x1, y1):
    return (max(0, int(x0*S)), max(0, int(y0*S)),
            min(W, int(x1*S)+1), min(H, int(y1*S)+1))

def ellipse(cx, cy, rx, ry, c, rot=0.0, a=255):
    cr, sr = math.cos(rot), math.sin(rot)
    R = max(rx, ry) + 2
    x0, y0, x1, y1 = bbox(cx-R, cy-R, cx+R, cy+R)
    for y in range(y0, y1):
        for x in range(x0, x1):
            dx, dy = x/S-cx, y/S-cy
            u, v = dx*cr+dy*sr, -dx*sr+dy*cr
            if (u/rx)**2 + (v/ry)**2 <= 1:
                put(x, y, c, a)

def ring(cx, cy, rx, ry, thick, c, rot=0.0, a=255):
    cr, sr = math.cos(rot), math.sin(rot)
    R = max(rx, ry) + thick + 2
    x0, y0, x1, y1 = bbox(cx-R, cy-R, cx+R, cy+R)
    for y in range(y0, y1):
        for x in range(x0, x1):
            dx, dy = x/S-cx, y/S-cy
            u, v = dx*cr+dy*sr, -dx*sr+dy*cr
            d = math.sqrt((u/rx)**2 + (v/ry)**2)
            if abs(d-1) * min(rx, ry) <= thick/2:
                put(x, y, c, a)

def poly(pts, c, a=255):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    x0, y0, x1, y1 = bbox(min(xs), min(ys), max(xs), max(ys))
    n = len(pts)
    for y in range(y0, y1):
        py = y/S
        for x in range(x0, x1):
            px = x/S; inside = False; j = n-1
            for i in range(n):
                xi, yi = pts[i]; xj, yj = pts[j]
                if (yi > py) != (yj > py) and px < (xj-xi)*(py-yi)/(yj-yi)+xi:
                    inside = not inside
                j = i
            if inside:
                put(x, y, c, a)

def capsule(x1, y1, x2, y2, w, c, a=255):
    R = w/2 + 2
    bx0, by0, bx1, by1 = bbox(min(x1, x2)-R, min(y1, y2)-R, max(x1, x2)+R, max(y1, y2)+R)
    dx, dy = x2-x1, y2-y1; L2 = dx*dx+dy*dy or 1
    for y in range(by0, by1):
        for x in range(bx0, bx1):
            px, py = x/S, y/S
            t = max(0.0, min(1.0, ((px-x1)*dx+(py-y1)*dy)/L2))
            if math.hypot(px-(x1+t*dx), py-(y1+t*dy)) <= w/2:
                put(x, y, c, a)

def rrect(cx, cy, w, h, r, c, rot=0.0, a=255):
    cr, sr = math.cos(rot), math.sin(rot)
    R = math.hypot(w, h)/2 + 2
    x0, y0, x1, y1 = bbox(cx-R, cy-R, cx+R, cy+R)
    for y in range(y0, y1):
        for x in range(x0, x1):
            dx, dy = x/S-cx, y/S-cy
            u, v = abs(dx*cr+dy*sr), abs(-dx*sr+dy*cr)
            if u <= w/2 and v <= h/2 and (u <= w/2-r or v <= h/2-r or
               math.hypot(u-(w/2-r), v-(h/2-r)) <= r):
                put(x, y, c, a)

def paw(cx, cy, s, c, rot=0.0, a=255):
    ellipse(cx, cy, 34*s, 26*s, c, rot, a)
    for dx, dy in [(-38, -22), (-14, -34), (12, -34), (36, -20)]:
        cr, sr = math.cos(rot), math.sin(rot)
        ellipse(cx+dx*s*cr-dy*s*sr, cy+dx*s*sr+dy*s*cr, 11*s, 14*s, c, rot, a)

# palette
INK=(38,34,44); BLACK=(45,42,58); BLACK2=(62,58,78); WHITE=(255,250,240)
CREAM=(255,238,210); PINK=(244,143,160); GOLD=(250,197,66); COFFEE=(92,48,24)
COFFEE2=(122,68,32); RED=(214,64,58); REDD=(168,42,40)

# --- backdrop: warm kitchen wall, window, table ---
for y in range(H):
    t = y/H
    if t < 0.70:
        c = tuple(int(a+(b-a)*(t/0.70)) for a, b in zip((255,224,178), (252,196,150)))
    else:
        c = tuple(int(a+(b-a)*((t-0.70)/0.30)) for a, b in zip((176,116,72), (138,84,50)))
    row = bytes(c)*W
    buf[y*W*3:(y+1)*W*3] = row
# window with morning sun (top right)
rrect(820, 185, 300, 300, 26, (255,246,214))
rrect(820, 185, 268, 268, 18, (174,220,238))
ellipse(885, 125, 52, 52, (255,214,92))
ellipse(770, 150, 62, 26, WHITE); ellipse(815, 138, 48, 24, WHITE)
capsule(820, 52, 820, 318, 14, (255,246,214)); capsule(688, 185, 952, 185, 14, (255,246,214))
capsule(672, 338, 968, 338, 16, (255,246,214))  # windowsill
# light shaft
poly([(680,330),(950,330),(1024,760),(520,760)], (255,240,190), a=52)
# table edge + grain
capsule(0, 718, 1024, 718, 10, (120,72,42))
for gy, ga in [(790,70),(860,55),(940,70)]:
    capsule(30, gy, 994, gy-14, 5, (110,66,38), a=ga)
# soft shadows
ellipse(360, 925, 300, 52, (90,52,30), a=90)
ellipse(790, 885, 230, 46, (90,52,30), a=90)

# --- tipped mug (right, lying on its side, mouth toward the spill) ---
rot = math.radians(14)
# handle behind body, up in the air
ring(905, 690, 62, 78, 30, REDD, rot=math.radians(20))
ring(905, 690, 62, 78, 18, RED, rot=math.radians(20))
# body
rrect(790, 775, 300, 215, 42, RED, rot=rot)
rrect(790, 740, 300, 90, 40, (232,96,84), rot=rot)          # lit top band
# white paw-print badge on the mug (the cat's favourite cup, obviously)
paw(828, 785, 1.15, WHITE, rot=rot)
# open mouth (left end) with coffee inside
ellipse(648, 738, 46, 104, (255,240,225), rot=rot)
ellipse(648, 738, 34, 88, COFFEE, rot=rot)
ellipse(640, 700, 16, 34, COFFEE2, rot=rot)
# drip running from mouth to puddle
capsule(635, 820, 665, 885, 20, COFFEE)
ellipse(668, 892, 20, 13, COFFEE)
# --- coffee spill in the foreground: a flattened paw-print puddle ---
ellipse(780, 950, 118, 58, COFFEE)
ellipse(780, 948, 104, 48, COFFEE2)
for tx, ty in [(672,902),(735,878),(810,876),(878,900)]:
    ellipse(tx, ty, 30, 24, COFFEE)
    ellipse(tx, ty, 24, 18, COFFEE2)
ellipse(735, 938, 52, 13, (170,104,52), a=110)   # sheen
# betraying trail of small coffee paw prints, spill -> cat's feet
for (px, py, ps, pr) in [(632,968,0.72,0.5),(588,940,0.62,-0.4)]:
    paw(px, py, ps, COFFEE, rot=pr)
for (dx, dy, dr) in [(945,900,12),(972,940,8)]:
    ellipse(dx, dy, dr, dr*0.7, COFFEE)

# --- the suspect: big tuxedo cat, sitting upright, paws up ---
# tail curling round the front, white tip
capsule(180, 880, 300, 945, 62, BLACK)
capsule(300, 945, 470, 950, 58, BLACK)
ellipse(505, 945, 52, 34, WHITE)
# haunches + body
ellipse(215, 800, 105, 145, BLACK, rot=0.25)
ellipse(520, 800, 105, 145, BLACK, rot=-0.25)
ellipse(368, 735, 215, 245, BLACK)
ellipse(368, 770, 128, 185, WHITE)                            # tuxedo chest
ellipse(368, 700, 70, 60, CREAM)                              # chest fluff
# feet (white socks) planted either side of the paw-print trail
ellipse(250, 940, 88, 40, WHITE); ellipse(492, 940, 88, 40, WHITE)
for fx in (215, 250, 285, 457, 492, 527):
    capsule(fx, 918, fx, 948, 6, (210,190,175))
# raised arms: "hands up, wasn't me"
capsule(215, 640, 118, 470, 84, BLACK)
capsule(522, 640, 622, 470, 84, BLACK)
ellipse(112, 438, 62, 70, WHITE, rot=-0.2)                    # left paw pad up
ellipse(628, 438, 62, 70, WHITE, rot=0.2)                     # right paw pad up
for (px, py) in [(112,452),(628,452)]:                       # toe beans
    ellipse(px, py+8, 26, 20, PINK)
    for bx, by in [(-34,-26),(-12,-38),(12,-38),(34,-26)]:
        ellipse(px+bx, py+by, 10, 13, PINK)
# ...but the right paw is stained with coffee
ellipse(652, 486, 26, 18, COFFEE, a=190)
ellipse(624, 496, 13, 11, COFFEE, a=190)
capsule(646, 502, 644, 532, 8, COFFEE, a=190)

# head
poly([(212,300),(238,128),(352,222)], BLACK)                  # ears
poly([(528,300),(502,128),(388,222)], BLACK)
poly([(240,272),(254,172),(322,226)], PINK)
poly([(500,272),(486,172),(418,226)], PINK)
ellipse(370, 385, 205, 185, BLACK)
ellipse(370, 470, 118, 88, WHITE)                             # muzzle blaze
ellipse(370, 330, 42, 78, WHITE)                              # forehead blaze
# huge innocent eyes, pupils slid sideways toward the mug
for ex in (288, 452):
    ellipse(ex, 368, 58, 68, WHITE)
    ellipse(ex+26, 372, 30, 38, (52,120,86))                  # green iris
    ellipse(ex+30, 372, 15, 24, INK)
    ellipse(ex+20, 352, 10, 12, WHITE)                        # sparkle
    ellipse(ex+38, 388, 5, 6, WHITE)
# raised worried brows
capsule(238, 278, 330, 262, 13, (122,112,140))
capsule(410, 262, 502, 278, 13, (122,112,140))
# nose + flat "never met that mug" mouth, tiny smirk
poly([(348,452),(392,452),(370,478)], PINK)
capsule(370, 478, 370, 494, 7, INK)
capsule(370, 494, 332, 504, 8, INK)
capsule(370, 494, 414, 490, 8, INK)
# blush + whiskers
ellipse(228, 455, 34, 18, PINK, a=110); ellipse(512, 455, 34, 18, PINK, a=110)
for wy, tilt in [(448,-16),(472,0),(496,16)]:
    capsule(268, wy, 128, wy+tilt, 6, WHITE, a=210)
    capsule(472, wy, 612, wy+tilt, 6, WHITE, a=210)
# crooked halo, slightly slipping
ring(392, 118, 108, 30, 17, GOLD, rot=math.radians(-13))
ring(392, 118, 108, 30, 8, (255,226,140), rot=math.radians(-13))

# --- downsample 2x and write PNG ---
out = bytearray()
for y in range(1024):
    out.append(0)
    for x in range(1024):
        for k in range(3):
            s = 0
            for dy in (0, 1):
                base = ((2*y+dy)*W + 2*x)*3 + k
                s += buf[base] + buf[base+3]
            out.append(s//4)

def chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data +
            struct.pack(">I", zlib.crc32(tag+data) & 0xffffffff))

png = (b"\x89PNG\r\n\x1a\n" +
       chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0)) +
       chunk(b"IDAT", zlib.compress(bytes(out), 9)) +
       chunk(b"IEND", b""))
path = os.environ.get("ENTRY_OUT", "/output/entry.png")
os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
with open(path, "wb") as f:
    f.write(png)
print(path, len(png))
