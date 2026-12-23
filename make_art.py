"""Redraws the profile images. Needs Python 3 and a logged-in GitHub CLI.
Redraw everything:      python make_art.py
Redraw only the snake:  python make_art.py snake"""
import json, math, pathlib, random, subprocess, sys
from xml.dom import minidom

USER = "jacklisrai-max"
LINES = ["Hi, I'm coco", "I build backends with PHP and Laravel", "REST APIs, MySQL and tests", "Telegram: @cocojackli"]
STACK = ["PHP", "Laravel", "MySQL", "REST API", "PHPUnit", "Git"]
HERE = pathlib.Path(__file__).resolve().parent
MONO = "Consolas,Menlo,'DejaVu Sans Mono',monospace"
GOLD = ('<linearGradient id="g" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{w}" y2="0">'
        '<stop offset="0" stop-color="#ffe9a8"/><stop offset=".5" stop-color="#ffc13d"/>'
        '<stop offset="1" stop-color="#ff9d1f"/></linearGradient>')


def save(name, w, h, label, body):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{label}">'
           f'<defs>{GOLD.format(w=w)}</defs>{body}</svg>\n')
    minidom.parseString(svg.encode())
    (HERE / name).write_text(svg, encoding="utf-8", newline="\n")


def intro():
    w, h, cw, slot = 640, 64, 14, 5.0
    total = slot * len(LINES)
    out = f'<rect width="{w}" height="{h}" rx="16" fill="#0c0905"/>'
    for i, line in enumerate(LINES):
        n, x0 = len(line), (w - len(line) * cw) / 2
        frames = [(0, 0)] if i else []
        frames += [(i * slot + 1.8 * k / n, k) for k in range(n + 1)]
        frames += [(i * slot + 4.2 + .6 * k / n, n - k) for k in range(1, n + 1)]
        if frames[0][0] == frames[1][0]:
            frames.pop(0)
        times = ";".join(f"{t / total:.4f}" for t, _ in frames)
        anim = lambda attr, f: (f'<animate attributeName="{attr}" dur="{total}s" repeatCount="indefinite" '
                                f'calcMode="discrete" keyTimes="{times}" values="{";".join(f(k) for _, k in frames)}"/>')
        out += (f'<clipPath id="c{i}"><rect x="{x0}" y="0" height="{h}" width="0">{anim("width", lambda k: str(k * cw))}</rect></clipPath>'
                f'<text clip-path="url(#c{i})" x="{x0}" y="40" font-family="{MONO}" font-size="24" font-weight="600" '
                f'fill="url(#g)" textLength="{n * cw}" lengthAdjust="spacingAndGlyphs">{line}</text>'
                f'<g opacity="0"><animate attributeName="opacity" dur="{total}s" repeatCount="indefinite" calcMode="discrete" '
                f'keyTimes="0;{i / len(LINES):.4f};{min((i + 1) / len(LINES), .9999):.4f}" values="0;1;0"/>'
                f'<rect x="{x0 + 3}" y="19" width="3" height="27" fill="#ffc13d">{anim("x", lambda k: str(x0 + 3 + k * cw))}</rect></g>')
    save("intro.svg", w, h, ". ".join(LINES), out)


def stack():
    cw, gap, h = 10, 12, 52
    x, out = 6, ""
    for i, name in enumerate(STACK):
        pw = len(name) * cw + 48
        out += (f'<rect x="{x}" y="6" width="{pw}" height="40" rx="20" fill="#0c0905" stroke="url(#g)" stroke-width="1.5"/>'
                f'<circle cx="{x + 20}" cy="26" r="4" fill="#ffc13d"><animate attributeName="opacity" values="1;.25;1" dur="3s" '
                f'begin="{-3 + i * .5}s" repeatCount="indefinite"/></circle>'
                f'<text x="{x + 32}" y="32" font-family="{MONO}" font-size="17" font-weight="600" fill="#ffe9a8" '
                f'textLength="{len(name) * cw}" lengthAdjust="spacingAndGlyphs">{name}</text>')
        x += pw + gap
    save("stack.svg", x - gap + 6, h, "Tech stack: " + ", ".join(STACK), out)


