"""Looping line art for the four "What I build" cards, drawn in the box x 330-570, y 26-176.

SMIL, because it plays inside <img> on GitHub. Every loop starts and ends in the same
state, and the plain attributes hold a finished pose for viewers without animation.
- learn:  scattered points gather into a turning sphere, then let go
- act:    an agent sends work to three tools; each result closes a third of its ring
- embody: a two-link arm carries a block across and back (joint angles from inverse kinematics)
- verify: a scan confirms marks one column at a time and holds back the two that are wrong
"""
import math
import random
import re


def f(v):
    s = f"{v:.1f}"
    return s[:-2] if s.endswith(".0") else s


def smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * x * (x * (6 * x - 15) + 10)


def anim(attr, frames, dur, spline=None):
    """frames: [(seconds, value)]; the first and last value should match for a clean loop."""
    if frames[0][0] > 0:
        frames = [(0, frames[0][1])] + frames
    if frames[-1][0] < dur:
        frames = frames + [(dur, frames[-1][1])]
    ks = ""
    if spline:
        ks = f' calcMode="spline" keySplines="{";".join([spline] * (len(frames) - 1))}"'
    n = len(frames) - 1
    even = all(abs(t - dur * i / n) < 1e-6 for i, (t, _) in enumerate(frames))  # then keyTimes is the default
    kt = "" if even else ' keyTimes="' + ";".join(f"{t / dur:.4f}".rstrip("0").rstrip(".") or "0" for t, _ in frames) + '"'
    vals = ";".join(str(v) for _, v in frames)
    tail = f'values="{vals}"{kt}{ks} dur="{dur}s" repeatCount="indefinite"/>'
    if attr in ("translate", "rotate"):
        return f'<animateTransform attributeName="transform" type="{attr}" {tail}'
    return f'<animate attributeName="{attr}" {tail}'


def still(art):
    """The same drawing without its animations, for visitors who ask for reduced motion."""
    return re.sub(r"<animate\w*[^>]*/>", "", art)


SOFT = "0.45 0 0.2 1"


def learn(c):
    D, N, K, CX, CY, R = 14, 96, 56, 462, 102, 66
    rnd = random.Random(7)
    out = []
    for i in range(N):
        y = 1 - 2 * (i + .5) / N
        rad, lon = math.sqrt(1 - y * y), i * math.pi * (3 - math.sqrt(5))
        nx, ny = rnd.uniform(346, 566), rnd.uniform(34, 170)
        ph, lag = rnd.uniform(0, 6.28), rnd.uniform(0, 1.3)

        def at(t):
            g = smooth((t - .9 - lag) / 2.6) * (1 - smooth((t - 11 - lag * .6) / 2.1))
            a = lon + 2 * math.pi * t / D
            x3, z3 = rad * math.cos(a), rad * math.sin(a)
            tilt = .38
            yy, zz = y * math.cos(tilt) - z3 * math.sin(tilt), y * math.sin(tilt) + z3 * math.cos(tilt)
            w = 2 * math.pi * t / D
            x = (1 - g) * (nx + 5 * math.sin(w + ph)) + g * (CX + R * x3)
            yv = (1 - g) * (ny + 4 * math.cos(w + ph)) + g * (CY + R * yy)
            return x, yv, (1 - g) * .28 + g * (.2 + .8 * (zz + 1) / 2)

        fr = [(D * k / K, at(D * k / K)) for k in range(K + 1)]
        x, yv, o = at(7)
        out.append(f'<g transform="translate({f(x)} {f(yv)})">{anim("translate", [(t, f"{f(p[0])} {f(p[1])}") for t, p in fr], D)}'
                   f'<circle r="2.5" opacity="{o:.2f}">{anim("opacity", [(t, f"{p[2]:.2f}") for t, p in fr[::2]], D)}</circle></g>')
    return f'<g fill="{c["acc"]}">{"".join(out)}</g>'


