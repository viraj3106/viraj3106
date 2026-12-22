"""Build every static panel: python3 studio/build.py  ->  assets/studio/*.svg"""
import re
import sys
from pathlib import Path
import play
from kit import GLYPHS, Svg, measure, OUT, IO, SPRING

DEST = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent.parent / "assets" / "studio"


def rect(x, y, w, h, r=0, fill="none", extra=""):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{fill}" {extra}/>'


def circ(x, y, r, fill="none", extra=""):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}" {extra}/>'


# ---------------------------------------------------------------- hero
INK, PAPER, RED, YELLOW, GREEN, PINK = "#17171B", "#FFFFFF", "#F4512C", "#FFD449", "#00604F", "#FFB3A3"


def flex_name(x0, base, width, size, still):
    """VIRAJ, set in a variable font. Weight and width pass from letter to letter; the word always fills the measure."""
    word, flex = "VIRAJ", GLYPHS["flex"]
    state = lambda i, on: "rest" if on is None else ("big", "near", "thin", "thin", "thin")[abs(i - on)]
    frames = [None, 0, 1, 2, 3, 4, None]
    xs, ds = [[] for _ in word], [[] for _ in word]
    for on in frames:
        use = [flex[state(i, on)][ch] for i, ch in enumerate(word)]
        k = width / (sum(a for a, _ in use) * size / 1000)
        pen = x0
        for i, (a, d) in enumerate(use):
            # bake the horizontal fit into the outline so letters and gaps move as one
            nums = iter(range(10 ** 6))
            d = re.sub(r"-?\d+", lambda q: str(round(int(q[0]) * k)) if next(nums) % 2 == 0 else q[0], d)
            xs[i].append(f"{pen:.1f} {base}")
            ds[i].append(d)
            pen += a * size / 1000 * k
    # move, hold, move: two stops per frame
    n = len(frames)
    times, idx = [], []
    for f in range(n):
        a = f / n
        times += [a, a + .45 / n]
        idx += [f, f]
    times.append(1)
    idx.append(0)
    kt = ";".join(f"{v:.4f}" for v in times)
    ks = ";".join([".7 0 .15 1"] * (len(times) - 1))
    tm = f'dur="9.8s" begin="1.2s" repeatCount="indefinite" calcMode="spline" keyTimes="{kt}" keySplines="{ks}"'
    out = []
    for i in range(len(word)):
        mv = "" if still else f'<animateTransform attributeName="transform" type="translate" values="{";".join(xs[i][q] for q in idx)}" {tm}/>'
        sh = "" if still else f'<animate attributeName="d" values="{";".join(ds[i][q] for q in idx)}" {tm}/>'
        out.append(f'<g transform="translate({xs[i][0]})">{mv}<g transform="scale({size / 1000:.4f})"><path d="{ds[i][0]}">{sh}</path></g></g>')
    return out


def hero(still):
    def make(theme, m):
        W, H = (420, 372) if m else (840, 560)
        s = Svg(W, H, "light", "Viraj designs interfaces, prototypes ideas and ships products. Open to product and design internships.", bg=False)
        x0 = 20 if m else 36
        size = 268 if m else 470
        cap = size * .70
        base = round(x0 + 4 + cap)
        s.add(rect(0, 0, W, H, 14, RED), f'<defs><clipPath id="up"><rect width="{W}" height="{base + 12}"/></clipPath></defs><g clip-path="url(#up)" fill="{INK}">')
        for i, letter in enumerate(flex_name(x0, base, W - 2 * x0, size, still)):
            rise = "" if still else s.anim(f"from{{transform:translateY({cap + 40:.0f}px)}}to{{transform:none}}", 1, OUT, i * .07, False)
            s.add(f'<g class="{rise}">{letter}</g>')
        s.add("</g>")
        words = ["designs interfaces", "prototypes ideas", "ships products"]
        rs = 41 if m else 80
        ry = base + (58 if m else 92)
        for i, w in enumerate(words[:1] if still else words):
            a, b = i * 100 / 3, (i + 1) * 100 / 3
            on, up, dn = "opacity:1;transform:none", "opacity:0;transform:translateY(-22px)", "opacity:0;transform:translateY(22px)"
            f = (f"0%,{b - 3}%{{{on}}}{b}%{{{up}}}{b + .1}%,96%{{{dn}}}100%{{{on}}}" if i == 0 else
                 f"0%,{a - .4}%{{{dn}}}{a + 2.5}%,{b - 3}%{{{on}}}{b - .5}%,100%{{{up}}}")
            s.add(f'<g class="{"" if still else s.anim(f, 9.8, OUT, 1.2)}" {"" if i == 0 else "opacity=" + chr(34) + "0" + chr(34)}>{s.text(x0, ry, w, rs, "D", PAPER)}</g>')
        fs = 17 if m else 21
        fy = H - (30 if m else 36)
        s.add(circ(x0 + 7, fy - fs * .35, 6, INK) if still else
              circ(x0 + 7, fy - fs * .35, 6, INK, f'class="{s.anim("0%{opacity:.5;transform:scale(1)}70%,100%{opacity:0;transform:scale(3)}", 2.8, OUT)} c"') + circ(x0 + 7, fy - fs * .35, 6, INK),
              s.text(x0 + 26, fy, "Open to product and design internships", fs, "S", INK))
        if not m:
            s.add(s.text(W - x0, fy, "Tiruchirappalli, India", fs, "S", INK, "end"))
        return s
    return make


