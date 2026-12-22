"""Tiny SVG kit: outlined type, themes and shared motion. Standard library only."""
import json
from pathlib import Path

GLYPHS = json.loads((Path(__file__).parent / "glyphs.json").read_text(encoding="utf-8"))

THEMES = {
    "light": dict(canvas="#ECEDEF", dot="#D2D4D9", ink="#17171B", sub="#555761", panel="#FFFFFF",
                  line="#C6C8CF", soft="#DDDFE4", sel="#D93A1C", onsel="#FFFFFF", you="#007A68",
                  onyou="#FFFFFF", note="#FFD449", noteink="#2B2410",
                  heat=["#DCDEE3", "#F6BBAF", "#EF8A75", "#E35B3E", "#B92B10"]),
    "dark": dict(canvas="#17181B", dot="#2B2D33", ink="#F3F3F5", sub="#A9ACB6", panel="#24262B",
                 line="#444751", soft="#30333A", sel="#FF6A4D", onsel="#1B0D09", you="#2CC4AB",
                 onyou="#04211C", note="#FFD449", noteink="#2B2410",
                 heat=["#26282E", "#5A2A20", "#96402D", "#DB573C", "#FF9B85"]),
}

OUT = "cubic-bezier(.16,1,.3,1)"      # settle
IO = "cubic-bezier(.65,0,.2,1)"       # travel
SPRING = "cubic-bezier(.34,1.56,.64,1)"  # overshoot


def measure(s, size, font="B"):
    f = GLYPHS[font]
    return sum(f["g"][c][0] + f["k"].get(s[i:i + 2], 0) for i, c in enumerate(s)) * size / 1000


class Svg:
    def __init__(self, w, h, theme, title, bg=True):
        self.w, self.h, self.c, self.title = w, h, THEMES[theme], title
        self.used, self.body, self.css, self.n = {}, [], [], 0
        if bg:
            self.add(f'<defs><pattern id="dots" width="20" height="20" patternUnits="userSpaceOnUse">'
                     f'<circle cx="10" cy="10" r="1.1" fill="{self.c["dot"]}"/></pattern></defs>'
                     f'<rect width="{w}" height="{h}" rx="14" fill="{self.c["canvas"]}"/>'
                     f'<rect width="{w}" height="{h}" rx="14" fill="url(#dots)"/>')

    def add(self, *parts):
        self.body.extend(parts)

    def glyph(self, font, ch):
        return self.used.setdefault((font, ch), f"{font}{ord(ch):x}")

    def text(self, x, y, s, size, font="B", fill=None, anchor="start"):
        """Return outlined text as markup."""
        fill = fill or self.c["ink"]
        w = measure(s, size, font)
        x -= {"start": 0, "middle": w / 2, "end": w}[anchor]
        f, pen, out = GLYPHS[font], 0, []
        for i, ch in enumerate(s):
            if ch != " ":
                out.append(f'<use href="#{self.glyph(font, ch)}" x="{pen}"/>')
            pen += f["g"][ch][0] + f["k"].get(s[i:i + 2], 0)
        return f'<g transform="translate({x:.1f} {y:.1f}) scale({size / 1000:.4f})" fill="{fill}">{"".join(out)}</g>'

    def anim(self, frames, dur, ease=IO, delay=0, loop=True, extra=""):
        """Register keyframes and return a class name. Base state is always the resting state."""
        self.n += 1
        name = f"a{self.n}"
        self.css.append(f"@keyframes {name}{{{frames}}}"
                        f".{name}{{animation:{name} {dur}s {ease} {delay}s {'infinite' if loop else '1'} both;{extra}}}")
        return name

    def cursor(self, label, color, on, cls="", inner=""):
        w = measure(label, 14, "S") + 18
        return (f'<g class="{cls}"><g class="{inner}"><path d="M0 0V20L5.4 15.2 9 23 12.6 21.3 9.1 13.7 16.2 13.4Z" '
                f'fill="{color}" stroke="{self.c["panel"]}" stroke-width="1.5" stroke-linejoin="round"/>'
                f'<rect x="14" y="22" width="{w:.1f}" height="24" rx="6" fill="{color}"/>'
                f'{self.text(23, 39, label, 14, "S", on)}</g></g>')

    def render(self):
        defs = "".join(f'<path id="{i}" d="{GLYPHS[f]["g"][c][1]}"/>' for (f, c), i in self.used.items())
        css = (".c{transform-box:fill-box;transform-origin:center}" + "".join(self.css) +
               "@media (prefers-reduced-motion:reduce){*{animation:none!important}}")
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" '
                f'height="{self.h}" role="img" aria-label="{self.title}"><title>{self.title}</title>'
                f'<style>{css}</style><defs>{defs}</defs>{"".join(self.body)}</svg>\n')
