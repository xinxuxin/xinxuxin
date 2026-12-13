"""Profile banner. Run: python3 assets/make_banner.py assets

SMIL animations (they play inside <img>, unlike scripts):
- a light sheen crosses the name every few seconds
- the network draws itself in, column by column, on load
- comets with tapered tails glide along curved links data -> models -> agents
  -> world; each node they reach answers with a ripple
- two soft aurora glows drift behind the network
- the bottom line cycles through what I am doing now
"""
import math
import random
import sys

out = sys.argv[1]

import json, os

GLY = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "name_glyphs.json")))["glyphs"]
T = 6.4  # name animation length, seconds; plays once on load, then holds on "Xin Xu"
M = 4.25  # when "X in Xu" closes up into "Xin Xu"
EASE = {"lin": "0 0 1 1", "in": "0.5 0 0.9 0.5", "out": "0.2 0.7 0.3 1", "io": "0.6 0 0.3 1"}


def kf(kind, frames, additive=False):
    """frames: [(t seconds, value, easing into the next frame)]."""
    if frames[0][0] != 0:
        frames = [(0, frames[0][1], "lin")] + frames
    if frames[-1][0] < T:
        frames = frames + [(T, frames[-1][1], "lin")]
    kt = ";".join(f"{t / T:.4f}" for t, _, _ in frames)
    vals = ";".join(str(v) for _, v, _ in frames)
    ks = ";".join(EASE[e] for _, _, e in frames[:-1])
    common = f'values="{vals}" keyTimes="{kt}" calcMode="spline" keySplines="{ks}" dur="{T}s" fill="freeze"'
    if kind in ("opacity", "fill", "stroke"):
        return f'<animate attributeName="{kind}" {common}/>'
    add = ' additive="sum"' if additive else ""
    return f'<animateTransform attributeName="transform" type="{kind}" {common}{add}/>'


def paint(frames, final):
    """Animate fill and stroke together, then hand over to the sheen gradient."""
    return kf("fill", frames) + kf("stroke", frames) + \
        f'<set attributeName="fill" to="{final}" begin="{T}s" fill="freeze"/><set attributeName="stroke" to="{final}" begin="{T}s" fill="freeze"/>'


def actor(inner, pivot, move=None, scale=None, skew=None, fade=None, colors=None, rotate=None):
    px, py = pivot
    a = (kf("opacity", fade) if fade else "") + (kf("translate", move) if move else "") + (colors or "")
    b = (kf("scale", scale) if scale else "") + (kf("skewX", skew, additive=True) if skew else "") + \
        (kf("rotate", rotate, additive=True) if rotate else "")
    return (f'<g>{a}<g transform="translate({px:.2f} {py:.2f})"><g>{b}'
            f'<g transform="translate({-px:.2f} {-py:.2f})">{inner}</g></g></g></g>')