# ---------------------------------------------------------------- results
def results(theme, m):
    W, H = (420, 874) if m else (840, 330)
    s = Svg(W, H, theme, "AI Pamphlet Generator: a process of roughly 55 clicks redesigned as one flow. BOCT: 90% of business information in one place. "
                         "Ollama alternative: local AI setup guided across 7 core screens.")
    c = s.c
    cols = [("AI Pamphlet Generator", "55 to 1", ["Roughly 55 clicks,", "redesigned as one flow"]),
            ("BOCT", "90%", ["of business info, brought", "into one landing page"]),
            ("Ollama alternative", "7 screens", ["that turn local AI setup", "into guided steps"])]
    for i, (name, big, cap) in enumerate(cols):
        x, y = (28, 30 + i * 284) if m else (44 + i * 262, 40)
        if i:
            s.add(f'<path d="M{x} {y - 20}H{W - 28}" stroke="{c["line"]}" stroke-width="1.5"/>' if m else
                  f'<path d="M{x - 24} 40V{H - 40}" stroke="{c["line"]}" stroke-width="1.5"/>')
        ay = y + 4
        if i == 0:  # 55 clicks fold into one
            for n in range(55):
                px, py = x + 6 + (n % 11) * 19, ay + 6 + n // 11 * 19
                f = f"0%,12%,96%,100%{{transform:none;opacity:1}}46%,84%{{transform:translate({x + 101 - px:.0f}px,{ay + 44 - py:.0f}px);opacity:{1 if n == 27 else 0}}}"
                s.add(circ(px, py, 4.5, c["sel"] if n == 27 else c["mist"] if theme == "light" else c["line"], f'class="{s.anim(f, 7, IO, abs(n % 11 - 5) * .05)}"'))
            s.add(f'<g opacity="0" class="{s.anim("0%,44%,88%,100%{opacity:0;transform:scale(.2)}56%,82%{opacity:1;transform:none}", 7, OUT)} c">{circ(x + 101, ay + 44, 30, c["sel"])}'
                  f'<path d="M{x + 89} {ay + 44}l8 9l16 -18" fill="none" stroke="{c["onsel"]}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></g>')
        elif i == 1:  # scattered information settles into one page
            s.add(rect(x, ay, 196, 88, 8, c["panel"]))
            for n in range(10):
                px, py = x + 12 + (n % 5) * 35, ay + 12 + n // 5 * 34
                ox, oy, ro = [(-8, 20, -20), (18, -8, 14), (-8, 26, 24), (20, 16, -16), (4, -6, 30), (-6, 6, 18), (22, 5, -26), (-20, -16, 12), (10, 6, -14), (0, 0, 0)][n]
                if n == 9:
                    s.add(rect(px, py, 30, 29, 4, "none", f'stroke="{c["line"]}" stroke-width="1.5" stroke-dasharray="4 4"'))
                    continue
                f = f"0%,10%,96%,100%{{transform:translate({ox}px,{oy}px) rotate({ro}deg);opacity:.55}}40%,84%{{transform:none;opacity:1}}"
                s.add(rect(px, py, 30, 29, 4, [c["you"], c["mist"], c["note"], c["blush"]][n % 4], f'class="{s.anim(f, 7, IO, n * .07)} c"'))
        else:  # seven screens open like a hand of cards
            for n in range(7):
                f = f"0%,10%,96%,100%{{transform:translateX({-n * 22}px)}}42%,84%{{transform:none}}"
                col = c["you"] if n == 6 else c["panel"]
                q = x + n * 22
                s.add(f'<g class="{s.anim(f, 7, IO, n * .04)}">{rect(q, ay, 58, 88, 7, col, f"""stroke="{c["line"]}" stroke-width="1.5" """)}'
                      + (rect(q + 10, ay + 12, 38, 28, 4, c["onyou"], 'opacity=".9"') + rect(q + 10, ay + 50, 30, 4, 2, c["onyou"]) + rect(q + 10, ay + 60, 20, 4, 2, c["onyou"]) if n == 6 else "") + "</g>")
        s.add(s.text(x - 2, y + 160, big, 58, "D"), s.text(x, y + 196, name, 17, "S"))
        for j, l in enumerate(cap):
            s.add(s.text(x, y + 222 + j * 23, l, 17, "B", c["sub"]))
    return s


