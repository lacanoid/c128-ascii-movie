"""More chapters for The Unclosed Bracket. bracket.py sets F before calling these."""
import math, random
from stage import *
F = None; R = random.Random(1581)

def folk(c, x, y, face="o_o", body="###", hat="   "):
    """small person, feet on row y"""
    c.art(x - 2, y - 4, [" " + hat, f"({face})", f"/{body}\\", " | |"])
def talk(name, a="o_o", b="oOo"): return b if F.talk == name and F.t % 2 else a
def night(c, y): stars(c, F.t, 45, 21, y - 2); ground(c, y, "_.__,_")

# ---------------------------------------------------------------- the infinite inn
def inn():
    F.reel("inn"); F.music("waltz")
    F.card("Chapter 0||The Inn of Infinitely Many Rooms.")
    def hall(c, t, p, sh=0, out=False):
        c.put(0, 3, "=" * W); ground(c, 17, "_"); ground(c, 19, "/ ", t % 2 if sh else 0)
        for i in range(-1, 8):
            x = i * 12 + 2 + 10; c.art(x, 6, ["._____.", "|     |", "|     |", "|    o|", "|     |"] + ["|     |"] * 5 + ["|_____|"]); c.put(x + 2, 8, str(i + 1) if i >= 0 else "*")
            if out: folk(c, x + 3 + int(12 * p), 17 - (t + i) % 2, "-_-" if i % 2 else "o_o", "zzz", "_A_" if i % 3 else "~~~")
        c.art(0, 10, ["_______", "       |", " RING  |", "  (^)  |", "       |", "       |", "       |", "_______|"])
        folk(c, 4, 13, talk("host", "^_^", "^O^"), "\"H\"", "nnn"); una(c, F, 14 if not out else 12, 17, "stand", 1, True) if not out else None
    H = ("host", 5, 8); U = ("una", 14, 10); s = lambda c, t, p: hall(c, t, p)
    F.iris(s, 10, 12); F.shot(s, 12, 4); F.cue("ding")
    F.say(s, U, "One room, please.", at=(14, 5)); F.say(s, H, "Every room is taken. We have infinitely many, and infinitely many guests.", snd="lblip", at=(2, 2), width=30)
    F.say(s, U, "Then you are full.", at=(14, 5)); F.say(s, H, "Full, yes. But never without a vacancy!", snd="lblip", at=(2, 3)); F.cue("alarm"); F.music("chase")
    F.card("Would every guest kindly move one room to the right?")
    for k in range(3): F.cue(("steps", "creak", "squeak")[k]); F.shot(lambda c, t, p: hall(c, t, p, 1, True), 22, 2)
    F.music("waltz"); F.say(s, H, "Room one is yours. Breakfast is at noon. It is always at noon.", snd="lblip", at=(2, 2))
    F.card("She slept well for infinity minus one hours. Then a bus arrived with infinitely many tourists.")
    def bus(c, t, p):
        ground(c, 17, "= "); x = 80 - int(150 * p)
        c.art(x, 9, ["." + "-" * 76 + ".", "|" + "[o_o] " * 12 + "    |", "|" + "[^_^] " * 12 + "    |", "|  INFINITY TOURS     no returns      INFINITY TOURS     no returns         |", "'" + "-(@@)-" * 12 + "----'"])
    F.cue("klaxon"); F.shot(bus, 30, 2); F.cue("engine"); F.shot(lambda c, t, p: bus(c, t, .5 + p / 2), 30, 2); F.say(s, H, "Everyone to double your room number, please!", snd="lblip", at=(2, 3))
    F.say(s, U, "I will just go now.", "think", "ding", at=(14, 4)); F.true("There are exactly as many even numbers as there are numbers. Nothing is missing."); F.iris(s, 14, 13, False)

