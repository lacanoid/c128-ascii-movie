#!/usr/bin/env python3
"""Play a disk image in VICE and compare the real VDC memory with the movie.

usage: vicetest.py x128-binary image.d81 movie.amv [options]      (see --help)
Uses VICE's binary monitor. The emulator runs in warp mode with its own empty configuration.
"""
import argparse, os, re, shutil, signal, socket, struct, subprocess, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import asciipack

class Mon:
    def __init__(self, port, proc):
        self.buf, self.id = b"", 0
        for _ in range(150):
            try: self.s = socket.create_connection(("127.0.0.1", port), 1); break
            except OSError:
                if proc.poll() is not None: sys.exit("emulator quit")
                time.sleep(.1)
        else: sys.exit("no monitor")
        self.s.settimeout(50)
        self.banks = {}
        d = self.cmd(0x82); p = 2
        for _ in range(struct.unpack_from("<H", d)[0]):
            n = d[p]; self.banks[d[p+4:p+4+d[p+3]].decode()] = struct.unpack_from("<H", d, p + 1)[0]; p += n + 1
        d = self.cmd(0x83, b"\0"); p = 2; self.regs = {}
        for _ in range(struct.unpack_from("<H", d)[0]):
            n = d[p]; self.regs[d[p+1]] = d[p+4:p+4+d[p+3]].decode(); p += n + 1
    def take(self, n):
        while len(self.buf) < n:
            d = self.s.recv(65536)
            if not d: raise EOFError
            self.buf += d
        r, self.buf = self.buf[:n], self.buf[n:]; return r
    def msg(self):
        _, _, n, kind, err, rid = struct.unpack("<BBIBBI", self.take(12))
        return kind, err, rid, self.take(n)
    def cmd(self, c, body=b""):
        self.id += 1
        self.s.sendall(struct.pack("<BBIIB", 2, 2, len(body), self.id, c) + body)
        while True:
            kind, err, rid, d = self.msg()
            if rid == self.id:
                if err: raise RuntimeError(f"monitor error {err:#x} for command {c:#x}")
                return d
    def mem(self, a, n, bank): return self.cmd(1, struct.pack("<BHHBH", 0, a, a + n - 1, 0, self.banks[bank]))[2:]
    def brk(self, a): return struct.unpack_from("<I", self.cmd(0x12, struct.pack("<HHBBBB", a, a, 1, 1, 4, 0)))[0]
    def delete(self, k): self.cmd(0x13, struct.pack("<I", k))
    def ignore(self, k, n):                       # stop only when the hit counter condition allows
        self.cmd(0x22, struct.pack("<I", k) + bytes([len(n)]) + n.encode())
    def reg(self):
        d = self.cmd(0x31, b"\0"); p = 2; r = {}
        for _ in range(struct.unpack_from("<H", d)[0]):
            r[self.regs[d[p+1]]] = struct.unpack_from("<H", d, p + 2)[0]; p += d[p] + 1
        return r
    def go(self, stop=True):
        self.cmd(0xAA)
        while stop:
            if self.msg()[0] == 0x62: return
    def setpc(self, a):
        k = [i for i, n in self.regs.items() if n == "PC"][0]
        self.cmd(0x32, struct.pack("<BHBBH", 0, 1, 3, k, a))
    def seta(self, v):
        k = [i for i, n in self.regs.items() if n == "A"][0]
        self.cmd(0x32, struct.pack("<BHBBH", 0, 1, 3, k, v))
    def keys(self, t): self.cmd(0x72, bytes([len(t)]) + t)

def free_port(port):
    """stop if another program has the port: we would talk to its VICE. Bind, do not connect: that would halt it"""
    with socket.socket() as t:
        t.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try: t.bind(("127.0.0.1", port))
        except OSError: sys.exit(f"port {port} is in use: choose another with --port")

def own_copy(image, folder):
    """each run gets its own copy of the disk"""
    return shutil.copy(image, os.path.join(folder, "disk.d81"))