def act(c):
    D, CX, CY, RR = 12, 378, 101, 25
    ys, tx = (46, 101, 156), 528
    icons = [
        '<path d="M-8 -6 L-2 0 L-8 6 M2 6 H9"/>',
        '<path d="M-8 -7 H8 M-8 0 H8 M-8 7 H2"/>',
        '<path d="M-8 8 V1 M0 8 V-8 M8 8 V-3"/>',
    ]
    circ = 2 * math.pi * RR
    wires, tiles, comets, arcs = [], [], [], []
    for i, y in enumerate(ys):
        t0 = .7 + i * 2.7
        p = f"M{CX + RR + 5} {CY} C{CX + 80} {CY} {tx - 70} {y} {tx - 24} {y}"
        wires.append(f'<path d="{p}"/>')
        # out in 0.8 s, 0.9 s of work, back in 0.7 s
        kt = [0, t0, t0 + .8, t0 + 1.7, t0 + 2.4, D]
        comets.append(
            f'<g opacity="0">{anim("opacity", [(0, 0), (t0, 0), (t0 + .12, 1), (t0 + .72, 1), (t0 + .82, 0), (t0 + 1.66, 0), (t0 + 1.78, 1), (t0 + 2.3, 1), (t0 + 2.42, 0), (D, 0)], D)}'
            f'<g><animateMotion path="{p}" keyPoints="0;0;1;1;0;0" keyTimes="{";".join(f"{k / D:.4f}" for k in kt)}" calcMode="spline" '
            f'keySplines="0 0 1 1;{SOFT};0 0 1 1;{SOFT};0 0 1 1" dur="{D}s" repeatCount="indefinite"/>'
            f'<circle r="9" fill="{c["acc"]}" opacity=".18"/><circle r="3.6" fill="{c["acc"]}"/></g></g>')
        a, b, off = t0 + .75, t0 + 1.7, 10.6
        lit = [(0, 0), (a, 0), (a + .25, 1), (off, 1), (off + .8, 0), (D, 0)]
        tiles.append(
            f'<g transform="translate({tx} {y})"><rect x="-21" y="-21" width="42" height="42" rx="12" fill="{c["bg"]}" stroke="{c["rail"]}" stroke-width="1.6"/>'
            f'<g fill="none" stroke="{c["mono"]}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">{icons[i]}</g>'
            f'<g opacity="1">{anim("opacity", lit, D)}<rect x="-21" y="-21" width="42" height="42" rx="12" fill="{c["soft"]}" stroke="{c["acc"]}" stroke-width="1.6"/>'
            f'<g fill="none" stroke="{c["acc"]}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" pathLength="1">{icons[i]}</g></g>'
            f'<rect x="-21" y="-21" width="42" height="42" rx="12" fill="none" stroke="{c["acc"]}" stroke-width="1.4" opacity="0">'
            f'{anim("opacity", [(0, 0), (a, 0), (a + .1, .7), (b, 0), (D, 0)], D)}'
            f'<animateTransform attributeName="transform" type="scale" values="1;1;1.5;1.5" keyTimes="0;{a / D:.4f};{b / D:.4f};1" dur="{D}s" repeatCount="indefinite"/></rect></g>')
        seg = circ / 3
        arcs.append((t0 + 2.35, seg * (i + 1)))
    fr, prev = [(0, f(circ))], 0
    for t, v in arcs:
        fr += [(t, f(circ - prev)), (t + .55, f(circ - v))]
        prev = v
    fr += [(10.6, "0"), (11.4, f(-circ)), (D, f(-circ))]
    done = arcs[-1][0] + .45
    core = (f'<circle cx="{CX}" cy="{CY}" r="{RR}" fill="{c["bg"]}" stroke="{c["rail"]}" stroke-width="3"/>'
            f'<circle cx="{CX}" cy="{CY}" r="{RR}" fill="none" stroke="{c["acc"]}" stroke-width="3" stroke-dasharray="{f(circ)}" '
            f'transform="rotate(-90 {CX} {CY})">{anim("stroke-dashoffset", fr, D, SOFT)}</circle>'
            f'<circle cx="{CX}" cy="{CY}" r="5" fill="{c["acc"]}" opacity="0">{anim("opacity", [(0, 1), (done, 1), (done + .25, 0), (11.1, 0), (11.6, 1), (D, 1)], D)}</circle>'
            f'<path d="M{CX - 9} {CY + 1} l6 6 l12 -13" fill="none" stroke="{c["acc"]}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" '
            f'stroke-dasharray="28">{anim("stroke-dashoffset", [(0, 28), (done + .1, 28), (done + .6, 0), (D, 0)], D, SOFT)}'
            f'{anim("opacity", [(0, 0), (done, 0), (done + .1, 1), (10.6, 1), (11.1, 0), (D, 0)], D)}</path>')
    return f'<g fill="none" stroke="{c["rail"]}" stroke-width="1.8">{"".join(wires)}</g>{"".join(comets)}{"".join(tiles)}{core}'


