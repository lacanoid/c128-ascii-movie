"""Sound definitions -> bank for the player's SID driver (60 ticks per second).

  sound NAME VOICE        VOICE 1-4; a new sound replaces what its voice was playing;
                        4 borrows voice 2 (the bass) for as long as it plays
    env A D S R           envelope, 0-15 each
    wave tri|saw|pulse|noise [ring] [sync]      also closes the gate
    pulse PERCENT
    freq HZ   slide HZ    slide = change per tick
    on   off              gate
    wait TICKS
    vol 0-15
    tempo TICKS           length of one step in 'notes'
    notes c4 e4:2 r       note[:steps], r = rest; every note retriggers the envelope
    loop N ... end        one level
    forever               back to the start of 'notes'/commands after 'mark'
    mark
  kling NAME VOICE TABLE EFFECT     an effect from a sonido64 KLING table (12 bytes a row, 50 Hz):
                        TABLE.s is looked for in sonido64/ beside this file or in movie/; its chain is followed
"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
BASE, MAX = 0xE000, 0x1E00
SEMI = dict(c=0, d=2, e=4, f=5, g=7, a=9, b=11)
WAVE = dict(tri=16, saw=32, pulse=64, noise=128, sync=2, ring=4)

def reg(hz): return max(-32768, min(65535, round(float(hz) * 16777216 / 985248))) & 0xFFFF
def w16(v): return [v & 255, v >> 8 & 255]

def kling(path, table, effect):
    """translate a KLING row, and the rows it chains to, to program bytes"""
    rows, names = [], {}
    for l in open(next(f for d in (os.path.dirname(path), HERE + "/../movie") if os.path.exists(f := os.path.join(d, "sonido64", table + ".s")))):
        m = re.match(r"\s*\.byte\s+(.*?);\s*(\d+)\s+(.*)", l)
        if m: names[m[3].split("(")[0].split(":")[0].strip().replace(" ", "")] = len(rows); rows.append([int(v.strip().replace("$", "0x"), 0) for v in m[1].split(",") if v.strip()])
    n, out, seen = names[effect], [], set()
    while n != 255 and n not in seen:
        seen.add(n); _, wave, flo, fhi, slo, shi, length, ad, sr, pw, loop, n2 = rows[n]
        slide = slo | shi << 8; slide -= (slide & 0x8000) * 2; slide = round(slide / 1.2) & 0xFFFF      # 50 -> 60 Hz
        ticks = max(1, round(length * 1.2)); period = max(1, round((loop & 127) * 1.2)) if loop & 127 else 0
        out += [0x82, wave, 0x83, ad, sr, 0x84, 0, pw, 0x80, flo, fhi, 0x81] + w16(slide) + [0x82, wave | 1]
        if period and period < ticks:
            out += [0x85, min(255, max(1, ticks // period)), 0x80, flo, fhi] + ([0x82, wave, 0x82, wave | 1] if loop & 128 else []) + [min(127, period), 0x86]
        else:
            while ticks > 0: out.append(min(127, ticks)); ticks -= 127
        out += [0x82, wave]; n = n2
    return out + [14 + 3 * (sr & 15), 0x81, 0, 0]

def compile_bank(path):
    sounds, cur = [], None
    for no, line in enumerate(open(path), 1):
        w = line.split(";")[0].split()
        if not w: continue
        op, arg = w[0], w[1:]
        try:
            if op == "sound":
                cur = [arg[0], int(arg[1]) - 1, [], None, 8, 0]; sounds.append(cur); continue
            if op == "kling": sounds.append([arg[0], int(arg[1]) - 1, kling(path, arg[2], arg[3]), None, 8, 0]); cur = None; continue
            out = cur[2]
            def wait(n):
                while n > 0: out.append(min(n, 127)); n -= 127
            if op == "env": a, d, s, r = map(int, arg); out += [0x83, a << 4 | d, s << 4 | r]
            elif op == "wave": cur[5] = sum(WAVE[k] for k in arg); out += [0x82, cur[5]]
            elif op == "on": out += [0x82, cur[5] | 1]
            elif op == "off": out += [0x82, cur[5]]
            elif op == "pulse": out += [0x84] + w16(int(float(arg[0]) * 40.95))
            elif op == "freq": out += [0x80] + w16(reg(arg[0]))
            elif op == "slide": out += [0x81] + w16(reg(arg[0]))
            elif op == "wait": wait(int(arg[0]))
            elif op == "vol": out += [0x88, 24, int(arg[0])]
            elif op == "tempo": cur[4] = int(arg[0])
            elif op == "loop": out += [0x85, int(arg[0])]
            elif op == "end": out += [0x86]
            elif op == "mark": cur[3] = len(out)
            elif op == "forever": out += [0x87, None, None]
            elif op == "notes":
                for n in arg:
                    m = re.fullmatch(r"(?:([a-g])([#b]?)(\d)|r)(?::(\d+))?", n)
                    if m[1]: out.append(0xA0 + SEMI[m[1]] + {"#": 1, "b": -1, "": 0}[m[2]] + 12 * int(m[3]))
                    else: out += [0x82, cur[5]]
                    wait(cur[4] * int(m[4] or 1))
            else: raise ValueError(op)
        except (ValueError, KeyError, TypeError, IndexError) as e: sys.exit(f"{path}:{no}: {e!r} in {line.strip()!r}")
    table, body, at = [], [], BASE + 3 * len(sounds)
    for name, voice, out, mark, *_ in sounds:
        if None in out: k = out.index(None); out[k:k+2] = w16(at + (mark or 0))
        out.append(0); table += [voice] + w16(at); body += out; at += len(out)
    bank = bytes(table + body)
    if len(bank) > MAX or len(sounds) > 255: sys.exit(f"sound bank too big: {len(bank)} of {MAX} bytes")
    print(f"sound bank: {len(sounds)} sounds, {len(bank)} of {MAX} bytes")
    return bank, {s[0]: i for i, s in enumerate(sounds)}