# ---------------------------------------------------------------- process
def process(theme, m):
    W, H = (420, 700) if m else (840, 366)
    s = Svg(W, H, theme, "One screen moving through four stages: research notes, wireframe, prototype and shipped interface.")
    c, L = s.c, 11
    fw, fh = 174, 226
    pos = [(26, 50), (220, 50), (26, 388), (220, 388)] if m else [(36 + i * 198, 50) for i in range(4)]
    names = ["Research", "Wireframe", "Prototype", "Ship"]
    notes = [("Listen first,", "draw later"), ("Argue over boxes,", "not pixels"), ("Click it until", "it breaks"), ("Then write", "the code")]

    def beat(t, kind="up"):
        """Appear at t seconds, hold, clear just before the loop restarts."""
        a = t / L * 100
        hid = {"up": "opacity:0;transform:translateY(12px)", "pop": "opacity:0;transform:scale(.4)",
               "wipe": "opacity:1;transform:scaleX(0)"}[kind]
        org = "transform-box:fill-box;transform-origin:" + ("0 50%" if kind == "wipe" else "center")
        return s.anim(f"0%,{a:.2f}%{{{hid};animation-timing-function:{SPRING if kind == 'pop' else OUT}}}"
                      f"{a + 5:.2f}%,95%{{opacity:1;transform:none}}99%,100%{{{hid if kind != 'wipe' else 'opacity:0;transform:none'}}}", L, "linear", 0, extra=org)

    for i, (x, y) in enumerate(pos):
        t = .3 + i * 2.1
        s.add(s.text(x, y - 14, names[i], 19, "S"))
        for j, n in enumerate(notes[i]):
            s.add(s.text(x, y + fh + 28 + j * 21, n, 16, "B", c["sub"]))
        s.add(rect(x, y, fw, fh, 10, c["panel"]))
        P = x + 14
        if i == 0:
            for j, (ox, oy, r, col) in enumerate([(14, 18, -5, c["note"]), (92, 32, 4, c["mist"]), (22, 98, 3, c["blush"]), (94, 114, -4, c["note"])]):
                g = rect(x + ox, y + oy, 64, 64, 2, col) + "".join(rect(x + ox + 9, y + oy + 14 + l * 12, [44, 36, 24][l], 4, 2, c["noteink"], 'opacity=".55"') for l in range(3))
                s.add(f'<g transform="rotate({r} {x + ox + 32} {y + oy + 32})"><g class="{beat(t + j * .28, "pop")}">{g}</g></g>')
            s.add(f'<path class="{beat(t + 1.4)}" d="M{x + 50} {y + 190}q34 18 74 0" fill="none" stroke="{c["sel"]}" stroke-width="3" stroke-linecap="round"/>')
            continue
        wire, live = i == 1, i == 3
        st = f'stroke="{c["line"]}" stroke-width="2"'
        # header, media, two lines, button: the same screen at three fidelities
        if wire:
            parts = [rect(P, y + 16, 24, 24, 12, "none", st) + rect(P + 34, y + 24, 70, 8, 4, c["line"]),
                     rect(P, y + 52, fw - 28, 84, 6, "none", st) + f'<path d="M{P} {y + 52}l{fw - 28} 84M{P + fw - 28} {y + 52}l{28 - fw} 84" {st}/>',
                     rect(P, y + 150, 120, 8, 4, c["line"]) + rect(P, y + 165, 82, 8, 4, c["line"]),
                     rect(P, y + 184, fw - 28, 30, 6, "none", st)]
        else:
            scene = (rect(P, y + 52, fw - 28, 84, 8, c["mist"]) + circ(P + 108, y + 78, 13, c["note"]) +
                     f'<path d="M{P} {y + 128}L{P + 44} {y + 84}L{P + 78} {y + 116}L{P + 100} {y + 98}L{P + 146} {y + 130}V{y + 128}Q{P + 146} {y + 136} {P + 138} {y + 136}H{P + 8}Q{P} {y + 136} {P} {y + 128}Z" fill="#1F5245"/>')
            btn = rect(P, y + 184, fw - 28, 30, 8, c["sel"]) + s.text(P + (fw - 28) / 2, y + 204, "Book a trip", 14, "S", c["onsel"], "middle")
            parts = [circ(P + 12, y + 28, 12, c["blush"]) + s.text(P + 34, y + 33, "Weekend", 15, "S"), scene,
                     s.text(P, y + 158, "Hill cabin", 15, "S") + s.text(P, y + 175, "2 nights", 13, "B", c["sub"]), btn]
        for j, p in enumerate(parts):
            if live and j == 3:
                a = (t + 2) / L * 100
                press = s.anim(f"0%,{a:.2f}%,{a + 4:.2f}%,100%{{transform:none}}{a + 1.6:.2f}%{{transform:scale(.93)}}", L, "ease-out")
                p = f'<g class="{press} c">{p}</g>'
            s.add(f'<g class="{beat(t + j * .22)}">{p}</g>')
        if i == 2:
            # prototype noodle to the shipped frame
            sx, sy = x + fw - 14, y + 199
            s.add(f'<g class="{beat(t + 1.1, "pop")}">{circ(sx, sy, 7, c["panel"], f"""stroke="{c["you"]}" stroke-width="3" """)}</g>')
            tx, ty = pos[3][0], pos[3][1] + 94
            ln = 140
            a = (t + 1.3) / L * 100
            draw = s.anim(f"0%,{a:.2f}%{{stroke-dashoffset:{ln}}}{a + 6:.2f}%,95%{{stroke-dashoffset:0;opacity:1}}99%,100%{{stroke-dashoffset:0;opacity:0}}", L, IO)
            s.late = (f'<path class="{draw}" d="M{sx + 7} {sy}C{sx + 40} {sy} {tx - 34} {ty} {tx - 4} {ty}" fill="none" stroke="{c["you"]}" stroke-width="3" stroke-dasharray="{ln}"/>'
                      f'<path class="{beat(t + 1.8, "pop")}" d="M{tx - 10} {ty - 7}l9 7l-9 7" fill="none" stroke="{c["you"]}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')
        if live:
            s.add(f'<g class="{beat(t + 2.5, "pop")}">{circ(x + fw - 6, y + 6, 17, c["you"])}'
                  f'<path d="M{x + fw - 13} {y + 6}l5 5l9 -10" fill="none" stroke="{c["onyou"]}" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/></g>')
    s.add(s.late)
    # The cursor that does the work, one stop per frame. Rests on the shipped button.
    stops = [(x + fw - 52, y + 150) for x, y in pos[:3]] + [(pos[3][0] + fw - 48, pos[3][1] + 202)]
    ex, ey = stops[3]
    f = f"0%{{transform:translate({stops[0][0] - ex:.0f}px,{stops[0][1] - ey:.0f}px)}}"
    for i, (x, y) in enumerate(stops):
        a, b = (.3 + i * 2.1) / L * 100, (.3 + i * 2.1 + 1.6) / L * 100
        f += f"{a:.1f}%,{(b if i < 3 else 96):.1f}%{{transform:translate({x - ex:.0f}px,{y - ey:.0f}px)}}"
    f += f"100%{{transform:translate({stops[0][0] - ex:.0f}px,{stops[0][1] - ey:.0f}px)}}"
    s.add(f'<g transform="translate({ex} {ey})">{s.cursor("Viraj", c["sel"], c["onsel"], s.anim(f, L, IO))}</g>')
    return s


