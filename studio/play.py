"""The quiz: draws the A/B cards and writes one page per answer history, so the score needs no script."""
import re
from itertools import product
from pathlib import Path
from kit import Svg, measure, OUT, IO, SPRING

ROOT = Path(__file__).parent.parent
ROUNDS = [
    dict(ask="Someone taps delete. Which dialog would you ship?", good="b",
         alts=("Dialog: Are you sure? Buttons: No, Yes.", "Dialog: Delete this project? Buttons: Keep it, Delete project."),
         why="The buttons in B say what they do. In A you have to reread the question to know what “Yes” means, and people in a hurry don't reread."),
    dict(ask="Someone taps save. Which button would you ship?", good="a",
         alts=("Save button that shows a spinner, then a tick and Saved.", "Save button that is tapped three times and never responds."),
         why="A answers the tap straight away, then confirms the result. B may be saving just as fast, but with no response people tap again, and again."),
    dict(ask="Someone mistypes their email. Which form would you ship?", good="b",
         alts=("Form with a banner at the top: Error, invalid input.", "Form with a note under the email field: Add the @ sign."),
         why="B puts the message where the problem is and says how to fix it. A leaves people hunting for what went wrong."),
]


def box(x, y, w, h, r, fill, extra=""):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{fill}" {extra}/>'


def button(s, x, y, w, label, main):
    c = s.c
    return (box(x, y, w, 50, 11, c["sel"] if main else c["soft"]) +
            s.text(x + w / 2, y + 32, label, 19, "S", c["onsel"] if main else c["ink"], "middle"))


def pointer(s, x, y, cls):
    return (f'<g transform="translate({x} {y})"><path class="{cls}" d="M0 0V26L7 19.8 11.7 30 16.4 27.7 11.8 17.8 21 17.4Z" '
            f'fill="{s.c["ink"]}" stroke="{s.c["panel"]}" stroke-width="2" stroke-linejoin="round"/></g>')


