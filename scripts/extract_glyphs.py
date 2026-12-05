import json, sys
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

font = TTFont(sys.argv[1]); out = sys.argv[2]
gs = font.getGlyphSet(); cmap = font.getBestCmap(); upm = font["head"].unitsPerEm
SIZE = 74; k = SIZE / upm

def contours(name):
    rec = DecomposingRecordingPen(gs); gs[name].draw(rec)
    cs, cur = [], []
    for op, args in rec.value:
        cur.append((op, args))
        if op in ("closePath", "endPath"):
            cs.append(cur); cur = []
    return cs

def d_of(cs):
    pen = SVGPathPen(None, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
    tp = TransformPen(pen, (k, 0, 0, -k, 0, 0))
    for c in cs:
        for op, args in c:
            getattr(tp, op)(*args)
    return pen.getCommands()

data = {"size": SIZE, "ascender": font["hhea"].ascent * k, "glyphs": {}}
for ch in "Xinu ":
    name = cmap[ord(ch)]
    adv = gs[name].width * k
    cs = contours(name) if ch != " " else []
    g = {"adv": round(adv, 2), "d": d_of(cs)}
    if ch == "i":
        def top(c):
            ys = [a[1] for op, args in c for a in args if a]
            return max(ys)
        cs.sort(key=top)
        g["stem"], g["dot"] = d_of(cs[:-1]), d_of(cs[-1:])
        ys = [a[1] for op, args in cs[-1] for a in args if a]; xs = [a[0] for op, args in cs[-1] for a in args if a]
        g["dot_box"] = [min(xs) * k, -max(ys) * k, max(xs) * k, -min(ys) * k]
    data["glyphs"][ch] = g
# kerning between the pairs we use, from the font's GPOS is complex; report advances only
json.dump(data, open(out, "w"), indent=1)
print({c: g["adv"] for c, g in data["glyphs"].items()}, data["glyphs"]["i"]["dot_box"])
