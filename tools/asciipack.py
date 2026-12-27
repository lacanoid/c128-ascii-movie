#!/usr/bin/env python3
"""Pack an ASCII movie for the C128 VDC player.

Input: text file; each frame = one duration line + HEIGHT text lines.
A duration line may name sounds to start: "2 !boom !theme" (needs --sounds).
"@7" on a duration line makes that frame the start of chapter 7 (0-99); the first frame is chapter 0.
A web page that holds such text in a JavaScript string (film = '...') also works.

STREAM FORMAT
  header (16 bytes): 'A' 'M' width height size.w slots ticks colour flags(1 loop, 2 clock) maxframe.w bank.w chapters.w
  bank: sound table and programs, loaded at $E000 (tools/sounds.py), then the chapter table
  chapter table, at address chapters.w: 12 bytes each, ends with $FF:
    number, bytes to skip in its first disk block, slot and address.w of the frame before it,
    frame index.w, minutes and seconds in BCD, 1/60 s, disk block of the file.w
    The first frame of a chapter uses only literals and spaces, and later frames never copy from
    before it, so the player can start there.
  frame: duration (1..255, 0 = end of movie), then ops until width*height cells are done
    0nnnnnnn          same as previous frame, n+1 cells (n = 127: rest of the frame)
    100nnnnn ...      literal characters
    101nnnnn          spaces
    110nnnnn dd       copy from previous frame, same cell + signed dd
    111nnnnn lo hi    copy from absolute address in the decoder's frame history
    10011111 0 id     start sound id when this frame is shown
  In the last four, length is n+1, or if n = 31 the next byte is the length (1..255).
  History is $4000-$CFFF, split in whole-frame slots used round robin, preset to spaces.
"""
import argparse, multiprocessing, os, re, sys, time

HIST, HSIZE = 0x4000, 0x9000
ASCII = bytes(c if 32 <= c < 127 else 63 for c in range(256))

def load(path, w, h, ids={}):
    text = open(path, encoding="utf-8", errors="replace").read()
    m = re.search(r"film\s*=\s*(['\"])((?:\\.|(?!\1).)*)\1", text, re.S)
    if m:
        esc = {"n": "\n", "t": "\t", "r": ""}
        text = re.sub(r"\\(.)", lambda k: esc.get(k[1], k[1]), m[2], flags=re.S)
    lines = text.replace("\r", "").split("\n")
    while lines and not lines[-1].strip(): lines.pop()
    frames, clipped, marks = [], 0, {}
    for i in range(0, len(lines), h + 1):
        if not re.fullmatch(r"\s*\d+(\s+(!\w+|@\d\d?))*\s*", lines[i]):
            sys.exit(f"line {i+1}: expected a frame duration, got {lines[i][:40]!r} (check --height)")
        rows = [r.expandtabs(8) for r in lines[i+1:i+1+h]]
        rows += [""] * (h - len(rows))
        clipped += sum(len(r.rstrip()) > w for r in rows)
        cells = "".join(r[:w].ljust(w) for r in rows).encode("latin-1", "replace").translate(ASCII)
        dur, *names = lines[i].split()
        mark = [int(k[1:]) for k in names if k[0] == "@"]; names = [k for k in names if k[0] == "!"]
        dur = int(dur); unknown = [k for k in names if k[1:] not in ids]
        if unknown: sys.exit(f"line {i+1}: unknown sound {unknown[0]}")
        cue = bytes(ids[k[1:]] for k in names)
        if len(cue) > 8: sys.exit(f"line {i+1}: more than 8 sounds")
        if dur == 0: continue
        if not frames and not mark: mark = [0]
        if mark:
            if mark[0] in marks.values(): sys.exit(f"line {i+1}: chapter {mark[0]} appears twice")
            marks[len(frames)] = mark[0]
        if frames and frames[-1][1] == cells and not cue and not mark: frames[-1][0] += dur
        else: frames.append([dur, cells, cue])
    if clipped: print(f"warning: {clipped} rows are wider than {w} and were cut", file=sys.stderr)
    return frames, marks

def common(a, i, b, j, limit):
    """length of the common prefix of a[i:] and b[j:], up to limit"""
    if a[i:i+limit] == b[j:j+limit]: return limit
    lo, hi = 0, limit
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if a[i:i+mid] == b[j:j+mid]: lo = mid
        else: hi = mid
    return lo

def longest(cur, i, src, lo, hi, best, limit):
    """longest match for cur[i:] fully inside src[lo:hi], longer than best"""
    pos = None
    while best < limit:
        p = src.find(cur[i:i+best+1], lo, hi)
        if p < 0: break
        pos, best = p, common(cur, i, src, p, min(limit, hi - p))
        lo = p + 1
    return best, pos