def card(n, opt):
    def make(theme, m):
        s = Svg(400, 330, theme, f"Option {opt.upper()}. {ROUNDS[n]['alts'][opt == 'b']}")
        c = s.c
        s.add(box(20, 20, 360, 226, 14, c["panel"]))
        if n == 0:
            head, sub, no, yes = (("Are you sure?", "This can't be undone.", "No", "Yes") if opt == "a" else
                                  ("Delete this project?", "Its 12 files go too.", "Keep it", "Delete project"))
            s.add(s.text(44, 78, head, 30, "S"), s.text(44, 112, sub, 20, "B", c["sub"]))
            split = 148 if opt == "a" else 110
            s.add(button(s, 44, 170, split, no, False), button(s, 44 + split + 12, 170, 312 - split - 12, yes, True))
            if opt == "a":  # hesitates between the two
                f = "0%,8%{transform:none}28%,40%{transform:translateX(-160px)}58%,68%{transform:none}84%,92%{transform:translateX(-160px)}100%{transform:none}"
            else:
                f = "0%,10%,100%{transform:translate(-40px,-60px)}40%,80%{transform:none}"
            s.add(pointer(s, 290, 200, s.anim(f, 5, IO)))
        elif n == 1:
            s.add(s.text(44, 78, "Edit profile", 30, "S"), box(44, 100, 312, 12, 6, c["soft"]), box(44, 124, 220, 12, 6, c["soft"]))
            if opt == "a":
                L = 5
                s.add(f'<g class="{s.anim("0%,18%,30%,100%{transform:none}22%{transform:scale(.95)}", L, OUT)} c">{box(44, 170, 312, 50, 11, c["sel"])}</g>',
                      f'<g opacity="0" class="{s.anim("0%,22%,93%,100%{opacity:1}26%,90%{opacity:0}", L)}">{s.text(200, 202, "Save", 19, "S", c["onsel"], "middle")}</g>',
                      f'<g opacity="0" class="{s.anim("0%,24%,52%,100%{opacity:0}28%,48%{opacity:1}", L)}"><circle cx="200" cy="195" r="12" fill="none" stroke="{c["onsel"]}" stroke-width="3.4" stroke-dasharray="50 26" class="{s.anim("to{transform:rotate(360deg)}", .8, "linear")} c"/></g>')
                w = measure("Saved", 19, "S")
                s.add(f'<g class="{s.anim("0%,50%,94%,100%{opacity:0;transform:translateY(8px)}58%,88%{opacity:1;transform:none}", L, OUT)}">'
                      f'<path d="M{200 - w / 2 - 16:.1f} 195l6 7l12 -14" fill="none" stroke="{c["onsel"]}" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>{s.text(200 + 14, 202, "Saved", 19, "S", c["onsel"], "middle")}</g>')
                f = "0%,100%{transform:translate(40px,30px)}16%,26%{transform:none}40%,90%{transform:translate(40px,30px)}"
            else:
                L = 5
                s.add(button(s, 44, 170, 312, "Save", True))
                f = "0%,100%{transform:translate(40px,30px)}14%,18%,24%{transform:none}21%{transform:translateY(5px)}44%,54%{transform:none}48%,51%{transform:translateY(5px)}62%,72%{transform:none}65%,69%{transform:translateY(5px)}88%{transform:translate(40px,30px)}"
            s.add(pointer(s, 268, 200, s.anim(f, L, IO)))
        else:
            err = lambda: s.anim("0%,30%,95%,100%{opacity:0;transform:translateY(-8px)}38%,90%{opacity:1;transform:none}", 5, OUT)
            top = 104 if opt == "a" else 62
            if opt == "a":
                s.add(f'<g class="{err()}">{box(44, 40, 312, 46, 9, c["sel"])}{s.text(60, 70, "Error: invalid input", 19, "S", c["onsel"])}</g>')
            s.add(s.text(44, top + 14, "Email", 19, "S"), box(44, top + 26, 312, 52, 10, c["canvas"], f'stroke="{c["line"]}" stroke-width="2"'),
                  s.text(60, top + 59, "maya.example.com", 20, "B"))
            if opt == "b":
                s.add(f'<g class="{err()}">{box(44, top + 26, 312, 52, 10, "none", f"""stroke="{c["sel"]}" stroke-width="3" """)}'
                      f'{s.text(44, top + 108, "Add the @ sign, like", 19, "S", c["sel"])}{s.text(44, top + 133, "maya@example.com", 19, "S", c["sel"])}</g>')
            else:
                s.add(box(44, 200, 312, 26, 8, c["soft"]))
        lab = f"Ship {opt.upper()}"
        nud = s.anim("0%,55%,100%{transform:none}72%{transform:translateX(7px)}86%{transform:translateX(-1px)}", 3.2, IO, .3 if opt == "b" else 0)
        w = measure(lab, 30, "E")
        s.add(s.text(24, 299, lab, 30, "E", c["sel"]),
              f'<path class="{nud}" d="M{24 + w + 14:.1f} 289h26m-9 -9l9 9l-9 9" fill="none" stroke="{c["sel"]}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')
        return s
    return make


def score(k):
    def make(theme, m):
        W, H = (420, 210) if m else (840, 216)
        s = Svg(W, H, theme, f"You matched {k} of 3.")
        c = s.c
        size = 76 if m else 118
        s.add(s.text(28 if m else 44, H * (.56 if m else .69), f"{k} of 3", size, "E"))
        r = 13 if m else 22
        for i in range(3):
            x, y = (42 + i * 40, H - 42) if m else (W - 226 + i * 70, H * .5)
            pop = s.anim("0%{opacity:0;transform:scale(.2)}100%{opacity:1;transform:none}", .7, SPRING, .4 + i * .3, False)
            s.add(f'<circle cx="{x}" cy="{y:.1f}" r="{r}" fill="none" stroke="{c["line"]}" stroke-width="2"/>')
            if i < k:
                s.add(f'<circle cx="{x}" cy="{y:.1f}" r="{r}" fill="{c["you"]}" class="{pop} c"/>')
                for j, (ox, oy) in enumerate([(0, -40), (35, -20), (35, 20), (0, 40), (-35, 20), (-35, -20)]):
                    q = r / 22
                    f = f"0%{{opacity:0;transform:translate({-ox * q:.0f}px,{-oy * q:.0f}px)}}20%{{opacity:1}}100%{{opacity:0;transform:none}}"
                    s.add(f'<circle opacity="0" cx="{x + ox * q:.1f}" cy="{y + oy * q:.1f}" r="{4 * q:.1f}" fill="{c["note"] if j % 2 else c["sel"]}" class="{s.anim(f, .9, OUT, .6 + i * .3, False)}"/>')
        return s
    return make