def name_svg(c):
    """Xu arrives; the X inside it lights up and lifts out; Xu steps aside; "in" rises
    between them so the line reads "X in Xu"; then the gaps close into "Xin Xu"."""
    B, X0, TR = 146, 62, -1.2
    CAP = 58  # cap height of the name glyphs
    base, mute = c["name"], c["mono"]
    acc = base  # both X's keep the name colour; only "in" fades from grey
    X, I, N, U, SP = (GLY[ch] for ch in ["X", "i", "n", "u", " "])
    xi = X0 + X["adv"] + TR
    xn = xi + I["adv"] + TR
    xX2 = xn + N["adv"] + TR + SP["adv"]
    xu = xX2 + X["adv"] + TR
    glyph = lambda d, x: f'<path d="{d}" transform="translate({x:.2f} {B})"/>'
    start = X0 - xX2                                   # Xu first sits where the name begins
    gap = 30                                           # word spaces while the line reads "X in Xu"
    sp_in = X0 + X["adv"] + gap - xi
    sp_xu = (xi + sp_in) + I["adv"] + N["adv"] + 2 * TR + gap - xX2
    db = I["dot_box"]

    x2 = f'<g fill="{base}" stroke="{base}">' + paint(
        [(0, base, "lin"), (.85, base, "io"), (1.15, acc, "lin"), (1.4, acc, "io"), (1.95, base, "lin")], "url(#sheen)") + \
        actor(actor(glyph(X["d"], xX2), (xX2 + X["adv"] / 2, B - CAP / 2),
            # the X inside Xu shivers, a little harder each beat, then settles
            rotate=[(0, 0, "lin"), (.82, 0, "io"), (.88, -4, "io"), (.94, 5, "io"), (1.0, -6.5, "io"), (1.06, 7, "io"),
                    (1.12, -7, "io"), (1.18, 5.5, "io"), (1.24, -3, "io"), (1.3, 0, "lin")],
            move=[(0, "0 0", "lin"), (.82, "0 0", "io"), (.88, "1 0", "io"), (.94, "-1.2 0", "io"), (1.0, "1.5 0", "io"),
                  (1.06, "-1.6 0", "io"), (1.12, "1.6 0", "io"), (1.18, "-1.2 0", "io"), (1.24, ".6 0", "io"), (1.3, "0 0", "lin")]),
            (xX2 + X["adv"] / 2, B),
            # it gathers (squash on the baseline) and recoils as the copy leaves it
            scale=[(0, "1 1", "lin"), (1.28, "1 1", "in"), (1.4, "1.07 .9", "out"), (1.5, ".97 1.04", "io"), (1.62, "1 1", "lin")]) + \
        "</g>"
    xu_actor = actor(x2 + glyph(U["d"], xu), (xX2 + (X["adv"] + U["adv"]) / 2, B),
        fade=[(0, 0, "out"), (.6, 1, "lin")],
        move=[(0, f"{start:.2f} 16", "out"), (.7, f"{start:.2f} 0", "lin"), (1.5, f"{start:.2f} 0", "io"),
              (2.3, f"{sp_xu + 6:.2f} 0", "io"), (2.47, f"{sp_xu - 2:.2f} 0", "io"), (2.62, f"{sp_xu:.2f} 0", "lin"), (M, f"{sp_xu:.2f} 0", "io"),
              (M + .6, "-2 0", "out"), (M + .85, "0 0", "lin")],
        scale=[(0, "1 1", "lin"), (1.5, "1 1", "io"), (1.62, "1.02 .97", "out"), (1.85, "1 1", "lin"),
               (M + .55, "1 1", "out"), (M + .65, "1.02 .97", "out"), (M + .9, "1 1", "lin")],
        skew=[(0, 0, "lin"), (1.55, 0, "out"), (1.85, 6, "io"), (2.3, -3, "out"), (2.6, 0, "lin"),
              (M, 0, "out"), (M + .25, -5, "io"), (M + .6, 3, "out"), (M + .9, 0, "lin")])

    x1 = actor(glyph(X["d"], X0), (X0 + X["adv"] / 2, B),
        fade=[(0, 0, "lin"), (1.38, 0, "lin"), (1.4, 1, "lin")],
        colors=paint([(0, acc, "lin"), (M + .1, acc, "io"), (M + .7, base, "lin")], "url(#sheen)"),
        move=[(0, "0 0", "lin"), (1.4, "0 0", "out"), (1.85, "0 -34", "io"), (2.05, "0 -30", "io"), (2.2, "0 -32", "in"), (2.62, "0 0", "out"), (2.74, "0 -5", "in"), (2.85, "0 0", "lin")],
        scale=[(0, "1 1", "lin"), (1.4, ".95 1.07", "out"), (1.85, "1 1", "lin"), (2.2, "1 1", "in"),
               (2.58, ".97 1.04", "lin"), (2.64, "1.08 .92", "out"), (2.76, ".98 1.02", "io"), (2.9, "1 1", "lin"),
               (M + .5, "1 1", "out"), (M + .6, "1.02 .97", "out"), (M + .85, "1 1", "lin")],
        rotate=[(0, 0, "lin"), (1.4, 0, "out"), (1.62, -7, "io"), (1.86, 2.5, "io"), (2.05, 0, "lin")])

    # a faint ring where the X lets go
    ring = (f'<circle cx="{X0 + X["adv"] / 2:.2f}" cy="{B - CAP / 2:.2f}" r="8" fill="none" stroke="{c["acc"]}" stroke-width="1.4" opacity="0">'
            f'<animate attributeName="r" values="8;38" dur=".55s" begin="1.4s" fill="freeze" calcMode="spline" keySplines="0.2 0.7 0.3 1"/>'
            f'<animate attributeName="opacity" values=".45;0" dur=".55s" begin="1.4s" fill="freeze"/></circle>')

    dot = actor(glyph(I["dot"], xi), (xi + (db[0] + db[2]) / 2, B + db[3]),
        fade=[(0, 0, "lin"), (3.05, 0, "lin"), (3.07, 1, "lin")],
        move=[(0, "0 8", "lin"), (3.05, "0 8", "out"), (3.22, "0 -12", "in"), (3.36, "0 0", "lin"),
              (M + 1.0, "0 0", "out"), (M + 1.22, "0 -10", "in"), (M + 1.42, "0 0", "lin")],
        scale=[(0, "1 1", "lin"), (3.05, ".9 1.12", "out"), (3.22, "1 1", "in"), (3.34, "1 1", "lin"), (3.38, "1.15 .86", "out"), (3.5, "1 1", "lin"),
               (M + 1.42, "1 1", "out"), (M + 1.5, "1.12 .88", "out"), (M + 1.7, "1 1", "lin")])

    inn = actor(glyph(I["stem"], xi) + glyph(N["d"], xn) + dot, (xi + (I["adv"] + N["adv"]) / 2, B),
        fade=[(0, 0, "lin"), (2.75, 0, "lin"), (2.77, 1, "lin")],
        colors=paint([(0, mute, "lin"), (M + .1, mute, "io"), (M + .7, base, "lin")], "url(#sheen)"),
        move=[(0, f"{sp_in:.2f} 0", "lin"), (M, f"{sp_in:.2f} 0", "io"), (M + .55, "-2 0", "out"), (M + .75, "0 0", "lin")],
        scale=[(0, "1 .02", "lin"), (2.77, "1 .02", "out"), (3.03, ".93 1.1", "io"), (3.17, "1.04 .96", "io"), (3.3, ".99 1.01", "io"), (3.42, "1 1", "lin"),
               (M + .5, "1 1", "out"), (M + .6, "1.02 .97", "out"), (M + .85, "1 1", "lin")])

    return (f'<g stroke-width="2.2" stroke-linejoin="round" fill="url(#sheen)" stroke="url(#sheen)">'
            f'{ring}{x1}{inn}<g fill="{base}" stroke="{base}">{paint([(0, base, "lin")], "url(#sheen)")}{xu_actor}</g></g>')

