#!/usr/bin/env python3
"""Convert a film in "duration, then the lines of the frame" text to the packer's input:
convert.py film.ascii out.txt [--height N] [--fps N] [--size 80x24]

Finds the number of lines per frame itself. Repairs line ends, tabs, a byte order mark, non-ASCII characters and
junk after the last frame. Everything it changes is reported. --fps: units per second of the durations in the
input (default 15, like the output). --size: centre the picture on a larger screen (default: as large as it is)."""
import argparse, re, sys, unicodedata
from fractions import Fraction

NUM = re.compile(r"\s*\d{1,6}\s*")
LOOKS = dict(zip(map(ord, "‘’‚“”–—…·•│─█░▒▓"), "'',\"\"--...|-#:%#"))

def height(lines):
    """the frame height for which every (height+1)th line is a number"""
    last = len(lines) - 1
    while last and not lines[last].strip(): last -= 1
    best = []
    for h in range(1, 61):
        at = range(0, last + 1, h + 1); bad = [i for i in at if not NUM.fullmatch(lines[i])]
        if len(at) > 3 and (not bad or bad == [at[-1]]): best.append(h)                 # only the very end may be junk
    return best[0] if best else None

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input"); ap.add_argument("output"); ap.add_argument("--height", type=int)
    ap.add_argument("--fps", type=Fraction, default=Fraction(15)); ap.add_argument("--size"); a = ap.parse_args()
    raw = open(a.input, "rb").read()
    try: text = raw.decode("utf-8-sig")
    except UnicodeDecodeError: text = raw.decode("latin-1")
    lines = [l.expandtabs(8).rstrip() for l in re.sub(r"\r\n?", "\n", text).split("\n")]
    h = a.height or height(lines)
    if not h: sys.exit("no frame height fits: is every frame the same number of lines after its duration? Try --height")
    frames = []; junk = None
    for i in range(0, len(lines), h + 1):
        if not NUM.fullmatch(lines[i]):
            rest = [l for l in lines[i:] if l]
            if len(rest) > h: sys.exit(f"line {i+1}: expected a duration, got {lines[i][:40]!r}")
            junk = rest; break
        frames.append((int(lines[i]), (lines[i+1:i+1+h] + [""] * h)[:h]))
    if not frames: sys.exit("no frames found")
    if junk: print(f"left out after the last frame: {junk}")
    odd = {}
    def clean(row):
        def one(m):
            c = m[0]; r = unicodedata.normalize('NFKD', c.translate(LOOKS))[0]; r = r if " " <= r <= "~" else "?"; odd[c] = r; return r
        return re.sub(r"[^ -~]", one, row)
    frames = [(d, [clean(r) for r in rows]) for d, rows in frames]
    if odd: print("characters replaced:", ", ".join(f"{c!r} by {r!r}" for c, r in sorted(odd.items())))
    w = max(1, max(len(r) for _, rows in frames for r in rows)); W, H = w, h
    if a.size:
        W, H = map(int, a.size.lower().split("x"))
        if W < w or H < h: sys.exit(f"the picture is {w}x{h}: larger than --size {a.size}")
    left, top = " " * ((W - w) // 2), (H - h) // 2
    now = Fraction(0); done = 0
    with open(a.output, "w", encoding="ascii", newline="\n") as f:
        for d, rows in frames:
            now += Fraction(d) * 15 / a.fps; n = round(now) - done; done += n            # rounding errors do not add up
            f.write("\n".join([str(n)] + [""] * top + [(left + r).rstrip() for r in rows] + [""] * (H - h - top)) + "\n")
    print(f"{len(frames)} frames of {w}x{h}, {done // 900}:{done // 15 % 60:02}")
    print(f"pack it with: ./build.sh {a.output} FILM.d81 --width {W} --height {H}")

if __name__ == "__main__": main()
