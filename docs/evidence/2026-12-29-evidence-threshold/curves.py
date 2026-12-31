#!/usr/bin/env python3
"""Draws curves.svg: the chance that each option concludes to a gap, by true pass rates.

Usage, from the repository root: python3 docs/evidence/2026-12-29-evidence-threshold/curves.py
"""
from pathlib import Path

from threshold import chosen, looks

# name: (plan of `looks`, colour, threshold given in the legend). The colours stay distinct two by two, colour-blind readers included.
OPTIONS = {"5 runs": (((5, .05),), "#f2a600", "p &lt; 0.05"),
           "up to 10 runs": (((5, .05),) * 2, "#ec4647", "p &lt; 0.05"),
           "up to 20 runs": (((5, .01),) * 4, "#b0307a", "p &lt; 0.01"),
           "5, then 15 runs": (chosen(), "#1757ac", "p &lt; 0.01, then 0.05"),
           "20 runs at once": (((20, .05),), "#00b894", "p &lt; 0.05")}
WIDTH, HEIGHT, PLOT_W, PLOT_H = 1400, 1220, 560, 400
INK, GREY = "#191919", "#666"
out = []


def text(x, y, t, anchor="start", color=GREY, size=13, weight=400):
    out.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" fill="{color}" font-size="{size}" font-weight="{weight}">{t}</text>')


def line(x1, y1, x2, y2, color, width=1, dash=""):
    extra = f' stroke-dasharray="{dash}"' if dash else ""
    out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="{width}"{extra}/>')


def guide(x1, y1, x2, y2):
    line(x1, y1, x2, y2, GREY, 1.5, "6 4")


def dot(x, y, color):
    out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5.5" fill="{color}" stroke="#fff" stroke-width="2"/>')


def curves(px, py, f):
    for name, (plan, color, _) in OPTIONS.items():
        points = " ".join(f"{px(i / 100):.1f},{py(f(i / 100, plan)):.1f}" for i in range(101))
        out.append(f'<polyline fill="none" stroke="{color}" stroke-width="2" stroke-linejoin="round" points="{points}"/>')


def box(x, y, title, sub, rows, width):
    out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{width}" height="{46 + 18 * len(rows)}" rx="5" fill="#fff" stroke="#c4c4c4"/>')
    text(x + 10, y + 19, title, color=INK, weight=600)
    text(x + 10, y + 36, sub)
    for i, (name, value) in enumerate(rows):
        row, known = y + 55 + 18 * i, name in OPTIONS
        if known:
            out.append(f'<circle cx="{x + 15:.1f}" cy="{row - 4:.1f}" r="5" fill="{OPTIONS[name][1]}"/>')
        text(x + (26 if known else 10), row, name, color=INK)
        text(x + width - 10, row, value, "end", INK, weight=600)


def panel(left, top, title, sub, f, xlabel, harm_from=1):
    px, py = lambda v: left + v * PLOT_W, lambda v: top + PLOT_H - v * PLOT_H
    text(left - 35, top - 32, title, color=INK, size=16, weight=600)
    text(left - 35, top - 13, sub)
    if harm_from < 1:
        out.append(f'<rect x="{px(harm_from):.1f}" y="{top}" width="{(1 - harm_from) * PLOT_W:.1f}" height="{PLOT_H}" fill="#f3f3f3"/>')
    for i in range(11):
        shade = "#efefef" if i % 2 else "#dcdcdc"
        line(left, py(i / 10), left + PLOT_W, py(i / 10), shade)
        line(px(i / 10), top, px(i / 10), top + PLOT_H, shade)
        text(left - 7, py(i / 10) + 4, f"{i * 10} %", "end", size=12)
        text(px(i / 10), top + PLOT_H + 17, f"{i * 10} %", "middle", size=12)
    text(left + PLOT_W / 2, top + PLOT_H + 38, xlabel, "middle")
    curves(px, py, f)
    return px, py


def effect(px, py, f, x, title, sub, box_x, box_y, guide_y, width):
    """Mark the five options at x, and give their values in a box to the right (left if box_x < x)."""
    guide(px(x), py(0), px(x), py(1))
    guide(px(x), py(guide_y), px(box_x), py(guide_y))
    values = [(name, f(x, OPTIONS[name][0])) for name in OPTIONS]
    for name, value in values:
        dot(px(x), py(value), OPTIONS[name][1])
    box(px(box_x) - (width if box_x < x else 0), py(box_y), title, sub, [(n, f"{v:.0%}".replace("%", " %")) for n, v in values], width)