def embody(c):
    D, L1, L2, SX, SY, FLOOR = 12, 56, 50, 458, 142, 172
    B, HAND = 18, 14  # block size; wrist to the middle of the held block
    XA, XB = SX - 80, SX + 80

    def ik(x, y, side):
        """Shoulder and elbow angles (0 = up) for a wrist target; side -1 bends left, 1 right."""
        dx, dy = x - SX, SY - y
        d = min(math.hypot(dx, dy), L1 + L2 - .01)
        base = math.atan2(dx, dy)
        a = math.acos((L1 ** 2 + d ** 2 - L2 ** 2) / (2 * L1 * d))
        t1 = base - side * a
        ex, ey = SX + L1 * math.sin(t1), SY - L1 * math.cos(t1)
        return t1, math.atan2(x - ex, ey - y) - t1

    low, high = FLOOR - B / 2 - HAND, FLOOR - B / 2 - HAND - 30
    PA, HA = ik(XA, low, -1), ik(XA, high, -1)
    PB, HB = ik(XB, low, 1), ik(XB, high, 1)
    steps = [(0, HA), (.6, HA), (1.3, PA), (1.7, PA), (2.3, HA), (4.3, HB), (4.9, PB), (5.3, PB), (6, HB),
             (6.6, HB), (7.3, PB), (7.7, PB), (8.3, HB), (10.3, HA), (10.9, PA), (11.3, PA), (D, HA)]

    def pose(t):
        for (a, p), (b, q) in zip(steps, steps[1:]):
            if a <= t <= b:
                g = smooth((t - a) / (b - a)) if p != q else 0
                return tuple(u + (v - u) * g for u, v in zip(p, q))
        return steps[-1][1]

    def wrist(p):
        ex, ey = SX + L1 * math.sin(p[0]), SY - L1 * math.cos(p[0])
        return ex + L2 * math.sin(p[0] + p[1]), ey - L2 * math.cos(p[0] + p[1])

    ts = sorted({round(D * k / 96, 4) for k in range(97)} | {a for a, _ in steps})
    deg = math.degrees
    s1 = [(t, f(deg(pose(t)[0]))) for t in ts]
    s2 = [(t, f(deg(pose(t)[1]))) for t in ts]
    s3 = [(t, f(-deg(sum(pose(t))))) for t in ts]

    def block(t):
        if 1.5 <= t <= 5.1 or 7.5 <= t <= 11.1:
            x, y = wrist(pose(t))
            return f"{f(x)} {f(y + HAND)}"
        return f"{f(XB if 5.1 < t < 7.5 else XA)} {f(FLOOR - B / 2)}"

    arc = [wrist(tuple(u + (v - u) * k / 40 for u, v in zip(HA, HB))) for k in range(41)]
    trail = "M" + " L".join(f"{f(x)} {f(y + HAND)}" for x, y in arc)
    ln = sum(math.dist(a, b) for a, b in zip(arc, arc[1:]))
    grip = [(0, 5), (1.3, 5), (1.55, 0), (5.05, 0), (5.3, 5), (7.3, 5), (7.55, 0), (11.05, 0), (11.3, 5), (D, 5)]
    fingers = "".join(
        f'<path d="M{s * 5} 0 H{s * 11} V20" fill="none" stroke="{c["acc"]}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">'
        f'{anim("translate", [(t, f"{s * v} 0") for t, v in grip], D, SOFT)}</path>' for s in (-1, 1))

    def link(n):
        return (f'<path d="M0 0 V{-n}" stroke="{c["acc"]}" stroke-width="13" stroke-linecap="round"/>'
                f'<path d="M0 0 V{-n}" stroke="{c["bg"]}" stroke-width="9" stroke-linecap="round"/>')

    joint = f'<circle r="3" fill="{c["acc"]}"/>'
    p0 = pose(3.0)
    bx, by = wrist(p0)
    sweep = [(0, f(ln)), (2.3, f(ln)), (4.3, 0), (8.3, 0), (10.3, f(ln)), (D, f(ln))]
    return (
        f'<path d="{trail}" fill="none" stroke="{c["rail"]}" stroke-width="1.8" stroke-dasharray="1 7" stroke-linecap="round"/>'
        f'<path d="{trail}" fill="none" stroke="{c["acc"]}" stroke-width="1.8" stroke-linecap="round" opacity=".5" stroke-dasharray="{f(ln)}">'
        f'{anim("stroke-dashoffset", sweep, D, SOFT)}</path>'
        f'<path d="M346 {FLOOR + 1} H570" stroke="{c["rail"]}" stroke-width="2" stroke-linecap="round"/>'
        f'<path d="M{SX - 20} {FLOOR} L{SX - 11} {SY} H{SX + 11} L{SX + 20} {FLOOR} Z" fill="{c["soft"]}" stroke="{c["acc"]}" stroke-width="2" stroke-linejoin="round"/>'
        f'<g transform="translate({f(bx)} {f(by + HAND)})">{anim("translate", [(t, block(t)) for t in ts], D)}'
        f'<rect x="{-B / 2}" y="{-B / 2}" width="{B}" height="{B}" rx="4.5" fill="{c["acc"]}"/></g>'
        f'<g transform="translate({SX} {SY})"><g transform="rotate({f(deg(p0[0]))})">{anim("rotate", s1, D)}{link(L1)}'
        f'<g transform="translate(0 {-L1})"><g transform="rotate({f(deg(p0[1]))})">{anim("rotate", s2, D)}{link(L2)}{joint}'
        f'<g transform="translate(0 {-L2})"><g transform="rotate({f(-deg(sum(p0)))})">{anim("rotate", s3, D)}'
        f'<path d="M-9 0 H9" stroke="{c["acc"]}" stroke-width="2.4" stroke-linecap="round"/>{fingers}{joint}</g></g></g></g>{joint}</g></g>')


