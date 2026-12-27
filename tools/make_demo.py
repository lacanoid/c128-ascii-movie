#!/usr/bin/env python3
"""Generate an original test animation in the common ASCII-movie text format:
each frame is one line with its duration (in 1/15 s) followed by 13 text lines.

usage: make_demo.py out.txt [--minutes N]
"""
import argparse, math, random

W, H = 67, 13

class Canvas:
    def __init__(self):
        self.r = [[" "] * W for _ in range(H)]
    def put(self, x, y, s, clear=True):
        for i, c in enumerate(s):
            if 0 <= x + i < W and 0 <= y < H and (clear or c != " "):
                self.r[y][x + i] = c
    def art(self, x, y, lines, clear=False):
        for j, l in enumerate(lines):
            self.put(x, y + j, l, clear)
    def lines(self):
        return ["".join(r).rstrip() for r in self.r]

LIGHTHOUSE = ["   _   ", "  /^\\  ", "  |#|  ", " _|_|_ ", " |   | ", " | o | ",
              " |   | ", " | o | ", "/_____\\"]
BOAT = ["    |\\    ", "    | \\   ", "    |__\\  ", " ___|____ ", " \\ o o o/ ", "  \\____/  "]
GULL = [["\\_ _/", "  v  "], ["__ __", "  v  "], [" _ _ ", "/ v \\"]]
KEEPER = ["  ___ ", " (o o)", "  \\-/ ", " /|:|\\", "  |:| ", "  / \\ "]
CAPTAIN = [" _===_", " (- -)", " {~~~}", " /[ ]\\", "  [_] ", "  | | "]
CHAT = [(0, "Evening! Fog is coming in."), (1, "Then keep that lamp burning."),
        (0, "It runs on 2 MHz and hope."), (1, "Same as my engine, then."),
        (0, "Mind the rocks at 80 columns."), (1, "I'll scroll around them.")]

def sea(c, t, top=10):
    for y in range(top, H):
        c.put(0, y, "".join("~" if math.sin(x * .45 + t * .22 + y * 1.7) > .3 else
                            ("-" if math.sin(x * .3 - t * .1 + y) > .8 else " ") for x in range(W)))

def title(rng, n):
    text = f"THE KEEPER'S LAMP  -  part {n}"
    for i in range(1, len(text) + 1):
        c = Canvas(); c.put((W - len(text)) // 2, 5, text[:i]); yield 1, c
    c = Canvas(); c.put((W - len(text)) // 2, 5, text)
    c.put(20, 7, "an ASCII test animation"); yield 40, c

def voyage(rng, n):
    stars = [(rng.randrange(W), rng.randrange(6), rng.choice(".*'`+")) for _ in range(22)]
    for t in range(150):
        c = Canvas()
        for x, y, s in stars:
            if (t // 9 + x) % 7: c.put(x, y, s)
        c.art(56, 1, LIGHTHOUSE)
        for k in range(1, 40):                       # sweeping beam
            c.put(57 - k, 3 + round(k * math.sin(t * .12) * .12), "=" if k % 3 else "-", False)
        c.art(-10 + t // 3, 4 + (t // 8) % 2, BOAT)
        c.art(60 - t // 2, 1 + (t // 11) % 2, GULL[t // 3 % 3])
        sea(c, t); yield 1, c

def dialogue(rng, n):
    for who, line in rng.sample(CHAT, 4):
        for t in range(len(line) + 1):
            c = Canvas(); art = CAPTAIN if who else KEEPER
            c.art(44 if who else 10, 4, art)
            c.put(0, 10, "_" * W)
            if who: c.art(4, 1, [" .----. ", " |{}{}| ", " '----' "])
            else:   c.art(52, 1, [" ______ ", " | || | ", " |_||_| "])
            c.put((W - len(line)) // 2, 12, line[:t]); yield 1, c
        yield 22, c

def crawl(rng, n):
    words = "fog lamp harbour rope tide lantern gull signal anchor stair brass north storm quiet".split()
    text = [" ".join(rng.choice(words) for _ in range(rng.randrange(4, 8))) for _ in range(18)]
    for t in range(len(text) + H):
        c = Canvas()
        for y in range(H):
            k = t - H + y
            if 0 <= k < len(text): c.put((W - len(text[k])) // 2, y, text[k])
        yield 5, c

def storm(rng, n):                                   # worst case: nearly every cell changes
    for t in range(24):
        c = Canvas()
        for y in range(H):
            c.put(0, y, "".join(rng.choice("/ / | \\ ' , .:") for _ in range(W)))
        yield 1, c

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("out")
    ap.add_argument("--minutes", type=float, default=2.0); a = ap.parse_args()
    rng, units, n, out = random.Random(128), 0, 0, []
    while units < a.minutes * 900:
        n += 1
        for scene in (title, voyage, dialogue, crawl, storm):
            for dur, c in scene(rng, n):
                out.append(str(dur)); out += c.lines(); units += dur
    open(a.out, "w").write("\n".join(out) + "\n")
    print(f"{len(out) // (H + 1)} frames, {units / 15:.0f} s")
main()