# ---------------------------------------------------------------- project illustrations (300 x 170 stage)
def art_mobiliiq(s):
    c, o = s.c, []
    hs, vs = [40, 92, 140], [54, 150, 242]
    o += [rect(0, y - 9, 300, 18, 0, c["soft"]) for y in hs] + [rect(x - 9, 0, 18, 170, 0, c["soft"]) for x in vs]
    jam = s.anim("0%,20%,100%{opacity:1}50%,85%{opacity:0}", 7, "ease-in-out")
    o.append(rect(63, 88, 78, 8, 4, c["you"]))
    o.append(rect(63, 88, 78, 8, 4, c["sel"], f'class="{jam}"'))
    ping = s.anim("0%{opacity:.7;transform:scale(.4)}100%{opacity:0;transform:scale(1.6)}", 1.8, OUT)
    o.append(f'<g class="{jam}">{circ(150, 92, 22, "none", f"""class="{ping} c" stroke="{c["sel"]}" stroke-width="3" """)}{circ(150, 92, 8, c["sel"])}</g>')
    for y, d, t, col, rev in [(40, 5, 0, c["ink"], 0), (40, 5, -2.4, c["you"], 0), (140, 6, -1, c["ink"], 1), (140, 6, -4, c["note"], 1), (92, 7, -3, c["ink"], 0)]:
        a, b = (-168, 168) if not rev else (168, -168)
        o.append(rect(141, y - 5, 18, 10, 4, col, f'class="{s.anim(f"from{{transform:translateX({a}px)}}to{{transform:translateX({b}px)}}", d, "linear", t)}"'))
    # response unit drives to the junction and clears it
    unit = s.anim("0%,12%{transform:translate(0,94px)}42%,70%{transform:none}92%,100%{transform:translate(0,-130px)}", 7, IO)
    o.append(f'<g class="{unit}">{rect(144, 106, 12, 20, 4, c["you"])}{rect(146, 113, 8, 4, 2, "#FFFFFF")}</g>')
    return "".join(o)


