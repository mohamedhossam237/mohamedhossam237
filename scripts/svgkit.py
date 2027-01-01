"""Shared drawing helpers. Text is drawn as outlines, so no font is needed to view or build it."""
import json
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GLYPHS = json.loads((ROOT / "scripts" / "glyphs.json").read_text(encoding="utf-8"))

THEMES = {
    "dark": dict(bg="#071330", grid="#14264f", text="#eaf2ff", mute="#a9b9d8", line="#1f3566",
                 sky="#38BDF8", green="#6CC463", amber="#FFC93C", paper="#eaf2ff", ink="#0F2454"),
    "light": dict(bg="#F3F7FB", grid="#dfe9f4", text="#0F2454", mute="#4b5b7c", line="#c5d6ea",
                  sky="#0277B5", green="#137640", amber="#C98500", paper="#ffffff", ink="#0F2454"),
}


def width(s, size, weight="600"):
    f = GLYPHS[weight]
    return sum(f["g"].get(c, f["g"]["?"])[0] for c in s) * size / f["upm"]


def text(s, x, y, size, fill, weight="600", anchor="start"):
    f = GLYPHS[weight]
    k = size / f["upm"]
    x -= {"start": 0, "middle": .5, "end": 1}[anchor] * width(s, size, weight)
    out, pos = [], 0
    for c in s:
        adv, d = f["g"].get(c, f["g"]["?"])
        if d:
            out.append(f'<path transform="translate({pos})" d="{d}"/>')
        pos += adv
    return f'<g transform="translate({x:.1f} {y:.1f}) scale({k:.5f} {-k:.5f})" fill="{fill}">{"".join(out)}</g>'


def svg(w, h, title, body, t, css="", radius=20):
    """A panel with the monitor grid behind it. Motion is off for people who ask for less of it."""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(title)}">'
        f'<title>{escape(title)}</title><style>{css}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>'
        f'<defs><pattern id="grid" width="28" height="28" patternUnits="userSpaceOnUse"><path d="M28 0H0V28" fill="none" stroke="{t["grid"]}"/></pattern>'
        f'<clipPath id="panel"><rect width="{w}" height="{h}" rx="{radius}"/></clipPath></defs>'
        f'<g clip-path="url(#panel)"><rect width="{w}" height="{h}" fill="{t["bg"]}"/><rect width="{w}" height="{h}" fill="url(#grid)"/>{body}</g></svg>'
    )


def beat(h):
    """One heartbeat as relative path commands, 64 wide, h tall."""
    return f"h10q5 {-h*.16:.1f} 10 0h6l4 {h*.1:.1f} 6 {-h*1.1:.1f} 7 {h*1.3:.1f} 5 {-h*.3:.1f}h4q6 {-h*.24:.1f} 12 0"


def save(name, theme, content):
    (ROOT / "assets" / f"{name}-{theme}.svg").write_text(content, encoding="utf-8", newline="\n")