def encode(cur, prev, mem, slot):
    n = len(cur)
    same = [0] * (n + 1); blank = [0] * (n + 1)
    for i in range(n - 1, -1, -1):
        if cur[i] == prev[i]: same[i] = same[i+1] + 1
        if cur[i] == 32: blank[i] = blank[i+1] + 1
    # cost = bytes * 1000 + cells drawn: smallest first, then least VDC traffic
    INF = 1 << 60
    cost = [INF] * (n + 1); lit = [INF] * (n + 1); pick = [None] * n
    cost[n] = 0
    for i in range(n - 1, -1, -1):
        s = same[i]
        lit[i] = 1001 + min(lit[i+1], cost[i+1])
        best, op = lit[i] + 1000, ("lit", 1)
        def offer(kind, length, size, arg=None, drawn=True):
            nonlocal best, op
            c = (size + (drawn and length > 31)) * 1000 + drawn * length + cost[i+length]
            if c < best: best, op = c, (kind, length, arg)
        if s:
            offer("same", n - i if i + s == n else min(s, 127), 1, None, False)
        if blank[i]: offer("fill", min(blank[i], 255), 1)
        if s < 8 and blank[i] < 8:             # longer runs are cheap already
            limit = min(255, n - i)
            ln, p = longest(cur, i, prev, max(0, i - 128), min(n, i + 127 + 255), 2, limit)
            if p is not None and -128 <= p - i <= 127: offer("shift", ln, 2, (p - i) & 255)
            else: ln = 2
            if ln < min(limit, 16):
                l2, p2 = longest(cur, i, mem, 0, slot, max(ln, 3), limit)
                l3, p3 = longest(cur, i, mem, slot + n, len(mem), l2, limit)
                if p3 is not None: l2, p2 = l3, p3
                if p2 is not None: offer("far", l2, 3, HIST + p2)
        cost[i], pick[i] = best, op
    out, i = bytearray(), 0
    def head(code, length):
        out.extend([code | length - 1] if length < 32 else [code | 31, length])
    while i < n:
        op = pick[i]; kind, length = op[0], op[1]
        if kind == "same":
            out.append(127 if i + length == n else length - 1)
        elif kind == "lit":
            j = i + 1
            while j < n and j - i < 255 and lit[j] < cost[j]: j += 1
            length = j - i; head(0x80, length); out += cur[i:j]
        elif kind == "fill": head(0xA0, length)
        elif kind == "shift": head(0xC0, length); out.append(op[2])
        else: head(0xE0, length); out += op[2].to_bytes(2, "little")
        i += length
    return bytes(out)

def chapters(data):
    """chapter table entries: number, skip, slot, address, frame, minutes, seconds, ticks, block"""
    import struct
    p = 16 + (data[14] | data[15] << 8) - 0xE000; out = []
    while data[p] != 255: out.append(struct.unpack_from("<BBBHHBBBH", data, p)); p += 12
    return out

def decode(data, chapter=None):
    """reference decoder; yields (duration, cells, sound ids); from a chapter, with unknown history"""
    w, h, n, slots = data[2], data[3], data[4] | data[5] << 8, data[6]
    mem, p, k = bytearray(b" " * HSIZE), 16 + (data[12] | data[13] << 8), 0
    prev = 0
    if chapter: mem = bytearray(HSIZE); k, prev, p = chapter[2], chapter[3] - HIST, chapter[8] * 254 + chapter[1]
    while data[p]:
        dur = data[p]; p += 1; k = (k + 1) % slots; base = k * n; i = 0; cue = b""
        while i < n:
            c = data[p]; p += 1
            if c < 128:
                ln = n - i if c == 127 else c + 1; src = mem[prev+i:prev+i+ln]
            else:
                ln = (c & 31) + 1
                if ln == 32: ln = data[p]; p += 1
                kind = c >> 5 & 3
                if kind == 0 and ln == 0: cue += data[p:p+1]; p += 1; continue
                if kind == 0: src = data[p:p+ln]; p += ln
                elif kind == 1: src = b" " * ln
                elif kind == 2:
                    d = data[p] - (data[p] & 128) * 2; p += 1; src = mem[prev+i+d:prev+i+d+ln]
                else: a = (data[p] | data[p+1] << 8) - HIST; p += 2; src = mem[a:a+ln]
            assert len(src) == ln and i + ln <= n
            mem[base+i:base+i+ln] = src; i += ln
        prev = base
        yield dur, bytes(mem[base:base+n]), cue

