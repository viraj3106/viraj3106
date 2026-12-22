"""Draw the contribution panel from the public calendar: python3 studio/activity.py USER OUTDIR"""
import re
import sys
import urllib.request
from datetime import date
from pathlib import Path
from kit import Svg, OUT


def fetch(user):
    req = urllib.request.Request(f"https://github.com/users/{user}/contributions", headers={"User-Agent": "Mozilla/5.0"})
    html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8")
    days = {}
    for tag in re.findall(r"<td[^>]*data-date[^>]*>", html):
        days[re.search(r'data-date="([^"]+)"', tag)[1]] = int(re.search(r'data-level="(\d)"', tag)[1])
    total = re.search(r"([\d,]+)\s+contributions?\s+in the last year", html)
    if len(days) < 300 or not total:
        sys.exit("Calendar markup changed; keeping the previous card.")
    # The page lists cells weekday by weekday, so sort by date before counting anything.
    return sorted(days.items()), total[1]


def streaks(levels):
    best = run = 0
    for v in levels:
        run = run + 1 if v else 0
        best = max(best, run)
    tail = levels if levels[-1] else levels[:-1]  # today may not have started yet
    cur = 0
    for v in reversed(tail):
        if not v:
            break
        cur += 1
    return cur, best


def card(theme, m, days, total):
    levels = [v for _, v in days]
    cur, best = streaks(levels)
    active = sum(v > 0 for v in levels)
    W, H = (420, 330) if m else (840, 268)
    s = Svg(W, H, theme, f"{total} contributions in the last year, {active} active days, longest streak {best} days, current streak {cur} days.")
    c = s.c
    stats = [(total, "contributions in a year"), (str(active), "active days"), (str(best), "day best streak"), (str(cur), "day streak now")]
    spots = [(24, 62), (270, 62), (24, 134), (270, 134)] if m else [(36, 70), (330, 70), (500, 70), (680, 70)]
    for (v, l), (x, y) in zip(stats, spots):
        s.add(s.text(x, y, v, 42 if m else 50, "D"), s.text(x, y + 25, l, 15 if m else 17, "B", c["sub"]))
    first = date.fromisoformat(days[0][0])
    off = (first.weekday() + 1) % 7
    weeks = (len(days) + off + 6) // 7
    show = 25 if m else weeks
    step = (W - (48 if m else 72)) / show
    cell, x0, y0 = step * .8, 24 if m else 36, 190 if m else 126
    cols = {}
    for i, v in enumerate(levels):
        w, d = divmod(i + off, 7)
        w -= weeks - show
        if w >= 0:
            cols.setdefault(w, []).append(f'<rect x="{x0 + w * step:.1f}" y="{y0 + d * step:.1f}" width="{cell:.1f}" height="{cell:.1f}" rx="{cell * .25:.1f}" fill="{c["heat"][v]}"/>')
    # One wave, offset per week: a ripple rather than 365 separate blinks.
    wave = s.anim("0%,16%,100%{transform:none}8%{transform:translateY(-5px)}", 6, "ease-in-out")
    for w, cells in cols.items():
        s.add(f'<g class="{wave}" style="animation-delay:{w * 2.4 / show:.2f}s">{"".join(cells)}</g>')
    return s


if __name__ == "__main__":
    user, dest = sys.argv[1], Path(sys.argv[2])
    days, total = fetch(user)
    dest.mkdir(parents=True, exist_ok=True)
    for theme in ("light", "dark"):
        for m in (False, True):
            (dest / f"activity-{theme}{'-m' if m else ''}.svg").write_text(card(theme, m, days, total).render(), encoding="utf-8")
    print(total, streaks([v for _, v in days]))
