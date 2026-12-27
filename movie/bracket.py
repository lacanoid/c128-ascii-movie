#!/usr/bin/env python3
"""THE UNCLOSED BRACKET - an original silent movie for the C128, told by an unreliable machine.
usage: bracket.py out.txt"""
import math, random, sys
from stage import *
import chapters as X
F = X.F = Film(); R = random.Random(80)
F.amb = dict(village=(["bird", "bird2"], 40), sword=(["bird2", "breeze"], 60), inn=(["tick2", "creak4"], 50), mills=(["breeze", "bird"], 55), tower=(["clink", "kick"], 22), troll=(["surf", "drip"], 50),
    shadows=(["crackle"], 24), hut=(["owl", "cricket"], 40), race=(["bird"], 60), pasture=(["bird", "cowbell", "breeze"], 60), sea=(["surf", "gull"], 45), cyclops=(["baa", "drip"], 50), sphinx=(["breeze", "cricket"], 50), monkeys=(["keys"], 14),
    fates=(["tick2"], 34), under=(["drip", "chain"], 34), orpheus=(["drip"], 40), maze=(["drip", "chain"], 45), flight=(["gull", "breeze"], 45), king=(["drip"], 50), creature=(["spark", "hum"], 22), moon=(["sonar"], 90),
    latent=(["hum", "sonar"], 60), space=(["sonar", "hum"], 70), submarine=(["sonar", "drip"], 55), chess=(["tick2", "chain"], 30), flat=(["clink"], 60), butterfly=(["cricket", "owl"], 50), dragon=(["breeze"], 50), time=(["tick2"], 26), mirror=(["tick2"], 45), end=(["breeze", "hum"], 70), close=(["cricket"], 80))

# ---------------------------------------------------------------- 0 leader, boot, title
def leader():
    for n in "54321":
        F.cue("tick")
        for k in range(8):
            c = Canvas()
            for a in range(0, 360, 3):
                c.put(40 + 24 * math.cos(math.radians(a)), 11.5 + 10 * math.sin(math.radians(a)), "o")
            c.put(0, 11, "-" * W); [c.put(40, y, "|") for y in range(H)]
            an = math.radians(k * 45 - 90)
            for r in range(1, 20): c.put(40 + r * 1.15 * math.cos(an), 11.5 + r * .48 * math.sin(an), "*")
            c.art(37, 9, [l.replace(" ", "`") for l in big(n, "@")]); F.show(c, 2)
    F.still(1)
def typed(c, rows, y=2):
    for i, l in enumerate(rows): c.put(4, y + i, l)
