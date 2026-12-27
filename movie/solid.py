"""Shaded 3D for ASCII frames. Sizes are in rows; a cell is twice as high as it is wide."""
import math
RAMP = ".,:;-~=+*ox#%@"
LIGHT = (-.62, -.42, .66)                       # x right, y down, z to the viewer

def ink(b): return RAMP[max(0, min(len(RAMP) - 1, int(b * len(RAMP))))]
def lit(n, light=LIGHT, base=0): return max(0, n[0] * light[0] + n[1] * light[1] + n[2] * light[2]) + base
def box(c, cx, cy, rx, ry):
    for y in range(max(0, math.ceil(cy - ry)), min(23, int(cy + ry)) + 1):
        for x in range(max(0, math.ceil(cx - rx)), min(79, int(cx + rx)) + 1): yield x, y

def sphere(c, cx, cy, r, spin, skin, light=LIGHT, keep=None):
    """skin(longitude, latitude) = brightness factor of the ground"""
    for x, y in box(c, cx, cy, 2 * r, r):
        u, v = (x - cx) / (2 * r), (y - cy) / r; d = 1 - u * u - v * v
        if d <= 0: continue
        z = math.sqrt(d); b = lit((u, v, z), light)
        c.put(x, y, ink(b * skin(math.atan2(u, z) + spin, math.asin(v))) if b > .04 else "`")
def world(lon, lat):
    h = math.sin(2 * lon + 1.3 * math.sin(3 * lat)) + .8 * math.sin(3 * lon - 2 * lat + 1) + .5 * math.sin(5 * lon + 4 * lat)
    return 1.05 if abs(lat) > 1.15 or h > .55 else .42
def bands(lon, lat): return .72 + .3 * math.sin(lat * 11 + .35 * math.sin(3 * lon))
def craters(lon, lat): return .8 + .25 * math.sin(4 * lon + 2 * math.sin(5 * lat)) * math.sin(6 * lat + lon)

def ringed(c, cx, cy, r, spin, tilt=.34):
    def ring(front):
        for x, y in box(c, cx, cy, 4.6 * r, 2.3 * r * tilt + 1):
            u, v = (x - cx) / (2 * r), (y - cy) / r / tilt; q = math.hypot(u, v)
            if (v > 0) == front and 1.32 < q < 2.25 and not 1.78 < q < 1.88:
                shade = .16 if not front and abs(u + .35) < .8 else .5 + .35 * math.sin(q * 17)       # the planet's shadow falls on the back
                c.put(x, y, ink(shade))
    ring(False); sphere(c, cx, cy, r, spin, bands); ring(True)

def turn(p, a, b):
    """rotate about x by a, then about z by b"""
    x, y, z = p; y, z = y * math.cos(a) - z * math.sin(a), y * math.sin(a) + z * math.cos(a)
    return x * math.cos(b) - y * math.sin(b), x * math.sin(b) + y * math.cos(b), z
def cloud(c, cx, cy, size, points, a, b, far=5):
    """draw (point, normal, brightness) samples of a solid with perspective and hidden surfaces"""
    seen = {}
    ca, sa, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b); lx, ly, lz = LIGHT
    for (x, y, z), (i, j, k), g in points:
        y, z = y * ca - z * sa, y * sa + z * ca; x, y = x * cb - y * sb, x * sb + y * cb
        s = size * far / (far - z); at = (round(cx + 2 * s * x), round(cy + s * y))
        if at not in seen or z > seen[at][0]:
            j, k = j * ca - k * sa, j * sa + k * ca; i, j = i * cb - j * sb, i * sb + j * cb
            seen[at] = z, max(.03, i * lx + j * ly + k * lz) * g
    for (x, y), (_, l) in seen.items(): c.put(x, y, ink(l))
def _torus(R=1.0, r=.42):
    out = []
    for i in range(176):
        a = i * math.tau / 176
        for j in range(66):
            b = j * math.tau / 66; q = R + r * math.cos(b); n = (math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b))
            out.append(((q * math.cos(a), q * math.sin(a), r * math.sin(b)), n, .45 if i % 22 < 3 else 1.08))    # ribs
    return out
def _cube(m=34):
    out = []
    for axis in range(3):
        for s in (-1, 1):
            for i in range(m + 1):
                for j in range(m + 1):
                    u, v = 2 * i / m - 1, 2 * j / m - 1; p = [u, v]; p.insert(axis, s); n = [0, 0, 0]; n[axis] = s
                    tape = abs(u) < .13 or (axis != 1 and abs(v) < .13)
                    out.append((tuple(p), tuple(n), .5 if tape else 1.1))
    return out