def labels():
    return {m[1]: int(m[2], 16) for l in open(HERE + "/../build/player.lbl")
            if (m := re.match(r"(\w+)\s*=\s*\$?([0-9a-f]+)$", l.strip()))}

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("vice"); ap.add_argument("image"); ap.add_argument("movie")
    ap.add_argument("--port", type=int, default=6502)
    ap.add_argument("--every", type=int, default=1, help="compare every Nth frame")
    ap.add_argument("--frames", type=int, default=10**9, help="stop after this many frames")
    ap.add_argument("--seconds", type=float, default=55, help="stop after this much real time")
    ap.add_argument("--exit", choices=["end", "stop"], help="also check the exit: natural end, or STOP key")
    ap.add_argument("--end-only", type=int, metavar="N", help="run unpaused to the end (N times, for --loop movies)")
    ap.add_argument("--jump", default="", help="chapters to jump to one after the other, e.g. 7,12,0,>,<<: compares --frames frames after each")
    ap.add_argument("--pick", default="", help="choose in the menu first: a film's number, or the keys u, d, r (up, down, RETURN), e.g. ddr")
    ap.add_argument("--vice-opts", default="", help="extra emulator options")
    a = ap.parse_args(); L = labels(); free_port(a.port); tmp = tempfile.mkdtemp()
    movie = list(asciipack.decode(open(a.movie, "rb").read()))
    head = open(a.movie, "rb").read(16); w = head[2]
    def same_picture(x, y): return x == y if not head[9] & 2 else x[:w-5] + x[w:] == y[:w-5] + y[w:]   # clock shown
    p = subprocess.Popen([a.vice, "-config", tmp + "/rc", "-default", "-80col", "-warp", "-sounddev", "dummy",
        "-soundwarpmode", "0", "-drive8type", "1581", "-drive8truedrive", "-binarymonitor",
        "-binarymonitoraddress", f"ip4://127.0.0.1:{a.port}", "-8", own_copy(a.image, tmp)] + a.vice_opts.split(),
        stdout=open(tmp + "/log", "w"), stderr=subprocess.STDOUT,
        start_new_session=True, env={**os.environ, "SDL_VIDEODRIVER": "dummy"})     # no window, so no stray key presses either
    good = bad = 0; i = -1; t0 = time.time(); ok = False
    try:
        m = Mon(a.port, p); cnt = L["frames"]
        def pick(keys):
            q = m.brk(L["mgot"]); codes = [int(keys)] if keys.isdigit() else [{"u": 12, "d": 13, "r": 14}[k] for k in keys]
            for k, c in enumerate(codes):
                m.go(); m.seta(255); m.go(); m.seta(c)              # A = the key just read; between presses none
            m.delete(q)
        if a.pick:
            q = m.brk(L["mgot"]); m.go(); m.delete(q); scr = m.mem(0, 2000, "vdc").decode("latin-1")
            print("\n".join("  | " + scr[k:k+80].rstrip() for k in range(0, 2000, 80) if scr[k:k+80].strip())); pick(a.pick)
        bp = m.brk(L["shown"])
        if a.end_only:
            m.delete(bp); m.s.settimeout(a.seconds); bp = m.brk(L["mend"]); a.frames = 0
            for _ in range(a.end_only):
                m.go(); i = len(movie) - 1; same = same_picture(m.mem(0, len(movie[i][1]), "vdc"), movie[i][1])
                if head[9] & 2: print("  clock at the end:", m.mem(w - 5, 5, "vdc").decode())
                good += same; bad += not same
        total = min(len(movie), a.frames); i = -1
        if a.jump:
            table = {t[0]: t for t in asciipack.chapters(open(a.movie, "rb").read())}
            for _ in range(5): m.go()
            here = 0
            for c in a.jump.split(","):
                press = [10 if x == "<" else 11 if x == ">" else int(x) for x in c]
                last = here == max(table) and c[0] == ">"; c = max(0, min(max(table), here + c.count(">") - c.count("<"))) if c[0] in "<>" else int(c)
                n0 = m.mem(cnt, 2, "ram")
                m.delete(bp); q = m.brk(L["dgot"])                  # the keyboard was just read: A = digit or $FF
                for k, d in enumerate(press):
                    if k: m.go()                                    # one look with no key pressed
                    m.go(); m.seta(d)
                m.delete(q)
                if c not in table or last:                          # no such chapter, or already the last: the film just goes on
                    bp = m.brk(L["shown"]); [m.go() for _ in range(12)]; n = struct.unpack("<H", m.mem(cnt, 2, "ram"))[0]; ok1 = 12 <= n - struct.unpack("<H", n0)[0] < 16 and same_picture(m.mem(0, len(movie[n-1][1]), "vdc"), movie[n-1][1])
                    good += ok1; bad += not ok1; print(f"  no chapter {c + last}: film goes on {'correctly' if ok1 else 'WRONGLY'}"); continue
                here = c; t2 = time.time(); bp = m.brk(L["jstarted"]); m.go(); t2 = time.time() - t2; m.delete(bp); bp = m.brk(L["shown"]); first = table[c][4]; t1 = good
                for k in range(first, min(len(movie), first + a.frames)):
                    m.go(); n = struct.unpack("<H", m.mem(cnt, 2, "ram"))[0]; ok1 = n == k + 1 and same_picture(m.mem(0, len(movie[k][1]), "vdc"), movie[k][1])
                    good += ok1; bad += not ok1
                    if not ok1 and bad < 4: x = m.mem(0, len(movie[k][1]), "vdc"); print(f"  chapter {c}: frame {k} differs, player says {n - 1}, clock on: {m.mem(L['clkon'], 1, 'ram')[0]}, cells", [j for j in range(len(x)) if x[j] != movie[k][1][j]][:12])
                sec = sum(x[0] for x in movie[:k]) * head[7] // 60; i = k; clk = m.mem(L["clock"], 5, "ram").decode(); print(f"  chapter {c}: {good - t1} frames match, clock {clk}, table {table[c][5]:02x}:{table[c][6]:02x}, expected {sec // 60:02}:{sec % 60:02}, jump took {t2:.1f} s")
            total = 0
        while not a.end_only and i + a.every < total and time.time() - t0 < a.seconds:
            i += a.every; want = i + 1
            if a.every > 1: m.ignore(bp, f"(@ram:${cnt:x} == ${want & 255:x}) && (@ram:${cnt+1:x} == ${want >> 8:x})")
            m.go(); n = struct.unpack("<H", m.mem(cnt, 2, "ram"))[0]
            if n != want: raise RuntimeError(f"test stopped at frame {n}, wanted {want}")
            got = m.mem(0, len(movie[i][1]), "vdc")
            if same_picture(got, movie[i][1]): good += 1
            else:
                bad += 1
                if bad < 4: print("frame", i, "differs at", [k for k, (x, y) in enumerate(zip(got, movie[i][1])) if x != y][:10])
        s = struct.unpack("<6H", m.mem(L["stats"], 12, "ram"))
        print("  " + ", ".join(f"{n} {v}" for n, v in zip("frames late dry minbuf maxdec_us maxdraw_us".split(), s)))
        ok = good > 0 and bad == 0 and s[1] == 0 and s[2] == 0
        if a.exit:
            m.delete(bp); q = m.brk(L["quit"])
            if a.exit == "stop": m.setpc(L["mstop"])
            m.go(); m.delete(q)
            if a.pick:                                              # back to the menu, and STOP there
                q = m.brk(L["mgot"]); m.go(); print("  back in the menu"); m.seta(255); m.go(); m.seta(15); m.delete(q)
            m.go(False); time.sleep(5)
            m.keys(b"DIRECTORY\r"); m.go(False); time.sleep(3)
            scr = m.mem(0, 2000, "vdc")
            text = "".join(chr(c + 64) if 0 < c < 27 else chr(c) if 32 <= c < 64 else "." for c in (x & 127 for x in scr))
            rows = [text[k:k+80].rstrip() for k in range(0, 2000, 80)]
            print("\n".join("  | " + r for r in rows if r)); ok = ok and "BLOCKS FREE" in text
    except (OSError, EOFError, RuntimeError) as e: print("  failed:", repr(e))
    finally:
        os.killpg(p.pid, signal.SIGTERM); p.wait()      # the x128 launcher is a script: stop its child too
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"{'PASS' if ok else 'FAIL'}: {good} compared frames match, {bad} differ, reached frame {i + 1}/{len(movie)}, {time.time() - t0:.0f} s")
    sys.exit(not ok)
if __name__ == "__main__": main()
