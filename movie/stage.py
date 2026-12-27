"""A tiny silent-movie studio: canvas, title cards, balloons, iris, actors."""
import os, math, random, re, textwrap
W, H = 80, 24
R0 = random.Random(3)
SOFT = {"tick", "blip", "lblip", "deep", "card", "irisin", "irisout", "robo", "ook", "roarlet"}
VOICE = {l.split()[1]: int(l.split()[2]) for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "bracket.snd")) if l.startswith(("sound ", "kling "))}
VOICES = dict(cow="v_cow", knight="v_tin", troll="v_troll", elder="v_old", yaga="v_witch", whale="v_whale", dragon="roarlet", host="v_posh", hare="v_quick", tor="v_slow",
    cyc="v_troll", off="v_troll", mino="v_moo", sun="v_sun", moon="v_moon", mk="ook", baron="v_posh", king="v_old", sphinx="v_moon", doc="v_quick", eur="v_sun", orph="v_posh", anu="v_echo", turnip="v_turnip")
F_CARD, F_SAY = .54, .34      # reading time per letter, in 1/15 s

class Canvas:
    def __init__(self): self.r = [[" "] * W for _ in range(H)]
    def put(self, x, y, s, opaque=False):
        """spaces are transparent, ` is a solid space"""
        x, y = int(x), int(y)
        if not 0 <= y < H: return
        for i, c in enumerate(s):
            if 0 <= x + i < W and (opaque or c != " "): self.r[y][x+i] = " " if c == "`" else c
    def art(self, x, y, lines, opaque=False):
        """figures are solid: nothing behind them shows between their outlines"""
        for j, l in enumerate(lines):
            b = l.strip(" "); self.put(x + len(l) - len(l.lstrip(" ")), y + j, b.replace(" ", "`"), opaque)
    def mid(self, y, s, opaque=True): self.put((W - len(s)) // 2, y, s, opaque)
    def lines(self): return ["".join(r).rstrip() for r in self.r]

def art(s): return s.strip("\n").split("\n")
def flip(lines):
    n = max(map(len, lines)); t = str.maketrans("/\\()<>{}[]", "\\/)(><}{][")
    return [l.ljust(n)[::-1].translate(t).rstrip() for l in lines]

FONT = {k: v.split("/") for k, v in {
 "A": " ### /#   #/#####/#   #/#   #", "B": "#### /#   #/#### /#   #/#### ", "C": " ####/#    /#    /#    / ####",
 "D": "#### /#   #/#   #/#   #/#### ", "E": "#####/#    /###  /#    /#####", "F": "#####/#    /###  /#    /#    ",
 "G": " ####/#    /#  ##/#   #/ ####", "H": "#   #/#   #/#####/#   #/#   #", "I": "###/ # / # / # /###",
 "J": "  ###/   # /   # /#  # / ##  ", "K": "#   #/#  # /###  /#  # /#   #", "L": "#    /#    /#    /#    /#####",
 "M": "#   #/## ##/# # #/#   #/#   #", "N": "#   #/##  #/# # #/#  ##/#   #", "O": " ### /#   #/#   #/#   #/ ### ",
 "P": "#### /#   #/#### /#    /#    ", "Q": " ### /#   #/# # #/#  # / ## #", "R": "#### /#   #/#### /#  # /#   #",
 "S": " ####/#    / ### /    #/#### ", "T": "#####/  #  /  #  /  #  /  #  ", "U": "#   #/#   #/#   #/#   #/ ### ",
 "V": "#   #/#   #/#   #/ # # /  #  ", "W": "#   #/#   #/# # #/## ##/#   #", "X": "#   #/ # # /  #  / # # /#   #",
 "Y": "#   #/ # # /  #  /  #  /  #  ", "Z": "#####/   # /  #  / #   /#####", "0": " ### /#  ##/# # #/##  #/ ### ",
 "1": " # /## / # / # /###", "2": "#### /    #/ ### /#    /#####", "3": "#### /    #/ ### /    #/#### ",
 "4": "#   #/#   #/#####/    #/    #", "5": "#####/#    /#### /    #/#### ", "6": " ### /#    /#### /#   #/ ### ",
 "7": "#####/   # /  #  / #   /#    ", "8": " ### /#   #/ ### /#   #/ ### ", "9": " ### /#   #/ ####/    #/ ### ",
 "?": " ### /#   #/  ## /     /  #  ", "!": "#/#/#/ /#", " ": "   /   /   /   /   ", "'": "#/#/ / / ", ".": " / / / /#",
 "$": " ####/# #  / ### /  # #/#### ", "(": " #/# /# /# / #", ")": "# / #/ #/ #/# "}.items()}
def big(text, ink="#"):
    return [" ".join(FONT[c][y].replace("#", ink) for c in text) for y in range(5)]

class Film:
    def __init__(self):
        self.out, self.units, self.t, self.q, self.talk, self.marks = [], 0, 0, [], None, []; self.chapter = 0; self.mark = 0
        self.amb, self.next, self.step, self.quiet = {}, 0, 0, False; self.ambience = None; self.loud = 0
    def cue(self, *names): self.q += names
    def music(self, name): self.q += [name + "_m", name + "_b"] if name else ["hush1", "hush2"]
    def show(self, c, dur=2):
        if any(VOICE.get(n) == 4 for n in self.q): self.next = max(self.next, self.units + 24)   # let channel 4 finish
        if self.ambience and not self.quiet and self.units >= self.next:       # background noises of the place
            names, gap = self.ambience; self.q.append(R0.choice(names)); self.next = self.units + int(gap * R0.uniform(.6, 1.4))
        if self.step == 1 and not self.q: self.q.append("step"); self.step = -7
        elif self.step < 0: self.step = min(0, self.step + dur)
        elif self.step == 1: self.step = 0
        soft = lambda n: n.startswith("v_") or n in SOFT
        if any(VOICE.get(n) == 3 and not soft(n) for n in self.q): self.loud = self.units + 4
        if self.units < self.loud: self.q = [n for n in self.q if not soft(n)]                # do not cut a real effect short
        self.out.append((dur, c.lines(), self.q, self.mark)); self.q = []; self.mark = None; self.units += dur; self.t += 1; self.last = c
    def reel(self, name): self.ambience = self.amb.get(name); self.marks.append((name, self.units))
    def shot(self, bg, n, dur=2):
        """n frames of a moving scene; bg(canvas, frame clock, 0..1 progress)"""
        for i in range(n):
            c = Canvas(); bg(c, self.t, i / max(1, n - 1)); self.show(c, dur)
    def still(self, dur): self.show(self.last, dur)
    # -- text ---------------------------------------------------------------
    def card(self, text, hold=None, kind="fancy", snd="card"):
        if text.startswith("Chapter "): self.chapter += 1; self.mark = self.chapter; text = re.sub(r"\d+", str(self.chapter), text, count=1)
        paras = [l for p in text.split("|") for l in (textwrap.wrap(p.strip(), 50) or [""])]
        def frame(level):
            c = Canvas(); rnd = random.Random(7)
            if kind == "fancy":
                c.put(6, 2, ".-~*~-." + "-" * 54 + ".-~*~-."); c.put(6, 21, "'-~*~-'" + "-" * 54 + "'-~*~-'")
                for y in range(3, 21): c.put(7, y, "|"); c.put(72, y, "|")
                for x, y, s in ((9, 4, "/^`"), (68, 4, "`^\\"), (9, 19, "\\_,"), (68, 19, ",_/")): c.put(x, y, s)
                c.mid(21, "( ORACLE-80 presents )")
            else:
                for y in range(3, 21): c.put(8, y, ">" if y % 2 else ":")
            y0 = 12 - len(paras)
            for i, l in enumerate(paras):
                l = "".join(ch if rnd.random() < level else " " for ch in l)
                if kind == "fancy": c.mid(y0 + i * 2, l, False)
                else: c.put(12, y0 + i * 2, l)
            return c
        self.cue(snd); self.quiet = True
        for level in (.35, .7): self.show(frame(level), 3)
        self.show(frame(1.1), hold or int(len(text) * F_CARD) + 22)
        self.show(frame(.4), 3); self.quiet = False
    def true(self, text):
        """a numbered statement that sounds like nonsense and is nevertheless correct: keep it that way"""
        self.truths = getattr(self, "truths", 0) + 1; self.card(f"TRUE STATEMENT {self.truths}|{text}", kind="err", snd="question")
    def balloon(self, c, mouth, text, words, kind, at=None, width=26):
        lines = textwrap.wrap(text, width); w = max(map(len, lines)); mx, my = mouth
        seen, vis = words, []
        for l in lines:
            ws = l.split(" "); vis.append(" ".join(ws[:max(0, seen)])); seen -= len(ws)
        bx, by = at or (mx - w // 2 - 2, my - len(lines) - 4)
        bx = max(0, min(W - w - 4, bx)); by = max(0, by); ey = by + len(lines) + 1
        th = kind == "think"
        side = ("(", ")") if th else ("<", ">") if kind == "shout" else ("|", "|")
        edge = "~" if th else "^" if kind == "shout" else "-"
        c.put(bx, by, "." + edge * (w + 2) + ".", True)
        for i, l in enumerate(vis): c.put(bx, by + 1 + i, side[0] + " " + l.ljust(w) + " " + side[1], True)
        c.put(bx, ey, "'" + ("v" if kind == "shout" else edge) * (w + 2) + "'", True)
        n = my - ey - 1; tx = max(bx + 2, min(bx + w + 1, mx))
        for i in range(n):                                   # tail or bubbles
            x = tx + round((mx - tx) * (i + 1) / (n + 1))
            c.put(x, ey + 1 + i, "oO.o"[i % 4] if th else "\\" if mx > tx else "/" if mx < tx else "|", True)
    def say(self, bg, who, text, kind="say", snd="blip", at=None, width=26, hold=None):
        """who = (name, x, y) with x, y the mouth; words appear one by one"""
        if snd in ("blip", "lblip", "deep"): snd = VOICES.get(who[0], snd)
        if kind == "shout": self.cue("gong")
        name, x, y = who; n = len(text.split()); self.talk = name if kind != "think" else None
        for k in range(1, n + 1):
            c = Canvas(); bg(c, self.t, 0); self.balloon(c, (x, y), text, k, kind, at, width)
            if k % 2 == 1: self.cue(snd)
            self.show(c, 3)
        self.talk = None; left = hold or int(len(text) * F_SAY) + 10
        while left > 0:
            c = Canvas(); bg(c, self.t, 0); self.balloon(c, (x, y), text, n, kind, at, width)
            self.show(c, 4); left -= 4
    # -- transitions --------------------------------------------------------
    def iris(self, bg, x, y, opening=True, stop=0):
        sizes = [2, 5, 9, 14, 20, 27, 35, 46]
        if not opening: sizes = sizes[::-1] + [0]
        for r in sizes:
            if r < stop: break
            c = Canvas(); bg(c, self.t, 0 if opening else 1)
            if r == sizes[0]: self.cue("irisin" if opening else "irisout")
            for j in range(H):
                for i in range(W):
                    d = math.hypot((i - x) * .5, j - y) * 2 - r
                    if d > 0: c.r[j][i] = "." if d < 1.6 and r else " "
            self.show(c, 2)
    def write(self, path):
        with open(path, "w") as f:
            for dur, lines, q, mark in self.out:
                f.write(" ".join([str(dur)] + ([f"@{mark}"] if mark is not None else []) + ["!" + k for k in q]) + "\n" + "\n".join(lines) + "\n")

# ---------------------------------------------------------------- actors: x = centre, y = ground row
def una(c, F, x, y, pose="stand", face=1, sword=False):
    t = F.t; blink = t % 23 == 0; F.step = 1 if pose == "walk" and F.step == 0 else F.step; m = "o" if F.talk == "una" and t % 2 else "-" if pose != "smile" else "u"
    e = "-" if blink or pose == "asleep" else "o"
    if pose == "shock": e, m = "O", "O"
    legs = {"walk": [" / \\ ", " |\\  ", " / > ", "  |  "][t % 4]}.get(pose, " | | ")
    arms = {"up": ("\\", "/"), "shock": ("\\", "/")}.get(pose, ("/", "\\"))
    c.art(x - 4, y - 6, ["   _A_   ", "  /___\\", f" @( {e}{m}{e})" if face > 0 else f"  ({e}{m}{e} )@",
          f" {arms[0]}|:#:|{arms[1]}" , "  |_#_|", "  " + legs])
    if pose in ("up", "shock"): c.put(x - 4, y - 4, "\\"); c.put(x + 4, y - 4, "/")
    if sword:
        if face > 0: c.put(x + 4, y - 3, "+==>") if pose != "up" else c.art(x + 4, y - 7, ["A", "|", "|", "+"])
        else: c.put(x - 8, y - 3, "<==+")
def elder(c, F, x, y):
    m = "o" if F.talk == "elder" and F.t % 2 else "_"
    c.art(x - 4, y - 7, ["   ___", "  /~~~\\", f"  (-{m}-)", "  {%%%}  |", " /|%%%|\\_|", "  | % |  |", "  |___|  |"])
def knight(c, F, x, y, face=1):
    m = "O" if F.talk == "knight" and F.t % 2 else "="
    a = ["     ~~*", "    _|_", f"   [{'o' if m == 'O' else '-'}|o]", f"   [_{m}_]  ", "  /|xHx|\\_", "   |xxx| `", "   _/ \\_"]
    a = a if face > 0 else flip(a); c.art(x - 5, y - 7, a)
    c.put(x + 4 if face > 0 else x - 17, y - 4, "-------------->" if face > 0 else "<--------------")
def troll(c, F, x, y):
    m = "WWWW" if F.talk == "troll" and F.t % 2 else "vvvv"
    c.art(x - 9, y - 10, art(r"""
      .-'''''-.
     /  _   _  \
    |  (@) (@)  |
    |     U     |
   /|  `%s   |\
  / '._______.'  \
 |  /|  o   |\   |
 |_/ |      | \__|
     |__/\__|
    /__/  \__\ """ % m))
def yaga(c, F, x, y):
    m = "<" if F.talk == "yaga" and F.t % 2 else "-"
    c.art(x - 4, y - 7, ["   .^.", "  /###\\", f" <(.{'>'}.)", f"   {m}w{m}", " /|\"\"\"|\\", " ||\"\"\"||", "  /___\\"])
def eye(c, F, cx, cy, look=0, r=9, lid=0):
    """ORACLE-80, the narrator"""
    for j in range(-r, r + 1):
        w = int(math.sqrt(max(0, 1 - (j / (r + .5)) ** 2)) * r * 2.6)
        if w: c.put(cx - w, cy + j, ".'"[j > 0] + "-" * (2 * w - 1) + ".'"[j > 0] if abs(j) == r else "(" + "`" * (2 * w - 1) + ")")
    if lid >= r: c.put(cx - 22, cy, "~" * 45); return
    for j in range(-4, 5):
        w = int(math.sqrt(max(0, 1 - (j / 4.5) ** 2)) * 10)
        c.put(cx - w + look, cy + j, "".join("%#"[(i + j + F.t // 3) % 3 == 0] for i in range(2 * w + 1)))
    for j in range(-1, 2): c.put(cx - 3 + look, cy + j, "`" * 7)
    c.put(cx - 1 + look, cy, "( )" if F.t % 6 < 3 else "(_)")
    for k in range(lid): c.put(cx - 26, cy - r + k, " " * 53, True); c.put(cx - 24, cy - r + lid, "_" * 49)

# ---------------------------------------------------------------- scenery
def ground(c, y, tex="_", shift=0):
    pat = (tex * 80)[:80]; c.put(0, y, (pat * 2)[shift % len(pat):][:W], True)
def stars(c, t, n=60, seed=1, h=16):
    r = random.Random(seed)
    for i in range(n):
        x, y, s = r.randrange(W), r.randrange(h), r.choice("..'`+*").replace("`", ".")
        if (t // 6 + i) % 9: c.put(x, y, s)
SUN = art(r"""
   \  |  /
  .-'''''-.
 / o   o \
-|   >    |-
 \  %s  /
  '-.__.-'
   /  |  \ """)
def sun(c, x, y, t, mood="---"):
    a = [l % mood if "%s" in l else l for l in SUN]
    if t % 8 > 3: a[0], a[-1] = "  '  |  '", "  .  |  ."
    c.art(x, y, a)
MOON = art(r"""
      _..._
    .:::'  `'.
   :::  (o)  '.
  ::::    _>   :
  ::::   ___   :
   :::.  '-'  .'
    '::.___.-' """)
HOUSE = art(r"""
    ______[]
   /      \
  /________\
  | []  _  |
  |    | | |""")
TREE = art(r"""
   ,&&&,
  &&&%&&&
  '&&|&&'
     |
    /|\ """)
PINE = art(r"""
    A
   /*\
  /***\
 /*****\
/*******\
    H""")
def wave(c, t, top=16, amp=1.5):
    for y in range(top, H):
        d = y - top
        c.put(0, y, "".join("~" if math.sin(x * (.32 - d * .02) + t * (.2 + d * .03) + y * 2) > .35 else
              "_" if d == 0 else "`" for x in range(W)))
