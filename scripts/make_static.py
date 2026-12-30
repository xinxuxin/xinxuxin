"""Profile art: the four "What I build" cards and the career timeline.

Run: python3 scripts/make_static.py assets
"""
import sys

from area_art import ART, still

OUT = sys.argv[1] if len(sys.argv) > 1 else "assets"
SANS = 'ui-sans-serif,-apple-system,"Segoe UI",Helvetica,Arial,sans-serif'
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
THEMES = {
    "light": dict(bg="#ffffff", border="#e5e7eb", text="#0b1220", sub="#4b5563", mono="#9ca3af",
                  acc="#5b88bd", soft="#e8f0f9", line="#e5e7eb", rail="#dfe4ea", warn="#d9822b", glow=".10", head="#2f5f97"),
    "dark": dict(bg="#0d1117", border="#30363d", text="#e6edf3", sub="#9da7b3", mono="#6e7681",
                 acc="#9fc2e7", soft="#1b2c40", line="#30363d", rail="#30363d", warn="#e3a04f", glow=".13", head="#ffffff"),
}

TILES = [
    ("llms", "01 · MODELS", "Learn",
     ["The data, training and inference that", "turn raw compute into real skill."],
     "50K+", "training records · ByteDance"),
    ("agents", "02 · AGENTS", "Act",
     ["Agents that take on real work and finish it,", "and benchmarks that show when they don't."],
     "5", "agent benchmarks · Eragon"),
    ("robotics", "03 · MACHINES", "Embody",
     ["Intelligence off the screen and into robots,", "with simulation fast enough to build on."],
     "20×", "faster simulation · Rapyuta Robotics"),
    ("research", "04 · TRUST", "Verify",
     ["Knowing when AI is right, and catching it", "when it isn't, so people can rely on it."],
     "2", "oral papers in 2026"),
]

PATH = [
    ("2020", "Waterloo", "B.Math."),
    ("2023", "Q Toys Canada", "Co-founder &amp; CEO"),
    ("2024", "Rapyuta", "Robots, Tokyo"),
    ("2025", "Carnegie Mellon", "M.S. AI Systems"),
    ("2026", "ByteDance", "Language models"),
    ("2026", "Eragon", "Building agents"),
]


def tile(t, c):
    key, label, word, body, num, src = t
    W, H = 600, 330
    art = ART[key](c)
    lines = "".join(f'<text class="b" x="40" y="{218 + i * 30}">{x}</text>' for i, x in enumerate(body))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{label}: {word}. {' '.join(body)} {num} {src}.">
<style>
.l{{font:600 15px {MONO};fill:{c["acc"]};letter-spacing:2px}}
.n{{font:700 66px {SANS};fill:{c["text"]};letter-spacing:-2.6px}}
.b{{font:400 22.5px {SANS};fill:{c["sub"]};letter-spacing:-.1px}}
.v{{font:700 20px {SANS};fill:{c["text"]};letter-spacing:-.3px}}
.s{{font:400 18px {SANS};fill:{c["mono"]}}}
.still{{display:none}}
@media (prefers-reduced-motion:reduce){{.live{{display:none}}.still{{display:inline}}}}
</style>
<defs><radialGradient id="g"><stop offset="0" stop-color="{c["acc"]}" stop-opacity="{c["glow"]}"/><stop offset="1" stop-color="{c["acc"]}" stop-opacity="0"/></radialGradient>
<clipPath id="k"><rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="17"/></clipPath></defs>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="{c["bg"]}" stroke="{c["border"]}"/>
<g clip-path="url(#k)"><ellipse cx="462" cy="102" rx="210" ry="150" fill="url(#g)"/></g>
<g class="live">{art}</g>
<g class="still">{still(art)}</g>
<rect x="40" y="38" width="22" height="3" rx="1.5" fill="{c["acc"]}"/>
<text class="l" x="72" y="45">{label}</text>
<text class="n" x="37" y="132">{word}</text>
{lines}
<text x="40" y="{H - 34}"><tspan class="v">{num}</tspan><tspan class="s" dx="8">{src}</tspan></text>
</svg>
'''


def path(c):
    W, H, X0, X1, Y = 1200, 250, 130, 1070, 112
    # After the line has drawn itself, a light walks it from the first stop to the last, every D seconds.
    # The page cannot tell an image when it scrolls into view, so the motion has to come round again.
    D, GO, TRIP, TAIL = 9, 0.6, 4.2, 150
    step = (X1 - X0) / (len(PATH) - 1)
    nodes = []
    for i, (yr, org, role) in enumerate(PATH):
        x = X0 + i * step
        last = i == len(PATH) - 1
        delay = 0.25 + i * 0.22
        dot = (f'<circle class="pulse" cx="{x:.0f}" cy="{Y}" r="9" style="animation-delay:{delay + .6:.2f}s"/>'
               f'<circle cx="{x:.0f}" cy="{Y}" r="7" fill="{c["acc"]}"/>') if last else \
              f'<circle cx="{x:.0f}" cy="{Y}" r="6" fill="{c["bg"]}" stroke="{c["acc"]}" stroke-width="2.5"/>'
        arrive = 2 + GO + TRIP * i / (len(PATH) - 1)
        dot += f'<circle class="hit" cx="{x:.0f}" cy="{Y}" r="{7 if last else 6}" style="animation-delay:{arrive:.2f}s"/>'
        now = f'<text class="now" x="{x:.0f}" y="{Y - 50}" text-anchor="middle">NOW</text>' if last else ""
        nodes.append(f'''<g class="node" style="animation-delay:{delay:.2f}s">