def art_rag(s):
    c, o = s.c, []
    tags = ["PDF", "DOC", "IMG", "WAV"]
    hits = {1: 2, 3: 4}
    for i, t in enumerate(tags):
        x = 18 + i * 69
        g = rect(x, 74, 58, 76, 7, c["panel"], f'stroke="{c["line"]}" stroke-width="2"') + s.text(x + 29, 98, t, 15, "S", anchor="middle")
        g += "".join(rect(x + 10, 110 + l * 11, [38, 30, 22][l], 5, 2.5, c["line"]) for l in range(3))
        if i in hits:
            h = s.anim("0%,38%,94%,100%{opacity:0;transform:scaleX(0)}46%,88%{opacity:1;transform:none}", 6, OUT, i * .16, extra="transform-box:fill-box;transform-origin:0 50%")
            g += rect(x + 8, 107, 42, 11, 3, c["note"], f'class="{h}"')
            lift = s.anim("0%,38%,94%,100%{transform:none}48%,88%{transform:translateY(-8px)}", 6, SPRING, i * .16)
            g = f'<g class="{lift}">{g}</g>'
        o.append(g)
    o.append(rect(18, 18, 265, 38, 19, c["panel"], f'stroke="{c["ink"]}" stroke-width="2"') + circ(40, 36, 7, "none", f'stroke="{c["ink"]}" stroke-width="2.5"') + f'<path d="M45 41l6 6" stroke="{c["ink"]}" stroke-width="2.5" stroke-linecap="round"/>')
    q = "meeting notes, May"
    n = len(q)
    o.append('<g>')
    pen = 62
    for i, ch in enumerate(q):
        if ch != " ":
            a = 5 + i * 1.3
            o.append(f'<g class="{s.anim(f"0%,{a:.1f}%{{opacity:0}}{a + .1:.1f}%,95%{{opacity:1}}97%,100%{{opacity:0}}", 6, "linear")}">{s.text(pen, 42, ch, 17, "B")}</g>')
        pen += measure(ch, 17, "B")
    o.append('</g>')
    o.append(rect(8, 66, 4, 92, 2, c["sel"], f'opacity="0" class="{s.anim("0%,28%{opacity:0;transform:none}30%{opacity:1;transform:none}46%{opacity:1;transform:translateX(280px)}48%,100%{opacity:0;transform:translateX(280px)}", 6, IO)}"'))
    return "".join(o)


def art_collision(s):
    c, L = s.c, 4.2
    o = []
    for sign, col, cx in ((-1, c["sel"], 112), (1, c["you"], 188)):
        mv = s.anim(f"0%,100%{{transform:translateX({sign * 66}px);animation-timing-function:cubic-bezier(.6,0,1,.6)}}"
                    f"36%{{transform:none;animation-timing-function:ease-out}}40%{{transform:translateX({-sign * 5}px) scale(.84,1.12);animation-timing-function:{SPRING}}}52%{{transform:none;animation-timing-function:{IO}}}", L, "linear")
        o.append(circ(cx, 72, 38, col, f'class="{mv} c"'))
    for i in range(7):
        ox, oy = [(-58, -40), (-22, -56), (22, -56), (58, -40), (-44, 34), (44, 34), (0, 46)][i]
        o.append(rect(150 + ox - 4, 72 + oy - 4, 8, 8, 2, c["note"] if i % 2 else c["ink"],
                      f'opacity="0" class="{s.anim(f"0%,38%{{opacity:0;transform:translate({-ox}px,{-oy}px)}}42%{{opacity:1}}62%,100%{{opacity:0;transform:none}}", L, OUT)}"'))
    x = 20
    for i, w in enumerate(["small", "models", "real", "AI"]):
        wd = measure(w, 17, "S") + 22
        a = 40 + i * 6
        o.append(f'<g class="{s.anim(f"0%,{a}%{{opacity:0;transform:translateY(-16px) scale(.6)}}{a + 9}%,95%{{opacity:1;transform:none}}100%{{opacity:0;transform:none}}", L, SPRING)} c">'
                 f'{rect(x, 126, wd, 32, 8, c["panel"], f"""stroke="{c["line"]}" stroke-width="2" """)}{s.text(x + 11, 148, w, 17, "S")}</g>')
        x += wd + 8
    return "".join(o)