SANS = 'ui-sans-serif,-apple-system,"Segoe UI",Helvetica,Arial,sans-serif'
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
THEMES = {
    "light": dict(bg="#ffffff", border="#e5e7eb", grid="#e9eaee", name="#0b1220", sheen="#56627a", sub="#4b5563",
                  mono="#9ca3af", edge="#e4eaf2", node="#ffffff", ring="#b9d1ec", acc="#5b88bd", glow="#9fc2e7",
                  aur1="#e8f0f9", aur2="#e7f5f2", aur_op=".9", live="#10b981", head="#ffffff"),
    "dark": dict(bg="#0d1117", border="#30363d", grid="#1b212b", name="#e6edf3", sheen="#ffffff", sub="#9da7b3",
                 mono="#6e7681", edge="#26344a", node="#0d1117", ring="#3d6089", acc="#9fc2e7", glow="#b9d1ec",
                 aur1="#1e3a5a", aur2="#143f3b", aur_op=".55", live="#34d399", head="#ffffff"),
}
COLS = [(724, 3, "DATA"), (852, 4, "MODELS"), (980, 4, "AGENTS"), (1108, 3, "WORLD")]
TOP, BOT = 70, 202
NODES = [[(x, TOP + (BOT - TOP) * (i + .5) / n) for i in range(n)] for x, n, _ in COLS]
rng = random.Random(11)
COMETS = [[rng.randrange(len(col)) for col in NODES] for _ in range(8)]
PERIOD, TRAVEL, TAIL = 5.6, .62, 46  # seconds per cycle, share of cycle spent moving, tail length
NOW = ["NOW · BUILDING AT ERAGON", "MODELS · AGENTS · MACHINES · TRUST", "BASED IN SAN FRANCISCO"]