<text class="yr" x="{x:.0f}" y="{Y - 26}" text-anchor="middle">{yr}</text>{now}{dot}
<text class="org" x="{x:.0f}" y="{Y + 44}" text-anchor="middle">{org}</text>
<text class="role" x="{x:.0f}" y="{Y + 68}" text-anchor="middle">{role}</text></g>''')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Path: {'; '.join(f'{y} {o}, {r}' for y, o, r in PATH)}">
<style>
.yr{{font:600 13.5px {MONO};fill:{c["mono"]};letter-spacing:1.6px}}
.now{{font:700 12px {MONO};fill:{c["acc"]};letter-spacing:2px}}
.org{{font:700 18px {SANS};fill:{c["text"]};letter-spacing:-.3px}}
.role{{font:400 14px {SANS};fill:{c["sub"]}}}
.track{{stroke:{c["line"]};stroke-width:2}}
.draw{{stroke:{c["acc"]};stroke-width:2;stroke-dasharray:{X1 - X0};stroke-dashoffset:{X1 - X0};animation:draw 1.6s cubic-bezier(.6,0,.2,1) .2s forwards}}
.node{{opacity:0;animation:in .5s ease-out forwards}}
.pulse{{fill:none;stroke:{c["acc"]};stroke-width:2;transform-box:fill-box;transform-origin:center;animation:pulse 2.4s ease-out infinite}}
.hit{{fill:{c["acc"]};opacity:0;transform-box:fill-box;transform-origin:center;animation:hit {D}s ease-out infinite}}
.run{{opacity:0;animation:run {D}s linear 2s infinite}}
@keyframes hit{{0%{{opacity:0;transform:scale(1)}}2%{{opacity:1;transform:scale(1.55)}}14%,100%{{opacity:0;transform:scale(1)}}}}
@keyframes run{{0%,{100 * GO / D:.2f}%{{transform:none;opacity:0}}{100 * (GO + .25) / D:.2f}%{{opacity:1}}{100 * (GO + TRIP - .1) / D:.2f}%{{opacity:1}}{100 * (GO + TRIP) / D:.2f}%,100%{{transform:translateX({X1 - X0}px);opacity:0}}}}
@keyframes draw{{to{{stroke-dashoffset:0}}}}
@keyframes in{{from{{opacity:0;transform:translateY(6px)}}to{{opacity:1;transform:none}}}}
@keyframes pulse{{0%{{transform:scale(.8);opacity:.9}}100%{{transform:scale(2.4);opacity:0}}}}
@media (prefers-reduced-motion:reduce){{.draw{{animation:none;stroke-dashoffset:0}}.node{{animation:none;opacity:1}}.pulse,.hit,.run{{animation:none;opacity:0}}}}
</style>
<defs><linearGradient id="pt"><stop offset="0" stop-color="{c["head"]}" stop-opacity="0"/><stop offset="1" stop-color="{c["head"]}"/></linearGradient>
<clipPath id="pc"><rect x="{X0}" y="{Y - 12}" width="{X1 - X0 + 12}" height="24"/></clipPath></defs>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="{c["bg"]}" stroke="{c["border"]}"/>
<line class="track" x1="{X0}" y1="{Y}" x2="{X1}" y2="{Y}"/>
<line class="draw" x1="{X0}" y1="{Y}" x2="{X1}" y2="{Y}"/>
<g clip-path="url(#pc)"><g class="run"><rect x="{X0 - TAIL}" y="{Y - 2}" width="{TAIL}" height="4" rx="2" fill="url(#pt)"/><circle cx="{X0}" cy="{Y}" r="9" fill="{c["head"]}" opacity=".22"/><circle cx="{X0}" cy="{Y}" r="3.6" fill="{c["head"]}"/></g></g>
{"".join(nodes)}
</svg>
'''


for name, c in THEMES.items():
    sfx = "" if name == "light" else "-dark"
    for t in TILES:
        open(f"{OUT}/area-{t[0]}{sfx}.svg", "w").write(tile(t, c))
    open(f"{OUT}/path{sfx}.svg", "w").write(path(c))
print("ok")