def _rock():
    f = lambda a, b: 1 + .2 * math.sin(3 * a + 2 * b) * math.cos(b) + .16 * math.sin(5 * b - 2 * a) * math.cos(b) + .1 * math.cos(7 * a) * math.cos(b) ** 2
    def at(a, b): q = f(a, b); return (1.25 * q * math.cos(a) * math.cos(b), q * math.sin(b), q * math.sin(a) * math.cos(b))
    out = []
    for i in range(190):
        for j in range(1, 96):
            a, b = i * math.tau / 190, j * math.pi / 96 - math.pi / 2; p, q, w = at(a, b), at(a + .02, b), at(a, b + .02)
            u, v = [y - x for x, y in zip(p, q)], [y - x for x, y in zip(p, w)]
            n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]); l = math.hypot(*n) or 1
            if sum(x * y for x, y in zip(n, p)) < 0: l = -l
            out.append((p, tuple(x / l for x in n), 1.1))
    return out
TORUS, CUBE, ROCK = _torus(), _cube(), _rock()

def hole(c, cx, cy, r, t, tilt=.24):
    """black hole: disc, the bright rim, and the back of the disc bent over the top"""
    def disc(front):
        for x, y in box(c, cx, cy, 8.4 * r, 4.2 * r * tilt + 1):
            u, v = (x - cx) / (2 * r), (y - cy) / r / tilt; q = math.hypot(u, v)
            if (v >= 0) == front and 1.25 < q < 4.1:
                w = .5 + .5 * math.sin(2 * math.atan2(v, u) + 5 * math.log(q) - t * .45)
                b = (1.3 - q * .27) * (.45 + .55 * w) * (1 - .35 * u / q)                       # the side coming at us is brighter
                if b > .1: c.put(x, y, ink(b))
    disc(False)
    for x, y in box(c, cx, cy, 3.6 * r, 1.8 * r):
        q = math.hypot((x - cx) / (2 * r), (y - cy) / r)
        if q < 1: c.put(x, y, "`")
        elif q < 1.2: c.put(x, y, "@")
        elif q < 1.62 and y < cy: c.put(x, y, ink(.95 - (q - 1.2) * 1.7))
    disc(True)

def _hull():
    """submarine: a long body of revolution, a tower, portholes"""
    out = []
    for i in range(150):
        x = 2 * i / 149 - 1; r = .42 * max(0, 1 - abs(x) ** 2.6) ** .5; dr = -.42 * 2.6 * abs(x) ** 1.6 * (1 if x > 0 else -1) / max(.2, 2 * max(1e-3, 1 - abs(x) ** 2.6) ** .5)
        for j in range(60):
            a = j * math.tau / 60; n = (-dr, math.cos(a), math.sin(a)); l = math.hypot(*n)
            port = abs(math.cos(a) + .1) < .16 and int((x + 1) * 9) % 3 == 1 and abs(x) < .72
            out.append(((1.5 * x, r * math.cos(a), r * math.sin(a)), tuple(k / l for k in n), 3 if port else 1))
    for i in range(20):
        for j in range(30):
            a = j * math.tau / 30; out.append(((.1 + .22 * math.cos(a), -.38 - .3 * i / 20, .13 * math.sin(a)), (math.cos(a), 0, math.sin(a)), 1.1))
    return out
HULL = _hull()
def yaw(points, a):
    c, s = math.cos(a), math.sin(a); f = lambda p: (p[0] * c + p[2] * s, p[1], p[2] * c - p[0] * s)
    return [(f(p), f(n), g) for p, n, g in points]

def hills(x, z):
    """sharp ridges with valleys and lakes between them"""
    a = 1 - abs(math.sin(x * .16 + .9 * math.sin(z * .11))); b = 1 - abs(math.sin(z * .15 + .8 * math.sin(x * .13) + 1)); d = 1 - abs(math.sin(x * .37 - z * .29))
    return 9 * a * a * b + 2.2 * d * d * (a + b) - 1.6
def flight(c, px, pz, height=5, horizon=9, lake=-.5):
    """land seen from the air, shaded by slope and distance, nearest first"""
    for sx in range(80):
        low, z = 24, 3
        while z < 60 and low > 0:
            wx, wz = px + (sx - 40) * z * .025, pz + z; h = hills(wx, wz); wet = h < lake; h = max(h, lake)
            sy = int(horizon + (height - h) * 11 / z)
            if sy < low:
                if wet: ch = " " if int(wz * 1.5) % 3 else "~"
                else:
                    e = .6; b = .42 + .42 * (hills(wx + e, wz) - h) / e - .12 * (hills(wx, wz + e) - h) / e; ch = ink(min(1, max(.04, b)) * (1.05 - z / 85))
                for y in range(max(0, sy), low): c.put(sx, y, "`" if ch == " " else ch)
                low = sy
            z *= 1.045
def tunnel(c, t, twist=3):
    for y in range(24):
        for x in range(80):
            u, v = (x - 40) / 2, y - 11.5; q = math.hypot(u, v) + .01
            b = (.5 + .5 * math.sin(26 / q + t * .8)) * (.5 + .5 * math.sin(twist * math.atan2(v, u) + 9 / q + t * .2)) * min(1, q / 9)
            if b > .12: c.put(x, y, ink(b))