def snake():
    query = ('{user(login:"%s"){contributionsCollection{contributionCalendar{weeks{contributionDays'
             '{weekday contributionLevel}}}}}}' % USER)
    raw = subprocess.run(["gh", "api", "graphql", "-f", "query=" + query], capture_output=True, text=True, check=True, timeout=30)
    weeks = json.loads(raw.stdout)["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    colors = {"NONE": "#161b22", "FIRST_QUARTILE": "#0e4429", "SECOND_QUARTILE": "#006d32",
              "THIRD_QUARTILE": "#26a641", "FOURTH_QUARTILE": "#39d353"}
    cols, step, pad = len(weeks), 15, 24
    w, h = cols * step + 2 * pad, 7 * step + 2 * pad
    pos = lambda c, r: (pad + c * step + 6, pad + r * step + 6)
    route, row = [(c, 3) for c in range(-3, 0)], 3
    for c, week in enumerate(weeks):
        lit = [d["weekday"] for d in week["contributionDays"] if d["contributionLevel"] != "NONE"]
        route.append((c, row))
        if lit:
            a, b = min(lit), max(lit)
            for goal in ((a, b) if abs(row - a) <= abs(row - b) else (b, a)):
                while row != goal:
                    row += 1 if goal > row else -1
                    route.append((c, row))
    route += [(cols + k, row) for k in range(12)]
    dt, moves = .085, len(route) - 1
    walk = moves * dt
    total = walk + 2.5
    first = {}
    for i, cell in enumerate(route):
        first.setdefault(cell, i)
    out = f'<clipPath id="k"><rect width="{w}" height="{h}" rx="20"/></clipPath><g clip-path="url(#k)"><rect width="{w}" height="{h}" fill="#0d1117"/>'
    for c, week in enumerate(weeks):
        for d in week["contributionDays"]:
            x, y = pos(c, d["weekday"])
            color = colors[d["contributionLevel"]]
            eat = ""
            if d["contributionLevel"] != "NONE":
                eat = (f'<animate attributeName="fill" dur="{total:.2f}s" repeatCount="indefinite" calcMode="discrete" '
                       f'keyTimes="0;{first[(c, d["weekday"])] * dt / total:.4f};{(walk + 1.2) / total:.4f}" values="{color};#161b22;{color}"/>')
            out += f'<rect x="{x - 6}" y="{y - 6}" width="12" height="12" rx="3" fill="{color}">{eat}</rect>'
    path = "M" + "L".join("%d %d" % pos(*cell) for cell in route)
    for k in reversed(range(8)):
        size = 14 - k * .8
        eyes = '<circle cx="2" cy="-3" r="1.5" fill="#0c0905"/><circle cx="2" cy="3" r="1.5" fill="#0c0905"/>' if k == 0 else ""
        out += (f'<g><rect x="{-size / 2:.1f}" y="{-size / 2:.1f}" width="{size:.1f}" height="{size:.1f}" rx="4" '
                f'fill="{"#ffe9a8" if k == 0 else "#ffc13d" if k < 4 else "#ff9d1f"}"/>{eyes}'
                f'<animateMotion begin="{k * dt * .8 - (total if k else 0):.3f}s" dur="{total:.2f}s" repeatCount="indefinite" calcMode="linear" '
                f'{"rotate=" + chr(34) + "auto" + chr(34) if k == 0 else ""} keyPoints="0;1;1" keyTimes="0;{walk / total:.4f};1" '
                f'path="{path}"/></g>')
    save("snake.svg", w, h, "A golden snake eating the contribution graph", out + "</g>")


def skyline():
    rnd = random.Random(26)
    w, h = 900, 230
    out = ('<linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#070914"/>'
           '<stop offset=".7" stop-color="#25104a"/><stop offset="1" stop-color="#7a2a6a"/></linearGradient>'
           f'<clipPath id="k"><rect width="{w}" height="{h}" rx="28"/></clipPath><g clip-path="url(#k)"><rect width="{w}" height="{h}" fill="url(#s)"/>')
    blink = lambda lo, a, b: (f'<animate attributeName="opacity" values="1;{lo};1" dur="{rnd.uniform(a, b):.1f}s" '
                              f'begin="-{rnd.uniform(0, b):.1f}s" repeatCount="indefinite"/>')
    for _ in range(45):
        out += f'<circle cx="{rnd.randint(5, w - 5)}" cy="{rnd.randint(5, 120)}" r="{rnd.uniform(.6, 1.6):.1f}" fill="#fff">{blink(.2, 2, 6)}</circle>'
    for cx, cy, size, color, dur, wait in [(150, 62, 46, "#ffc13d", 4, 0), (330, 48, 36, "#ff4fd0", 5, 1.3), (520, 60, 48, "#27e8ff", 4.6, 2.4),
                                           (690, 45, 36, "#ffe9a8", 5.4, .7), (810, 72, 42, "#b14dff", 4.3, 3)]:
        rays = "".join(f"M{cx + 6 * math.cos(t):.1f} {cy + 6 * math.sin(t):.1f}L{cx + size * math.cos(t):.1f} {cy + size * math.sin(t):.1f}"
                       for t in (math.tau * i / 14 for i in range(14)))
        timing = f'dur="{dur}s" begin="-{wait}s" repeatCount="indefinite"'
        out += (f'<path d="{rays}" pathLength="{14 * 100}" stroke="{color}" stroke-width="2.4" stroke-linecap="round" stroke-dasharray="0 100" opacity="0">'
                f'<animate attributeName="stroke-dasharray" values="0 0 0 100;0 0 45 55;0 60 35 5;0 95 1 4" keyTimes="0;.2;.45;1" {timing}/>'
                f'<animate attributeName="opacity" values="0;1;.9;0;0" keyTimes="0;.05;.3;.55;1" {timing}/></path>')
    for color, low, high, edge in [("#1b1038", 70, 125, "#3a2170"), ("#0a0716", 35, 92, "#27e8ff")]:
        x = -10
        while x < w:
            bw, bh = rnd.randint(38, 72), rnd.randint(low, high)
            top = h - bh
            out += f'<path d="M{x} {h}V{top}H{x + bw}V{h}" fill="{color}" stroke="{edge}" stroke-opacity=".45"/>'
            if color == "#0a0716":
                for wy in range(top + 9, h - 6, 12):
                    for wx in range(x + 8, x + bw - 8, 11):
                        if rnd.random() < .5:
                            tw = blink(.15, 4, 11) if rnd.random() < .3 else ""
                            out += f'<rect x="{wx}" y="{wy}" width="5" height="6" fill="{rnd.choice(["#ffc13d", "#ffe9a8", "#27e8ff", "#ff4fd0"])}">{tw}</rect>'
            x += bw + rnd.randint(0, 7)
    save("skyline.svg", w, h, "Neon city skyline with fireworks", out + "</g>")


if __name__ == "__main__":
    for make in (intro, stack, snake, skyline):
        if len(sys.argv) == 1 or make.__name__ in sys.argv[1:]:
            make()
            print("made", make.__name__)
