"""Build the profile's generated SVGs: contribution grid and Keystone card.

The grid reads the same public calendar github.com/xinxuxin shows (it counts
private contributions too), so the two always match.
"""
import datetime as dt
import json
import os
import re
import sys
import urllib.parse
import urllib.request

USER = "xinxuxin"
OUT = sys.argv[1] if len(sys.argv) > 1 else "dist"
SANS = 'ui-sans-serif,-apple-system,"Segoe UI",Helvetica,Arial,sans-serif'
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"

THEMES = {
    "light": dict(bg="#ffffff", border="#e5e7eb", text="#0b1220", sub="#4b5563", mono="#9ca3af",
                  acc="#5b88bd", levels=["#eef0f3", "#dde8f5", "#b6cfea", "#86acd8", "#5b88bd"],
                  sweep="#5b88bd", glint="#ffffff", stone="#c7c7cc", key="#1d1d1f"),
    "dark": dict(bg="#0d1117", border="#30363d", text="#e6edf3", sub="#9da7b3", mono="#6e7681",
                 acc="#9fc2e7", levels=["#161b22", "#1c2b3d", "#30547a", "#5b88bd", "#acccee"],
                 sweep="#ffffff", glint="#ffffff", stone="#48484a", key="#f5f5f7"),
}


def get(url, headers=None):
    req = urllib.request.Request(url, headers={"User-Agent": "profile-cards", **(headers or {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode()


def calendar():
    html = get(f"https://github.com/users/{USER}/contributions", {"X-Requested-With": "XMLHttpRequest"})
    tips = {}
    for tid, text in re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]*)</tool-tip>', html):
        m = re.match(r"\s*(No|[\d,]+) contributions?", text)
        if m:
            tips[tid] = 0 if m.group(1) == "No" else int(m.group(1).replace(",", ""))
    days, counts = [], {}
    for td in re.findall(r"<td[^>]*ContributionCalendar-day[^>]*>", html):
        d = re.search(r'data-date="([\d-]+)"', td)
        lv = re.search(r'data-level="(\d)"', td)
        tid = re.search(r'id="([^"]+)"', td)
        if d and lv:
            day = dt.date.fromisoformat(d.group(1))
            days.append((day, int(lv.group(1))))
            counts[day] = tips.get(tid.group(1)) if tid else None
    days.sort()
    if sum(v is None for v in counts.values()) > 5:
        raise SystemExit("calendar tooltips missing")
    total = re.search(r"([\d,]+)\s+contributions?\s+in the last year", re.sub(r"\s+", " ", html))
    if len(days) < 300 or not total:
        raise SystemExit(f"calendar parse failed: {len(days)} days, total={total}")
    return days, total.group(1), {k: v or 0 for k, v in counts.items()}


def shades(counts):
    """Colour step (0-4) per day by rank among active days, so one huge month does not flatten the rest."""
    active = sorted(v for v in counts.values() if v > 0)
    cut = [active[int(len(active) * q)] for q in (.35, .65, .88)] if active else []
    return {d: 0 if v <= 0 else 1 + sum(v >= x for x in cut) for d, v in counts.items()}


def grid_svg(days, total, c, counts):
    W, PAD, TOP = 1200, 56, 92
    first = days[0][0] - dt.timedelta(days=(days[0][0].weekday() + 1) % 7)  # Sunday on or before
    cols = (days[-1][0] - first).days // 7 + 1
    pitch = (W - 2 * PAD) / cols
    size = pitch - 4
    H = TOP + 7 * pitch + 58
    level = shades(counts)
    cells, months, seen = [], [], set()
    for d, _ in days:
        lv = level[d]
        col, row = (d - first).days // 7, (d.weekday() + 1) % 7
        x, y = PAD + col * pitch, TOP + row * pitch
        cells.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{size:.1f}" height="{size:.1f}" rx="3.2" fill="{c["levels"][lv]}"/>')
        if d.day <= 7 and row == 0 and (d.year, d.month) not in seen and col < cols - 2:
            seen.add((d.year, d.month))
            months.append(f'<text class="m" x="{x:.1f}" y="{TOP - 14}">{d.strftime("%b").upper()}</text>')
    last_d, _ = days[-1]
    lc, lr = (last_d - first).days // 7, (last_d.weekday() + 1) % 7
    lx, ly = PAD + lc * pitch + size / 2, TOP + lr * pitch + size / 2
    box, step = size * .72, size * .72 + 5
    legend_x = W - PAD - 46 - 5 * step
    legend = "".join(
        f'<rect x="{legend_x + i * step:.1f}" y="{H - 41:.1f}" width="{box:.1f}" height="{box:.1f}" rx="2.6" fill="{col}"/>'
        for i, col in enumerate(c["levels"]))
    sweep_w = pitch * 3
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H:.0f}" width="{W}" height="{H:.0f}" role="img" aria-label="{total} contributions in the last year">
<style>
.t{{font:600 17px {SANS};fill:{c["text"]}}}
.n{{font:700 17px {SANS};fill:{c["acc"]}}}
.m,.l{{font:500 13px {MONO};fill:{c["mono"]};letter-spacing:1.4px}}
.sw{{animation:sw 9s cubic-bezier(.45,0,.25,1) infinite}}
.ring{{fill:none;stroke:{c["acc"]};stroke-width:2;transform-box:fill-box;transform-origin:center;animation:ring 2.4s ease-out infinite}}
@keyframes sw{{0%{{transform:translateX(-{sweep_w:.0f}px);opacity:0}}8%{{opacity:1}}70%{{opacity:1}}78%,100%{{transform:translateX({W:.0f}px);opacity:0}}}}
@keyframes ring{{0%{{transform:scale(.7);opacity:.9}}100%{{transform:scale(2.2);opacity:0}}}}
@media (prefers-reduced-motion:reduce){{.sw,.ring{{animation:none}}.sw{{opacity:0}}}}
</style>
<defs>
<linearGradient id="sg" x1="0" x2="1"><stop offset="0" stop-color="{c["sweep"]}" stop-opacity="0"/><stop offset=".5" stop-color="{c["sweep"]}" stop-opacity=".16"/><stop offset="1" stop-color="{c["sweep"]}" stop-opacity="0"/></linearGradient>
<clipPath id="cp"><rect x="{PAD - 6}" y="{TOP - 6}" width="{W - 2 * PAD + 12}" height="{7 * pitch + 8:.1f}" rx="6"/></clipPath>
</defs>
<rect x="1" y="1" width="{W - 2}" height="{H - 2:.0f}" rx="18" fill="{c["bg"]}" stroke="{c["border"]}"/>
<text class="m" x="{PAD}" y="44">CONTRIBUTIONS · LAST 12 MONTHS</text>
<text x="{W - PAD}" y="45" text-anchor="end"><tspan class="n">{total}</tspan><tspan class="t" dx="6">contributions</tspan></text>
{"".join(months)}
{"".join(cells)}
<g clip-path="url(#cp)"><rect class="sw" x="0" y="{TOP - 6}" width="{sweep_w:.0f}" height="{7 * pitch + 8:.1f}" fill="url(#sg)"/></g>
<circle class="ring" cx="{lx:.1f}" cy="{ly:.1f}" r="{size / 2:.1f}"/>
<text class="l" x="{legend_x - 10:.1f}" y="{H - 31:.1f}" text-anchor="end">LESS</text>
{legend}
<text class="l" x="{legend_x + 5 * step + 7:.1f}" y="{H - 31:.1f}">MORE</text>
<text class="l" x="{PAD}" y="{H - 31:.1f}">UPDATED {dt.date.today().strftime("%d %b %Y").upper()}</text>
</svg>
'''


def stars():
    headers = {"Accept": "application/vnd.github+json"}
    if os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    n = json.loads(get(f"https://api.github.com/repos/{USER}/keystone-bench", headers))["stargazers_count"]
    return f"{n / 1000:.1f}k".replace(".0k", "k") if n >= 1000 else str(n)


PRIVATE_ORGS = {"eragon-corp"}


def merged_elsewhere():
    """PRs of mine merged into other people's repositories, newest first."""
    headers = {"Accept": "application/vnd.github+json"}
    if os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    q = urllib.parse.quote(f"is:pr is:merged is:public author:{USER} -user:{USER} -org:eragon-corp")
    try:
        items = json.loads(get(f"https://api.github.com/search/issues?q={q}&sort=updated&per_page=50", headers))["items"]
    except Exception as e:  # keep the other cards even if search is unavailable
        print("open source: search failed:", e)
        return None
    out = []
    for it in items:
        repo = it["repository_url"].split("/repos/")[1]
        if repo.split("/")[0].lower() in PRIVATE_ORGS:  # work repos never go on the public page
            continue
        out.append({"repo": repo, "title": it["title"], "url": it["html_url"],
                    "merged": (it.get("pull_request") or {}).get("merged_at") or it["closed_at"]})
    return out


def keystone_svg(star, c):
    W, H = 1200, 250
    stats = [("7,419", "controlled variants"), ("1,260", "HealthBench sources"), ("10", "AI systems tested"), (star, "GitHub stars")]
    stat_svg = "".join(
        f'<text class="sn" x="{256 + i * 220}" y="190">{v}</text><text class="sl" x="{256 + i * 220}" y="215">{k}</text>'
        for i, (v, k) in enumerate(stats))
    # The keystone is pulled out, the arch gives, and it settles once the stone is back.
    D = 9
    stone = lambda *ds: "".join(f'<path d="{d}" fill="{c["stone"]}"/>' for d in ds)
    left = stone("M38.01 73.39 L8.02 72.55 A52.0 52.0 0 0 0 16.09 46.14 L41.42 62.21 A22.0 22.0 0 0 1 38.01 73.39 Z", "M42.34 60.88 L18.25 43.00 A52.0 52.0 0 0 0 40.02 25.99 L51.55 53.69 A22.0 22.0 0 0 1 42.34 60.88 Z")
    right = stone("M68.45 53.69 L79.98 25.99 A52.0 52.0 0 0 0 101.75 43.00 L77.66 60.88 A22.0 22.0 0 0 1 68.45 53.69 Z", "M78.58 62.21 L103.91 46.14 A52.0 52.0 0 0 0 111.98 72.55 L81.99 73.39 A22.0 22.0 0 0 1 78.58 62.21 Z")
    leg = stone("M8.00 74.00 L38.00 74.00 L38.00 100.00 L8.00 100.00 Z", "M82.00 74.00 L112.00 74.00 L112.00 100.00 L82.00 100.00 Z")
    KEY = "M53.06 53.12 L42.01 19.91 A57.0 57.0 0 0 0 77.99 19.91 L66.94 53.12 A22.0 22.0 0 0 1 53.06 53.12 Z"

    def move(attr, frames, ease="0.45 0 0.2 1"):
        kt = ";".join(f"{t / D:.3f}" for t, _ in frames)
        vals = ";".join(str(v) for _, v in frames)
        tag = "animate" if attr == "opacity" else "animateTransform"
        kind = "" if attr == "opacity" else f' type="{attr}"'
        name = "opacity" if attr == "opacity" else "transform"
        return (f'<{tag} attributeName="{name}"{kind} values="{vals}" keyTimes="{kt}" calcMode="spline" '
                f'keySplines="{";".join([ease] * (len(frames) - 1))}" dur="{D}s" repeatCount="indefinite"/>')

    def lean(px, py, a, t0, t1):
        """Tip by a degrees from t0, rock once, hold, and come back upright at t1."""
        r = lambda v: f"{v:.2f} {px} {py}"
        return move("rotate", [(0, r(0)), (t0, r(0)), (t0 + .45, r(a)), (t0 + .8, r(a * .72)), (t0 + 1.1, r(a * .86)),
                               (t1 - .7, r(a * .86)), (t1, r(0)), (D, r(0))])

    # Upper stones have lost their support first and lean further; they are nested, so they also ride on the lower ones.
    lift = move("translate", [(0, "0 0"), (1.2, "0 0"), (2.2, "0 -21"), (5.4, "0 -21"), (6.5, "0 0"), (6.7, "0 -1.6"), (6.95, "0 0"), (D, "0 0")])
    ghost = move("opacity", [(0, 0), (1.8, 0), (2.5, .9), (5.4, .9), (6.1, 0), (D, 0)])
    (l1, l2), (r1, r2) = (re.findall(r"<path[^>]*/>", x) for x in (left, right))
    arch = f'''<g transform="translate(58 62) scale(1.38)">
{leg}
<g>{lean(23, 74, 3.4, 2.0, 6.3)}{l1}<g>{lean(29, 53, 6.5, 1.75, 6.2)}{l2}</g></g>
<g>{lean(97, 74, -3.4, 2.1, 6.3)}{r2}<g>{lean(91, 53, -6.5, 1.85, 6.2)}{r1}</g></g>
<path d="{KEY}" fill="none" stroke="{c["acc"]}" stroke-width="1.4" stroke-dasharray="1 4" stroke-linecap="round" opacity="0">{ghost}</path>
<g>{lift}<path d="{KEY}" fill="{c["key"]}"/></g></g>'''
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Keystone: a clinical decision-evidence benchmark">
<style>
.k{{font:700 38px {SANS};fill:{c["text"]};letter-spacing:-.8px}}
.d{{font:400 22px {SANS};fill:{c["sub"]}}}
.e{{font:600 14px {MONO};fill:{c["acc"]};letter-spacing:1.6px}}
.sn{{font:700 30px {SANS};fill:{c["text"]};letter-spacing:-.5px}}
.sl{{font:400 17px {SANS};fill:{c["mono"]}}}
.still{{display:none}}
@media (prefers-reduced-motion:reduce){{.live{{display:none}}.still{{display:inline}}}}
.ar{{font:400 26px {SANS};fill:{c["mono"]}}}
</style>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="{c["bg"]}" stroke="{c["border"]}"/>
<g class="live">{arch}</g>
<g class="still">{re.sub(r"<animate[^>]*/>", "", arch)}</g>
<text class="e" x="256" y="62">FEATURED · OPEN-SOURCE BENCHMARK</text>
<text class="k" x="254" y="108">Keystone</text>
<text class="d" x="256" y="142">Take away the one fact a clinical answer rests on. Does the AI change its mind?</text>
{stat_svg}
<text class="ar" x="{W - 64}" y="112" text-anchor="end">↗</text>
</svg>
'''


def glint(c, boxes, wait, every=8):
    """A soft light that passes over a chart now and then, clipped to its bars. Images cannot know
    when they scroll into view, so a play-once entrance alone is usually missed."""
    x0 = min(b[0] for b in boxes)
    x1 = max(b[0] + b[2] for b in boxes)
    y0 = min(b[1] for b in boxes)
    y1 = max(b[1] + b[3] for b in boxes)
    w = max(90, (x1 - x0) * .28)
    clip = "".join(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="{r}"/>' for x, y, bw, bh, r in boxes)
    i = f"g{int(x0)}"
    css = (f".{i}{{animation:{i} {every}s cubic-bezier(.45,0,.3,1) {wait}s infinite;opacity:0}}"
           f"@keyframes {i}{{0%{{transform:none;opacity:1}}26%{{opacity:1}}30%,100%{{transform:translateX({x1 - x0 + w:.0f}px);opacity:0}}}}"
           f"@media (prefers-reduced-motion:reduce){{.{i}{{animation:none}}}}")
    svg = (f'<defs><linearGradient id="{i}l"><stop offset="0" stop-color="{c["glint"]}" stop-opacity="0"/>'
           f'<stop offset=".5" stop-color="{c["glint"]}" stop-opacity=".55"/><stop offset="1" stop-color="{c["glint"]}" stop-opacity="0"/></linearGradient>'
           f'<clipPath id="{i}c">{clip}</clipPath></defs>'
           f'<g clip-path="url(#{i}c)"><rect class="{i}" x="{x0 - w:.1f}" y="{y0:.1f}" width="{w:.1f}" height="{y1 - y0:.1f}" fill="url(#{i}l)"/></g>')
    return css, svg


def lines_shipped():
    """Saved estimate from scripts/count_lines.py (run locally: it needs private repos)."""
    path = os.path.join(os.path.dirname(__file__), "..", "data", "lines.json")
    try:
        n = json.load(open(path))["lines_added"]
    except (OSError, KeyError, ValueError):
        return None
    return f"~{n / 1e6:.1f}M" if n >= 1e6 else f"~{round(n / 1e3)}k"


def shipping_svg(counts, total, c, lines=None):
    W, H = 1200, 300
    days = sorted(counts)
    active = sum(1 for d in days if counts[d] > 0)
    pct = round(100 * active / len(days))
    best = run = 0
    for d in days:
        run = run + 1 if counts[d] > 0 else 0
        best = max(best, run)
    busiest = max(counts.values())
    months = []
    y, m = days[-1].year, days[-1].month
    for _ in range(12):
        months.append((y, m))
        y, m = (y, m - 1) if m > 1 else (y - 1, 12)
    months.reverse()
    per = [sum(v for d, v in counts.items() if (d.year, d.month) == ym) for ym in months]
    top = max(per) or 1
    R, CX, CY = 74, 150, 168
    circ = 2 * 3.14159265 * R
    X0, X1, BASE, BH = 600, 1140, 232, 150
    bw = (X1 - X0) / 12
    bars, boxes = [], []
    def compact(v):
        return f"{v / 1000:.1f}k" if v >= 1000 else str(v)
    for i, ((yy, mm), v) in enumerate(zip(months, per)):
        h = max(3, BH * (v / top) ** .5)  # square-root scale, so quieter months stay visible
        x = X0 + i * bw + 6
        boxes.append((x, BASE - h, bw - 12, h, 4))
        bars.append(f'<rect class="bar" x="{x:.1f}" y="{BASE - h:.1f}" width="{bw - 12:.1f}" height="{h:.1f}" rx="4" '
                    f'fill="{c["levels"][4] if v == top else c["levels"][3]}" style="animation-delay:{.15 + i * .06:.2f}s"/>'
                    f'<text class="ml" x="{x + (bw - 12) / 2:.1f}" y="{BASE + 24}" text-anchor="middle">{dt.date(yy, mm, 1).strftime("%b").upper()}</text>')
        bars.append(f'<text class="bv" x="{x + (bw - 12) / 2:.1f}" y="{BASE - h - 9:.1f}" text-anchor="middle">{compact(v)}</text>')
    stats = [(f"{best}", "DAY LONGEST STREAK"), (f"{busiest:,}", "BUSIEST DAY"), (total, "CONTRIBUTIONS")]
    if lines:
        stats.append((lines, "LINES MERGED · EST."))
    top_y, step = (118, 62) if len(stats) == 3 else (94, 55)
    stat_svg = "".join(f'<text class="{"sn wide" if k.startswith("LINES") else "sn"}" x="300" y="{top_y + i * step}">{v}</text><text class="sl" x="300" y="{top_y + 21 + i * step}">{k}</text>'
                       for i, (v, k) in enumerate(stats))
    gcss, gsvg = glint(c, boxes, 3)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Active on {pct}% of days in the last year; longest streak {best} days; {total} contributions">
<style>
.e{{font:600 13px {MONO};fill:{c["acc"]};letter-spacing:1.6px}}
.pc{{font:700 42px {SANS};fill:{c["text"]};letter-spacing:-1.5px}}
.pl,.sl,.ml{{font:500 12.5px {MONO};fill:{c["mono"]};letter-spacing:1.4px}}
.sn{{font:700 30px {SANS};fill:{c["text"]};letter-spacing:-.8px}}
.sn.wide{{letter-spacing:1.5px}}
.bv{{font:600 12px {MONO};fill:{c["acc"]}}}
.ring{{fill:none;stroke:{c["acc"]};stroke-width:14;stroke-linecap:round;stroke-dasharray:{circ:.1f};stroke-dashoffset:{circ:.1f};animation:ring 1.6s cubic-bezier(.6,0,.2,1) .2s forwards}}
.bar{{transform-box:fill-box;transform-origin:bottom;transform:scaleY(0);animation:grow .8s cubic-bezier(.3,0,.2,1) forwards}}
@keyframes ring{{to{{stroke-dashoffset:{circ * (1 - pct / 100):.1f}}}}}
@keyframes grow{{to{{transform:scaleY(1)}}}}
@media (prefers-reduced-motion:reduce){{.ring{{animation:none;stroke-dashoffset:{circ * (1 - pct / 100):.1f}}}.bar{{animation:none;transform:none}}}}
{gcss}
</style>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="{c["bg"]}" stroke="{c["border"]}"/>
<text class="e" x="56" y="50">SHIPPING · LAST 12 MONTHS</text>
<text class="pl" x="{X0 + 6}" y="50">CONTRIBUTIONS PER MONTH · √ SCALE</text>
<circle cx="{CX}" cy="{CY}" r="{R}" fill="none" stroke="{c["levels"][0]}" stroke-width="14"/>
<circle class="ring" cx="{CX}" cy="{CY}" r="{R}" transform="rotate(-90 {CX} {CY})"/>
<text class="pc" x="{CX}" y="{CY + 8}" text-anchor="middle">{pct}%</text>
<text class="pl" x="{CX}" y="{CY + 32}" text-anchor="middle">DAYS ACTIVE</text>
{stat_svg}
<line x1="{X0}" y1="{BASE + .5}" x2="{X1}" y2="{BASE + .5}" stroke="{c["border"]}"/>
{"".join(bars)}
{gsvg}
</svg>
"""


# Papers on the Scholar profile left out of the card's paper list (titles, case-insensitive).
# The card's numbers stay exactly as Scholar reports them.
HIDE = {"a survey of mamba"}


def scholar():
    path = os.path.join(os.path.dirname(__file__), "..", "data", "scholar.json")
    data = json.load(open(path))
    try:
        html = get("https://scholar.google.com/citations?user=VAVwY2UAAAAJ&hl=en",
                   {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36"})
        std = [int(x) for x in re.findall(r'<td class="gsc_rsb_std">(\d+)</td>', html)]
        years = re.findall(r'class="gsc_g_t"[^>]*>(\d{4})<', html)
        vals = [int(v) for v in re.findall(r'class="gsc_g_al">(\d+)<', html)]
        rows = re.findall(r'<tr class="gsc_a_tr">(.*?)</tr>', html, re.S)
        if len(std) >= 5 and years and rows:
            papers = []
            for r in rows:
                t = re.sub(r"<.*?>", "", re.search(r'class="gsc_a_at"[^>]*>(.*?)</a>', r).group(1))
                cc = re.search(r'class="gsc_a_ac[^"]*"[^>]*>(\d*)<', r)
                papers.append({"title": t, "citations": int(cc.group(1) or 0) if cc else 0})
            shown = [p for p in papers if p["title"].strip().lower() not in HIDE]
            data = {"citations": std[0], "h_index": std[2], "i10_index": std[4], "by_year": dict(zip(years, vals)),
                    "papers": len(papers), "top": sorted(shown, key=lambda p: -p["citations"])[:3],
                    "fetched": dt.date.today().isoformat()}
    except Exception as e:  # Scholar often refuses CI runners; keep the stored numbers
        print("scholar: using stored data:", e)
    data["top"] = [p for p in data["top"] if p["title"].strip().lower() not in HIDE]
    return data


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def scholar_svg(d, c):
    W, H = 1200, 300
    years = sorted(d["by_year"].items())
    top = max(v for _, v in years) or 1
    X0, BASE, BH, bw = 560, 232, 140, 58
    cols, boxes, rows = [], [], []
    for i, (yr, v) in enumerate(years):
        h = max(3, BH * v / top)
        x = X0 + i * (bw + 22)
        boxes.append((x, BASE - h, bw, h, 5))
        cols.append(f'<rect class="bar" x="{x}" y="{BASE - h:.1f}" width="{bw}" height="{h:.1f}" rx="5" fill="{c["levels"][4] if v == top else c["levels"][3]}" style="animation-delay:{.2 + i * .12:.2f}s"/>'
                    f'<text class="bv" x="{x + bw / 2}" y="{BASE - h - 10:.1f}" text-anchor="middle">{v}</text>'
                    f'<text class="ml" x="{x + bw / 2}" y="{BASE + 24}" text-anchor="middle">{yr}</text>')
    TX = X0 + len(years) * (bw + 22) + 60
    tmax = max(p["citations"] for p in d["top"]) or 1
    tops = []
    for i, p in enumerate(d["top"]):
        title = p["title"][0].upper() + p["title"][1:]
        title = esc(title if len(title) <= 52 else title[:50].rstrip(" :,") + "…")
        y = 96 + i * 54
        rows.append((TX, y + 10, (1140 - TX - 40) * p["citations"] / tmax, 6, 3))
        tops.append(f'<text class="tt" x="{TX}" y="{y}">{title}</text>'
                    f'<rect x="{TX}" y="{y + 10}" width="{(1140 - TX - 40) * p["citations"] / tmax:.1f}" height="6" rx="3" fill="{c["levels"][3]}"/>'
                    f'<text class="bv" x="1140" y="{y + 17}" text-anchor="end">{p["citations"]}</text>')
    stats = [(str(d["citations"]), "CITATIONS"), (str(d["h_index"]), "H-INDEX"), (str(d["papers"]), "PAPERS")]
    stat_svg = "".join(f'<text class="sn" x="{56 + i * 150}" y="150">{v}</text><text class="sl" x="{58 + i * 150}" y="176">{k}</text>'
                       for i, (v, k) in enumerate(stats))
    fetched = dt.date.fromisoformat(d["fetched"]).strftime("%d %b %Y").upper()
    gcss, gsvg = glint(c, boxes, 3)
    rcss, rsvg = glint(c, rows, 4)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Google Scholar: {d["citations"]} citations, h-index {d["h_index"]}, {d["papers"]} papers">
<style>
.e{{font:600 13px {MONO};fill:{c["acc"]};letter-spacing:1.6px}}
.sn{{font:700 56px {SANS};fill:{c["text"]};letter-spacing:-2px}}
.sl,.ml,.pl{{font:500 12.5px {MONO};fill:{c["mono"]};letter-spacing:1.4px}}
.bv{{font:600 13px {MONO};fill:{c["acc"]}}}
.tt{{font:500 14px {SANS};fill:{c["sub"]}}}
.bar{{transform-box:fill-box;transform-origin:bottom;transform:scaleY(0);animation:grow .9s cubic-bezier(.3,0,.2,1) forwards}}
@keyframes grow{{to{{transform:scaleY(1)}}}}
@media (prefers-reduced-motion:reduce){{.bar{{animation:none;transform:none}}}}
{gcss}{rcss}
</style>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="{c["bg"]}" stroke="{c["border"]}"/>
<text class="e" x="56" y="50">RESEARCH · GOOGLE SCHOLAR</text>
{stat_svg}
<text class="pl" x="58" y="256">UPDATED {fetched}</text>
<text class="pl" x="{X0}" y="50">CITATIONS PER YEAR</text>
<line x1="{X0 - 10}" y1="{BASE + .5}" x2="{X0 + len(years) * (bw + 22) - 12}" y2="{BASE + .5}" stroke="{c["border"]}"/>
{"".join(cols)}
{gsvg}
<text class="pl" x="{TX}" y="50">MOST CITED</text>
{"".join(tops)}
{rsvg}
</svg>
"""


def main():
    os.makedirs(OUT, exist_ok=True)
    days, total, counts = calendar()
    star = stars()
    sch = scholar()
    lines = lines_shipped()
    for name, c in THEMES.items():
        suffix = "" if name == "light" else "-dark"
        open(f"{OUT}/contributions{suffix}.svg", "w").write(grid_svg(days, total, c, counts))
        open(f"{OUT}/keystone{suffix}.svg", "w").write(keystone_svg(star, c))
        open(f"{OUT}/shipping{suffix}.svg", "w").write(shipping_svg(counts, total, c, lines))
        open(f"{OUT}/scholar{suffix}.svg", "w").write(scholar_svg(sch, c))
    # plain numbers for the personal site, which reads them at build time
    oss = merged_elsewhere()
    json.dump({"scholar": sch, "keystone_stars": star, "contributions": total, "lines_merged": lines, "open_source": oss},
              open(f"{OUT}/stats.json", "w"), indent=1)
    print(f"{len(days)} days, {total} contributions, {sum(counts.values()):,} counted, keystone {star} stars, scholar {sch['citations']} ({sch['fetched']})")


if __name__ == "__main__":
    main()
