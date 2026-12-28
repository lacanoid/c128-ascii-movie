#!/usr/bin/env python3
"""Record a movie disk from VICE as an .mp4: record.py x128-binary image.d81 movie.amv out.mp4 [--frames N]

No window opens. The picture is VICE's own 80-column output, taken once per movie frame; every picture is checked
against the movie. The sound is VICE's own recording of the SID. The player shows each frame exactly on its tick,
so picture and sound are put together from the movie's own timing. Needs ffmpeg."""
import argparse, os, signal, struct, subprocess, sys, tempfile, time, wave, array
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asciipack, vicetest as V

W, H, FPS = 856, 288, 15
def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    for k in ("vice", "image", "movie", "out"): ap.add_argument(k)
    ap.add_argument("--frames", type=int, default=10**9); ap.add_argument("--port", type=int, default=6750); a = ap.parse_args()
    data = open(a.movie, "rb").read(); movie = list(asciipack.decode(data)); w, h, ticks = data[2], data[3], data[7]
    if ticks != 60 // FPS: sys.exit("only movies in 1/15 s units")
    if not any(f[2] for f in movie[:a.frames]): sys.exit("this movie has no sound: the recorder needs at least one to line things up")
    total = min(len(movie), a.frames); L = V.labels(); V.free_port(a.port); tmp = tempfile.mkdtemp(); wav, video = tmp + "/s.wav", tmp + "/v.mkv"
    p = subprocess.Popen([a.vice, "-config", tmp + "/rc", "-default", "-80col", "-sound", "-sounddev", "wav", "-soundarg", wav, "-soundoutput", "1",
        "-speed", "200", "-soundrate", "96000",         "-drive8type", "1581", "-drive8truedrive",      # VICE divides the rate by the speed: 48000 samples per emulated second
        "-binarymonitor", "-binarymonitoraddress", f"ip4://127.0.0.1:{a.port}", "-8", V.own_copy(a.image, tmp)],
        stdout=open(tmp + "/log", "w"), stderr=subprocess.STDOUT, start_new_session=True, env={**os.environ, "SDL_VIDEODRIVER": "dummy"})
    rows = max(h, 24)                                                               # only the area for characters, 4:3, each pixel 2 x 5
    enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-vf", f"crop=640:{rows*8}:112:{135-rows*4},scale=1280:{rows*40}:flags=neighbor,pad=1440:1080:80:(oh-ih)/2,setsar=1,format=yuv420p", "-r", "30", "-c:v", "libx264", "-preset", "fast", "-crf", "17",
        "-tune", "animation", "-g", "150", video], stdin=subprocess.PIPE)
    lum = origin = None; look = {}; wrong = checked = 0; units = 0; t0 = time.time()
    def grab(m):
        nonlocal lum
        d = m.cmd(0x84, b"\0\0"); n, sw, sh = struct.unpack_from("<IHH", d); assert (sw, sh) == (W, H), (sw, sh)
        if lum is None:
            c = m.cmd(0x91, b"\0"); q, t = 2, []
            for _ in range(struct.unpack_from("<H", c)[0]): t.append((c[q+1] * 299 + c[q+2] * 587 + c[q+3] * 114) // 1000); q += c[q] + 1
            lum = bytes(t).ljust(256, b"\0")
        return d[8+n:8+n+W*H].ljust(W*H, b"\0").translate(lum)                             # VICE leaves out the last pixels
    def same(px, cells):
        """does the picture show these characters? every character must always look the same, and no two alike"""
        nonlocal origin
        def cell(x, y, k): x += k % w * 8; y += k // w * 8; return b"".join(px[(y+j)*W+x:(y+j)*W+x+8] for j in range(8))
        if origin is None:
            if len(set(cells)) < 12: return True
            blank = bytes(64); k = [i for i, c in enumerate(cells) if c != 32]; one = {}
            for c in k: one.setdefault(cells[c], []).append(c)
            pairs = [v for v in one.values() if len(v) > 1]
            fit = [(x, y) for y in range(H - h * 8 + 1) for x in range(W - w * 8 + 1) if all(cell(x, y, i) != blank for i in k[:40])
                   and all(cell(x, y, v[0]) == cell(x, y, v[-1]) for v in pairs) and all(cell(x, y, i) == blank for i in range(w * h) if cells[i] == 32)]
            if len(fit) != 1: return True
            origin = fit[0]
        x, y = origin
        return all(look.setdefault(c, g) == g for c, g in ((c, cell(x, y, i)) for i, c in enumerate(cells)))
    def add(px, n):
        nonlocal units
        units += n
        for _ in range(n): enc.stdin.write(px)
    ok = False
    try:
        m = V.Mon(a.port, p); m.s.settimeout(120)
        b = m.brk(L["cdark"]); m.go(); m.delete(b); add(grab(m), 7 * FPS)              # start screen
        b = m.brk(L["mstart"]); m.go(); m.delete(b); dark = grab(m); add(dark, 3 * FPS // 2)
        lead = units
        b = m.brk(L["draw"]); m.go()                                                    # about to draw frame 0
        mark = os.path.getsize(wav)
        q = m.brk(L["quit"])
        for i in range(total):
            m.go(); px = grab(m); add(px, movie[i][0]); cells = movie[i][1]
            if origin or i % 10 == 0:
                checked += origin is not None; wrong += not same(px, cells)
            if i % 500 == 0: print(f"{i}/{total}, {time.time() - t0:.0f} s", flush=True)
        s = struct.unpack("<6H", m.mem(L["stats"], 12, "ram")); print("frames, late, dry:", s[:3])
        ok = s[1] == 0 and s[2] == 0
        end = os.path.getsize(wav); print(f"{checked} pictures checked, {wrong} wrong, {len(look)} characters, {len(set(look.values()))} shapes"); ok = ok and not wrong and checked > total * .9 and len(look) == len(set(look.values()))
    finally:
        os.killpg(p.pid, signal.SIGTERM); p.wait()
    add(dark, FPS); enc.stdin.close(); enc.wait()
    # sound: samples per 1/15 s from the C128's own timer, start from the first sound the movie asks for
    clock = 985248; step = 48000 * ticks * (clock // 60) / clock; shown = sum(f[0] for f in movie[:total])
    raw = open(wav, "rb").read(); s = array.array("h"); s.frombytes(raw[44:44 + (len(raw) - 44) // 2 * 2]); m0, m1 = (mark - 44) // 2, (end - 44) // 2
    first = next(i for i, f in enumerate(movie) if f[2]); before = sum(f[0] for f in movie[:first])
    want = m0 + int(before * step); near = s[want - 2400:want + 9600]; base = near[0]
    onset = want - 2400 + next(i for i, v in enumerate(near) if abs(v - base) > 60); zero = onset - before * step
    print(f"marks: picture runs {(m1 - m0) / 48000:.2f} s, by the timer {shown * step / 48000:.2f} s; first sound {1000 * (onset - want) / 48000:.0f} ms after its frame's mark")
    lead_s = lead / FPS; rate = round(48000 * step / 3200)
    level = max(map(abs, s[int(zero):m1])); gain = 29000 / level; print("peak", level, "gain", round(gain, 2))
    with wave.open(tmp + "/c.wav", "wb") as o: o.setnchannels(1); o.setsampwidth(2); o.setframerate(rate); o.writeframes(bytes(2 * int(lead_s * rate)) + s[int(zero):m1].tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-i", tmp + "/c.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", f"aresample=48000,volume={gain:.3f},apad",
        "-t", f"{units / FPS:.3f}", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", a.out], check=True)
    print(f"{'PASS' if ok else 'FAIL'}: {a.out}, {units / FPS:.1f} s, {os.path.getsize(a.out) / 1e6:.1f} MB, {time.time() - t0:.0f} s; parts kept in {tmp}"); sys.exit(not ok)
main()