def art_anime(s):
    c, L = s.c, 4.8
    o = []
    lunge = lambda sg: s.anim(f"0%,30%{{transform:none}}36%{{transform:translateX({-sg * 10}px)}}42%{{transform:translateX({sg * 14}px)}}56%,100%{{transform:none}}", L, OUT)
    o.append(f'<g class="{lunge(1)}"><path d="M14 40H158L122 150H14Z" fill="{c["sel"]}"/><path d="M40 128L78 60L88 84L112 62L82 132L70 108Z" fill="{c["note"]}"/></g>')
    o.append(f'<g class="{lunge(-1)}"><path d="M178 40H286V150H142Z" fill="{c["you"]}"/><path d="M252 56a36 36 0 1 0 8 62a28 28 0 1 1 -8 -62Z" fill="#CFF5EC"/></g>')
    shake = s.anim("0%,40%{opacity:0;transform:scale(.2)}44%{opacity:1;transform:scale(1.25) rotate(8deg)}54%,90%{opacity:1;transform:none}96%,100%{opacity:0;transform:scale(.2)}", L, OUT)
    star = "M150 58L160 80L184 74L172 95L188 114L164 114L156 138L143 117L119 126L129 103L112 84L137 83Z"
    o.append(f'<g class="{shake} c"><path d="{star}" fill="{c["panel"]}" stroke="{c["ink"]}" stroke-width="3" stroke-linejoin="round"/>{s.text(150, 104, "VS", 21, "S", c["ink"], "middle")}</g>')
    for x, org, a, b, col in ((14, "0 50%", .72, .5, c["sel"]), (160, "100% 50%", .86, .34, c["you"])):
        o.append(rect(x, 16, 126, 12, 6, c["soft"]))
        o.append(rect(x, 16, 126, 12, 6, col, f'class="{s.anim(f"0%,42%{{transform:scaleX({a})}}52%,90%{{transform:scaleX({b})}}100%{{transform:scaleX({a})}}", L, OUT, extra=f"transform:scaleX({a});transform-box:fill-box;transform-origin:{org}")}"'))
    return "".join(o)


PROJECTS = {
    "mobiliiq": ("MobiliiQ", ["Spots traffic bottlenecks and sends", "the nearest unit, in simulation."], "JavaScript", art_mobiliiq),
    "omnisearch": ("OmniSearch", ["Searches your PDFs, images and", "audio without leaving your laptop."], "Python", art_rag),
    "collision": ("Collision", ["A compact language model with its", "own NLP toolkit, for edge devices."], "Python", art_collision),
    "animeverse": ("Anime Verse", ["A real-time 1v1 crossover battle", "game you play in the browser."], "TypeScript", art_anime),
}


POSTER = {"mobiliiq": (YELLOW, INK), "omnisearch": (GREEN, PAPER), "collision": (PINK, INK), "animeverse": (INK, PAPER)}


def project(key):
    title, desc, lang, art = PROJECTS[key]
    bg, fg = POSTER[key]

    def make(theme, m):
        W, x0 = (420, 20) if m else (840, 36)
        s = Svg(W, 100, "light", f"{title}: {' '.join(desc)} {lang}.", bg=False)
        size = min((W - 2 * x0) / measure(title, 1, "D"), 104 if m else 200)
        base = x0 + size * .72
        top = base + size * (.30 if "Q" in title else .16) + (8 if m else 14)
        k = (W - 2 * x0) / 300 if m else 420 / 300
        ah = 170 * k
        s.h = round(top + ah + (152 if m else 36))
        s.add(rect(0, 0, W, s.h, 14, bg))
        s.add(s.text(x0 - size * .03, base, title, size, "D", fg))
        ax = x0 if m else W - x0 - 420
        s.add(f'<defs><clipPath id="st"><rect width="300" height="170" rx="6"/></clipPath></defs>'
              f'<g transform="translate({ax:.1f} {top:.1f}) scale({k:.4f})" clip-path="url(#st)">{rect(0, 0, 300, 170, 6, PAPER)}{art(s)}</g>')
        ty = top + ah + 34 if m else top + 24
        lines = desc if m else WRAP[key]
        for i, d in enumerate(lines):
            s.add(s.text(x0, ty + i * (27 if m else 31), d, 20 if m else 24, "B", fg))
        ly = s.h - 26 if m else s.h - x0 - 4
        fs = 18 if m else 22
        s.add(s.text(x0, ly, "View code", fs, "S", fg))
        ax2 = x0 + measure("View code", fs, "S") + 12
        nud = s.anim("0%,60%,100%{transform:none}75%{transform:translateX(9px)}88%{transform:translateX(-1px)}", 3, IO)
        s.add(f'<path class="{nud}" d="M{ax2:.1f} {ly - fs * .35:.1f}h24m-8 -8l8 8l-8 8" fill="none" stroke="{fg}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')
        s.add(s.text(W - x0, ly, lang, fs, "B", fg, "end") if m else s.text(x0, ly - 34, lang, 19, "B", fg))
        return s
    return make


WRAP = {"mobiliiq": ["Spots traffic bottlenecks", "and sends the nearest", "unit, in simulation."],
        "omnisearch": ["Searches your PDFs,", "images and audio without", "leaving your laptop."],
        "collision": ["A compact language", "model with its own NLP", "toolkit, for edge devices."],
        "animeverse": ["A real-time 1v1", "crossover battle game", "you play in the browser."]}