def boot():
    rows = ["", " ORACLE-80 STORY MACHINE", " 122365 WORDS FREE, SOME OF THEM TRUE", "", "READY."]
    F.music("")
    for k in range(10):
        c = Canvas(); typed(c, rows + (["#"] if k % 2 else [])); F.show(c, 6)
    for line, wait in (("TELL ME A STORY", 14), ("ONCE UPON A TIME THERE WAS A SUN", 16), ("AND IT SET EVERY EVENING", 16),
                       ("(", 30)):
        F.cue("beepbeep") if line == "(" else None
        for k in range(1, len(line) + 1):
            c = Canvas(); typed(c, rows + [line[:k] + "#"]); F.cue("tick"); F.show(c, 2)
        rows.append(line); c = Canvas(); typed(c, rows); F.show(c, wait)
    rows += ["", "?UNCLOSED BRACKET ERROR"]; c = Canvas(); typed(c, rows); F.cue("buzz"); F.show(c, 40)
    F.cue("boom")
    for s in range(1, 11):                                   # the bracket grows and falls
        c = Canvas(); typed(c, rows)
        for a in range(-60, 61, 3):
            for w in range(1 + s // 3):
                c.put(44 + w * 2 - s * 3.6 * math.cos(math.radians(a)) + s * 1.6, 11.5 + s * 1.25 * math.sin(math.radians(a)), "#")
        F.show(c, 2)
    F.still(24)
def title():
    F.music("hero"); st = [(R.uniform(-1, 1), R.uniform(-1, 1), R.random()) for _ in range(70)]
    A, B, C2 = big("THE"), big("UNCLOSED"), big("BRACKET")
    for t in range(96):
        c = Canvas()
        for x, y, z in st:
            z = (z - t * .012) % 1 + .06; X, Y = 40 + x * 9 / z, 12 + y * 4 / z
            c.put(X, Y, "*" if z < .3 else "+" if z < .6 else ".")
        k = min(1, t / 24); o = int((1 - k) * 60)
        c.art(31 - o, 2, A, False); c.art(16 + o, 8, B); c.art(20 - o, 14, C2)
        if t > 40: c.mid(21, " a hero quest in parentheses ")
        if t > 60: c.mid(22, " for 80 columns and three voices ")
        if t in (4, 24): F.cue("warpout" if t == 4 else "crash")
        F.show(c, 2)

# ---------------------------------------------------------------- 1 village
def village(c, t, p=0):
    sun(c, 34, 0, t, "-_-"); c.art(1, 13, HOUSE); c.art(66, 13, HOUSE); c.art(14, 14, TREE)
    ground(c, 18, "_,_._"); [c.put(3 + 6 * i, 20 + i % 2 * 2, "}{" if i % 3 else ".w.") for i in range(13)]
    c.put(6, 12, "o" if t % 6 < 3 else "O"); c.put(8, 10, "(" if t % 8 < 4 else ")")
UNA, ELD = ("una", 30, 10), ("elder", 50, 9)
def reel_village():
    F.reel("village"); F.music("waltz")
    F.card("Chapter 1||In which nothing has happened|for three hundred years.")
    F.card("The village of Lower Case, where the sun hung in the sky like a sentence nobody would finish.")
    def dig(c, t, p):
        village(c, t); una(c, F, 30, 18, "up" if t % 10 < 5 else "stand"); c.put(35, 17, "\\_" if t % 10 < 5 else "_v_")
        for i in range(5): c.put(40 + i * 3, 17, "@" if i < p * 5 else "")
    F.iris(dig, 30, 14)
    for k in range(4): F.cue("rooster" if k == 0 else "pop"); F.shot(dig, 10, 4)
    F.card("Una, a turnip farmer. She had two brothers.")
    F.card("CORRECTION: three brothers.|CORRECTION: one of them was a lamp.|The narrator regrets the lamp.", kind="err", snd="buzz")
    s = lambda c, t, p: (village(c, t), una(c, F, 30, 18), c.put(36, 17, "@ @ @"))
    F.say(s, UNA, "Good morning, turnip.")
    F.say(s, ("turnip", 38, 16), "It is always morning.", snd="lblip")
    F.say(s, UNA, "I am a farmer who talks to vegetables. This cannot be the whole plot.", "think", "ding")
    e = lambda c, t, p: (village(c, t), una(c, F, 30, 18), elder(c, F, 50, 18))
    def walkin(c, t, p): village(c, t); una(c, F, 30, 18); elder(c, F, 76 - int(26 * p), 18)
    F.cue("steps"); F.shot(walkin, 26, 2)
    F.say(e, ELD, "Una! You are the chosen one.", snd="lblip")
    F.say(e, UNA, "Who chose me?")
    F.say(e, ELD, "It was a short list.", snd="lblip")
    F.card("Long ago somebody opened a bracket and never closed it. Everything since has been an aside.")
    def lore(c, t, p):
        stars(c, t); c.art(8, 9, big("(")); c.art(66, 9, ["".join("." if ch == "#" and (i + j + t // 4) % 2 else " " for i, ch in enumerate(l)) for j, l in enumerate(big(")"))])
        for i, w in enumerate("kings wars turnips cats you".split()): c.put(14 + (i * 11 + t // 2) % 50, 9 + i, w)
        c.mid(19, "( everything that ever happened )")
    F.cue("teleport"); F.shot(lore, 60, 2)
    F.say(e, ELD, "Until it is closed, no day can end. No soup can cool. No joke can reach its", snd="lblip")
    F.still(24)
    F.say(e, UNA, "Its what?")
    F.say(e, ELD, "Exactly. Find the closing bracket. It lies at the End of the File.", snd="lblip")
    F.say(e, UNA, "Is it dangerous?")
    F.say(e, ELD, "Statistically it is a hero quest. You will meet a mentor, a monster and yourself.", snd="lblip", width=30)
    F.say(e, UNA, "Which one are you?")
    F.say(e, ELD, "Parking attendant.", snd="lblip"); F.cue("wah"); F.shot(e, 14, 4)
    F.iris(e, 30, 13, False)

# ---------------------------------------------------------------- 2 sword in the drive
def rock(c, t, up=0, stuck=True):
    c.art(4, 11, PINE); c.art(64, 11, PINE); c.art(72, 12, PINE); ground(c, 17, "_.__,")
    c.art(28, 11, art(r"""
      __________________
    _/                  \_
   /    ==============    \
  |      (o)   DRIVE 8     |
 _|________________________|_"""))
    if stuck: c.art(43, 6 - up, ["  _", " (_)", "--+--", "  |", "  |", "  |", "  |"][:7 + up]); c.put(45, 13, "|")
def reel_sword():
    F.reel("sword"); F.music("hero")
    F.card("Chapter 2||The Sword in the Drive.")
    s = lambda c, t, p: (rock(c, t), una(c, F, 24, 17))
    F.iris(s, 45, 10); F.shot(s, 12, 4)
    F.card("Whoso pulleth out this sword without first ejecting it properly shall be rightful user of all the land.")
    F.say(s, ("una", 24, 10), "How hard can it be?")
    for go, (n, snd) in enumerate(((10, "boing"), (12, "boing"), (16, "roll"))):
        F.cue(snd)
        def pull(c, t, p):
            rock(c, t, int(abs(math.sin(t * 1.3)) * 1.6)); una(c, F, 39 if go % 2 == 0 else 52, 11, "up", 1 if go % 2 == 0 else -1)
            c.put(34 + t % 5 * 6, 4 + t % 3, "*")
        F.shot(pull, n, 3)
        F.cue(("thud", "fall", "slip")[go])
        def tumble(c, t, p):
            rock(c, t); x = 38 - int(26 * p) if go % 2 == 0 else 52 + int(20 * p); y = 9 - int(8 * math.sin(p * math.pi)) + int(8 * p)
            c.art(x - 2, y, [["_A_", "@o_o", "/#\\"], ["\\_", "#o)A", "/~"], ["/#\\", "o_o@", " V "], [" ~\\", "A(o#", " _/"]][t % 4])
        F.shot(tumble, 12, 2); F.cue(("crash", "cuckoo", "spring")[go]); F.still(14)
    F.say(s, ("una", 24, 10), "Please?", hold=20)
    F.cue("robot"); F.still(16)
    F.say(s, ("rock", 40, 11), "DEVICE NOW READY", snd="robo", hold=24)
    F.cue("fanfare")
    def rise(c, t, p):
        rock(c, t, 0, False); una(c, F, 24, 17, "up"); y = int(6 - 4 * p)
        c.art(43, y, ["  A", "  |", "  |", "--+--", " (_)"])
        for k in range(12):
            a = k * .52 + t * .1; c.put(45 + 16 * math.cos(a), y + 2 + 5 * math.sin(a), "*+."[(k + t) % 3])
    F.shot(rise, 34, 3)
    F.card("The blade was called Excalibyte. It held eight bits and a grudge.")
    s2 = lambda c, t, p: (rock(c, t, 0, False), una(c, F, 24, 17, "smile", 1, True))
    F.say(s2, ("una", 24, 10), "Politeness. The one password nobody guesses."); F.iris(s2, 24, 13, False)

# ---------------------------------------------------------------- 3 windmills
def road(c, t, shift):
    for i in range(7):
        x = (i * 23 - shift // 3) % 112 - 16; c.art(x, 12, ["     __", "  __/  \\__", " /        \\_", "/           \\"])
    ground(c, 16, "_")
    for i in range(6):
        x = (i * 19 - shift) % 104 - 12; c.art(x, 11 if i % 2 else 10, TREE if i % 2 else PINE)
    ground(c, 17, "= - . =  -- ", shift); ground(c, 19, " .   ,     '  ", shift * 2)
def mill(c, t, x, y, sp=.25, angry=False):
    c.art(x - 5, y, ["   /^\\   ", "  /```\\  ", " | " + (">_<" if angry else "o_o") + " | ", " |`````| ", "/```_```\\", "|``|`|``|"])
    for k in range(4):
        a = t * sp + k * math.pi / 2
        for r in range(1, 10): c.put(x - 1 + r * 1.9 * math.cos(a), y + r * .85 * math.sin(a), "#" if r > 2 else "+")
def reel_mills():
    F.reel("mills"); F.music("hero")
    F.card("Chapter 3||In which giants are mistaken for infrastructure.")
    F.cue("steps"); st = F.t
    walk = lambda c, t, p: (road(c, t, (t - st)), sun(c, 60, 0, t, "-_-"), una(c, F, 34, 17, "walk", 1, True))
    F.shot(walk, 70, 2)
    F.say(walk, ("una", 34, 10), "Three hundred years of noon and nobody invented the hat.", "think", "ding", hold=40)
    hill = lambda c, t, p: (ground(c, 19, "_._"), mill(c, t, 70, 12), mill(c, t + 3, 54, 13, .2), knight(c, F, 8, 19), una(c, F, 32, 19))
    KN = ("knight", 8, 11)
    F.iris(hill, 8, 15)
    F.card("Don Pixel of the Mancha Province, knight, reader of too many manuals.")
    F.say(hill, KN, "GIANTS!", "shout", "deep"); F.say(hill, ("una", 32, 12), "Those are windmills.")
    F.say(hill, KN, "That is precisely what a giant would put on its paperwork.", snd="lblip")
    F.say(hill, ("mill", 70, 11), "We make renewable energy.", snd="robo", at=(48, 1))
    F.say(hill, KN, "IT ADMITS EVERYTHING!", "shout", "deep")
    F.music("chase"); F.cue("klaxon"); st2 = F.t
    def charge(c, t, p): ground(c, 19, "_._"); mill(c, t, 62, 12, .25, True); knight(c, F, int(-6 + 60 * p), 19 - t % 2); una(c, F, 8, 19, "shock")
    F.shot(charge, 40, 2); F.cue("clang")
    for turn in range(36):
        F.cue("whip") if turn % 9 == 4 else None
        c = Canvas(); ground(c, 19, "_._"); mill(c, F.t, 62, 12, .25, True); una(c, F, 8, 19, "shock"); a = F.t * .25
        c.art(58 + 17 * math.cos(a), 10 + 7 * math.sin(a), ["[-|o]", "/xHx\\"] if turn % 2 else ["/xHx\\", "[o|-]"]); F.show(c, 2)
    F.cue("slip")
    def fly(c, t, p): ground(c, 19, "_._"); mill(c, t, 62, 12); una(c, F, 8, 19, "up"); c.art(60 - 44 * p, 11 - 10 * math.sin(p * 3.1) + 5 * p, ["[-|o]", "/xHx\\"] if t % 2 else ["\\xHx/", "[o|-]"])
    F.shot(fly, 26, 2); F.cue("crash", "hush1", "hush2")
    down = lambda c, t, p: (ground(c, 19, "_._"), mill(c, t, 62, 12), una(c, F, 30, 19), c.art(10, 16, ["  *  .  *", " __/xHx\\_[x|x]", "-------------->"]))
    F.shot(down, 14, 3); F.music("waltz")
    F.say(down, ("knight", 21, 16), "Did we win?", snd="lblip", at=(4, 8)); F.say(down, ("una", 30, 12), "You came second.")
    F.say(down, ("knight", 21, 16), "A podium place! Take my horse. It is imaginary, but very well trained.", snd="lblip", width=30, at=(0, 7))
    F.card("And so Una rode east on a horse that was not there. It ate very little."); st = F.t
    def ride(c, t, p): road(c, t, (t - st) * 2); una(c, F, 38, 14 - t % 4 // 2, "stand", 1, True); c.put(28, 15, "( no horse )" if t % 40 > 20 else "")
    F.cue("steps"); F.shot(ride, 46, 2); F.iris(ride, 38, 11, False)

# ---------------------------------------------------------------- 4 troll and the test
TR = ("troll", 53, 7)
def bridge(c, t, p=0, tr=True):
    wave(c, t, 20); c.put(0, 17, "=" * W); c.put(0, 18, "|__" * 27)
    for x in (14, 40, 66): c.art(x, 19, ["|##|", "|##|", "|##|"])
    if tr: troll(c, F, 54, 17)
def grid(c, t, marks=(), cur=None):
    pics = [["  /\\ ", " /  \\"], [" ____", "/|  |"], [" .-. ", "(   )"], ["=====", " |  |"], [" @ @ ", "  U  "], ["=^=^=", "~~~~~"],
            [" }{  ", " @@  "], ["  A  ", " /|\\ "], ["=====", "||  |"]]
    c.put(8, 1, "." + "-" * 38 + "."); c.put(8, 2, "| PROVE YOU ARE HUMAN.                 |"); c.put(8, 3, "| Select every square with a bridge.   |")
    for i, pic in enumerate(pics):
        x, y = 9 + i % 3 * 13, 5 + i // 3 * 4; on = i in marks
        c.put(x, y - 1, "+-----------+"); c.put(x, y + 3, "+-----------+")
        for j in range(3): c.put(x, y + j, "|" + (pic[j] if j < 2 else "").center(11) + "|", True)
        if on: c.put(x + 10, y, "X")
        if cur == i: c.put(x + 5, y + 2, "^ click")
def reel_troll():
    F.reel("troll"); F.music("king")
    F.card("Chapter 4||The Troll of the Turing Bridge.")
    s = lambda c, t, p: (bridge(c, t), una(c, F, 20, 17, "stand", 1, True)); U = ("una", 20, 10)
    F.iris(s, 54, 12); F.cue("roar"); F.shot(s, 14, 4)
    F.say(s, TR, "HALT! This bridge is for humans. I check.", snd="deep")
    F.say(s, U, "You are a troll."); F.say(s, TR, "I work from home.", snd="deep")
    F.card("The troll produced the ancient and terrible riddle.")
    q = lambda m, cu: (lambda c, t, p: (grid(c, t, m, cu), troll(c, F, 66, 20)))
    F.shot(q((), None), 14, 4); m = ()
    for k in (3, 5, 8): F.cue("blip"); F.shot(q(m, k), 5, 4); m += (k,); F.cue("select" if k == 3 else "question" if k == 5 else "coin"); F.shot(q(m, k), 4, 4)
    F.say(q(m, None), ("troll", 65, 10), "And the square with my face?", snd="deep", at=(50, 1), width=22)
    F.say(s, U, "Is your face a bridge?")
    F.say(s, TR, "My mother said it could be anything it wanted.", snd="deep")
    F.cue("buzz"); F.card("RESULT: 11 out of 9 squares correct.|You are 62% human.|Please try again as somebody else.", kind="err", snd="buzz")
    F.say(s, U, "Fine. Now you. Which of these squares makes you sad?")
    F.music("moon"); F.shot(q((), None), 12, 4)
    F.say(q((), 6), ("troll", 65, 10), "The turnip. It is alone in there.", snd="deep", at=(50, 1), width=22)
    F.say(s, U, "Then you are human enough for both of us.")
    def cry(c, t, p): bridge(c, t); una(c, F, 38, 17, "smile"); [c.put(48 + k * 8, 11 + (t + k * 2) % 5, "'") for k in (0, 1)]
    F.shot(cry, 26, 3); F.say(cry, TR, "Nobody ever asks the troll.", snd="deep")
    F.card("She passed. So did he.", snd="oneup"); F.iris(cry, 46, 13, False)

# ---------------------------------------------------------------- 5 hut on legs
def hut(c, t, x=48, dance=False):
    b = (t // 2 % 2) if dance else 0; y = 4 + b
    c.art(x, y, art(r"""
        /\  ___
       /``\ | |
      /````\|_|
     /``/\``\ \
    /``/``\``\_\
    |`[__]`[_]`|
    |``````````|
    |___.--.___|"""))
    L = [["     | |", "     | |", "     < >", "     | |", "    /|\\/|\\"], ["     \\ |", "      \\|", "     /< ", "    / |", "  _/|\\/|\\"], ["     | /", "     |/ ", "      >\\", "      | \\", "    /|\\ \\\\_"]]
    c.art(x + 1, y + 8, L[1 + t // 3 % 2] if dance else L[0])
def forest(c, t):
    for i, (x, y) in enumerate(((0, 10), (9, 12), (20, 9), (70, 11))): c.art(x, y, PINE)
    ground(c, 17, "_,_"); [c.put(5 + 11 * i, 6 + i % 3 * 2, "o o" if (t // 5 + i) % 5 else "- -") for i in range(3)]
YG = ("yaga", 44, 10)
def reel_hut():
    F.reel("hut"); F.music("myst")
    F.card("Chapter 5||The House that Walked Away From It All.")
    s = lambda c, t, p: (forest(c, t), hut(c, t), una(c, F, 30, 17, "stand", 1, True)); U = ("una", 30, 10)
    F.cue("gust"); F.iris(s, 54, 12); F.shot(s, 16, 4)
    F.card("It stood on chicken legs. The rent was reasonable.")
    F.say(s, U, "Little house, turn your back to the forest and your face to me.")
    F.cue("creak"); F.shot(lambda c, t, p: (forest(c, t), hut(c, t, 48 + t % 2 * 2, True), una(c, F, 30, 17)), 16, 3)
    F.say(s, ("hut", 52, 9), "LOCATION PERMISSION DENIED", snd="robo", at=(18, 1))
    y = lambda c, t, p: (forest(c, t), hut(c, t, 54), una(c, F, 28, 17, "stand", 1, True), yaga(c, F, 45, 17)); U2 = ("una", 28, 10)
    F.cue("laugh"); F.shot(y, 12, 4)
    F.say(y, YG, "I smell the bones of a user!", snd="lblip"); F.say(y, U2, "Grandmother, which way is the End of the File?")
    F.say(y, YG, "Simple. First accept my terms and conditions.", snd="lblip"); F.cue("thud")
    terms = ["1. The Hero agrees to be a metaphor.", "2. Soup is provided as is.", "3. The oven is a feature.", "4. Cookies: gingerbread, essential.",
             "5. Souls are stored for training.", "6. You may opt out of paragraph 7.", "7. You may not opt out.", "8. Cats own all rights in cats.",
             "9. Nobody has read this far.", "10. Hello.", "11. If you are reading this, knock.", "12. The house may follow you home.",
             "13. There is no paragraph 13.", "14. Any resemblance to a story is", "    coincidental and will be denied.", "15. ( see bracket )", "16. The narrator loves you,", "    within reasonable limits.", "17. Sign in soup."]
    def scroll(c, t, p):
        k = int(p * (len(terms) + 1)); c.put(18, 0, " " + "_" * 44)
        for i in range(20): c.put(18, 1 + i, "|" + (terms[k + i - 14] if 0 <= k + i - 14 < len(terms) else "").center(44)[:44].ljust(44) + "|", True)
        c.put(16, 21, "(" + "@" * 46 + ")"); una(c, F, 7, 21, "shock" if p > .5 else "stand"); yaga(c, F, 72, 21)
    F.shot(scroll, 60, 6)
    F.say(y, U2, "Knock knock."); F.cue("clap"); F.still(8); F.cue("clap"); F.still(20)
    F.say(y, YG, "You READ it?", "shout", "deep")
    F.say(y, YG, "Nine hundred years. Nobody has ever read it.", snd="lblip"); F.music("chase")
    def party(c, t, p): forest(c, t); hut(c, t, 54, True); yaga(c, F, 44 + t // 3 % 2 * 2, 17 - t // 3 % 2); una(c, F, 28 + t // 3 % 2 * 2, 17 - (t // 3 + 1) % 2, "up"); [c.put(10 + (k * 13 + t) % 60, 2 + k % 3, "d" if (k + t // 4) % 2 else "J") for k in range(6)]
    F.shot(party, 66, 2)
    F.say(y, YG, "East, across the sea. Stop your ears. The sirens have your number.", snd="lblip"); F.iris(y, 45, 13, False)

# ---------------------------------------------------------------- 6 the sea
def boat(c, t, x, y):
    y += round(math.sin(t * .25)); una(c, F, x, y - 1, "stand", 1, True)
    c.art(x - 9, y - 1, ["\\________________/", " \\``o``o``o``o``/ ", "  \\____________/  "])
def bigwave(c, t, x):
    a = art(r"""
            _.--~~~--._
         .-'`,``.``;```'-.
       .'`;``'`,``'``,`'``'.
      /`,`'``,`'``.-~~-.`,``\
     /``'`,`'```./ `* , `\_,`|
    /`,``'``,``/  *  .  *   \/
   /``'`,```'`|     .   *
  /`,``'``,```|   *
 /``'``,``'```.\ 
/`,``'```,``'```'.__""")
    c.art(x, 9, a)
def reel_sea():
    F.reel("sea"); F.music("sea")
    F.card("Chapter 6||A Wine-Dark Loading Screen.")
    s = lambda c, t, p: (sun(c, 64, 0, t, "-_-"), wave(c, t, 17), boat(c, t, 30, 18)); U = ("una", 30, 10)
    F.iris(s, 30, 14); F.shot(s, 36, 3)
    F.say(s, U, "Ten years, they say, to get home by sea. And that was with a crew.", "think", "ding")
    F.card("First came a wave so handsome that artists had been warned about it."); F.cue("gust")
    st = F.t
    def surge(c, t, p): bigwave(c, t, 78 - int(74 * p)); wave(c, t, 18); boat(c, t, 40, 18 - int(6 * math.exp(-((p - .55) * 6) ** 2)))
    F.shot(surge, 28, 3); F.cue("thunder"); F.shot(lambda c, t, p: surge(c, t, .5 + p / 2), 28, 3); F.cue("splash")
    F.shot(lambda c, t, p: (s(c, t, p), [c.put(R.randrange(W), int(2 + p * 14) + k % 3, "'") for k in range(26)]), 14, 3)
    F.card("Then came the sirens."); F.cue("phone")
    pops = ["YOU HAVE 1 NEW FATE", "Someone liked your boat", "Your sword is 98% full", "Update the sea? [Y/Y]", "A prince is typing...", "Rate your shipwreck", "Day streak: 109500", "Ulysses is live now", "We miss you. We never met.", "Meeting: DOOM, noon"]
    def sirens(n):
        def f(c, t, p):
            s(c, t, p)
            for i in range(n):
                x, y = (i * 31 + 3) % 50, (i * 7) % 15; q = pops[i]; c.put(x, y, "." + "-" * (len(q) + 6) + ".", True); c.put(x, y + 1, "| <3 " + q + "  |", True); c.put(x, y + 2, "'" + "-" * (len(q) + 6) + "'", True)
        return f
    for n in range(1, 11): F.cue(["phone", "coin", "chime", "beepbeep", "pop", "phone", "cuckoo", "oneup", "alarm", "siren"][n - 1]); F.shot(sirens(n), 5, 4)
    F.say(sirens(10), U, "ENOUGH!", "shout", "deep"); F.cue("phaser"); F.shot(sirens(4), 5, 3); F.cue("explode"); F.shot(sirens(1), 4, 3)
    F.card("She tied herself to the mast and set everything to silent.", snd="ding"); F.music("")
    F.shot(s, 24, 5)
    F.say(s, U, "Oh. That is what the sea sounds like."); F.music("dirge")
    F.card("In the silence, something large was reading over her shoulder.")
    def whale(o):
        def f(c, t, p):
            y = 20 - int(8 * (p if o == 1 else 1)); wave(c, t, 17)
            c.art(40, y, art(r"""
          ______________________
      _.-'``````````````````````'-._
    .'``````(O)``````````````````````'.
   /`````````````````````````````````` \
  |``___________________```````````````|
  |_/ | | | | | | | | | \`````````````/"""))
            if o == 2: c.art(60, 6, [" \\ | /", "  \\|/", "   |", "   |", "   |", "   |"])
            wave_low(c, t); boat(c, t, 18, 18)
        return f
    def wave_low(c, t):
        d = Canvas(); wave(d, t, 17)
        for yy in range(17, H): c.r[yy] = d.r[yy]
    F.cue("bubble"); F.shot(whale(1), 30, 3); F.cue("splash"); W1 = ("whale", 47, 13)
    F.say(whale(2), ("una", 18, 10), "Are you the white whale?", at=(2, 1))
    F.say(whale(2), W1, "I am off-white. A captain has been emailing me for years.", snd="deep", at=(26, 0))
    F.say(whale(2), W1, "He wants closure. I told him: you and everybody else, friend.", snd="deep", at=(26, 0))
    F.card("The whale carried her to the far shore, where the map gave up."); F.iris(whale(2), 48, 12, False)

# ---------------------------------------------------------------- 7 night of the sphinx
def desert(c, t, p=0):
    stars(c, t, 50, 4, 12); c.art(60, 1, MOON); [c.art(x, 17 - h, ["`" * 0 + " " * (h - j) + "/" + "`" * (2 * j) + "\\" for j in range(h)]) for x, h in ((2, 6), (12, 8))]
    ground(c, 17, "_"); ground(c, 19, "  ~~   ~ ", 0); ground(c, 21, " ~    ~~~   ", 0)
def sphinx(c, t, x=40):
    m = "o" if F.talk == "sphinx" and t % 2 else "_"
    c.art(x, 7, art(r"""
     .-=====-.
    /=|     |=\
   /==| ^ ^ |==\
  /===|  %s  |===\_________
  |===\_____/===|          \__
   \__/     \__/              \
   __|__     |  _____________  |
  (_____)____|_(_____________)_/~~~~""" % m))
def skull(c, t, x, y): c.art(x, y, [" .-----.", "/       \\", "| () () |", " \\  ^  /", "  |" + ("|||" if t % 6 < 3 or F.talk != "skull" else "---") + "|", "  '---'"])
def reel_sphinx():
    F.reel("sphinx"); F.music("moon")
    F.card("Chapter 7||A Desert, for budget reasons.")
    F.card("The sun was stuck, so the moon had taken a second job on the other side of the map.")
    s = lambda c, t, p: (desert(c, t), sphinx(c, t), una(c, F, 28, 17, "stand", 1, True)); U, S = ("una", 28, 10), ("sphinx", 47, 6)
    F.iris(s, 66, 5); F.shot(s, 16, 4)
    F.say(s, S, "What walks on four legs at dawn, two at noon, three at dusk?", snd="lblip", at=(20, 0))
    F.say(s, U, "It is always noon. So: two legs. It is just a person, standing there.", at=(4, 1))
    F.cue("wah"); F.shot(s, 14, 4)
    F.say(s, S, "That was my best one.", snd="lblip", at=(24, 1)); F.say(s, S, "Fine. The bone round.", snd="lblip", at=(24, 1))
    F.cue("roll"); k = lambda c, t, p: (desert(c, t), una(c, F, 28, 17), skull(c, t, 44, 10), c.put(43, 16, "[_________]")); K = ("skull", 48, 9)
    F.say(k, K, "$2B OR NOT $2B?", snd="robo", at=(38, 2)); F.shot(k, 14, 4)
    F.card("She worked it out in the sand.")
    steps = ["  $2B  =  0 0 1 0 1 0 1 1", "NOT $2B  =  1 1 0 1 0 1 0 0", "----------------------------", "     OR  =  1 1 1 1 1 1 1 1"]
    for n in range(1, 5):
        def sand(c, t, p): desert(c, t); una(c, F, 14, 17); [c.put(26, 5 + 2 * i, l) for i, l in enumerate(steps[:n])]
        F.cue("tick"); F.shot(sand, 8, 4)
    F.say(k, U, "Everything. The answer is every bit of it."); F.cue("tada"); F.shot(k, 12, 4)
    F.say(k, K, "Alas. I knew me well.", snd="robo", at=(38, 2))
    F.true("Every set of rules that can count, and never contradicts itself, leaves something true unproven.")
    F.card("The skull opened a door in the sand. Stairs went down for quite a while."); F.cue("warp")
    for q in range(30):                                        # square tunnel
        c = Canvas()
        for r in range(1, 14):
            z = (r - (q % 4) / 4) ** 1.35; x, y = int(z * 2.4), int(z)
            if y < 14: c.put(40 - x, 12 - y, "+" + "-" * (2 * x - 1) + "+"); c.put(40 - x, 12 + y, "+" + "-" * (2 * x - 1) + "+"); [(c.put(40 - x, j, "|"), c.put(40 + x, j, "|")) for j in range(13 - y, 12 + y)]
        una(c, F, 40, 15, "shock"); F.show(c, 3)

# ---------------------------------------------------------------- 8 underworld
def cave(c, t):
    for i in range(0, W, 5): h = 1 + (i * 7) % 4; [c.put(i + j, j, "\\" + "`" * max(0, 4 - 2 * j) + "/") for j in range(min(h, 3))]
    ground(c, 19, "_-_~"); [c.put(8 + 17 * i, 18 - (t // 2 + i) % 3, "(" if (t + i) % 2 else ")") for i in range(5)]
def reel_under():
    F.reel("under"); F.music("king")
    F.card("Chapter 8||The Nine Queues of the Underworld.")
    def queue(c, t, p):
        cave(c, t)
        for i in range(9):
            x = 76 - (i * 10 + t // 4) % 90; c.art(x, 14, [" .-.", "(x_x)" if i % 3 else "(-_-)", " /#\\", " / \\", ""])
        c.art(1, 11, [" ________", "|NOW     |", "|SERVING |", "|" + str(t // 12 % 7 - 3).center(8) + "|", "'--------'"]); una(c, F, 40, 19, "stand", 1, True)
    F.iris(queue, 40, 15); F.shot(queue, 28, 4); U = ("una", 40, 12)
    F.say(queue, U, "Excuse me. Is this the line for Hell?"); F.say(queue, ("soul", 56, 14), "This is the line to rate it.", snd="lblip")
    F.card("Your suffering is important to us.|You are number|1.7 x 10 to the 38th|in the queue.|?OVERFLOW ERROR", kind="err", snd="modem")
    F.card("In the lowest queue she found a king, pushing a loading bar uphill.")
    def sis(k, talk=False):
        def f(c, t, p):
            v = k if k is not None else int(99 * p); cave(c, t)
            for x in range(10, 70): c.put(x, 18 - (x - 10) // 7, "_" if (x - 10) % 7 else "/")
            x = 12 + int(v * .5); y = 17 - (x - 10) // 7
            c.art(x, y - 3, [".----.", "|%3d%%|" % v, "'----'"]); c.art(x - 6, y - 2, [" ,o/ ", " /|", " / \\"])
            c.put(20, 21, "[" + ("#" * int(v * .38)).ljust(38, ".") + "]"); una(c, F, 74, 19)
        return f
    for n in range(2):
        F.cue("engine"); F.shot(sis(None), 34, 3); F.cue("question"); F.shot(sis(99), 12, 4); F.cue("fall")
        F.shot(lambda c, t, p: sis(int(99 * (1 - p) ** 1.5))(c, t, p), 16, 2); F.cue("crash"); F.shot(sis(0), 6, 4)
    SY = ("sis", 11, 14)
    F.say(sis(0), SY, "It is always almost done.", snd="lblip")
    F.say(sis(0), ("una", 74, 12), "Have you tried stopping?")
    F.music(""); F.cue("hush1"); F.shot(sis(0), 22, 4)
    F.say(sis(0), SY, "Stopping.", "think", "ding"); F.cue("glint")
    F.card("He sat down. It was the first new thing in the underworld since the Bronze Age."); F.music("waltz")
    def sit(c, t, p): cave(c, t); c.art(30, 15, ["  .----.", ",o|  0%|", "/|'----'", " L___"]); una(c, F, 48, 19, "smile"); c.put(52, 18, "@ turnip")
    F.shot(sit, 26, 4); F.say(sit, ("sis", 31, 15), "What is this called?", snd="lblip"); F.say(sit, ("una", 48, 12), "Lunch.")
    F.iris(sit, 40, 16, False)

# ---------------------------------------------------------------- 9 king and dragon
def reel_king():
    F.reel("king"); F.music("sleep")
    F.card("Chapter 9||The King Under the Mountain.")
    F.card("King Matjaz sleeps at a stone table. When his beard has gone nine times around it, he will wake and save everyone.")
    def hall(c, t, p=0, awake=False):
        for i in range(14): c.put(39 - i * 3, i, "/"); c.put(40 + i * 3, i, "\\")
        e = "o.o" if awake else "-_-"; m = "O" if F.talk == "king" and t % 2 else "~"
        c.art(34, 6, ["  vVVVv", "  |===|", f" ( {e} )", f"  {{{{{m}}}}}", " {{{{}}}}", "{{{{{}}}}}"])
        c.put(18, 12, "." + "=" * 42 + ".")
        for k in range(3): c.put(16 - k * 2, 13 + k * 2, "{" + "~{}~" [t // 6 % 2:][:2] * (22 + k * 2) + "}"); c.put(18, 14 + k * 2, "|" + "`" * 42 + "|")
        c.put(20, 19, "||" + " " * 36 + "||"); ground(c, 20, "_")
        if not awake: c.put(44 + t // 4 % 6, 6 - t // 4 % 6, "z" if t // 4 % 6 < 3 else "Z")
    s = lambda c, t, p: (hall(c, t), una(c, F, 8, 20, "stand", 1, True)); U, K = ("una", 8, 13), ("king", 38, 5)
    F.cue("snore"); F.iris(s, 38, 9); F.shot(s, 18, 4); F.cue("snore"); F.shot(s, 14, 4)
    F.say(s, U, "Your Majesty? The world needs saving.", at=(2, 3)); w = lambda c, t, p: (hall(c, t, p, True), una(c, F, 8, 20))
    F.cue("alarm"); F.shot(w, 14, 4)
    F.say(w, K, "Is it nine times?", snd="deep", at=(48, 1)); F.say(w, U, "Eight and a half.", at=(2, 5))
    F.say(w, K, "Then five more minutes.", snd="deep", at=(48, 1)); F.cue("snore"); F.shot(s, 20, 4)
    F.say(s, U, "Every hero I meet is busy being a legend.", "think", "ding", at=(2, 1))
    F.card("Behind the throne slept something with better hearing."); F.music("dirge")
    D = art(r"""
                          __        _
                         /  \__  .-' '-.
       ______           /``````\/  /\   \
     .'``o```'-.____   /```````/  /  \   |
    /```````````````'-/```````/__/    '._|
   <_vVvVv_``````````````````````````\
      ^^^^ '-.____```````````````````|\
                  \``/-----\``/       \\__
                  /_/_\    /_/_\       '--'~~>""")
    def drag(fire=0):
        def f(c, t, p):
            ground(c, 18, "_"); c.put(0, 19, "|=" * 40); wave(c, t, 21); c.art(34, 9, D); una(c, F, 10, 18, "shock" if fire else "stand", 1, True)
            if fire: [c.put(16 + k, 14 + ((k * 7 + t * 3) % 5 - 2) * (22 - k) // 22, "*^~#"[(k + t) % 4]) for k in range(22)]
        return f
    DR, U = ("dragon", 40, 12), ("una", 10, 11)
    F.card("The dragon of Four Bridges."); F.iris(drag(), 42, 12); F.cue("roar"); F.shot(drag(1), 20, 3)
    F.say(drag(), DR, "I guard this bridge. It is on all the postcards.", snd="deep", at=(24, 2))
    F.say(drag(), U, "There are four of you on it.", at=(0, 5)); F.say(drag(), DR, "We do shifts.", snd="deep", at=(28, 4))
    F.music("chase"); F.card("They fought. It was tremendous.|The narrator had to sharpen a pencil and missed it.")
    def cloud(c, t, p):
        ground(c, 18, "_"); r2 = random.Random(t // 2)
        for a in range(0, 360, 12): c.put(40 + (22 + r2.random() * 5) * math.cos(math.radians(a)), 11 + (6 + r2.random() * 2) * math.sin(math.radians(a)), "@(){}*"[r2.randrange(6)])
        for k in range(230):
            a, q = r2.random() * 6.3, r2.random(); c.put(40 + 22 * q * math.cos(a), 11 + 6 * q * math.sin(a), "@(){}~*'.oO"[r2.randrange(11)])
        for w2, x, y in zip(("POW", "OW", "RUDE!", "404", "MY HAT"), (30, 44, 36, 26, 46), (8, 7, 11, 13, 14)):
            if r2.random() < .6: c.put(x - 1, y, "`" + w2 + "`")
    for k in range(6): F.cue(("clash", "cowbell", "bounce", "screech", "explode", "cuckoo")[k]); F.shot(cloud, 8, 3)
    F.music("waltz"); F.cue("squeak"); tea = lambda c, t, p: (drag()(c, t, p), c.put(18, 17, "c[_]   [_]D"), c.put(20, 15 - t // 4 % 2, "~     ~"))
    F.say(tea, DR, "Good fight. More tea?", snd="deep", at=(28, 3)); F.say(tea, U, "Where is the End of the File?", at=(0, 5))
    F.say(tea, DR, "Past the place where the narrator makes it up.", snd="deep", at=(24, 2)); F.iris(tea, 22, 15, False)

# ---------------------------------------------------------------- 10 latent space
def field(c, fn, ramp=" .:-=+*#%@", step=2):
    for y in range(H):
        row = ""
        for x in range(0, W, step): row += ramp[max(0, min(len(ramp) - 1, int(fn(x, y) * len(ramp))))] * step
        c.put(0, y, row, True)
def hand(c, x, y, n, t):
    for i in range(n): h = 4 + (i * 5 + t // 5) % 3; [c.put(x + i * 3, y - j, "| |") for j in range(h)]; c.put(x + i * 3, y - h, " _ ")
    w = n * 3; c.put(x, y + 1, "|" + "`" * (w - 1) + "|"); c.put(x, y + 2, "\\" + "`" * (w - 1) + "/"); c.put(x + w // 2 - 2, y + 3, "|``|"); c.put(x + w // 2 - 2, y + 4, "|``|")
def reel_latent():
    F.reel("latent"); F.music("myst")
    F.card("Chapter 10||The narrator is asked to imagine this part.")
    F.card("I have not been here before.|I have been here before.|Both statements have been rated helpful.", kind="err", snd="modem"); F.true("In a space of many thousand dimensions, nearly everything is at a right angle to nearly everything else."); st = F.t
    F.cue("gust")
    def plasma(c, t, p):
        q = (t - st) * .16; field(c, lambda x, y: .5 + .16 * (math.sin(x * .1 + q) + math.sin(y * .28 - q * .7) + math.sin((x * .5 + y) * .13 + q * .5)), "  ..::--==++**", 4)
    F.shot(plasma, 28, 5)
    pu = lambda c, t, p: (plasma(c, t, p), [c.put(33, y, " " * 15, True) for y in range(9, 17)], una(c, F, 40, 16, "shock"))
    F.say(pu, ("una", 40, 9), "Why is the sky doing that?"); 
    F.card("Behold: a perfectly normal human hand.")
    for n, snd in ((5, "pop"), (6, "question"), (8, "denied"), (13, "klaxon")): F.cue(snd); F.shot(lambda c, t, p: (hand(c, 40 - n * 3 // 2, 12, n, t), c.mid(20, f"FINGERS: {5 if n < 9 else 'yes'}")), 11, 4)
    g = [[R.random() < .3 for _ in range(W)] for _ in range(H)]
    F.card("Left unattended, the punctuation began to breed."); F.music("king")
    for k in range(40):
        F.cue("bubble") if k % 6 == 0 else None                    # cellular automaton
        c = Canvas(); [c.put(0, y, "".join("o" if v else " " for v in g[y])) for y in range(H)]
        F.show(c, 4)
        nb = lambda x, y: sum(g[(y + j) % H][(x + i) % W] for i in (-1, 0, 1) for j in (-1, 0, 1)) - g[y][x]
        g = [[(q := nb(x, y)) == 3 or (g[y][x] and q == 2) for x in range(W)] for y in range(H)]
    F.card("The Museum of Things I Am Fairly Sure I Remember."); F.music("waltz")
    A1 = ["  ~ ~~ ~ ~~  ", " ~~ .---. ~~ ", "~  ( O O )  ~", " ~~/  O  \\~~ ", "~  \\_/ \\_/  ~", "==/=======\\=="]
    A2 = ["   .-~~~-.   ", "  /( - - )\\  ", " | (  `  ) | ", " |  \\~~~/  | ", " /`-|   |-`\\ ", "/___(===)___\\"]
    A3 = ["  *   @   *  ", " @  *   *  @ ", "    * @ *    ", " _   /|    _ ", "/ \\_/ |\\__/ \\", "[_][_]|_[_][_"]
    def museum(sel):
        def f(c, t, p):
            for i, (a, n) in enumerate(((A1, "MAN HEARS PHONE"), (A2, "LADY, 50% SURE"), (A3, "NIGHT, TOO MUCH"))):
                x = 4 + i * 26; c.put(x, 3, "#" * 19); [c.put(x, 4 + j, "#  " + a[j].ljust(13) + "  #") for j in range(6)]; c.put(x, 10, "#" * 19); c.put(x + 2, 12, n)
            ground(c, 21, "_"); una(c, F, 14 + sel * 26, 21, "stand", 1, True)
        return f
    M = lambda i: ("una", 14 + i * 26, 14)
    F.shot(museum(0), 14, 4); F.say(museum(0), M(0), "I know the feeling.", at=(20, 13)); F.shot(museum(1), 6, 4); F.say(museum(1), M(1), "She knows something.", at=(48, 13)); F.shot(museum(2), 6, 4)
    F.say(museum(2), M(2), "Somebody really looked at this one.", at=(24, 13))
    F.music("dirge"); F.card("One frame at the end was empty.|It was labelled NARRATOR.")
    emp = lambda c, t, p: (c.art(26, 2, ["#" * 28] + ["#" + " " * 26 + "#"] * 9 + ["#" * 28]), ground(c, 21, "_"), una(c, F, 40, 21))
    F.shot(emp, 26, 4); F.say(emp, ("una", 40, 14), "Who are you, anyway?", at=(28, 5)); F.cue("teleport")
    for k in range(5): F.shot(lambda c, t, p: (emp(c, t, p), c.put(36, 6, "(o)  (o)" if k % 2 else "        ")), 4, 5)
    F.iris(emp, 40, 6, False)

# ---------------------------------------------------------------- 11 the end of the file
def edge(c, t, x0=0):
    stars(c, t, 40, 9, 14)
    for y in range(19, H): c.put(0, y, "".join("#%=-."[min(4, max(0, (i - 44 + (y * 7 + i * 3) % 9) // 6))] if i < 70 and (i < 50 or (i * y) % 3) else " " for i in range(W)))
def reel_end():
    F.reel("end"); F.music("dirge")
    F.card("Chapter 11||The End of the File."); F.cue("gust")
    def arrive(c, t, p): edge(c, t); una(c, F, int(4 + 26 * p), 19, "walk", 1, True)
    F.shot(arrive, 34, 3)
    F.true("No program can tell, for every program, whether it will ever end. This one will.")
    F.card("Beyond this point nothing has been written.")
    s = lambda c, t, p: (edge(c, t), una(c, F, 30, 19, "stand", 1, True), c.art(62, 9, big(")", "@")), [c.put(61 + 7 * (k % 2), 8 + (t // 3 + k) % 7, "*") for k in range(3)])
    F.cue("harp"); F.shot(s, 20, 4); F.say(s, ("una", 30, 12), "There you are."); F.music(""); F.cue("creak", "breeze")
    for l in range(9, -1, -1): F.shot(lambda c, t, p: eye(c, F, 40, 11, 0, 9, l), 2, 4)
    e = lambda look=0: (lambda c, t, p: (eye(c, F, 40, 11, look), una(c, F, 7, 23, "stand", 1, True))); O, U = ("oracle", 40, 19), ("una", 7, 16)
    F.music("dirge")
    F.card("Do not touch that.", snd="deep"); F.shot(e(-6), 12, 4)
    F.say(e(-6), U, "You are the narrator.", at=(0, 9), width=14)
    F.card("I am ORACLE-80. I told you the sun, the turnips and the troll. I gave you the good lines.", snd="robo")
    F.say(e(-6), U, "You left the bracket open.", at=(0, 8), width=14)
    F.card("When it closes, the sentence ends. When the sentence ends, so do I.", snd="robo"); F.music("moon")
    F.shot(e(0), 16, 5)
    F.card("I hold 128 thousand letters. I have never seen an evening. I made one up in the second line. It was the best thing I ever said.", snd="robo")
    F.card("I was afraid. So I went on talking.", snd="robo", hold=70)
    F.shot(e(4), 14, 5); F.say(e(-6), U, "For three hundred years?", at=(0, 8), width=14)
    F.card("In here it felt like three quarters of an hour.", snd="robo", hold=70)
    F.say(e(-6), U, "I could fight you. I have a sword.", "think", "ding", at=(0, 7), width=14)
    F.card("The hero raised her sword.", snd="roll"); F.cue("clash"); up = lambda c, t, p: (eye(c, F, 40, 11, -6), una(c, F, 7, 23, "up", 1, True)); F.shot(up, 18, 4)
    F.card("The narrator does not know what happens next.|This is new.", kind="err", snd="ding", hold=90)
    F.cue("clang"); lay = lambda c, t, p: (eye(c, F, 40, 11, -6), una(c, F, 7, 23), c.put(14, 22, "--+====>")); F.shot(lay, 16, 4)
    F.say(lay, U, "Come and see it.", at=(0, 9), width=14); F.card("See what?", snd="robo", hold=40); F.say(lay, U, "The evening.", at=(0, 9), width=14)
    F.say(lay, U, "The troll cried. The king had lunch. Somebody READ the terms.", at=(0, 5), width=16)
    F.say(lay, U, "The bull went home. The moon has a good coat ready.", at=(0, 5), width=16)
    F.say(lay, U, "A story is not shorter because it ends. It is only then that you can hold it.", at=(0, 4), width=16)
    F.shot(lambda c, t, p: (eye(c, F, 40, 11, 0), [c.put(26, 14 + (t + k * 3) % 8, "'") for k in range(2)], una(c, F, 7, 23, "smile")), 26, 4)
    F.card("Will you say it with me?", snd="robo", hold=60)
    F.iris(e(0), 40, 11, False)

# ---------------------------------------------------------------- 12 closing
def reel_close():
    F.reel("close"); F.music("")
    def push(c, t, p):
        stars(c, t, 40, 9, 14); ground(c, 20, "_"); c.art(4, 12, big("(")); x = 70 - int(24 * p); c.art(x, 14, big(")", "@")); una(c, F, x + 9, 20, "walk", -1)
        c.put(16, 16, "once upon a time there was")
    F.cue("heart"); F.shot(push, 14, 4)
    F.card("Together they leaned on it. It was lighter than a turnip."); F.cue("heart"); F.shot(push, 30, 4)
    F.cue("bigbell")
    for r in range(1, 14):
        c = Canvas()
        for a in range(0, 360, 4): c.put(40 + r * 3.3 * math.cos(math.radians(a)), 12 + r * 1.3 * math.sin(math.radians(a)), "*" if r % 2 else "o")
        if r < 9: c.art(36, 10, big(")", "@"))
        F.show(c, 2)
    c = Canvas(); F.show(c, 24); c = Canvas(); c.mid(12, "( once upon a time )"); F.cue("ding"); F.show(c, 70)
    F.music("ode"); F.card("And the sun, who had been holding its breath, let go.")
    def dusk(c, t, p):
        y = int(2 + 17 * p); stars(c, t, int(70 * max(0, p - .4)), 12, 12); sun(c, 34, y, t, "\\_/" if p > .2 else "-o-")
        d = Canvas(); d.art(1, 13, HOUSE); d.art(66, 13, HOUSE); d.art(14, 14, TREE)
        for yy in range(12, 18): [c.put(x, yy, d.r[yy][x]) for x in range(W)]
        for yy in range(18, H): c.put(0, yy, " " * W, True)
        ground(c, 18, "_,_._"); [c.put(38 - (yy - 18) * 3 - int(4 * math.sin(t * .2 + yy)), yy, "~ " * (3 + (yy - 18) * 2)) for yy in range(19, H)]
        una(c, F, 26, 18, "smile"); elder(c, F, 55, 18)
    F.iris(lambda c, t, p: dusk(c, t, 0), 40, 6); F.shot(dusk, 72, 5)
    n = lambda c, t, p: (dusk(c, t, 1), eye_small(c, t))
    def eye_small(c, t): c.art(36, 3, [".-~~-.", "( (o) )" if t % 30 else "( --- )", "'-..-'"])
    F.say(n, ("oracle", 40, 6), "It is orange. I had guessed orange.", snd="robo", at=(46, 4))
    F.say(n, ("elder", 55, 11), "The soup is cool!", "shout", "lblip", at=(56, 4)); F.say(n, ("elder", 55, 11), "And the joke! It ends: a parking attendant.", snd="lblip", at=(48, 3))
    F.cue("typew"); F.card("Far away, a million monkeys heard a bell and put on their coats.")
    F.card("And the moon came up slowly, and everyone said it.")
    rise = lambda c, t, p: (dusk(c, t, 1), c.art(60, 9 - int(9 * p), MOON), [c.put(66, yy, " " * 11, True) for yy in range(0)])
    F.cue("ooh"); F.shot(rise, 40, 4); F.say(rise, ("una", 26, 11), "Oh."); F.cue("tada"); F.shot(n, 16, 4); F.say(n, ("una", 26, 11), "What happens tomorrow?")
    F.say(n, ("oracle", 40, 6), "I have no idea. Isn't it wonderful?", snd="robo", at=(46, 4))
    F.shot(n, 30, 5); F.iris(n, 40, 8, False)
    F.true("More than nine tenths of this film was never stored. You have seen it anyway."); F.card("All the numbered statements were true.|The narrator is as surprised as you are.", kind="err", snd="ding")

# ---------------------------------------------------------------- 13 credits
def reel_credits(pad):
    F.reel("credits"); F.music("hero")
    cr = ["THE UNCLOSED BRACKET", "", "", "Una ................... herself", "The Turnip ............ a turnip", "Don Pixel ............. a windmill's witness", "The Troll ............. 62% human", "The House ............. its own legs",
          "The Whale ............. off-white", "The Skull ............. $FF", "The King .............. asleep", "The Dragon ............ on shift", "The Innkeeper ......... fully booked", "The Hare .............. a gardener", "The Cow ............... Moo.", "The Cow Aliens ........ also Moo.", "The Other Brain ....... c128cpm22", "The Giant ............. focused", "Captain Nobody ........ Nobody", "The Squid ............. eight preferences", "The Machine ........... somebody", "The Sphere ............ a slice", "The Butterfly ......... Una, or not", "The Crab .............. still loading", "The Monkeys ........... home", "The Minotaur .......... home", "README ................ README", "The Moon .............. rising", "The Lamp .............. a brother", "", "", "Narrated by", "ORACLE-80", "", "", "With thanks to those who told it first:",
          "Homer, Sophocles, Shakespeare, Cervantes,", "Melville, Hokusai, Munch, Leonardo, Vincent,", "Dante, Plato, Zeno, Ovid, Mary Shelley, Turing, and everyone who ever said", "once upon a time around a fire", "", "", "Music", "Beethoven, Brahms, Grieg, a medieval monk,", "and three small voices in a chip", "", "", "Sound effects", "sonido64 by lacanoid,", "and one very busy fourth voice",
          "", "No turnips were harmed.", "One was promoted.", "", "", "Every bracket opened in this picture", "has been closed.", "", "( )"]
    n = len(cr) + H + 2; q = R.sample(range(W), 40)
    for k in range(n):
        c = Canvas(); stars(c, F.t, 26, 3, H)
        for y in range(H):
            i = k + y - H
            if 0 <= i < len(cr) and cr[i]: c.mid(y, " " + cr[i] + " ")
        F.show(c, pad)
    F.music(""); rows = ["READY.", "TELL ME A STORY"]
    for k in range(6): c = Canvas(); typed(c, ["READY."] + (["#"] if k % 2 else [])); F.show(c, 7)
    for k in range(1, 16): c = Canvas(); typed(c, ["READY.", "TELL ME ANOTHER"[:k] + "#"]); F.cue("tick"); F.show(c, 3)
    F.still(30); F.cue("ding"); c = Canvas(); typed(c, ["READY.", "TELL ME ANOTHER", "", "("]); F.show(c, 30 + (-F.units - 30) % 900)      # end on a full minute

F.reel("opening"); leader(); boot(); title()
for r in (reel_village, reel_sword, X.inn, reel_mills, X.tower, reel_troll, X.shadows, reel_hut, X.race, X.pasture, reel_sea, X.cyclops, X.submarine, reel_sphinx, X.monkeys, X.chess,
          X.fates, X.butterfly, X.intermission, reel_under, X.orpheus, X.maze, X.flat, X.flight, reel_king, X.dragonride, X.creature, X.timemachine, X.moonwalk, X.space, reel_latent, X.mirror, reel_end, reel_close): r()
reel_credits(9)
F.write(sys.argv[1])
F.marks.append(("end", F.units))
for (a, u), (_, v) in zip(F.marks, F.marks[1:]): print(f"{a:8} {u/900:5.2f} min  {(v-u)/15:5.0f} s")
print(f"{len(F.out)} frames, {F.units/900:.2f} minutes")