def verify(c):
    D, X0, Y0, S, COLS, ROWS = 12, 354, 42, 24, 9, 6
    T0, T1, OFF = .8, 6.0, 10.4
    wrong = {(2, 3), (6, 1)}
    xa, xb = X0 - 16, X0 + S * (COLS - 1) + 16
    ink = "0.4 0 0.6 1"
    out = []
    for i in range(COLS):
        t = T0 + (T1 - T0) * (X0 + i * S - xa) / (xb - xa)
        for j in range(ROWS):
            x, y = X0 + i * S, Y0 + j * S
            out.append(f'<circle cx="{x}" cy="{y}" r="2.4" fill="{c["mono"]}" opacity=".45"/>')
            show = [(0, 0), (t, 0), (t + .3, 1), (OFF + i * .06, 1), (OFF + .6 + i * .06, 0), (D, 0)]
            if (i, j) in wrong:
                pulse = "".join(
                    f'<circle r="8" fill="none" stroke="{c["warn"]}" stroke-width="1.6" opacity="0">'
                    f'{anim("opacity", [(0, 0), (t + s, 0), (t + s + .1, .8), (t + s + 1.3, 0), (D, 0)], D)}'
                    f'{anim("r", [(0, 8), (t + s, 8), (t + s + 1.3, 19), (D, 19)], D, "0.1 0.6 0.3 1")}</circle>' for s in (0, 1.1))
                out.append(f'<g transform="translate({x} {y})">{pulse}<g opacity="1">{anim("opacity", show, D)}'
                           f'<circle r="8" fill="{c["bg"]}" stroke="{c["warn"]}" stroke-width="2.2"/>'
                           f'<path d="M-2.8 -2.8 L2.8 2.8 M2.8 -2.8 L-2.8 2.8" stroke="{c["warn"]}" stroke-width="2.2" stroke-linecap="round"/></g></g>')
            else:
                out.append(f'<circle cx="{x}" cy="{y}" r="5" fill="{c["acc"]}" opacity="1">{anim("opacity", show, D)}'
                           f'{anim("r", [(0, 2.4), (t, 2.4), (t + .22, 6.6), (t + .5, 5), (D, 5)], D, ink)}</circle>')
    h0, h1 = Y0 - 16, Y0 + S * (ROWS - 1) + 16
    scan = (f'<defs><linearGradient id="tr" x1="0" x2="1"><stop offset="0" stop-color="{c["acc"]}" stop-opacity="0"/><stop offset="1" stop-color="{c["acc"]}" stop-opacity=".22"/></linearGradient></defs>'
            f'<g transform="translate({xa} 0)" opacity="0">'
            f'{anim("translate", [(0, f"{xa} 0"), (T0, f"{xa} 0"), (T1, f"{xb} 0"), (D, f"{xb} 0")], D)}'
            f'{anim("opacity", [(0, 0), (T0 - .3, 0), (T0 + .1, 1), (T1 - .1, 1), (T1 + .35, 0), (D, 0)], D)}'
            f'<rect x="-46" y="{h0}" width="46" height="{h1 - h0}" fill="url(#tr)"/>'
            f'<path d="M0 {h0} V{h1}" stroke="{c["acc"]}" stroke-width="2" stroke-linecap="round"/></g>')
    return "".join(out) + scan


ART = {"llms": learn, "agents": act, "robotics": embody, "research": verify}
