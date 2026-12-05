"""Static profile art: research finding tiles and the career timeline.

Run: python3 scripts/make_static.py assets
Every number on a tile is quoted from the linked paper's abstract.
"""
import sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "assets"
SANS = 'ui-sans-serif,-apple-system,"Segoe UI",Helvetica,Arial,sans-serif'
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
THEMES = {
    "light": dict(bg="#ffffff", border="#e5e7eb", text="#0b1220", sub="#4b5563", mono="#9ca3af",
                  acc="#5b88bd", soft="#e8f0f9", line="#e5e7eb"),
    "dark": dict(bg="#0d1117", border="#30363d", text="#e6edf3", sub="#9da7b3", mono="#6e7681",
                 acc="#9fc2e7", soft="#1b2c40", line="#30363d"),
}

TILES = [
    ("llms", "01 · MODELS", "Learn", "",
     ["How intelligence is made: the data, the", "training and the inference that turn", "computation into capability."],
     "BYTEDANCE · 50K+ TRAINING RECORDS"),
    ("agents", "02 · AGENTS", "Act", "",
     ["Turning models into systems that take", "action and do real work for real people,", "every day."],
     "ERAGON · 5 AGENT BENCHMARKS"),
    ("robotics", "03 · MACHINES", "Embody", "",
     ["Carrying intelligence out of the screen", "and into robots that move through", "the physical world."],
     "RAPYUTA ROBOTICS · 20× FASTER SIM"),
    ("research", "04 · TRUST", "Verify", "",
     ["Knowing when AI is right and when it", "isn't, so people can hand it work that", "matters."],
     "KEYSTONE · 2 ORALS IN 2026"),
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
    _, label, num, unit, body, src = t
    W, H = 600, 300
    lines = "".join(f'<text class="b" x="40" y="{176 + i * 27}">{s}</text>' for i, s in enumerate(body))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{label}: {num} {unit}. {' '.join(body)}">
<style>
.l{{font:600 14px {MONO};fill:{c["acc"]};letter-spacing:2px}}
.n{{font:700 64px {SANS};fill:{c["text"]};letter-spacing:-2.5px}}
.b{{font:400 19px {SANS};fill:{c["sub"]}}}
.s{{font:500 12.5px {MONO};fill:{c["mono"]};letter-spacing:1.4px}}
.u{{font:500 20px {SANS};fill:{c["sub"]}}}
</style>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="{c["bg"]}" stroke="{c["border"]}"/>
<rect x="40" y="38" width="22" height="3" rx="1.5" fill="{c["acc"]}"/>
<text class="l" x="72" y="45">{label}</text>
<text x="38" y="128"><tspan class="n">{num}</tspan><tspan class="u" dx="12">{unit}</tspan></text>
{lines}
<text class="s" x="40" y="{H - 30}">{src}</text>
</svg>
'''


def path(c):
    W, H, X0, X1, Y = 1200, 250, 130, 1070, 112
    step = (X1 - X0) / (len(PATH) - 1)
    nodes = []
    for i, (yr, org, role) in enumerate(PATH):
        x = X0 + i * step
        last = i == len(PATH) - 1
        delay = 0.25 + i * 0.22
        dot = (f'<circle class="pulse" cx="{x:.0f}" cy="{Y}" r="9" style="animation-delay:{delay + .6:.2f}s"/>'
               f'<circle cx="{x:.0f}" cy="{Y}" r="7" fill="{c["acc"]}"/>') if last else \
              f'<circle cx="{x:.0f}" cy="{Y}" r="6" fill="{c["bg"]}" stroke="{c["acc"]}" stroke-width="2.5"/>'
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
@keyframes draw{{to{{stroke-dashoffset:0}}}}
@keyframes in{{from{{opacity:0;transform:translateY(6px)}}to{{opacity:1;transform:none}}}}
@keyframes pulse{{0%{{transform:scale(.8);opacity:.9}}100%{{transform:scale(2.4);opacity:0}}}}
@media (prefers-reduced-motion:reduce){{.draw{{animation:none;stroke-dashoffset:0}}.node{{animation:none;opacity:1}}.pulse{{animation:none;opacity:0}}}}
</style>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="{c["bg"]}" stroke="{c["border"]}"/>
<line class="track" x1="{X0}" y1="{Y}" x2="{X1}" y2="{Y}"/>
<line class="draw" x1="{X0}" y1="{Y}" x2="{X1}" y2="{Y}"/>
{"".join(nodes)}
</svg>
'''


for name, c in THEMES.items():
    sfx = "" if name == "light" else "-dark"
    for t in TILES:
        open(f"{OUT}/area-{t[0]}{sfx}.svg", "w").write(tile(t, c))
    open(f"{OUT}/path{sfx}.svg", "w").write(path(c))
print("ok")