def draw():
    text(40, 38, "Chance of concluding that there is a gap, by true pass rates", color=INK, size=22, weight=600)
    for x, (name, (_, color, label)) in zip((40, 235, 480, 725, 1040), OPTIONS.items()):
        line(x, 66, x + 26, 66, color, 3)
        text(x + 34, 71, f'<tspan font-weight="600">{name}</tspan>: {label}', color=INK, size=14)
    text(40, 99, "Runs per version. &quot;Up to&quot;: a look every 5 runs. The test stops as soon as the gap is clear. Each dot gives the chance for one example of effect.", size=14)
    text(40, 119, "In each box, the pass rates with the rule, then without it. Grey area: the rule harms, the case passes more often without it.", size=14)
    seen, without = "Chance of seeing the gap", "True pass rate without the rule"
    given = lambda p: lambda q, plan: looks(p, q, plan)[0]

    f = given(1)
    px, py = panel(85, 190, "With the rule: passes 100 % of the time", seen, f, without)
    dot(px(0), py(1), INK)
    guide(px(0) + 3, py(1) + 5, px(.03), py(.57))
    box(px(.015), py(.57), "Total effect", "with 100, without 0", [("All five", "100 %")], 145)
    effect(px, py, f, .5, "Strong effect", "with 100, without 50", .4, .385, .05, 185)
    effect(px, py, f, .8, "Small effect", "with 100, without 80", .82, .93, .8, 185)

    f = given(.9)
    px, py = panel(785, 190, "With the rule: passes 90 % of the time", seen, f, without, .9)
    effect(px, py, f, .5, "Medium effect", "with 90, without 50", .585, .95, .85, 185)
    text(px(.95), py(.955), "harms", "middle")

    f = given(.7)
    px, py = panel(85, 720, "With the rule: passes 70 % of the time", seen, f, without, .7)
    effect(px, py, f, .3, "Same gap as medium", "with 70, without 30", .34, .95, .85, 185)
    effect(px, py, f, 1, "Harmful rule", "with 70, without 100", .985, .9, .8, 172)
    text(px(.85), py(.955), "the rule harms", "middle")

    f = lambda p, plan: looks(p, p, plan)[0]
    px, py = panel(785, 720, "Useless rule: same rate with and without it", "Chance of a false alarm, in both directions (the rule seems to help, or to harm)",
                   f, "True pass rate, the same with and without the rule")
    worst = [(name, f(.5, OPTIONS[name][0])) for name in OPTIONS]
    for name, value in worst:
        dot(px(.5), py(value), OPTIONS[name][1])
    out.append(f'<rect x="{px(.02):.1f}" y="{py(.98):.1f}" width="{PLOT_W * .96:.1f}" height="{PLOT_H * .76:.1f}" rx="5" fill="#fff" stroke="#c4c4c4"/>')
    text(px(.04), py(.92), "Zoom on the same curves: vertical axis from 0 to 5 %", color=INK, weight=600)
    left, top, w, h = px(.1), py(.86), 300, 215
    zx, zy = lambda v: left + v * w, lambda v: top + h - v / .05 * h
    for i in range(6):
        line(left, zy(i / 100), left + w, zy(i / 100), "#dcdcdc")
        text(left - 6, zy(i / 100) + 4, f"{i} %", "end", size=12)
        line(zx(i / 5), top, zx(i / 5), top + h, "#efefef")
        text(zx(i / 5), top + h + 16, f"{i * 20} %", "middle", size=12)
    curves(zx, zy, f)
    guide(zx(.5), top, zx(.5), top + h)
    guide(zx(.5), zy(.047), px(.65), zy(.047))
    for name, value in worst:
        dot(zx(.5), zy(value), OPTIONS[name][1])
    box(px(.65), top, "False alarms", "both pass 50 %", [(n, f"{v:.1%}".replace("%", " %")) for n, v in worst], 180)


if __name__ == "__main__":
    draw()
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" width="{WIDTH}" height="{HEIGHT}" '
           'font-family="system-ui, Arial, sans-serif" role="img"><title>Chance of concluding that there is a gap, by true pass rates, for five ways to choose the number of runs</title>'
           f'<rect width="100%" height="100%" fill="#fff"/>\n' + "\n".join(out) + "\n</svg>\n")
    (Path(__file__).parent / "curves.svg").write_text(svg, encoding="utf-8")