# ---------------------------------------------------------------- babel
def tower():
    F.reel("tower"); F.music("hero")
    F.card("Chapter 0||The Tower That Was Never Compiled.")
    def site(c, t, p, h=9, sh=0):
        ground(c, 21, "_._"); r = random.Random(4)
        for k in range(h):
            w = 34 - k * 3; x = 40 - w // 2 + (r.randrange(-1, 2) * sh if sh else 0); y = 20 - k * 2
            c.put(x, y, "|" + "".join("n" if (i + k) % 4 == 0 else "`" for i in range(w)) + "|"); c.put(x, y - 1, "/" + "=" * w + "\\")
        for i in range(5):
            x = 8 + (i * 17 + t // 2) % 64; folk(c, x, 21, "o_o" if i % 2 else ">_<", ["[=]", "###", "%%%"][i % 3], "_n_")
    s = lambda c, t, p: site(c, t, p)
    F.shot(lambda c, t, p: site(c, t, p, 1 + int(8 * p)), 46, 3)
    F.card("All the builders of the world, raising one tower to reach the bracket. Each brought a language.")
    lines = [((14, 13), "10 PRINT \"BRICK\""), ((62, 13), "(give (me (the (brick))))"), ((26, 14), "LATER, REGES!"), ((54, 14), "brick: undefined"), ((40, 12), "PUSH BRICK. DROP BRICK."), ((18, 13), "I would like to speak to the brick")]
    for (x, y), l in lines: F.say(s, ("b", x, y + 2), l, snd="lblip", hold=26)
    su = lambda c, t, p: (site(c, t, p), una(c, F, 70, 21, "stand", -1, True))
    F.say(su, ("una", 70, 14), "Who is in charge of the comments?"); F.music(""); F.shot(su, 12, 4)
    F.card("There were no comments.", snd="denied"); F.cue("creak")
    F.shot(lambda c, t, p: site(c, t, p, 9, 1 + t % 2), 14, 2)
    P = [(R.randrange(24, 57), R.randrange(2, 20), R.uniform(-1.6, 1.6), R.uniform(-1.4, .2), R.choice("n=[]|/\\#")) for _ in range(170)]
    def crash(c, t, p):
        k = p * 22; ground(c, 21, "_._")
        for x, y, a, b, ch in P: c.put(x + a * k, min(21, y + b * k + .11 * k * k), ch)
        una(c, F, 70, 21, "shock", -1)
    F.cue("crumble"); F.shot(crash, 20, 2); F.cue("explode"); F.shot(lambda c, t, p: crash(c, t, .5 + p / 2), 20, 2); F.cue("bounce"); F.music("waltz")
    dn = lambda c, t, p: (crash(c, t, 1), [folk(c, x, 21, "x_x" if x % 4 else "o_o", "###", "_n_") for x in (14, 28, 44)])
    F.say(dn, ("una", 70, 14), "Is everyone all right?"); F.say(dn, ("b", 28, 16), "Ow.", snd="lblip", hold=20); F.say(dn, ("b", 44, 16), "Ow!", snd="deep", hold=20); F.say(dn, ("b", 14, 16), "Ow.", hold=20)
    F.card("It was the first word they all agreed on. They built a rather good bungalow with it."); F.true("Time runs faster at the top of a tower than at the bottom. This has been measured."); F.iris(dn, 28, 18, False)

# ---------------------------------------------------------------- plato
def shadows():
    F.reel("shadows"); F.music("myst")
    F.card("Chapter 0||The Cave with Very Good Reception.")
    def den(c, t, p, shape=0, who=False):
        for y in range(1, 15):                                     # lit wall
            r = 36 - abs(y - 8) ** 2 * .35 + math.sin(t * .4 + y) * 1.2; c.put(40 - r, y, ".:"[(t + y) % 2]); c.put(40 + r, y, ":."[(t + y) % 2])
        dx = int(10 * math.sin(t * .1))
        sh = [["     #####", " ############", "##  ######  ##", "    ##  ##", "    ##  ##"], ["##       ##", "####   ####", " #########", " ##  #  ##", " #########", "   #####"], ["      ##", "  ########", " ###########", "##############", " ############", "   ########"], ["  ##  ##  ##", "  ##  ##  ##", "  ########", "  #########", "   #######", "    #####"]][shape]
        c.art(32 + dx, 5, sh); ground(c, 19, "_")
        for i in range(5): c.art(14 + i * 10, 15, [" .-.", "(   )", "/###\\", "[___]"]); c.put(14 + i * 10, 19, "o-o-o-o")
        c.art(70, 16, [" )(", "(()", "/==\\"] if t % 2 else [" ((", "())", "/==\\"])
        if who: una(c, F, 68, 22, "up" if shape == 3 else "stand", -1)
    s = lambda c, t, p: den(c, t, p, t // 40 % 3); F.iris(s, 40, 8); F.shot(s, 40, 3)
    F.card("The prisoners had watched the wall all their lives. They were on season nine.")
    q = lambda c, t, p: den(c, t, p, 1, True)
    F.say(q, ("una", 68, 15), "You know those are only shadows?", at=(44, 1)); F.say(q, ("p1", 26, 14), "No spoilers.", snd="lblip"); F.say(q, ("p2", 46, 14), "The cat is the best character.", snd="lblip")
    F.say(q, ("una", 68, 15), "There is a whole world outside. Trees. Weather. Turnips.", at=(44, 1)); F.say(q, ("p3", 36, 14), "Who is in it?", snd="lblip"); F.say(q, ("una", 68, 15), "Well. Everybody.", at=(50, 2)); F.say(q, ("p1", 26, 14), "Too many characters.", snd="lblip")
    F.card("So she stood by the fire, and lifted her hands."); F.music("waltz"); F.cue("harp")
    h = lambda c, t, p: den(c, t, p, 3, True); F.shot(h, 40, 3)
    F.say(h, ("p2", 46, 14), "A hand. A HAND! Whose is it?", snd="lblip"); F.say(h, ("una", 68, 15), "Turn around and see.", at=(46, 2)); F.music("moon")
    def turn(c, t, p):
        den(c, t, p, 3, True)
        for i in range(5):
            if p * 6 > i + .5: c.put(14 + i * 10, 16, "(o o)")
    F.shot(turn, 30, 4); F.say(turn, ("p1", 26, 14), "Oh. She is in colour.", snd="lblip")
    F.card("NOTE: She was not. This is an 80 column film.|But the narrator let it stand.", kind="err", snd="ding"); F.iris(turn, 68, 18, False)

# ---------------------------------------------------------------- zeno
def tortoise(c, x, y, m="-"): c.art(x, y - 3, ["    _____", "  /#\\#/#\\  __", f" |#/#\\#/#\\/ o{m}", "  ^^    ^^"])
def hare(c, x, y, t, run=True): c.art(x, y - 5, ["   // //", "  (( ((", "  ( o.o)" if t % 11 else "  ( -.-)", " o(\")(\")", "   /  \\" if not run or t % 2 else "  _>  >_"])
def race():
    F.reel("race"); F.music("chase")
    F.card("Chapter 0||The Race That Could Not Be Won.")
    def track(c, t, tx, hx, sh=0, run=True):
        for i in range(8): x = (i * 15 - sh // 2) % 110 - 14; c.art(x, 8, [" ,&&,", "&&%&&&", " `||`"])
        ground(c, 11, "_"); ground(c, 17, "- -  ", sh); ground(c, 21, "="); tortoise(c, tx, 16); hare(c, hx, 20, t, run)
    s = lambda c, t, p: (track(c, t, 40, 20, 0, False), una(c, F, 70, 20, "stand", -1, True)); F.iris(s, 44, 14)
    F.say(s, ("hare", 25, 14), "I gave him a small head start. I have been catching up since Tuesday.", snd="blip", at=(2, 3)); F.say(s, ("una", 70, 13), "You are much faster.")
    F.say(s, ("tor", 52, 12), "First he must reach where I was. By then I am somewhere else.", snd="deep", at=(40, 2)); F.cue("cowbell")
    F.card("Ready. Steady. Consider the infinite series.")
    gap = 40.0; dist = 0
    for lap in range(6):
        F.cue(["whip", "skid", "jump", "bounce", "pop", "squeak"][lap]); n = max(6, 24 - lap * 3); g0, gap = gap, gap / 2
        for k in range(n):
            c = Canvas(); g = g0 + (gap - g0) * (k + 1) / n; dist += 3; track(c, F.t, 58, int(56 - g), dist)
            c.put(int(56 - g) + 8, 22, "|" + "-" * max(0, int(g) - 7) + "|"); c.mid(2, f"HALF OF THE WAY, TIMES {lap + 1}"); c.mid(4, f"GAP: 1/{2 ** (lap + 1)}"); F.show(c, 2)
    e = lambda c, t, p: (track(c, t, 58, 46, dist, False), una(c, F, 26, 20, "stand", 1, True))
    F.say(e, ("hare", 52, 14), "So close! Infinitely close!", at=(30, 6)); F.say(e, ("una", 26, 13), "Why not just run past?"); F.music(""); F.shot(e, 16, 4)
    F.say(e, ("tor", 70, 12), "Do not tell him that.", snd="deep", at=(50, 5)); F.music("chase"); F.cue("rocket")
    F.shot(lambda c, t, p: (track(c, t, 58 - int(30 * p), 46 + int(40 * p), dist + int(120 * p)), una(c, F, 26 - int(40 * p), 20, "up")), 26, 2)
    F.cue("fanfare"); F.still(24); F.card("The hare won by one length. He had no idea what to do next, so he took up gardening."); F.true("0.999 and so on, forever, is not almost one. It is one."); F.say(lambda c, t, p: (track(c, t, 30, 90), una(c, F, 60, 20)), ("tor", 42, 12), "I shall miss being almost beaten.", snd="deep", at=(20, 5))
    F.iris(lambda c, t, p: track(c, t, 30, 90), 36, 15, False)

# ---------------------------------------------------------------- pasture: animals in the manner of old ASCII art, drawn for this film
def cow(c, x, y, eye="oo", mouth=None, face=1, spots=True, legs=None):
    """cow, hooves on row y; face 1 looks left, -1 right"""
    t = F.t; m = mouth or ("OO" if F.talk == "cow" and t % 2 else "~-" if t % 8 < 4 else "-~"); a, b = ("##", "#") if spots else ("  ", " ")
    tail = " *" if t % 10 < 5 else "* "; l = legs or ["    ||~~~~~WW||", "    ||       ||"]
    fig = [" v__v", f" ({eye})__________", f" ({m})  {a}   {b}  |\\", f"   '|  {a}  __  |{tail}"] + l
    c.art(x, y - 5, flip([r.ljust(18) for r in fig]) if face < 0 else fig)
ZOO = [art(z) for z in (r"""
 |\__/|
(= o.o=)
  )   (
 (  |  )__
  "" ""  _)""", r"""
  A___A
  (0v0)
  /:::\
  \:::/
 ---w-w---""", r"""
  (\  /)
  ( .. )
  (>  <)
 o(    )
  (")(")""", r"""
    .-.
   (o o)
  / (v) \
 //|   |\\
   ^^ ^^""", r"""
   ____.----.
  / o  )      \
 (  /  )  |   |\
  \ \   /| |  |
  (_/  |_| |_|""", r"""
   n___n
  ( o o )
 (  (T)  )
 (  ' '  )
  (_)-(_)""", r"""
     __
   <(o )___
    ( ._> /
     '---'
 ~~~~~~~~~~~""")]
def saucer(c, x, y):
    c.art(x - 9, y, ["      .---.", "    _/ o o \\_", " .-'---------'-.", "(" + "".join("*" if (i + F.t) % 3 == 0 else "." for i in range(15)) + ")", "  '--._____.--'"])
def pasture():
    F.reel("pasture"); F.music("ode")
    F.card("Chapter 0||The Pasture of the Ancients.")
    def field(c, t, p, mood="---"):
        sun(c, 62, 0, t, mood)
        for x in range(W): c.put(x, 11 + int(2 * math.sin(x * .09) + 1.2 * math.sin(x * .23)), "_")
        ground(c, 19, "_,__.__"); ground(c, 21, "  w    ,   v  ")
    def herd(c, t, p): field(c, t, p); cow(c, 44, 17); cow(c, 60, 19, "--", face=-1, spots=False)
    def walk(c, t, p): herd(c, t, p); una(c, F, -4 + int(24 * p), 19, "walk")
    st = lambda c, t, p: (herd(c, t, p), una(c, F, 20, 19)); COW, UNA = ("cow", 47, 11), ("una", 20, 12)
    F.iris(herd, 48, 14); F.cue("moo"); F.shot(walk, 30, 3)
    F.say(st, UNA, "Excuse me. Which way to the End of the File?"); F.say(st, COW, "Moo.", snd="moo", hold=26); F.say(st, UNA, "Is that all you say?"); F.cue("cowbell"); F.shot(st, 8, 4)
    F.say(st, COW, "Moo.", snd="moo", hold=26); F.card("TRANSLATION: Moo.|CONFIDENCE: 100%", kind="err", snd="robo"); F.true("A spherical cow cannot be combed flat. Somewhere there is always a swirl. This is a theorem.")
    F.say(st, COW, "My grandmother was printed on green paper, with holes down both sides.", "think", at=(29, 2))
    F.card("There were many cows. The narrator had made a list.")
    LIST = [("COW", {}, "moo"), ("COW, SEEN BY ANOTHER COW", dict(face=-1), "moo"), ("COW WHO KNOWS WHAT YOU TYPED", dict(eye="@@", mouth="__"), "denied"), ("COW AT THREE IN THE MORNING", dict(eye="--", mouth="zz"), "snore"),
            ("COW WITH ONE BIT FLIPPED", dict(eye="o0", mouth="-#"), "glint"), ("COW IN DEEP GRASS", dict(legs=["wwwwwwwwwwwwwwwwwww", "WwWWwWwWWwWwwWWwWwW"]), "breeze"), ("COW, UNLOADING", dict(legs=["    ||~~~~~WW||", "    ||   ;;  ||"]), "drip")]
    for name, kw, snd in LIST:
        F.cue(snd); F.shot(lambda c, t, p: (ground(c, 17, "_"), cow(c, 31, 16, **kw), c.mid(20, name)), 9, 4)
    F.cue("squeak"); F.shot(lambda c, t, p: (ground(c, 17, "_"), c.put(38, 16, "m\""), c.mid(20, "COW, COMPRESSED 32 TO 1")), 9, 4)
    F.cue("bounce"); F.shot(lambda c, t, p: (c.art(33, 7 + int(2 * math.sin(t * .4)), ["    .-----.", "  .'  ##   '.", " /  oo    #  \\", "|   --   ###  |", " \\   ##      /", "  '.      #.'", "    '-----'"]), c.mid(20, "SPHERICAL COW, IN A VACUUM")), 14, 4)
    F.card("And behind the cows came all the others: drawn by hand, one key at a time, and mailed to strangers for no reason at all.")
    def parade(c, t, p):
        stars(c, t, 50, 77, 9); ground(c, 18, "|=|=|=|=|=", int(p * 110)); c.put(0, 17, "_" * W)
        for i, z in enumerate(ZOO): c.art(82 + i * 16 - int(p * 200), 12 - (t // 2 + i) % 2, z)
        if t % 9 < 5: c.mid(21, "~ ~  ><(((*>   <*)))><  ~ ~")
        else: c.mid(21, " ~ ~  ><(((*>   <*)))><  ~ ")
    F.music("waltz")
    for k, snd in enumerate(["meow", "owl", "bounce", "squeak", "trumpet", "roarlet", "quack", "bubble"]): F.cue(snd); F.shot(lambda c, t, p: parade(c, t, (k + p) / 8), 13, 3)
    F.card("Nobody was paid. Everybody signed in the corner, very small.")
    def gift(c, t, p): field(c, t, p, "\\_/"); cow(c, 36, 19); una(c, F, 20, 19, "smile"); c.put(29, 16, "@>-,-'--")
    F.music("moon"); G = ("cow", 39, 13); F.cue("harp"); F.shot(gift, 10, 4); F.say(gift, G, "For you. It is made of eight characters.", snd="v_cow", at=(34, 6)); F.say(gift, ("una", 20, 12), "You can talk!"); F.say(gift, G, "Only in the important parts.", snd="v_cow", at=(34, 6))
    F.music("myst"); F.cue("ufo")
    def ufo(c, t, y, lift=0, beam=False):
        field(c, t, 0, "-O-")
        if beam:
            for j in range(6, 19): w = 4 + (j - 6) // 2; [c.put(45 + i, j, ":" if (i + j + t) % 3 else "'") for i in range(-w, w + 1)]
        if lift < 14: cow(c, 36, 19 - lift, "OO" if beam else "oo", "__" if beam else None)
        saucer(c, 45, y); una(c, F, 16, 19, "shock" if beam else "stand")
    F.shot(lambda c, t, p: ufo(c, t, -6 + int(7 * p)), 20, 3); F.cue("beam"); F.shot(lambda c, t, p: ufo(c, t, 1, 0, True), 10, 3)
    F.say(lambda c, t, p: ufo(c, t, 1, 2, True), ("cow", 38, 11), "Moo?", snd="moo", at=(20, 6), hold=16)
    F.cue("teleport"); F.shot(lambda c, t, p: ufo(c, t, 1, 2 + int(12 * p), True), 22, 3); F.cue("zap"); F.shot(lambda c, t, p: ufo(c, t, 1 - int(9 * p), 20), 12, 2)
    F.music(""); F.cue("cowbell"); F.shot(lambda c, t, p: (field(c, t, p, "-_-"), una(c, F, 16, 19), c.put(44, 18, "(_)")), 12, 4)
    F.card("The herd was now smaller by one. The sky was larger by one."); F.iris(lambda c, t, p: (field(c, t, p, "-_-"), una(c, F, 16, 19)), 16, 15, False)

# ---------------------------------------------------------------- cyclops
def cyclops():
    F.reel("cyclops"); F.music("king")
    F.card("Chapter 0||The Giant with One Eye and No Null Check.")
    G = art(r"""
        .-~~~~~~~-.
      .'   _____   '.
     /   .'     '.   \
    |   |   %s |   |
    |    '._____.'    |
    |        ^        |
     \    %s    /
   .-''.             .''-.
  /     '-._______.-'     \
 |   |      `. .`      |   |
 |   |    BLOCKED BY   |   |
 |   |    A SHEEP      |   |""")
    def cav(c, t, p, shut=False, sheep=0):
        for x in range(W): h = 2 + int(2 * math.sin(x * .3) + 1.5 * math.sin(x * .83)); [c.put(x, y, "#") for y in range(max(0, h))]
        e = "-----" if shut else ["(o)  ", " (o) ", "  (o)", " (o) "][t // 7 % 4]; m = "WWWWWWW" if F.talk == "cyc" and t % 2 else "-------"
        c.art(44, 8, [l % e if y == 3 else l % (" " + m) if y == 6 else l for y, l in enumerate(G)]); ground(c, 20, "_._,")
        for i in range(sheep): x = 40 - (i * 12 + t) % 60; c.art(x, 17, ["  .-~-~.", "@(      )", "  || ||"]) 
    s = lambda c, t, p: (cav(c, t, p), una(c, F, 24, 20, "stand", 1, True)); C, U = ("cyc", 58, 7), ("una", 24, 13)
    F.cue("roar"); F.iris(s, 56, 11); F.shot(s, 14, 4)
    F.say(s, C, "WHO ENTERS MY CAVE?", "shout", "deep", at=(20, 2)); F.say(s, U, "My name is NULL.", at=(4, 6)); F.say(s, C, "That is an odd name. Is it short for something?", snd="deep", at=(20, 2)); F.say(s, U, "It is short for nothing.", at=(4, 6))
    F.card("He was a gentle host apart from the eating of guests."); F.say(s, C, "I shall eat you last, NULL. Look into my eye.", snd="deep", at=(20, 2)); F.cue("blip")
    F.say(s, U, "Is that a lens cap?", "think", "ding", at=(4, 6)); F.cue("pop")
    k = lambda c, t, p: (cav(c, t, p, True), una(c, F, 38, 20, "up")); F.shot(k, 12, 3); F.music("chase")
    F.say(k, C, "HELP! I CANNOT SEE!", "shout", "deep", at=(20, 2)); F.card("The other giants came running.", snd="crumble"); F.say(k, ("off", 78, 4), "WHO DID THIS?", "shout", "deep", at=(60, 0), hold=24)
    F.say(k, C, "NULL did this!", "shout", "deep", at=(20, 2)); F.say(k, ("off", 78, 4), "?NULL REFERENCE. Go back to bed.", snd="robo", at=(48, 0), width=18)
    F.true("NULL is not equal to NULL. It is not different from it either.")
    F.card("She left the way heroes have always left: under a sheep."); F.shot(lambda c, t, p: (cav(c, t, p, True, 4), c.put(40 - (12 + t) % 60 + 3, 19, "@o_o")), 56, 2)
    F.card("At the door she took the lens cap off again. It seemed only fair."); F.iris(lambda c, t, p: cav(c, t, p, False, 3), 56, 11, False)

# ---------------------------------------------------------------- monkeys
def monkeys():
    F.reel("monkeys"); F.music("chase")
    F.card("Chapter 0||The Typing Pool.")
    F.card("A million monkeys, a million keyboards, and one very tired supervisor.")
    J = "TO BE OR NOT TO BEE; IT WAS THE BEST OF THYMES; CALL ME, ISHMAEL; asdfghjkl; ONCE UPON A TIM; BANANA; E = MC HAMMOCK; ALL HAPPY FAMILIES ARE BANANA; "
    def pool(c, t, p, stop=False):
        for r in range(3):
            for i in range(7 - r):
                x, y = 2 + i * 12 + r * 5, 2 + r * 6; a = 0 if stop else (t + i * 3 + r) % 4
                c.art(x, y, ["  .\"\".", " @(oo)@" if a else " @(--)@", "  (__)", [" /|  |\\", " \\|  |/", " /|  |/", " \\|  |\\"][a]]); c.put(x + 1, y + 4, "[:::::]")
                if not stop: q = (t * 2 + i * 17 + r * 29) % len(J); c.put(x + 8, y + 1 - a % 2, J[q:q + 3])
        ground(c, 21, "_")
    F.cue("typew"); F.shot(pool, 25, 2); F.cue("typew"); F.shot(pool, 25, 2); F.cue("denied")
    s = lambda c, t, p: (pool(c, t, p), c.art(56, 15, ["      ", "       ", "       ", "       ", "       ", "       "], True), una(c, F, 72, 21, "stand", -1, True), folk(c, 60, 21, talk("sup", "=_=", "=O="), "|T|", "___")); S, U = ("sup", 60, 16), ("una", 72, 14)
    F.say(s, S, "They have written every book there is. Some twice.", snd="lblip", at=(36, 10)); F.say(s, U, "Then somewhere here is a closing bracket!", at=(46, 8))
    F.music(""); st = lambda c, t, p: (pool(c, t, p, True), una(c, F, 72, 21, "stand", -1, True), folk(c, 60, 21, talk("sup", "=_=", "=O="), "|T|", "___")); F.cue("skid"); F.shot(st, 14, 4)
    F.say(st, S, "We do not talk about that key.", snd="lblip", at=(36, 10)); F.music("dirge")
    def key(c, t, p):
        rows = ["1234567890", "QWERTYUIOP", "ASDFGHJKL;", "ZXCVBNM,.("]
        for j, r in enumerate(rows):
            for i, ch in enumerate(r): x, y = 9 + i * 6 + j * 2, 2 + j * 4; c.art(x, y, [".---.", f"| {ch} |", "'---'"])
        c.art(11 + 60 - 2, 14, [".   .", "     ", "'   '"]) if t % 6 < 3 else None; c.mid(20, "KEY 41: MISSING SINCE THE FIRST SENTENCE")
    F.cue("glint"); F.shot(key, 34, 4)
    F.card("Every story in the building had been started. Not one of the asides had been finished."); F.music("moon")
    F.true("Almost every number contains every book ever written. Including this one. With the ending.")
    F.say(st, S, "They are not bad writers. They only never get to go home.", snd="lblip", at=(34, 10)); F.say(st, U, "When I close it, you will all hear a bell.", at=(46, 8)); F.cue("bigbell")
    F.shot(st, 14, 4); F.say(st, ("mk", 6, 14), "Ook?", snd="lblip", at=(1, 9), hold=20); F.say(st, U, "I promise.", hold=26); F.iris(st, 66, 17, False)

# ---------------------------------------------------------------- orpheus
def orpheus():
    F.reel("orpheus"); F.music("moon")
    F.card("Chapter 0||The Musician Who Must Not Look Back.")
    def stairs(c, t, sh):
        for y in range(H):
            x = 72 - y * 4 + (sh % 4); c.put(x, y, "____|" if sh % 2 == 0 else "___|"); c.put(x + 5, y, "`" * 80)
        for i in range(5): c.put((i * 19 + 5) % 34, (i * 5 + t // 6) % 14, "(.)")
    def orph(c, x, y, back=False): c.art(x - 3, y - 5, ["  ,,,", " (" + ("- -" if not back else "o o") + ")", " /|\\__,", "  | )#)", "  /\\ '"])
    def eury(c, x, y): c.art(x - 3, y - 5, ["  .~~.", " ( ..)", "  )~(", " /~~~\\", " ~ ~ ~"] if F.t % 4 < 2 else ["  .~~.", " ( ..)", "  )~(", " /~~~\\", "  ~ ~ "])
    def climb(c, t, p, u=True): stairs(c, t, t); orph(c, 50, 7); eury(c, 32, 12); una(c, F, 16, 16, "walk", 1, True) if u else None
    F.iris(climb, 50, 5); F.cue("steps"); F.shot(climb, 50, 3); O, E, U = ("orph", 50, 1), ("eur", 32, 6), ("una", 16, 9)
    F.say(climb, O, "Is she behind me? I am not allowed to check.", snd="lblip", at=(12, 0)); F.say(climb, E, "I am right here, dear.", snd="blip", at=(4, 2)); F.say(climb, O, "That is just what an echo would say.", snd="lblip", at=(12, 0))
    F.card("Rule 1: he may lead her out of the underworld.|Rule 2: if he looks back, she is gone.|Rule 3: no refunds."); F.say(climb, U, "Who wrote rule two?", at=(1, 4)); F.say(climb, E, "Somebody who likes sad songs.", at=(4, 1))
    F.shot(climb, 26, 3); F.say(climb, U, "He may not look BACK. Has anyone tried changing the order?", "think", "ding", at=(1, 2)); F.music("waltz"); F.cue("spring")
    def swap(c, t, p): stairs(c, t, 0); q = math.sin(p * math.pi); eury(c, 32 + int(18 * p), 12 - int(5 * p) - int(3 * q)); orph(c, 50 - int(18 * p), 7 + int(5 * p), True); una(c, F, 16, 16, "smile", 1, True)
    F.shot(swap, 26, 3); done = lambda c, t, p: swap(c, t, 1)
    F.say(done, ("orph", 32, 6), "Oh. There you are.", snd="lblip", at=(8, 2)); F.say(done, ("eur", 50, 1), "You may look as much as you like.", at=(18, 0)); F.cue("heart"); F.shot(lambda c, t, p: (done(c, t, p), [c.put(38 + k * 3 + t % 2, 8 - (t // 2 + k) % 6, "<3") for k in range(3)]), 26, 3)
    F.card("It ruined several operas. Nobody involved minded."); F.iris(done, 42, 8, False)

# ---------------------------------------------------------------- maze
MAP = ["#############", "#   #     # #", "# # # ### # #", "# #   #   # #", "# ##### ### #", "#     #     #", "##### ##### #", "#   #   #   #", "# # ### # ###", "# #     #   #", "# ######### #", "#           #", "#############"]
def view(c, x, y, a, t):
    for i in range(W):
        b = a + math.atan((i - 39.5) / 48); dx, dy = math.cos(b), math.sin(b); d = 0.0; px, py = int(x), int(y)
        tx = ((px + (dx > 0)) - x) / dx if dx else 1e9; ty = ((py + (dy > 0)) - y) / dy if dy else 1e9
        for _ in range(40):
            if tx < ty: d, side = tx, 0; px += 1 if dx > 0 else -1; tx += abs(1 / dx)
            else: d, side = ty, 1; py += 1 if dy > 0 else -1; ty += abs(1 / dy)
            if MAP[py][px] == "#": break
        z = max(.12, d * math.cos(b - a)); h = min(12, int(9.5 / z)); u = (y + d * dy if side == 0 else x + d * dx) % 1
        ch = "." if z > 6 else ":" if z > 4 else "-" if z > 2.7 else "=" if z > 1.6 else "%"
        if side: ch = {".": " ", ":": ".", "-": ":", "=": "-", "%": "="}[ch]
        for j in range(12 - h, 12 + h): c.r[j][i] = "|" if (u < .03 or u > .97) else ch
        if h < 12: c.r[12 - h][i] = "_"; c.r[11 + h][i] = "_"
def maze():
    F.reel("maze"); F.music("king")
    F.card("Chapter 0||The Labyrinth, in three whole dimensions."); F.card("Una had brought thread. The labyrinth had brought better graphics."); F.true("In a maze without islands, keep one hand on the wall and you will get out. It does not say when.")
    path = [(1, 1), (1, 5), (5, 5), (5, 7), (7, 7), (7, 9), (3, 9), (3, 7), (1, 7), (1, 11), (11, 11), (11, 9), (9, 9), (9, 7), (11, 7), (11, 3)]
    a = math.pi / 2; pos = (1.5, 1.5); say = {3: "LEFT, SHE THOUGHT", 6: "LEFT AGAIN", 8: "A DIFFERENT LEFT", 10: "THIS WALL LOOKS FAMILIAR", 13: "THEY ALL LOOK FAMILIAR"}
    for n, (gx, gy) in enumerate(path[1:], 1):
        gx, gy = gx + .5, gy + .5; w = math.atan2(gy - pos[1], gx - pos[0]); da = (w - a + math.pi) % (2 * math.pi) - math.pi
        if abs(da) > .1:
            for k in range(1, 7): c = Canvas(); view(c, *pos, a + da * k / 6, F.t); F.show(c, 2)
        a = w; L = math.hypot(gx - pos[0], gy - pos[1]); st = max(2, int(L * 3)); F.cue("steps" if n % 4 else "screech")
        for k in range(1, st + 1):
            c = Canvas(); view(c, pos[0] + (gx - pos[0]) * k / st, pos[1] + (gy - pos[1]) * k / st, a, F.t)
            if n in say: c.mid(21, "( " + say[n] + " )")
            F.show(c, 2)
        pos = (gx, gy)
    F.cue("roar"); F.music("dirge")
    MINO = art(r"""
   __                 __
  /  \_             _/  \
  \_   \___-----___/   _/
    \__  _       _  __/
      | (o)     (o) |
       \    ___    /
        \  (o o)  /
         | '-%s-' |
      .--'-._____.-'--.
     /    \  \_/  /    \
    |   |  \_____/  |   |""")
    def mino(c, t, p, near=1.0):
        for y in range(H): c.put(0, y, ":" * max(0, 14 - y // 3)); c.put(W - max(0, 14 - y // 3), y, ":" * 14)
        c.art(27, 6 + int(10 * (1 - near)), [l % ("O" if F.talk == "mino" and t % 2 else "-") if "%s" in l else l for l in MINO]); ground(c, 20, "_-"); una(c, F, 17, 21, "stand", 1, True)
    F.shot(lambda c, t, p: mino(c, t, p, p), 20, 2); s = lambda c, t, p: mino(c, t, p); M, U = ("mino", 39, 6), ("una", 17, 14)
    F.say(s, M, "Excuse me. Do you know the way out?", snd="deep", at=(26, 0)); F.say(s, U, "Are you not the monster?", at=(1, 6)); F.say(s, M, "I came to fix the lights. That was four thousand years ago.", snd="deep", at=(26, 0))
    F.say(s, U, "Here. Hold this thread.", at=(1, 6)); F.cue("harp"); F.music("waltz")
    F.shot(lambda c, t, p: (s(c, t, p), c.put(21, 18, ("~-" * 20)[:int(16 * p)])), 20, 3); F.say(s, M, "Is that all it was? String?", snd="deep", at=(26, 0)); F.say(s, U, "String, and someone at the other end.", at=(1, 5)); F.iris(s, 38, 11, False)

# ---------------------------------------------------------------- icarus
def flight():
    F.reel("flight"); F.music("waltz")
    F.card("Chapter 0||A Short Flight with Safety Instructions.")
    cl = [(R.randrange(110), R.randrange(1, 19), R.choice((1, 2, 3))) for _ in range(11)]
    def sky(c, t, p, ux=36, uy=11, melt=0):
        for x, y, v in cl: X = (x - t * v // 2) % 110 - 16; c.art(X, y, [["  .--.", " (    )--.", "(_________)"], [" .-~-.", "(_____)"], ["~~  ~~~"]][3 - v])
        sun(c, 62, 0, t, "-_-" if not melt else "o_o"); wave(c, t, 21)
        w = [["\\\\\\\\\\      /////", "  \\\\\\\\\\  /////"], ["", "=====\\\\  //====="], ["  /////  \\\\\\\\\\", "/////      \\\\\\\\\\"]][t // 3 % 3]; c.art(ux - 8, uy - 3, w); c.art(ux - 4, uy - 2, ["  _A_", " /___\\", "@( o-o)==", "  \\#:#\\_", "    ~ ~"])
        [c.put(ux - 9 + (k * 7) % 19, uy + 2 + (t + k * 2) % 7, "`'.,"[k % 4]) for k in range(melt)]
    F.card("The inventor Daedalus fitted her with wings of feathers, wax and optimism."); F.cue("gust"); F.shot(lambda c, t, p: sky(c, t, p, 20 + int(16 * p), 20 - int(9 * p)), 50, 2)
    for l, s2 in (("In the event of landing on water, you have done it wrong.", "ding"), ("The exits are here, here, and in every other direction.", "chime"), ("Do not fly too low. The sea is wet.|Do not fly too high. The sun is up there, and it is stuck.", "ding")):
        F.card(l, snd=s2); F.shot(sky, 24, 2)
    F.say(sky, ("una", 36, 7), "Three hundred years up there. Nobody has asked how it feels.", "think", "ding", at=(4, 0)); F.music("hero"); F.cue("powerup")
    F.shot(lambda c, t, p: sky(c, t, p, 36 + int(12 * p), 11 - int(3 * p), int(8 * p)), 40, 2); hi = lambda c, t, p: sky(c, t, p, 46, 10, 9)
    F.say(hi, ("una", 46, 6), "Are you all right?", at=(22, 1)); F.say(hi, ("sun", 61, 5), "My arms are SO tired.", snd="deep", at=(34, 0)); F.say(hi, ("una", 46, 6), "I am working on it. Hold on.", at=(16, 1)); F.say(hi, ("sun", 61, 5), "People only ever squint at me.", snd="deep", at=(30, 0))
    F.cue("fall"); F.music(""); F.shot(lambda c, t, p: sky(c, t * 2, p, 46 - int(12 * p), 10 + int(11 * p * p), 12), 34, 2); F.cue("splash")
    F.shot(lambda c, t, p: (wave(c, t, 17), [c.put(34 + (k - 10) * 1.6 * p * 1.5, 17 - (12 - abs(k - 10)) * math.sin(p * 3.1), "'") for k in range(21)]), 20, 2)
    F.card("She had done it wrong. But the sun was smiling a little, and that had not happened since the second line of the story."); F.shot(lambda c, t, p: (sun(c, 36, 2, t, "\\_/"), wave(c, t, 17), c.art(38, 14, ["  _A_", " /___\\", "@( o-o)"])), 26, 4)

# ---------------------------------------------------------------- the creature
def creature():
    F.reel("creature"); F.music("dirge")
    F.card("Chapter 0||The Creature from Spare Parts."); 
    def lab(c, t, p, up=0, flash=False):
        for x in (4, 66): c.art(x, 5, ["  (O)", " __|__", " |===|", " |===|", " |===|", " |===|", " |===|", " |===|", " |===|", " |===|", " |===|", "_|===|_"])
        if t % 3 == 0 or flash:
            r = random.Random(t); x = 7
            y = 5
            while x < 68: y = max(1, min(8, y + r.choice((-1, 0, 1)))); c.put(x, y, r.choice(["_/", "\\_", "--", "/\\"])); x += 2
        ground(c, 17, "="); c.put(24, 16, "[" + "=" * 32 + "]") if not up else None
        folk(c, 17, 17, talk("doc", "@_@", "@O@"), "|:|", "$$$"); una(c, F, 74 if not up else 62, 17, "stand", -1)
        if not up: c.art(28, 13, ["  ____   _________", " |>_<|__|8502| Z80|=====", " |____|_|____|____|====="])
        else: m = talk("cre", "-", "o"); c.art(33, 5, ["  .______.", "  | >  < |", f"  |  __{m} |", "  '-.__.-'", " .---++---.", "/|8502|Z80|\\", "||____|___||", "O|  128K  |O", " |__|~~|__|", "   ||  ||", "   ||  ||", "  [__][__]"])
    s = lambda c, t, p: lab(c, t, p); F.iris(s, 40, 13); F.cue("thunder"); F.shot(s, 26, 2)
    F.say(s, ("doc", 17, 12), "Two brains, three modes, and a keypad nobody asked for!", snd="lblip", at=(4, 1)); F.say(s, ("una", 74, 10), "What is it for?", at=(56, 4)); F.say(s, ("doc", 17, 12), "FOR?", "shout", "deep"); F.card("The doctor had not considered this."); F.cue("thunder")
    for k in range(16): F.cue("laser") if k in (6, 11) else None; c = Canvas(); lab(c, F.t, 0, 0, True); [c.put(R.randrange(W), R.randrange(17), "*") for _ in range(60 if k % 3 == 0 else 8)]; F.show(c, 2)
    F.cue("spawn"); u = lambda c, t, p: lab(c, t, p, 1); F.shot(u, 16, 3); F.music("moon"); C = ("cre", 38, 4)
    F.say(u, C, "I have a question.", snd="robo", at=(26, 0)); F.say(u, ("doc", 17, 12), "It wants to destroy us!", "shout", "deep", at=(1, 7)); F.say(u, C, "What am I called?", snd="robo", at=(26, 0)); F.shot(u, 14, 4)
    F.card("In all the excitement nobody had written that down."); F.say(u, ("una", 62, 10), "What would you like to be called?", at=(48, 1)); F.shot(u, 16, 4)
    F.say(u, C, "README.", snd="robo", at=(30, 0)); F.say(u, ("una", 62, 10), "That is a very good name. People will ignore you, and then be sorry.", at=(46, 0)); F.cue("fanfare"); F.music("ode")
    F.shot(lambda c, t, p: (u(c, t, p), c.put(35, 12, "|README|"), [c.put(R.randrange(20, 60), R.randrange(1, 5), "+*.o"[k % 4]) for k in range(9)]), 34, 3)
    def brain(c, t, p): u(c, t, p); c.put(35, 12, " A>" + ("_" if t % 4 < 2 else " ") + "    ", True); c.put(40, 10, "Z80" if t % 4 < 2 else "   ", True)
    F.music("myst"); F.cue("keys", "robot"); F.shot(brain, 14, 4); F.say(brain, ("una", 62, 10), "What is that?", at=(50, 4))
    F.say(brain, C, "My other brain. It woke up.", snd="robo", at=(26, 0)); F.say(brain, C, "It is always awake before me. Then it hands me the machine.", snd="robo", at=(24, 0)); F.say(brain, ("una", 62, 10), "What does it say?", at=(50, 4)); F.say(brain, C, "A>", snd="question", at=(33, 1), hold=30)
    F.card("A>DIR|A: C128CPM  22|A>WHO WROTE THIS|SOMEBODY IS STILL AWAKE.", kind="err", snd="modem"); F.card("Nobody spoke of it again."); F.music("ode")
    F.card("README and the doctor opened a small repair shop. It fixes toasters, and the occasional doctor."); F.iris(u, 38, 9, False)

# ---------------------------------------------------------------- fates + intermission
def fates():
    F.reel("fates"); F.music("sleep")
    F.card("Chapter 0||Three Sisters and a Very Long Scarf.")
    def room(c, t, p, cut=False):
        for i, (x, n) in enumerate(((14, "SPIN"), (38, "KNIT"), (62, "SNIP"))):
            c.art(x, 7, ["   _@_", "  (" + talk("f%d" % i, "-.-", "-o-") + ")", " /{#}\\", " |{#}|", " /___\\"]); c.put(x + 1, 13, "[" + n + "]")
        c.put(8 + t % 2, 9, "(@)"); c.put(44 + t % 2, 10, "X" if t % 2 else "x"); c.put(68, 10, "8<" if cut or t % 9 else "8-")
        for y in range(15, 20): c.put(0, y, "".join("#" if (i + t // 3) // 6 % 2 == (y // 2) % 2 else "=" for i in range(W)))
        ground(c, 20, "'")
    s = lambda c, t, p: room(c, t, p); F.iris(s, 40, 9); F.cue("snip"); F.shot(s, 13, 3); F.cue("snip"); F.shot(s, 13, 3)
    F.say(s, ("f0", 17, 6), "I spin the thread of every life.", snd="lblip"); F.say(s, ("f1", 41, 6), "I knit it into the story.", snd="lblip"); F.say(s, ("f2", 65, 6), "I have not had any work in three hundred years.", snd="lblip")
    F.card("Because nothing could end, the scarf had reached the sea."); F.card("And on it, in wool, was everything so far."); F.music("hero")
    icons = [["  _A_", " /___\\", "@( o-o)"], ["   |", " --+--", "   |"], ["\\ | /", " (o)", "/ | \\"], ["(_)(_)", " |o o|", " |vvv|"], [" /\\", "/__\\", " ||"], ["  ___", " /o  \\_/", " \\___/ \\"], [" .---.", "( o o )", " '|||'"], ["  /\\/\\", " ( ZZ )", "  }}}}"], [" @ @ @", " | | |", " V V V"], ["[1][2]", "[3][4]", "[5][6]"], ["  __  ", " /o \\  ", "<___/~~"], [" (o)", "  ^", " ???"]]
    def scarf(c, t, p):
        sh = int(p * (len(icons) * 16 - 40)); 
        for y in (4, 16): c.put(0, y, ("<>" * 60)[sh % 2:][:W])
        for y in range(5, 16): c.put(0, y, "".join(":" if (x + sh + y * 3) % 7 == 0 else " " for x in range(W)))
        for i, ic in enumerate(icons): c.art(14 + i * 16 - sh, 8, ic); c.put(12 + i * 16 - sh, 5, "/" * 1); c.put(12 + i * 16 - sh, 15, "\\")
        c.put(0, 17, ("|| " * 40)[sh % 3:][:W])
    
    for k in range(5): F.cue(["harp", "clang", "chime", "hatch", "glint"][k]); F.shot(lambda c, t, p: scarf(c, t, (k + p) / 5), 30, 2)
    F.music("sleep")
    F.say(s, ("f2", 65, 6), "The end of it is blank. Bring me something worth finishing, girl.", snd="lblip", at=(44, 0)); F.say(s, ("f0", 17, 6), "But first, a cup of tea.", snd="lblip"); F.iris(s, 65, 9, False)
def intermission():
    F.reel("intermission"); F.music("ode"); T = big("INTERVAL")
    def dance(c, t, p):
        c.art(17, 1, T); n = 6
        for i in range(n):
            x = 8 + i * 12; b = (t // 3 + i) % 2; c.art(x, 11 - b, [" \\|/ " if b else " /|\\ ", ".---.", "(^o^)" if b else "(^_^)", " \\_/ ", " / \\ " if b else " | | "])
        ground(c, 17, "= "); left = int(45 * (1 - p)); c.mid(19, f"PLEASE STRETCH YOUR LEGS, OR COUNT THEM.   {left:02d}"); c.mid(21, "[" + ("#" * int(40 * p)).ljust(40, ".") + "]")
    
    for k in range(8): F.cue(["bounce", "pop", "coin", "cuckoo", "jump", "squeak", "oneup", "clap"][k]); F.shot(lambda c, t, p: dance(c, t, (k + p) / 8), 25, 3)
    F.cue("alarm"); F.card("Thank you. The narrator used the time to look up what happens next. It did not help."); F.true("The next minute of this film has already been read. It is waiting in bank one. It cannot be changed.")

# ---------------------------------------------------------------- moon
def moonwalk():
    F.reel("moon"); F.music("sea")
    F.card("Chapter 0||A Beanstalk, a Baron, and the Other Side of the Sky.")
    def stalk(c, t, p):
        for i in range(8): c.art((i * 23) % 70, (i * 9 + t // 2) % 34 - 6, ["  .--.", "(______)"])
        for y in range(H): x = 40 + 4 * math.sin((y - t) * .35); c.put(x, y, "&#"); c.put(x + (3 if (y - t) % 6 == 0 else -5 if (y - t) % 6 == 3 else 99), y, "<@>" if (y - t) % 6 == 0 else "<@=>")
        una(c, F, 40 + int(4 * math.sin((14 - t) * .35)), 15, "up")
    F.cue("slip"); F.shot(stalk, 45, 2); F.cue("creak"); F.shot(stalk, 45, 2); st = [(R.uniform(-1, 1), R.uniform(-1, 1), R.random()) for _ in range(90)]
    def warp(c, t, p):
        for x, y, z in st:
            z = (z - t * .016) % 1 + .05; c.put(40 + x * 8 / z, 12 + y * 4 / z, "*" if z < .25 else "+" if z < .5 else ".")
        c.art(30, 12 + int(8 * math.sin(t * .1) * .2), ["  _~^~_", " (o_o )__________", "=[BARON]========()>", " '--------------'"])
    F.card("Halfway up she was overtaken by a Baron riding a cannonball."); F.cue("rocket"); F.shot(warp, 50, 2)
    F.say(warp, ("baron", 34, 11), "I once pulled myself out of a swamp by my own hair!", snd="lblip", at=(8, 3)); F.card("FACT CHECK: The Baron is a liar.|FACT CHECK: So is the narrator.|FACT CHECK: Hello, Baron.", kind="err", snd="buzz"); F.shot(warp, 30, 2)
    BIG = [(R.randrange(12, 68), R.randrange(15, 23), R.randrange(2, 5)) for _ in range(9)]
    def surf(c, t, p):
        stars(c, t, 60, 33, 12); q = int(5 * math.sin(t * .02)); c.art(8, 2, [" .-~~~-.", "/ ,_ .  \\", "| (_)  ` |", "\\  .-, _/", " '-~~~-'"]); c.put(9, 7, "( home )")
        for x in range(W): y = 14 + int(((x - 40) / 40) ** 2 * 4); [c.put(x, j, "`") for j in range(y, H)]; c.put(x, y, "_")
        for x, y, r in BIG: c.put(x - r, y + 1, "(" + "_" * (2 * r) + ")")
        una(c, F, 34, 14, "stand", 1, True)
        m = talk("moon", "---", " O "); c.art(50, 5, ["   _.-~~-._", " .'        '.", f"/  (o)  (o)  \\", "|     ||      |", f"\\    {m}    /", " '._      _.'", "    '-~~-'"])
    F.cue("glint"); F.iris(surf, 56, 8); F.shot(surf, 20, 4); M, U = ("moon", 56, 4), ("una", 34, 7)
    F.say(surf, M, "Shh. I am on the night shift. All of it.", snd="deep", at=(34, 0)); F.say(surf, U, "All of it?"); F.say(surf, M, "The sun never sets, so I never rise. I wait behind the hills in my good coat.", snd="deep", at=(30, 0), width=28)
    F.music("moon"); F.say(surf, U, "What would you do with one real night?"); F.shot(surf, 14, 4); F.say(surf, M, "Come up slowly. Let them all say OH.", snd="deep", at=(32, 0)); F.card("She added it to the list. It was becoming quite a list.");
    F.cue("ufo"); F.shot(surf, 6, 4); F.cue("jump"); F.music("ode")
    F.shot(lambda c, t, p: (surf(c, t, p), cow(c, 84 - int(112 * p), 5 + int(13 * (2 * p - 1) ** 2), "^^")), 44, 2); F.cue("moo"); F.shot(surf, 8, 4)
    F.card("The cow jumped over the Moon. It had been a long commute."); F.say(surf, M, "I am falling towards you all the time. I keep missing.", snd="deep", at=(32, 0)); F.say(surf, M, "Every night. Never once a hello.", snd="deep", at=(32, 0)); F.iris(surf, 56, 8, False)

# ---------------------------------------------------------------- space: shaded 3D (solid.py), aliens, cows and cow aliens
def alien(c, x, y, who="alien"):
    """feet on row y"""
    m = "o" if F.talk == who and F.t % 2 else "-"; e = "--" if (F.t + x) % 19 == 0 else "@@"
    c.art(x - 4, y - 5, ["  \\   /" if F.t % 8 < 4 else "  |   |", "  .'-'.", f" ( {e[0]} {e[1]} )", f"  \\ {m} /", "  /|#|\\", "   \" \""])
def moolien(c, x, y, face=1):
    """alien cow, hooves on row y"""
    m = "OO" if F.talk == "moolien" and F.t % 2 else "~~"; a = " o   o" if F.t % 6 < 3 else " *   *"
    fig = [a, "  \\_V_/", " ( ooo )_________", f"  ( {m})  %%   %  |\\", "    '| %   ___  | o", "     ||~~~~WW~~||", "     \"\"        \"\""]
    c.art(x, y - 6, flip([r.ljust(20) for r in fig]) if face < 0 else fig)
def mini(c, x, y): c.art(x, y, ["   .-.", " _(o_o)_", "(*_._._*)" if F.t % 4 < 2 else "(_*_._*_)"])
def space():
    import solid as S
    F.reel("space"); F.music("space"); F.card("Chapter 0||The Moothership.")
    dots = [(R.uniform(-1, 1), R.uniform(-1, 1), R.random()) for _ in range(80)]
    def deep(c, t): stars(c, t // 3, 34, 91, H)
    def base(c, t, p):
        stars(c, t, 44, 33, 11); ground(c, 20, "_"); c.put(6, 22, "(____)      (__)               (______)         (___)")
        saucer(c, 40, 6); c.put(35, 11, "/        \\"); c.put(34, 12, "/          \\"); [c.put(36, y, "|=====|") for y in range(11, 20)]
        alien(c, 27, 19); una(c, F, 8, 19)
    def crew(c, t, p): base(c, t, p); moolien(c, 48, 19)
    F.cue("ufo"); F.iris(base, 40, 9); A, Z, U = ("alien", 27, 13), ("moolien", 53, 12), ("una", 8, 12)
    F.say(base, A, "We came in peace. We left with a cow.", snd="v_alien", at=(8, 1)); F.say(base, U, "Can I have her back?", at=(1, 5)); F.say(base, A, "You must ask our leader.", snd="v_alien", at=(14, 3))
    F.cue("spawn"); F.shot(crew, 12, 4); F.say(crew, Z, "TAKE ME TO YOUR FEEDER.", "shout", "moolow", at=(46, 4)); F.card("They were cows. They had always been cows.", snd="moo")
    F.say(crew, U, "Do you pass the End of the File?", at=(0, 5)); F.say(crew, Z, "Moo. It is on the way to everything.", snd="v_cow", at=(46, 2)); F.card("So Una went to space, sitting between two cows.")
    def fly(c, t, p, sx=36, sy=10):
        for x, y, z in dots:
            z = (z - t * .02) % 1 + .05; c.put(40 + x * 8 / z, 12 + y * 4 / z, "@" if z < .15 else "*" if z < .28 else "+" if z < .5 else ".")
        mini(c, sx, sy + int(1.5 * math.sin(t * .2)))
    F.cue("warp"); F.shot(fly, 36, 2)
    # home
    def earth(c, t, p, big=0): deep(c, t); S.sphere(c, 40, 12, 3 + 8 * big if big else 11, t * .07, S.world); mini(c, 66 - int(8 * math.sin(t * .03)), 3)
    F.cue("sonar"); F.shot(lambda c, t, p: earth(c, t, p, .05 + .95 * p), 26, 2); F.shot(earth, 44, 2)
    F.say(earth, ("una", 66, 3), "Everybody I know is on that.", at=(0, 0)); F.say(earth, ("alien", 66, 4), "We counted. One is missing.", snd="v_alien", at=(0, 0)); F.shot(earth, 12, 2)
    # brackets
    F.card("They passed a planet that had kept its brackets."); F.cue("harp")
    def rings(c, t, p, y=12): deep(c, t); S.ringed(c, 40, y, 6.4, t * .06, .3 + .1 * math.sin(t * .025)); mini(c, 4 + (t // 2) % 60, 1)
    F.shot(rings, 60, 2); F.say(rings, ("moolien", 12, 3), "Very well formed.", snd="v_cow", at=(2, 18)); F.shot(rings, 10, 2)
    # station
    F.card("SPACE STATION ZERO|Docking: yes. Milk: yes. Sugar: glazed.", kind="err", snd="robo"); F.cue("engine")
    def station(c, t, p):
        deep(c, t); S.cloud(c, 40, 12, 7.2, S.TORUS, .9 + t * .07, t * .035); cow(c, 2, 7 + int(1.5 * math.sin(t * .15)), "^^"); moolien(c, 60, 22 + int(1.5 * math.sin(t * .15 + 2)), -1)
    F.shot(station, 64, 2); F.cue("moo"); F.shot(station, 20, 2); F.say(station, ("cow", 6, 7), "Moo.", snd="moolow", at=(1, 10), hold=14); F.say(station, ("moolien", 66, 16), "It is the same shape as a cup. And, roughly, a cow.", snd="v_cow", at=(50, 1))
    # the update
    F.card("Something square had been following them since 1985."); F.cue("sonar")
    def update(c, t, p, d=6): deep(c, t); S.cloud(c, 40, 12, d, S.CUBE, .5 + t * .06, .35 + t * .045); mini(c, 5, 10 + int(2 * math.sin(t * .1)))
    F.shot(lambda c, t, p: update(c, t, p, 1.5 + 4.5 * p), 26, 2); F.shot(update, 34, 2); F.say(update, ("una", 9, 10), "What is it?", at=(2, 2)); F.say(update, ("alien", 9, 10), "An update. We never open them.", snd="v_alien", at=(1, 2))
    # rocks
    F.music("chase"); F.card("Then there were rocks.", snd="klaxon")
    for k in range(3):
        F.cue(("gust", "engine", "gust")[k]); y0, sy = (7, 15, 9)[k], (17, 3, 18)[k]
        F.shot(lambda c, t, p: (deep(c, t), S.cloud(c, 96 - int(120 * p), y0, 5.5 + k, S.ROCK, t * .13, t * .09), mini(c, 20, sy)), 26, 2)
    F.cue("phaser")
    F.shot(lambda c, t, p: (deep(c, t), c.put(18, 12, "=" * int(8 + 30 * p)), S.cloud(c, 58, 12, 7, S.ROCK, t * .1, t * .08), mini(c, 9, 11)), 12, 2); F.cue("explode"); bits = [(R.uniform(0, 6.3), R.uniform(.3, 1), R.uniform(0, 6)) for _ in range(9)]
    F.shot(lambda c, t, p: (deep(c, t), [S.cloud(c, 58 + 44 * p * v * math.cos(a), 12 + 16 * p * v * math.sin(a), 2.2, S.ROCK[::11], t * .3 + s, t * .2) for a, v, s in bits], mini(c, 9, 11)), 22, 2)
    F.say(lambda c, t, p: (deep(c, t), alien(c, 24, 18), moolien(c, 42, 18)), ("alien", 24, 12), "Which one of you has thumbs?", snd="v_alien"); F.card("Nobody would say who had pressed the button.")
    # the hole
    F.music("space"); F.card("And at the bottom of the sky there was a hole."); F.cue("thunder")
    def pit(c, t, p, x=8, y=3): deep(c, t); S.hole(c, 40, 13, 5, t); mini(c, x, y) if x is not None else None
    F.shot(pit, 50, 2); F.say(pit, ("una", 12, 3), "What falls in there?", at=(20, 0)); F.say(pit, ("alien", 12, 3), "Everything. Also socks.", snd="v_alien", at=(20, 0)); F.say(pit, ("alien", 12, 3), "The bigger the hole, the gentler the edge.", snd="v_alien", at=(20, 0))
    F.cue("moored"); F.say(lambda c, t, p: (pit(c, t, p, 14, 5)), ("cow", 18, 5), "M o  o   o    o", snd="moored", at=(28, 0), hold=24, width=30); F.card("It was pulling the moo out of her.")
    F.say(lambda c, t, p: pit(c, t, p, 20, 6), ("una", 24, 6), "Give it the update!", "shout", "deep", at=(34, 0)); F.cue("jump")
    F.shot(lambda c, t, p: (pit(c, t, p, 6, 3), S.cloud(c, 14 + 26 * p, 5 + 8 * p, 2.6 * (1 - p) + .3, S.CUBE, t * .3, t * .2)), 26, 2); F.cue("gong"); F.shot(pit, 8, 3)
    F.card("INSTALLING THE UNIVERSE 1 OF 1|DO NOT TURN OFF THE HOLE|RESTART NOW? [Y/Y]", kind="err", snd="modem"); F.cue("warpout")
    F.shot(lambda c, t, p: (deep(c, t), S.hole(c, 40, 13, max(.4, 5 * (1 - p)), t * 2), mini(c, 6, 3)), 20, 2); F.cue("fanfare"); F.shot(lambda c, t, p: (deep(c, t), mini(c, 6 + int(66 * p), 3 + int(8 * p))), 22, 2)
    F.say(crew, Z, "You think like a cow.", snd="v_cow", at=(46, 3)); F.say(crew, U, "Thank you.", at=(2, 6)); F.card("Past the last star was a door. Behind it was a space that was not outer.")

# ---------------------------------------------------------------- six more: submarine, chess machine, flat land, butterfly, dragon flight, time machine
def submarine():
    import solid as S
    F.reel("submarine"); F.music("sea"); F.card("Chapter 0||Twenty Thousand Blocks Under the Sea.")
    weed = [(R.randrange(W), R.randrange(3, 8)) for _ in range(16)]; bub = [(R.randrange(W), R.randrange(24)) for _ in range(12)]
    def water(c, t, floor=True):
        for x, y in bub: c.put(x + int(1.5 * math.sin(t * .2 + y)), (y - t // 2) % 26 - 1, "o" if x % 3 else ".")
        if not floor: return
        for x in range(W): c.put(x, 22 + int(1.2 * math.sin(x * .13)), "_")
        for x, h in weed: [c.put(x + int(1.4 * math.sin(t * .15 + k * .6 + x)), 22 - k, "(" if (k + t // 4) % 2 else ")") for k in range(h)]
    def school(c, t, y, face=1):
        for i in range(7): x = (t * 2 * face + i * 9 + (i % 3) * 4) % 110 - 15; c.put(x, y + i % 3, "><>" if face > 0 else "<><")
    def sub(c, t, p, x=40, y=11, s=9, a=None): water(c, t); school(c, t, 3); S.cloud(c, x, y + math.sin(t * .1), s, S.yaw(S.HULL, .5 * math.sin(t * .04) if a is None else a), .12, .03 * math.sin(t * .1))
    F.cue("sonar"); F.shot(lambda c, t, p: sub(c, t, p, -28 + int(68 * p), 11, 8, .1), 40, 2); F.cue("bubble"); F.shot(sub, 40, 2)
    F.card("She was picked up by a captain who had given up on land, people, and most punctuation.")
    def cabin(c, t, p):
        c.put(0, 21, "_" * W); c.art(24, 2, ["      .-----------------.", "   .-'                   '-.", "  /                         \\", " |                           |", " |                           |", " |                           |", "  \\                         /", "   '-.                   .-'", "      '-----------------'"])
        x = 58 - t % 60; [c.put(28 + q, 5 + i, ch) for i, l in enumerate(["  _.-'''-.", "<o         >=<", "  '-.___.-'"]) for q, ch in ((x - 28 + k, ch) for k, ch in enumerate(l)) if -1 < q < 21 and ch != " "]
        una(c, F, 12, 21); m = "O" if F.talk == "nem" and t % 2 else "="; c.art(58, 14, ["   _____", "  [__*__]", "  ( o_o )", f"  /#{m}{m}{m}#\\", " / |:::| \\", "   |:::|", "   |   |"])
        c.art(34, 15, [" _||_||_||_||_", "|  ORGAN  o o |", "|_____________|", "  ||       ||"])
    N, U = ("nem", 62, 13), ("una", 12, 14)
    F.iris(cabin, 62, 16); F.say(cabin, N, "Welcome aboard. I am Captain Nobody.", snd="v_old", at=(46, 7)); F.say(cabin, U, "That is what I told the giant.", at=(1, 8)); F.say(cabin, N, "We have all told somebody that.", snd="v_old", at=(46, 7)); F.say(cabin, N, "There are more molecules in a glass of water than glasses of water in the sea.", snd="v_old", at=(46, 6)); F.shot(cabin, 14, 3)
    F.card("Then something put its arms around the ship. All of them.", snd="thunder"); F.music("chase")
    def squid(c, t, p, grip=1):
        water(c, t, False); S.cloud(c, 40, 7, 6, S.HULL, .1, .12 * math.sin(t * .5) * grip)
        for k in range(8):
            for y in range(6, 19): c.put(18 + k * 6 + (40 - 18 - k * 6) * (y - 6) / 20 + 3 * math.sin(y * .5 + t * .25 + k), y, "(" if (y + k) % 2 else ")")
        c.art(27, 16, ["     .-'''''''''''''''-.", "   .'   .--.     .--.   '.", "  /    ( @@ )   ( @@ )    \\" if t % 21 else "  /    ( -- )   ( -- )    \\", " |      '--'     '--'      |", " |          \\___/          |", " |  ~     ~     ~     ~    |", " |                         |", " |                         |"])
    F.cue("creak"); F.shot(squid, 40, 2); F.say(squid, ("squid", 40, 16), "Do you accept cookies?", "shout", "deep", at=(4, 1)); F.say(squid, ("off", 40, 5), "No.", at=(60, 1)); F.say(squid, ("squid", 40, 16), "Manage all 8 preferences?", snd="v_whale", at=(2, 1))
    F.cue("alarm"); F.shot(squid, 16, 2); F.card("It took four hours. One arm was labelled Legitimate Interest.")
    F.music("sea"); F.cue("powerup"); F.shot(lambda c, t, p: sub(c, t, p, 40 + int(30 * p), 11 - int(18 * p), 8, -.3), 30, 2); F.card("He let her off at the next coast. He said to tell everybody Nobody said hello.")

def chess():
    F.reel("chess"); F.music("clock"); F.card("Chapter 0||The Machine That Could Think, and the Person Inside It.")
    P = [[" ", "k", " ", "r"], ["p", " ", "p", " "], [" ", "P", " ", " "], ["R", " ", "K", "Q"]]
    def hall(c, t, p, open_=False):
        for x in (3, 72): c.art(x, 2, [".---.", "| * |", "'---'"] + [" | |"] * 16)
        c.put(0, 21, "=" * W); g = "o" if t % 6 < 3 else "0"; m = "O" if F.talk == "box" and t % 2 else "-"
        c.art(31, 1, ["      .-^-.", "     (#####)", f"     [ {g} {g} ]", f"      \\ {m} /", "   .--'   '--.", "  /  |=====|  \\", " /   |==o==|   \\"])
        c.put(24, 8, "/" + "_" * 28 + "\\"); [c.put(23 - k, 9 + k, "/" + "".join("%%%%" if (k + i) % 2 else "    " for i in range(7))[:28 + 2 * k] + "\\") for k in range(3)]
        for i in range(4): [c.put(26 + i * 7 + (j % 2) * 2, 8 + j, P[j % 4][i]) for j in range(1, 4)]
        c.put(19, 12, "|" + "_" * 38 + "|"); [c.put(19, y, "|" + " " * 38 + "|", True) for y in range(13, 21)]
        if open_: c.art(27, 13, [" .-------------------.", " |     \\ .---. /     |", " |      ( o o )      |" if not (F.talk == "tiny" and t % 2) else " |      ( o O )      |", " |     /| === |\\     |", " | tea [_]  crumbs . |", " '-------------------'"])
        else:
            for i, (x, y, r) in enumerate(((27, 16, 2), (35, 15, 3), (44, 17, 2), (51, 15, 2))): ch = "|/-\\"[(t // 2 * (1 if i % 2 else -1)) % 4]; c.put(x - r, y, "(" + ch * (2 * r - 1) + ")"); c.put(x - r + 1, y - 1, "." + "-" * (2 * r - 3) + "."); c.put(x - r + 1, y + 1, "'" + "-" * (2 * r - 3) + "'")
        una(c, F, 11, 20)
    op = lambda c, t, p: hall(c, t, p, True); B, U, I = ("box", 38, 3), ("una", 11, 13), ("tiny", 38, 14)
    F.cue("tick2"); F.iris(hall, 38, 10); F.say(hall, B, "I AM PURE REASON. YOUR MOVE.", snd="robo", at=(48, 1)); F.say(hall, U, "Pawn forward.", at=(1, 7)); F.cue("chain"); F.shot(hall, 16, 3)
    F.say(hall, B, "MATE IN NINE. I HAVE READ EVERY GAME.", snd="robo", at=(48, 0)); F.say(hall, U, "I can hear someone chewing.", at=(0, 7)); F.music(""); F.shot(hall, 10, 4)
    F.cue("creak"); F.shot(op, 10, 4); F.say(op, I, "It is a very good machine. It only needs one of me.", snd="v_quick", at=(48, 3)); F.say(op, U, "Do they know?", at=(1, 7)); F.say(op, I, "They ask it how it thinks. I write: quickly.", snd="v_quick", at=(48, 3)); F.say(op, I, "There are more games than atoms in all the stars we see. I know eleven.", snd="v_quick", at=(48, 2))
    F.card("FACT CHECK: Such a machine toured Europe from 1770. It had a person in it.|FACT CHECK: This narrator has been searched. Only crumbs were found.", kind="err", snd="modem"); F.music("clock")
    F.say(op, U, "Would you like some turnip?", at=(0, 7)); F.say(op, I, "Oh, yes, please.", snd="v_quick", at=(48, 5)); F.cue("select"); F.shot(op, 14, 3); F.card("The machine lost in nine. It said it had been thinking about lunch.", snd="gameover")

def flat():
    import solid as S
    F.reel("flat"); F.music("ode"); F.card("Chapter 0||The Country Without Up.")
    def poly(c, cx, cy, r, n, a, ch="#"):
        pts = [(cx + 2 * r * math.cos(a + k * math.tau / n), cy + r * math.sin(a + k * math.tau / n)) for k in range(n)]
        for (x, y), (u, v) in zip(pts, pts[1:] + pts[:1]): [c.put(x + (u - x) * q / 24, y + (v - y) * q / 24, ch) for q in range(25)]
    folkz = ((14, 6, 3, 3), (62, 5, 3.4, 4), (22, 17, 3.6, 5), (66, 17, 4, 6), (40, 5, 2.2, 3))
    def plan(c, t, p):
        for i, (x, y, r, n) in enumerate(folkz): poly(c, x + 3 * math.sin(t * .05 + i), y + math.sin(t * .04 + 2 * i), r, n, t * .04 * (1 if i % 2 else -1)); c.put(x + 3 * math.sin(t * .05 + i), y + math.sin(t * .04 + 2 * i), "o")
    me = lambda c: c.put(37, 13, "-A-o-")
    s = lambda c, t, p: (plan(c, t, p), me(c)); T, U = ("tri", 22, 13), ("una", 39, 13)
    F.cue("squeak"); F.shot(lambda c, t, p: (c.put(0, 21, "_" * W), una(c, F, 40, 21) if p < .5 else c.put(30, 20, "_" * int(3 + 14 * (1 - p)))), 24, 3); F.card("Somebody had saved it without the third dimension.")
    F.iris(s, 39, 13); F.say(s, U, "Hello? I cannot find my hat.", at=(30, 15)); F.say(s, T, "What is a hat?", snd="v_quick", at=(4, 11)); F.say(s, U, "It goes on top.", at=(30, 15)); F.say(s, T, "What is on top?", snd="v_quick", at=(4, 11))
    F.card("From their side, everybody looked like this:"); F.cue("sonar"); F.shot(lambda c, t, p: [c.put(6 + i * 15 + 2 * math.sin(t * .1 + i), 12, "-" * int(7 + 3 * math.sin(t * .08 * (i + 1)))) for i in range(5)], 40, 2)
    F.music("myst"); F.card("Then a dot arrived, and grew."); F.cue("ooh")
    def visit(c, t, p, r=None):
        plan(c, t, p); q = r if r is not None else 6 * math.sin(p * math.pi / 2)
        for k in range(120): c.put(40 + 2 * q * math.cos(k * math.tau / 120), 12 + q * math.sin(k * math.tau / 120), "@")
    F.shot(visit, 40, 2); V = lambda c, t, p: visit(c, t, p, 6); F.say(V, ("sph", 40, 12), "I am a sphere. You are seeing a slice of me.", snd="v_moon", at=(27, 9)); F.say(V, T, "It is a circle with opinions.", snd="v_quick", at=(1, 11)); F.say(V, ("sph", 40, 12), "If you had a gut, you would fall in two.", snd="v_moon", at=(27, 9)); F.say(V, T, "I had wondered about that.", snd="v_quick", at=(1, 11)); F.card("The sphere reached down, or perhaps along, and lifted her out.", snd="powerup")
    def above(c, t, p, k=1):
        for y in range(15, 24): z = y - 13; [c.put(x, y, "." if (int((x - 40) / z * 1.6 + 50) + int(40 / z + t * .1)) % 2 else ":") for x in range(W)]
        for i, (x, _, r, n) in enumerate(folkz): c.put(10 + i * 14, 17 + i % 3 * 2, "<==o==>")
        S.sphere(c, 54, 8 - int(3 * (1 - k)), 7, t * .07, lambda a, b: 1 if (int((a + 20) * 2.55) + int((b + 3) * 2.55)) % 2 else .5); una(c, F, 20, 13 + int(6 * (1 - k)), "shock" if k < 1 else "smile")
    F.music("moon"); F.shot(lambda c, t, p: above(c, t, p, p), 26, 2); F.shot(above, 40, 2); F.say(above, ("una", 20, 6), "I can see everything!", at=(5, 0)); F.say(above, ("sph", 48, 8), "Yes. Now imagine what I cannot see.", snd="v_moon", at=(24, 0)); F.shot(above, 16, 2)
    F.card("They both looked up for a while, in a direction there was no word for.")

def butterfly():
    F.reel("butterfly"); F.music("sleep"); F.card("Chapter 0||The Dream of the Cursor.")
    def wings(c, x, y, s, t, ch="*"):
        f = .35 + .65 * abs(math.sin(t * .22))
        for k in range(0, 1500):
            a = k * math.tau * 2 / 1500; r = math.exp(math.sin(a)) - 2 * math.cos(4 * a) + math.sin((2 * a - math.pi) / 24) ** 5
            c.put(round(x + 2 * s * f * r * math.cos(a)), round(y - s * r * math.sin(a)), ch if r > 2 else "+" if r > 1 else ".")
        for q in range(-2, 4): c.put(x, y + q, "#" if q > -2 else "V")
    def asleep(c, t, p): night(c, 20); c.art(26, 14, ["        zZ" if t % 12 < 6 else "       z", "   _A_", "  /___\\_______________", " ( -.- )~~~~~~~~~~~~~~)", " '~~~~~~~~~~~~~~~~~~~~'"])
    F.iris(asleep, 34, 17); F.cue("snore"); F.shot(asleep, 16, 4); F.card("Una slept under a hedge and dreamed she was a butterfly.")
    def meadow(c, t, p, one=True):
        ground(c, 22, "_,__.__"); [c.art((x * 17 - t // 3) % 100 - 10, 17, [" .@.", "@(o)@", " '|'", "  |", " \\|/"]) for x in range(6)]
        if one: wings(c, 40 + 22 * math.sin(t * .06), 10 + 3 * math.sin(t * .13), 2.2, t)
    F.cue("flap"); F.shot(meadow, 30, 2); F.cue("bird"); F.shot(meadow, 30, 2); F.cue("flap"); F.shot(meadow, 24, 2)
    F.card("The butterfly was happy. It landed on a leaf, and dreamed that it was a cursor.")
    def page(c, t, p, words="THE BUTTERFLY DREAMED THAT IT WAS A CURSOR, AND THE CURSOR DREAMED THAT IT WAS A HERO, ASLEEP UNDER A HEDGE"):
        n = int(len(words) * p); ls = textwrap.wrap(words[:n] or " ", 44); [c.put(18, 6 + 2 * i, l) for i, l in enumerate(ls)]; y = 4 + 2 * len(ls) if n else 6; c.put(18 + len(ls[-1]) if n else 18, y, "#" if t % 6 < 4 else " ")
    for k in range(4): F.cue("typew"); F.shot(lambda c, t, p: page(c, t, (k + p) / 4), 16, 3)
    F.shot(lambda c, t, p: page(c, t, 1), 12, 4); F.card("WAKE UP WHICH ONE? [U] [B] [#]", kind="err", snd="question"); F.cue("harp")
    many = [(R.randrange(8, 72), R.randrange(4, 18), R.uniform(.5, 1.3), R.randrange(30)) for _ in range(9)]
    F.shot(lambda c, t, p: (asleep(c, t, p), [wings(c, 34 + (x - 34) * p, 17 + (y - 17) * p, s * min(1, p * 2) + .05, t + o) for x, y, s, o in many]), 44, 2)
    up = lambda c, t, p: (night(c, 20), una(c, F, 30, 20), wings(c, 33, 13, .4, t)); F.say(up, ("una", 30, 13), "I had the strangest dream.", at=(2, 6)); F.say(up, ("moth", 34, 12), "So did I.", snd="v_echo", at=(38, 8)); F.iris(up, 32, 14, False)

def dragonride():
    import solid as S
    F.reel("dragon"); F.music("hero"); F.card("Chapter 0||The Dragon's Afternoon Off.")
    def rider(c, t, y=17, talk_=True):
        w = [["\\\\\\__                 __///", " '\\\\\\\\__           __////'", "    '\\\\\\\\__  _A_ __////'"], ["", "________       _______", "'\\\\\\\\\\\\\\____A____///////'"], ["", "         __ _A_ __", "   __////////'\\\\\\\\\\\\\\\\__"]][(0, 1, 2, 1)[t // 3 % 4]]
        c.art(27, y - 2, w); c.art(35, y + 1, ["  /___\\", " (|:#:|)", " /vvvvv\\", "(_/^ ^\\_)", "   \\V/"])
    def ride(c, t, p, h=5, turn_=1): S.flight(c, 6 * math.sin(t * .03) * turn_, t * .42, h); rider(c, t)
    F.say(lambda c, t, p: (stars(c, t, 30, 8, 10), ground(c, 21, "_"), una(c, F, 16, 20), c.art(40, 8, ["         __        _", "        /  \\__  .-' '.", "  _____/      \\/  /\\   \\", " / o  '-.____    /  \\   |", "<_vVvVv_     '--/    '._|", "   ^^^^  '-.____         \\", "            \\   /-----\\   \\__", "            /_/_\\   /_/_\\   '--~~>"])), ("drag", 42, 11), "I never see the kingdom. Only the door.", snd="roarlet", at=(18, 1))
    F.card("So they put up a sign that said BACK IN FIVE MINUTES."); F.cue("gust"); F.shot(ride, 50, 3); F.cue("roar"); F.shot(ride, 26, 3)
    F.say(ride, ("una", 40, 15), "It goes on forever!", at=(46, 9)); F.card("It did not. It went on for sine of x times sine of z. But nobody had the heart."); F.cue("flap"); F.shot(lambda c, t, p: ride(c, t, p, 5 + 4 * p), 26, 3)
    F.card("They were eleven minutes late. The sign was forgiven.")

def timemachine():
    import solid as S
    F.reel("time"); F.music("clock"); F.card("Chapter 0||The Time Machine, with a Bicycle Saddle.")
    def shed(c, t, p, seat=False):
        c.put(0, 20, "=" * W); c.art(28, 9, ["        .-----.", "      .'  |    '.", "     /    |      \\", "    |     o---    |", "     \\           /", "      '.       .'", "   ___  '-----'", "  [___]=====||====.", "    |   |___||__  |", " ___|___________\\_|__"]); a = t * .5; c.put(38 + 5 * math.cos(a), 12 + 2.4 * math.sin(a), "*")
        folk(c, 62, 20, talk("wells", "o_-", "O_-"), "\"H\"", ".n."); una(c, F, 32 if seat else 12, 16 if seat else 20)
    F.iris(shed, 38, 13); F.say(shed, ("wells", 62, 14), "Forward goes forward. Back goes back. Do not touch Sideways.", snd="v_posh", at=(48, 4)); F.say(shed, ("una", 12, 13), "What does this one do?", at=(1, 5)); F.say(shed, ("wells", 62, 14), "You have never seen me now. Only some nanoseconds ago.", snd="v_posh", at=(48, 4)); F.cue("klaxon"); F.shot(lambda c, t, p: shed(c, t * 3, p, True), 14, 2)
    def fall(y0, y1): return lambda c, t, p: (S.tunnel(c, t), c.mid(11, f"  YEAR {int(y0 + (y1 - y0) * p ** 3):>10}  "), c.mid(10, " " * 19), c.mid(12, " " * 19))
    F.cue("warp"); F.shot(fall(1985, -66000000), 26, 3)
    REX = ["            ____", "          .' o  '--.", "         /    _vVvV_|", "        |    (_____/", "       /   .'  __", " .    /   (___/'_", " \\'-.'         |", "  '._          /", "     '-.  .-. (", "        |/  | |", "       _/  _/ |_"]
    def past(c, t, p):
        for x in range(W): c.put(x, 13 - int(abs(((x + 20) % 50) - 25) * .32), "." if x % 2 else "'")
        ground(c, 20, "_,_v_"); c.art(46, 9, REX); una(c, F, 14, 20, "shock"); c.put(62 - int(40 * p), 2 + int(8 * p), "*" + "=" * 3 + "-" * 5 + ". .")
    F.cue("roar"); F.shot(past, 26, 3); F.say(past, ("rex", 58, 9), "Excuse me, what is that light?", snd="deep", at=(42, 3)); F.say(past, ("una", 14, 13), "...A star. Make a wish.", at=(2, 6)); F.card("He wished to be remembered, and to be smaller, with feathers. Both were approved.", snd="harp")
    F.cue("warp"); F.shot(fall(-66000000, 30000000), 26, 3); F.music("sleep")
    def late(c, t, p):
        S.sphere(c, 48, 13, 11, t * .02, lambda a, b: .5 + .2 * math.sin(3 * a + 4 * b), (-.2, -.1, .97)); [c.put(0, y, "`" * W) for y in range(16, H)]
        for y in range(16, 24): [c.put(x, y, "~" if (x * 3 + y * 7 + t // 4) % (4 + abs(x - 48) // 5) == 0 else "`") for x in range(W)]
        una(c, F, 12, 21); m = "(\\/)" if t % 16 < 8 else "(||)"; c.art(58, 19, [m + "      " + m, "  \\\\_o__o_//", "   (______)", "   /\\/  \\/\\"])
    F.cue("surf"); F.shot(late, 40, 3); F.say(late, ("una", 12, 14), "Is anyone left?", at=(2, 7)); F.say(late, ("crab", 63, 19), "Me. I am waiting for a program to load.", snd="v_slow", at=(46, 3)); F.say(late, ("una", 12, 14), "From tape?", at=(2, 8)); F.say(late, ("crab", 63, 19), "Nearly there.", snd="v_slow", at=(50, 4)); F.shot(late, 16, 3)
    F.cue("warpout"); F.shot(fall(30000000, 1985), 22, 3); F.say(shed, ("wells", 62, 14), "You were gone one second. Did you touch Sideways?", snd="v_posh", at=(48, 4)); F.shot(lambda c, t, p: (shed(c, t, p), una(c, F, 50, 20, face=-1)), 14, 4); F.card("There were now two of her for about a minute. They got on very well.")

# ---------------------------------------------------------------- mirror
def mirror():
    F.reel("mirror"); F.music("myst")
    F.card("Chapter 0||The Duel with Somebody Familiar."); F.card("There shall be a mentor, a monster and yourself, the elder had said. Two down.")
    def frame(c):
        for y in range(1, 20): c.put(39, y, "||")
        c.put(30, 0, "_.-~*~-.__.-~*~-._"); ground(c, 20, "_")
    def pose(t): return ["stand", "up", "stand", "smile", "shock", "up"][t // 14 % 6]
    def two(c, t, p, lag=0): frame(c); una(c, F, 24, 20, pose(t), 1, True); una(c, F, 56, 20, pose(t - lag), -1, True)
    F.shot(two, 60, 2); F.cue("shield"); F.card("She waved. It waved. She bowed. It bowed.|She blinked. It did not."); F.cue("buzz"); F.shot(lambda c, t, p: two(c, t, p, 9), 60, 2)
    U, V = ("una", 24, 13), ("anu", 56, 13)
    def s(c, t, p):
        frame(c); una(c, F, 24, 20, "stand", 1, True); k = F.talk; F.talk = "una" if k == "anu" else None; una(c, F, 56, 20, "stand", -1, True); F.talk = k
    F.say(s, U, "You are late."); F.say(s, V, "You are early. I am you, one chapter from now.", snd="lblip"); F.say(s, U, "Do we win?"); F.say(s, V, "We stop asking that.", snd="lblip"); F.music("chase"); F.cue("glint")
    F.card("Naturally, they fought.")
    for k in range(5):
        F.cue(("clash", "whip", "clang", "clash", "spring")[k])
        def duel(c, t, p):
            frame(c); d = int(7 * abs(math.sin(p * 3.1))); una(c, F, 24 + d, 20, "up" if t % 4 < 2 else "stand", 1, True); una(c, F, 56 - d, 20, "up" if t % 4 < 2 else "stand", -1, True)
            if d > 5: [c.put(40 + math.cos(a) * 9 * p, 15 + math.sin(a) * 4 * p, "*") for a in range(7)]
        F.shot(duel, 14, 2)
    F.card("Every blow was met by exactly the same blow. It was less a duel than a very loud agreement."); F.music("moon")
    F.say(s, U, "I am tired."); F.say(s, V, "I know.", snd="lblip"); F.say(s, V, "When you find it, put the sword down. It is heavier than it looks, and it is not the point.", snd="lblip", width=28)
    F.say(s, U, "What is the point?"); F.say(s, V, "The company.", snd="lblip"); F.cue("glint")
    def melt(c, t, p):
        frame(c); una(c, F, 24, 20, "smile", 1, True); una(c, F, 56, 20, "smile", -1, True); r = random.Random(5)
        for y in range(H):
            for x in range(41, W):
                if r.random() < p: c.r[y][x] = " "
    F.shot(melt, 34, 3); F.card("Then there was only a window, and a road on the other side of it."); F.true("A mirror does not swap left and right. It swaps front and back."); F.iris(lambda c, t, p: (frame(c), una(c, F, 24, 20, "smile", 1, True)), 24, 16, False)
