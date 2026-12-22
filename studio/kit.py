"""Tiny SVG kit: outlined type, themes and shared motion. Standard library only."""
import json
from pathlib import Path

GLYPHS = json.loads((Path(__file__).parent / "glyphs.json").read_text(encoding="utf-8"))

THEMES = {
    "light": dict(canvas="#EFF1EF", ink="#141816", sub="#535B57", panel="#FFFFFF", line="#C5CBC7", soft="#DFE4E0",
                  sel="#B23A1E", onsel="#FFFFFF", you="#1F5245", onyou="#FFFFFF", note="#E3BC62", noteink="#2B2410",
                  mist="#BCD5CB", blush="#E9BFB1", heat=["#DDE2DE", "#B4CDC3", "#7FA899", "#477A69", "#1F5245"]),
    "dark": dict(canvas="#131715", ink="#F1F4F1", sub="#A5AEA9", panel="#1F2522", line="#414A45", soft="#2B322E",
                 sel="#FF8563", onsel="#220D06", you="#84C5AF", onyou="#0B211A", note="#E3BC62", noteink="#2B2410",
                 mist="#BCD5CB", blush="#E9BFB1", heat=["#222825", "#2C4A40", "#3F705F", "#5F9C88", "#9ADBC5"]),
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
            self.add(f'<rect width="{w}" height="{h}" rx="14" fill="{self.c["canvas"]}"/>')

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