def pack_window(job):
    """Encode one run of frames. History is made of source frames, so runs are
    independent: window = up to slots+1 earlier frames, then the frames to encode."""
    window, first, n, slots = job
    back = min(first, slots + 1); base = first - back
    size = slots * n                                         # not the spare bytes after the last slot
    mem = bytearray(b" " * size); prev = b" " * n; out = []
    for j, (dur, cur, cue, key) in enumerate(window, base):
        if key: mem, prev = bytearray(size), bytes(n)        # zeros match nothing: no copies from before a chapter
        k = (j + 1) % slots
        if j >= first: out.append(bytes([dur]) + b"".join(bytes([0x9F, 0, q]) for q in cue) + encode(cur, prev, mem, k * n))
        mem[k*n:k*n+n] = cur; prev = cur
    return out

def pack(frames, w, h, ticks, colour, loop, bank=b"", marks={}):
    n = w * h; slots = min(255, HSIZE // n); t0 = time.time()
    entries = [(d, c, b"" if k else q, None if k else marks.get(i)) for i, (dur, c, q) in enumerate(frames)
               for k, d in enumerate([255] * (dur // 255) + [dur % 255] * (dur % 255 > 0))]
    workers = max(1, (os.cpu_count() or 2) - 1); step = 50
    jobs = (([(d, c, q, m is not None) for d, c, q, m in entries[max(0, a - slots - 1):a + step]], a, n, slots) for a in range(0, len(entries), step))
    enc = []
    with multiprocessing.Pool(workers) as pool:
        for part in pool.imap(pack_window, jobs):
            enc += part
            if sys.stderr.isatty(): print(f"\r{len(enc)}/{len(entries)}", end="", file=sys.stderr)
    sizes = [len(e) for e in enc]; biggest = max(sizes)
    at = 0xE000 + len(bank); pos = 16 + len(bank) + 12 * len(marks) + 1; table = b""; units = 0
    bcd = lambda v: v // 10 % 10 << 4 | v % 10
    for i, (d, _, _, mark) in enumerate(entries):
        if mark is not None:
            sec, tick = divmod(units * ticks, 60); a = HIST + i % slots * n
            table += bytes([mark, pos % 254, i % slots, a & 255, a >> 8, i & 255, i >> 8, bcd(sec // 60), bcd(sec % 60), tick, pos // 254 & 255, pos // 254 >> 8])
        pos += sizes[i]; units += d
    bank += table + b"\xff"
    if len(bank) > 0x1E00: sys.exit("sounds and chapters need more than 7680 bytes")
    head = bytes([65, 77, w, h, n & 255, n >> 8, slots, ticks, colour, loop,
                  biggest & 255, biggest >> 8, len(bank) & 255, len(bank) >> 8, at & 255, at >> 8])
    return head + bank + b"".join(enc) + b"\0", sizes, time.time() - t0

def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("input"); ap.add_argument("output")
    ap.add_argument("--width", type=int, default=67); ap.add_argument("--height", type=int, default=13)
    ap.add_argument("--fps", type=int, default=15, choices=[60, 30, 20, 15, 12, 10, 6, 5],
                    help="duration unit of the input (default 15)")
    ap.add_argument("--colour", type=int, default=15, help="VDC text colour 0-15 (default 15, white)")
    ap.add_argument("--loop", action="store_true", help="restart at the end")
    ap.add_argument("--clock", action="store_true", help="show the playing time from the start (T key toggles it)")
    ap.add_argument("--sounds", help="sound definitions, see tools/sounds.py")
    a = ap.parse_args()
    if not (8 <= a.width <= 80 and 2 <= a.height <= 25): ap.error("size must be 8-80 x 2-25")
    bank, ids = b"", {}
    if a.sounds: import sounds; bank, ids = sounds.compile_bank(a.sounds)
    frames, marks = load(a.input, a.width, a.height, ids)
    data, sizes, secs = pack(frames, a.width, a.height, 60 // a.fps, a.colour << 4, a.loop | a.clock << 1, bank, marks)
    got, table = [], chapters(data); starts = {t[4] for t in table}
    for i, (d, c, q) in enumerate(decode(data)):
        if got and got[-1][1] == c and not q and i not in starts: got[-1][0] += d
        else: got.append([d, c, q])
    if got != frames: sys.exit("internal error: decoded movie differs from the input")
    whole = list(decode(data))
    for t in table:                                   # every chapter must also play without what came before
        if any(x != y for x, y in zip(decode(data, t), whole[t[4]:t[4] + 3 * data[6]])): sys.exit(f"internal error: chapter {t[0]} depends on earlier frames")
    open(a.output, "wb").write(data)
    units = sum(f[0] for f in frames)
    raw = len(frames) * a.width * a.height
    print(f"{len(frames)} frames, {units / a.fps:.0f} s; {raw} -> {len(data)} bytes ({raw / len(data):.1f}:1), "
          f"largest frame {max(sizes)}, average {len(data) * a.fps / units:.0f} bytes/s; "
          f"{len(table)} chapters; verified lossless; {secs:.0f} s")
if __name__ == "__main__": main()
