#!/usr/bin/env python3
"""Run the player's key scan (digits .. dgot) on a model of the C128 key matrix.  usage: keytest.py player.prg player.lbl"""
import re, sys
prg = open(sys.argv[1], "rb").read(); lab = {k: int(v, 16) for k, v in re.findall(r"^(\w+)\s*=\s*\$([0-9a-f]+)", open(sys.argv[2]).read(), re.M)}
def scan(keys, start="digits", stop="dgot"):
    """keys: set of (row, bit), rows 0-7 on $DC00, 8-10 on $D02F; returns A at the label stop"""
    m = bytearray(65536); o = prg[0] | prg[1] << 8; m[o:o+len(prg)-2] = prg[2:]; m[lab["now"]] = m[lab["jscan"]] ^ 1
    pc, a, x, y, c, nz = lab[start], 0, 0, 0, 0, 0; calls = []
    def rd(p):
        if p != 0xDC01: return m[p]
        rows = m[0xDC00] | (m[0xD02F] & 7) << 8; v = 255
        for r, b in keys:
            if not rows >> r & 1: v &= ~(1 << b)
        return v
    for _ in range(2000):
        if stop and pc == lab[stop]: return a
        op, l, w = m[pc], m[pc+1], m[pc+1] | m[pc+2] << 8; rel = l - (l & 128) * 2
        if op in (0xAD, 0xA5, 0xA9, 0xB9): a = nz = l if op == 0xA9 else rd(l if op == 0xA5 else w + (op == 0xB9) * y); pc += 3 if op in (0xAD, 0xB9) else 2
        elif op in (0x8D, 0x85): m[w if op == 0x8D else l] = a; pc += 3 if op == 0x8D else 2
        elif op == 0x8E: m[w] = x; pc += 3
        elif op in (0x39, 0x29): a = nz = a & (m[w+y] if op == 0x39 else l); pc += 3 if op == 0x39 else 2
        elif op in (0xCD, 0xC5, 0xC9, 0xC0): v = l if op in (0xC9, 0xC0) else m[w if op == 0xCD else l]; r = y if op == 0xC0 else a; c = r >= v; nz = r - v & 255; pc += 3 if op == 0xCD else 2
        elif op == 0xA0: y = nz = l; pc += 2
        elif op == 0xA2: x = nz = l; pc += 2
        elif op == 0x88: y = nz = y - 1 & 255; pc += 1
        elif op == 0x98: a = nz = y; pc += 1
        elif op == 0xE9: r = a - l - (not c); c = r >= 0; a = nz = r & 255; pc += 2
        elif op == 0x18: c = 0; pc += 1
        elif op == 0x38: c = 1; pc += 1
        elif op == 0x20: calls.append(pc + 3); pc = w
        elif op == 0x4C: pc = w
        elif op == 0x60:
            if not calls: return a
            pc = calls.pop()
        elif op in (0xD0, 0xF0, 0x10, 0x30, 0x90, 0xB0): t = {0xD0: nz != 0, 0xF0: nz == 0, 0x10: nz < 128, 0x30: nz > 127, 0x90: not c, 0xB0: c}[op]; pc += 2 + rel * t
        else: sys.exit(f"opcode {op:02x} at {pc:04x}")
    sys.exit("scan does not end")
top = [(4,3),(7,0),(7,3),(1,0),(1,3),(2,0),(2,3),(3,0),(3,3),(4,0)]
pad = [(10,1),(8,7),(8,4),(9,7),(8,5),(8,2),(9,5),(8,6),(8,1),(9,6)]
CRSR, LS, RS, LEFT, RIGHT = (0,2), (1,7), (6,4), (10,5), (10,6)
want = [({k}, d) for t in (top, pad) for d, k in enumerate(t)] + [({LEFT}, 10), ({RIGHT}, 11), ({CRSR}, 11), ({CRSR, LS}, 10), ({CRSR, RS}, 10)]
named = {k for s, _ in want[:23] for k in s}
want += [({(r, b)}, 255) for r in range(11) for b in range(8) if (r, b) not in named] + [(set(), 255), ({LS}, 255), ({RS}, 255)]
bad = [(s, d, scan(s)) for s, d in want if scan(s) != d]
# the menu: also up, down, CRSR up/down, RETURN, ENTER, SPACE, STOP
SPACE, STOP, RETURN, ENTER, UP, DOWN, VERT = (7,4), (7,7), (0,1), (9,4), (10,3), (10,4), (0,7)
more = {SPACE: 14, RETURN: 14, ENTER: 14, STOP: 15, UP: 12, DOWN: 13, VERT: 13}
menu = [(s, more.get(next(iter(s), None), d) if len(s) == 1 else d) for s, d in want] + [({VERT, LS}, 12), ({VERT, RS}, 12)]
bad += [("menu", s, d, scan(s, "mscan", None)) for s, d in menu if scan(s, "mscan", None) != d]
print("PASS" if not bad else "FAIL", len(want) + len(menu), "key combinations", bad); sys.exit(bool(bad))