# ---------------------------------------------------------------- tools
MAIN_TOOLS = [("Figma", "Design and prototype"), ("Stitch", "Prompt to first UI"), ("Antigravity", "Build with agents"), ("Claude Code", "Ship from the terminal")]
MORE_TOOLS = [("Code", ["React", "Next.js", "TypeScript", "Tailwind CSS", "Python"]),
              ("Data and hosting", ["Firebase", "MySQL", "GitHub", "Vercel", "Netlify"]),
              ("AI", ["Claude", "ChatGPT", "Lovable", "Replit"]),
              ("Planning", ["Notion", "Jira", "Miro", "Canva"])]


def tool_art(s, i, x, y, w, h):
    """Each tool moves the way its name or job suggests. Drawn motifs, not logos."""
    c, cx, cy = s.c, x + w / 2, y + h / 2
    if i == 0:  # a shape being resized, handles in step
        D, k = 4, 26
        o = rect(cx - 30, cy - 26, 60, 52, 0, c["mist"], f'class="{s.anim("0%,15%,100%{transform:none}45%,70%{transform:scaleX(1.8667)}", D)} c"')
        o += "".join(f'<path class="{s.anim(f"0%,15%,100%{{transform:none}}45%,70%{{transform:translateX({sg * k}px)}}", D)}" d="M{cx + sg * 30} {cy - 26}v52" stroke="{c["sel"]}" stroke-width="2"/>' for sg in (-1, 1))
        o += "".join(f'<path class="{s.anim("0%,15%,100%{transform:none}45%,70%{transform:scaleX(1.8667)}", D)} c" d="M{cx - 30} {cy + sg * 26}h60" stroke="{c["sel"]}" stroke-width="2"/>' for sg in (-1, 1))
        for sg in (-1, 1):
            m = s.anim(f"0%,15%,100%{{transform:none}}45%,70%{{transform:translateX({sg * k}px)}}", D)
            o += "".join(rect(cx + sg * 30 - 5, cy + v * 26 - 5, 10, 10, 1, c["panel"], f'class="{m}" stroke="{c["sel"]}" stroke-width="2"') for v in (-1, 1))
        return o
    if i == 1:  # a running stitch joins two patches
        run = s.anim("from{stroke-dashoffset:40}to{stroke-dashoffset:0}", 1.6, "linear")
        near = lambda sg: s.anim(f"0%,100%{{transform:translateX({sg * 7}px)}}40%,80%{{transform:none}}", 4)
        return (f'<g class="{near(-1)}">{rect(cx - 58, cy - 28, 58, 56, 6, c["note"])}</g><g class="{near(1)}">{rect(cx, cy - 28, 58, 56, 6, c["blush"])}</g>'
                f'<path class="{run}" d="M{cx - 44} {cy + 14}C{cx - 22} {cy - 30} {cx + 22} {cy + 30} {cx + 44} {cy - 14}" fill="none" stroke="{c["noteink"]}" stroke-width="4" stroke-linecap="round" stroke-dasharray="11 9"/>')
    if i == 2:  # blocks ignore gravity
        o = rect(cx - 50, cy + 36, 100, 5, 2.5, c["line"])
        for j, (ox, z, col) in enumerate([(-42, 24, c["you"]), (-12, 30, c["sel"]), (22, 20, c["note"])]):
            up = [30, 40, 50][j]
            f = f"0%,12%,100%{{transform:none}}50%{{transform:translateY(-{up}px) rotate({[-14, 10, 24][j]}deg)}}62%{{transform:translateY(-{up - 6}px) rotate({[-10, 6, 30][j]}deg)}}"
            o += f'<g class="{s.anim(f, 5, IO, j * .18)} c">{rect(cx + ox, cy + 35 - z, z, z, 5, col)}</g>'
        return o
    o = rect(cx - 66, cy - 36, 132, 72, 8, "#17171B", f'stroke="{c["line"]}" stroke-width="1.5"')  # terminal
    o += f'<path d="M{cx - 54} {cy - 23}l6 6l-6 6" fill="none" stroke="#FF6A4D" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
    pen, a = cx - 40, 4
    for ch in "ship it":
        if ch != " ":
            o += f'<g class="{s.anim(f"0%,{a}%{{opacity:0}}{a + .1}%,94%{{opacity:1}}96%,100%{{opacity:0}}", 5, "linear")}">{s.text(pen, cy - 11, ch, 16, "S", "#F3F3F5")}</g>'
        pen, a = pen + measure(ch, 16, "S"), a + 3
    for j, (wd, col) in enumerate([(84, "#6B6E78"), (58, "#6B6E78")]):
        b = 34 + j * 9
        o += rect(cx - 54, cy + 2 + j * 12, wd, 5, 2.5, col, f'class="{s.anim(f"0%,{b}%{{transform:scaleX(0)}}{b + 8}%,94%{{transform:none;opacity:1}}96%,100%{{transform:none;opacity:0}}", 5, OUT, extra="transform-box:fill-box;transform-origin:0 50%")}"')
    o += f'<path class="{s.anim("0%,56%{opacity:0;stroke-dashoffset:24}57%{opacity:1;stroke-dashoffset:24}64%,94%{opacity:1;stroke-dashoffset:0}96%,100%{opacity:0;stroke-dashoffset:0}", 5)}" d="M{cx + 40} {cy + 18}l5 5l10 -11" stroke-dasharray="24" fill="none" stroke="#2CC4AB" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/>'
    return o