def curve(a, b):
    """S-curve between two nodes, flat where it leaves and enters them."""
    dx = (b[0] - a[0]) * .5
    return f"C{a[0] + dx:.1f},{a[1]:.1f} {b[0] - dx:.1f},{b[1]:.1f} {b[0]},{b[1]:.1f}"


def curve_len(a, b, n=48):
    dx = (b[0] - a[0]) * .5
    p0, p1, p2, p3 = a, (a[0] + dx, a[1]), (b[0] - dx, b[1]), b
    pts = [tuple((1 - u) ** 3 * p0[i] + 3 * (1 - u) ** 2 * u * p1[i] + 3 * (1 - u) * u * u * p2[i] + u ** 3 * p3[i]
                 for i in (0, 1)) for u in (k / n for k in range(n + 1))]
    return sum(math.hypot(q[0] - p[0], q[1] - p[1]) for p, q in zip(pts, pts[1:]))


BUILD = .35  # network draws itself in, column by column, from this time
COL_GAP = .32  # seconds between columns during the build
LIVE = BUILD + COL_GAP * len(COLS) + .5  # comets start once the network is built
FILTER = ' filter="url(#blur)"'
SPLINE = 'calcMode="spline" keySplines="0.2 0.7 0.3 1"'

for t, c in THEMES.items():
    edges = []
    for ci, (L, R) in enumerate(zip(NODES, NODES[1:])):
        for a in L:
            for b in R:
                begin = BUILD + COL_GAP * ci + .1 + .04 * (b[1] - TOP) / (BOT - TOP)
                edges.append(f'<path d="M{a[0]},{a[1]:.1f} {curve(a, b)}" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1">'
                             f'<animate attributeName="stroke-dashoffset" values="1;0" dur=".7s" begin="{begin:.2f}s" fill="freeze" {SPLINE}/></path>')
    edges = "".join(edges)
    comets, flares = [], []
    for k, idx in enumerate(COMETS):
        pts = [NODES[i][j] for i, j in enumerate(idx)]
        d = f"M{pts[0][0]},{pts[0][1]:.1f} " + " ".join(curve(a, b) for a, b in zip(pts, pts[1:]))
        total = sum(curve_len(a, b) for a, b in zip(pts, pts[1:]))
        begin = f"{LIVE + k * PERIOD / len(COMETS):.2f}s"
        timing = f'dur="{PERIOD}s" begin="{begin}" repeatCount="indefinite"'
        # a tapered tail: three dashes share one head, each longer, thinner and fainter
        for L, w, op, blur in ((TAIL * 1.3, 8, .4, True), (TAIL, 1.2, .45, False), (TAIL * .55, 2, .75, False), (TAIL * .22, 3, 1, False)):
            done = min(TRAVEL * (1 + L / total), .99)
            comets.append(f'<path d="{d}" fill="none" stroke="url(#cg{k % 2})" stroke-width="{w}" stroke-linecap="round" '
                          f'stroke-dasharray="{L:.1f} {total + 2 * L:.0f}" stroke-dashoffset="{L:.1f}" opacity="{op}"'
                          f'{FILTER if blur else ""}>'
                          f'<animate attributeName="stroke-dashoffset" values="{L:.1f};{L - total:.1f};{-total:.1f};{-total:.1f}" '
                          f'keyTimes="0;{TRAVEL};{done:.3f};1" {timing}/></path>')
        comets.append(f'<circle r="2.6" fill="{c["head"]}" opacity="0">'
                      f'<animateMotion path="{d}" keyPoints="0;1;1" keyTimes="0;{TRAVEL};1" calcMode="linear" {timing}/>'
                      f'<animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;.03;{TRAVEL - .02:.3f};{TRAVEL + .04:.3f};1" {timing}/></circle>')
        run = 0.0
        for n, (x, y) in enumerate(pts):
            if n:
                run += curve_len(pts[n - 1], pts[n])
            f = max(TRAVEL * run / total, .002)
            e1, e2 = min(f + .05, .995), min(f + .16, .997)
            # the node the comet reaches answers: a ripple spreads and its core lights up
            flares.append(f'<circle cx="{x}" cy="{y:.1f}" r="6" fill="none" stroke="{c["acc"]}" stroke-width="1.4" opacity="0">'
                          f'<animate attributeName="r" values="6;6;17;17" keyTimes="0;{f:.3f};{e2:.3f};1" {timing}/>'
                          f'<animate attributeName="opacity" values="0;0;.7;0;0" keyTimes="0;{max(f - .001, .001):.3f};{f + .001:.3f};{e2:.3f};1" {timing}/></circle>'
                          f'<circle cx="{x}" cy="{y:.1f}" r="3" fill="{c["acc"]}" opacity="0">'
                          f'<animate attributeName="opacity" values="0;0;1;0;0" keyTimes="0;{max(f - .015, .001):.3f};{f + .004:.3f};{e1 + .06:.3f};1" {timing}/></circle>')
    nodes = []
    for ci, col in enumerate(NODES):
        for ri, (x, y) in enumerate(col):
            b = BUILD + COL_GAP * ci + .05 * ri
            nodes.append(f'<circle cx="{x}" cy="{y:.1f}" r="0" fill="{c["node"]}" stroke="{c["acc"]}" stroke-width="2">'
                         f'<animate attributeName="r" values="0;7;5;5.5" keyTimes="0;.45;.75;1" dur=".55s" begin="{b:.2f}s" fill="freeze"/></circle>')
    nodes = "".join(nodes)
    labels = "".join(f'<text class="cap" x="{x}" y="236" text-anchor="middle" opacity="0">{lab}'
                     f'<animate attributeName="opacity" values="0;1" dur=".6s" begin="{BUILD + COL_GAP * i + .2:.2f}s" fill="freeze"/></text>'
                     for i, (x, _, lab) in enumerate(COLS))
    n = len(NOW)
    now = []
    for i, s in enumerate(NOW):
        a = i / n
        keys = [0, a, a + .03, a + 1 / n - .03, a + 1 / n, 1]
        vals = [0, 0, 1, 1, 0, 0]
        if i == 0:
            keys, vals = [0, .03, 1 / n - .03, 1 / n, .97, 1], [0, 1, 1, 0, 0, 0]
        now.append(f'<text class="mono" x="86" y="252" opacity="0">{s.upper()}'
                   f'<animate attributeName="opacity" values="{";".join(map(str, vals))}" keyTimes="{";".join(f"{v:.3f}" for v in keys)}" dur="{3.6 * n}s" repeatCount="indefinite"/></text>')
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 290" width="1200" height="290" role="img" aria-label="Xin Xu, AI builder. From models to agents to machines: building AI that does real work in the world.">
<style>
.sub{{font:400 22px {SANS};fill:{c["sub"]}}}
.mono{{font:500 13.5px {MONO};fill:{c["mono"]};letter-spacing:1.8px}}
.eyebrow{{font:600 13.5px {MONO};fill:{c["acc"]};letter-spacing:2.2px}}
.cap{{font:500 12px {MONO};fill:{c["mono"]};letter-spacing:2px}}
</style>
<defs>
<pattern id="g" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="1.5" cy="1.5" r="1" fill="{c["grid"]}"/></pattern>
<linearGradient id="fade" x1="0" x2="1"><stop offset="0" stop-color="{c["bg"]}"/><stop offset=".5" stop-color="{c["bg"]}" stop-opacity=".9"/><stop offset=".75" stop-color="{c["bg"]}" stop-opacity="0"/></linearGradient>
<linearGradient id="hair" x1="0" x2="1"><stop offset="0" stop-color="{c["acc"]}" stop-opacity="0"/><stop offset=".5" stop-color="{c["acc"]}" stop-opacity=".8"/><stop offset="1" stop-color="{c["acc"]}" stop-opacity="0"/></linearGradient>
<linearGradient id="sheen" gradientUnits="userSpaceOnUse" x1="-260" y1="0" x2="-20" y2="0">
<stop offset="0" stop-color="{c["name"]}"/><stop offset=".5" stop-color="{c["sheen"]}"/><stop offset="1" stop-color="{c["name"]}"/>
<animateTransform attributeName="gradientTransform" type="translate" values="0 0;640 0;640 0" keyTimes="0;.3;1" dur="7s" begin="{T + .4:.1f}s" repeatCount="indefinite"/>
</linearGradient>
<linearGradient id="cg0" gradientUnits="userSpaceOnUse" x1="724" x2="1108"><stop offset="0" stop-color="{c["acc"]}"/><stop offset="1" stop-color="{c["glow"]}"/></linearGradient>
<linearGradient id="cg1" gradientUnits="userSpaceOnUse" x1="724" x2="1108"><stop offset="0" stop-color="{c["glow"]}"/><stop offset="1" stop-color="{c["acc"]}"/></linearGradient>
<radialGradient id="a1"><stop offset="0" stop-color="{c["aur1"]}"/><stop offset="1" stop-color="{c["aur1"]}" stop-opacity="0"/></radialGradient>
<radialGradient id="a2"><stop offset="0" stop-color="{c["aur2"]}"/><stop offset="1" stop-color="{c["aur2"]}" stop-opacity="0"/></radialGradient>
<filter id="blur" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="3"/></filter>
<clipPath id="card"><rect x="1" y="1" width="1198" height="288" rx="20"/></clipPath>
</defs>
<rect x="1" y="1" width="1198" height="288" rx="20" fill="{c["bg"]}"/>
<g clip-path="url(#card)">
<g opacity="{c["aur_op"]}">
<ellipse cx="900" cy="120" rx="260" ry="150" fill="url(#a1)"><animate attributeName="cx" values="880;980;880" dur="16s" repeatCount="indefinite"/><animate attributeName="cy" values="110;160;110" dur="13s" repeatCount="indefinite"/></ellipse>
<ellipse cx="1080" cy="220" rx="220" ry="130" fill="url(#a2)"><animate attributeName="cx" values="1100;1000;1100" dur="18s" repeatCount="indefinite"/></ellipse>
</g>
<rect width="1200" height="290" fill="url(#g)"/>
<rect width="1200" height="290" fill="url(#fade)"/>
<rect x="300" y="0" width="600" height="1.5" fill="url(#hair)"/>
</g>
<rect x="1" y="1" width="1198" height="288" rx="20" fill="none" stroke="{c["border"]}"/>
{name_svg(c)}
<g opacity="0"><animate attributeName="opacity" values="0;0;1" keyTimes="0;{(M + 1.1) / T:.3f};1" dur="{T}s" fill="freeze"/><animateTransform attributeName="transform" type="translate" values="0 10;0 10;0 0" keyTimes="0;{(M + 1.1) / T:.3f};1" calcMode="spline" keySplines="0 0 1 1;0.15 0.75 0.3 1" dur="{T}s" fill="freeze"/>
<circle cx="70" cy="62" r="4" fill="{c["live"]}"/>
<circle cx="70" cy="62" r="4" fill="none" stroke="{c["live"]}" stroke-width="1.5"><animate attributeName="r" values="4;11" dur="2.2s" repeatCount="indefinite"/><animate attributeName="opacity" values=".8;0" dur="2.2s" repeatCount="indefinite"/></circle>
<text class="eyebrow" x="86" y="67">AI BUILDER</text>
<text class="sub" x="66" y="188">From models to agents to machines:</text>
<text class="sub" x="66" y="216">building AI that does real work in the world.</text>
<rect x="66" y="243" width="10" height="10" rx="2" fill="none" stroke="{c["mono"]}" stroke-width="1.4"/>
<rect x="69" y="246" width="4" height="4" rx="1" fill="{c["acc"]}"><animate attributeName="opacity" values="1;.2;1" dur="1.2s" repeatCount="indefinite"/></rect>
{"".join(now)}
</g>
<g fill="none" stroke="{c["edge"]}" stroke-width="1.1">{edges}</g>
{"".join(comets)}
{"".join(flares)}
{nodes}
{labels}
</svg>
'''
    open(f"{out}/banner-{t}.svg", "w").write(svg)
    # the personal site uses the same art without the card: no background, border or rounded clip
    if len(sys.argv) > 2:
        hero = (svg.replace(f'<rect x="1" y="1" width="1198" height="288" rx="20" fill="{c["bg"]}"/>', "")
                   .replace(f'<rect x="1" y="1" width="1198" height="288" rx="20" fill="none" stroke="{c["border"]}"/>', "")
                   .replace('<rect x="1" y="1" width="1198" height="288" rx="20"/>', '<rect width="1200" height="290"/>'))
        assert hero.count("<rect") == svg.count("<rect") - 2
        open(f"{sys.argv[2]}/hero-{t}.svg", "w").write(hero)
print("ok")