PANELS = {f"play-{n + 1}{o}": card(n, o) for n in range(3) for o in "ab"}
PANELS |= {f"score-{k}": score(k) for k in range(4)}


def pair(n, history, base, pages):
    """Two cards side by side; each links to the page for that answer."""
    out = []
    for o, alt in zip("ab", ROUNDS[n]["alts"]):
        nxt = history + ("y" if o == ROUNDS[n]["good"] else "n")
        img = f"{base}assets/studio/play-{n + 1}{o}"
        out.append(f'<a href="{pages}{n + 1}-{nxt}.md"><picture><source media="(prefers-color-scheme: dark)" srcset="{img}-dark.svg">'
                   f'<img src="{img}-light.svg" alt="Option {o.upper()}. {alt}" width="49%"></picture></a>')
    return "<p>\n" + "\n".join(out) + "\n</p>\n"


def page(history):
    n, right = len(history) - 1, history[-1] == "y"
    q = ROUNDS[n]
    pick = q["good"] if right else ("a" if q["good"] == "b" else "b")
    out = f"# {'Same here' if right else 'I went the other way'}\n\n"
    out += f"You picked {pick.upper()}. {'So would I.' if right else 'I’d ship ' + q['good'].upper() + '.'} {q['why']}\n\n"
    if n < 2:
        out += f"## Round {n + 2} of 3\n\n{ROUNDS[n + 1]['ask']}\n\n" + pair(n + 1, history, "../", "")
    else:
        k = history.count("y")
        b = f"../assets/studio/score-{k}"
        line = ["Not one match. I’d like to hear your reasons, honestly.", "One match. We’d have a good debate.",
                "Two out of three. We’d get along.", "Every one. We should work together."][k]
        out += (f'<picture><source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="{b}-dark-m.svg"><source media="(max-width: 600px)" srcset="{b}-light-m.svg">'
                f'<source media="(prefers-color-scheme: dark)" srcset="{b}-dark.svg"><img src="{b}-light.svg" alt="You matched {k} of 3" width="100%"></picture>\n\n'
                f"{line}\n\n[See my portfolio](https://virajrpm.netlify.app/) · [Message me on LinkedIn](https://linkedin.com/in/viraj2006) · [Play again](https://github.com/viraj3106#which-one-would-you-ship)\n")
    return out + ("\n[Back to my profile](https://github.com/viraj3106)\n" if n < 2 else "")


def write_pages():
    d = ROOT / "play"
    d.mkdir(exist_ok=True)
    for n in range(1, 4):
        for h in product("yn", repeat=n):
            h = "".join(h)
            (d / f"{n}-{h}.md").write_text(page(h), encoding="utf-8")
    readme = ROOT / "README.md"
    t = readme.read_text(encoding="utf-8")
    new = f"<!-- play:start -->\n{ROUNDS[0]['ask']} Pick one and I'll tell you what I'd do. Three rounds.\n\n{pair(0, '', '', 'play/')}<!-- play:end -->"
    t, hits = re.subn(r"<!-- play:start -->.*?<!-- play:end -->", lambda _: new, t, flags=re.S)
    assert hits == 1, "README needs the play markers"
    readme.write_text(t, encoding="utf-8")