def tools(theme, m):
    W = 420 if m else 840
    fw, fh = 174, 122
    pos = [(26, 26), (220, 26), (26, 222), (220, 222)] if m else [(36 + i * 198, 32) for i in range(4)]
    left, right = pos[0][0], W - pos[0][0]
    top, rh = pos[-1][1] + fh + 72, 74 if m else 50
    s = Svg(W, top + len(MORE_TOOLS) * rh + 18, theme,
            "Tools I use: " + ", ".join([n for n, _ in MAIN_TOOLS] + [t for _, g in MORE_TOOLS for t in g]) + ".")
    c = s.c
    for i, ((x, y), (name, job)) in enumerate(zip(pos, MAIN_TOOLS)):
        s.add(rect(x, y, fw, fh, 10, c["panel"]), tool_art(s, i, x, y, fw, fh),
              s.text(x, y + fh + 27, name, 20, "S"), s.text(x, y + fh + 48, job, 15, "B", c["sub"]))
    for i, (group, items) in enumerate(MORE_TOOLS):
        y = top + i * rh
        s.add(f'<path d="M{left} {y}H{right}" stroke="{c["line"]}" stroke-width="1.5"/>')
        # a highlight travels down the index, one line at a time
        glide = s.anim("0%,24%,100%{transform:scaleX(0);opacity:1}10%,16%{transform:none;opacity:1}23%{transform:none;opacity:0}", 8, IO, i * 1.6, extra=f"transform-origin:{left}px 0")
        s.add(f'<path opacity="0" class="{glide}" d="M{left} {y}H{right}" stroke="{c["sel"]}" stroke-width="2"/>')
        s.add(s.text(left, y + (28 if m else 32), group, 16 if m else 18, "B", c["sub"]))
        x, ty = (left, y + 54) if m else (left + 198, y + 32)
        for t in items:
            fs = 15 if m else 18
            s.add(s.text(x, ty, t, fs, "S"))
            x += measure(t, fs, "S") + (13 if m else 26)
    return s


# ---------------------------------------------------------------- links
def link(label, primary):
    def make(theme, m):
        w = round(measure(label, 19, "S") + 78)
        s = Svg(w, 54, theme, label, bg=False)
        c = s.c
        bg, fg = (c["sel"], c["onsel"]) if primary else (c["canvas"], c["ink"])
        nud = s.anim("0%,55%,100%{transform:none}70%{transform:translate(4px,-4px)}84%{transform:translate(-1px,1px)}", 3.2, IO)
        s.add(rect(1, 1, w - 2, 52, 14, bg), s.text(24, 34, label, 19, "S", fg),
              f'<path class="{nud}" d="M{w - 40} 34l13 -13m-10 0h10v10" fill="none" stroke="{fg}" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>')
        return s
    return make


PANELS = {"results": results, "link-resume": link("Resume", False), "process": process, "tools": tools, "link-portfolio": link("See my portfolio", True), "link-linkedin": link("LinkedIn", False)}
PANELS |= play.PANELS
# Posters carry their own colour, so one file serves both themes.
POSTERS = {"hero": hero(False), "hero-still": hero(True)} | {k: project(k) for k in PROJECTS}

if __name__ == "__main__":
    DEST.mkdir(parents=True, exist_ok=True)
    for name, fn in PANELS.items():
        for theme in ("light", "dark"):
            for m in ((False,) if name.startswith(("link", "play")) else (False, True)):
                out = DEST / f"{name}-{theme}{'-m' if m else ''}.svg"
                out.write_text(fn(theme, m).render(), encoding="utf-8")
                print(f"{out.name:32}{out.stat().st_size / 1024:6.1f} KB")
    for name, fn in POSTERS.items():
        for m in (False, True):
            out = DEST / f"{name}{'-m' if m else ''}.svg"
            out.write_text(fn("light", m).render(), encoding="utf-8")
            print(f"{out.name:32}{out.stat().st_size / 1024:6.1f} KB")
    if len(sys.argv) == 1:
        play.write_pages()
