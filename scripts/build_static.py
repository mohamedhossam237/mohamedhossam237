"""Draws the parts of the profile that do not change: the name, and the three products."""
from svgkit import GLYPHS, THEMES, beat, save, svg, text

W = 840


def hero(t):
    n = GLYPHS["name"]
    x0, y0, x1, y1 = n["box"]
    k = 420 / (x1 - x0)
    ox, oy = W - 62 - x1 * k, 52 - y0 * k
    pt = lambda p: (ox + p[0] * k, oy + p[1] * k)
    (tx, ty), (hx, hy) = pt(n["tail"]), pt(n["head"])
    # The signal enters on the right, writes the name, and leaves as heartbeats.
    # Mirrored, because Arabic is written right to left.
    enter = f"M{W} {hy:.1f}H{hx-3:.1f}"
    leave = f'M0 0h14{beat(74)}h34{beat(74)}h34{beat(74)}h34{beat(74)}h300'
    css = (
        ".w{animation:w 2.2s .5s cubic-bezier(.5,0,.3,1) backwards}@keyframes w{from{transform:translateX(480px)}}"
        ".e{stroke-dasharray:1;animation:d .5s linear backwards}"
        ".l{stroke-dasharray:1;animation:d 2s 2.5s ease-out backwards}@keyframes d{from{stroke-dashoffset:1}}"
        ".p{stroke-dasharray:.07 1;stroke-dashoffset:.07;animation:p 4s 4.6s linear infinite}"
        "@keyframes p{from{stroke-dashoffset:.07}to{stroke-dashoffset:-1}}"
    )
    body = (
        f'<defs><linearGradient id="sig" gradientUnits="userSpaceOnUse" x1="{W}" x2="{W-500}" y1="0" y2="0">'
        f'<stop stop-color="{t["amber"]}"/><stop offset=".5" stop-color="{t["green"]}"/><stop offset="1" stop-color="{t["sky"]}"/></linearGradient>'
        f'<clipPath id="wipe"><rect class="w" x="{ox+x0*k-6:.0f}" y="0" width="480" height="420"/></clipPath></defs>'
        + text("Mohamed Hossam", 40, 84, 40, t["text"], "900")
        + text("AI engineer and software developer", 40, 122, 22, t["mute"])
        + f'<g fill="none" stroke-linejoin="round" stroke-linecap="round" stroke-width="4">'
        f'<path class="e" pathLength="1" stroke="{t["amber"]}" d="{enter}"/>'
        f'<g transform="translate({tx:.1f} {ty-2:.1f}) scale(-1 1)"><path class="l" pathLength="1" stroke="{t["sky"]}" d="{leave}"/>'
        f'<path class="p" pathLength="1" stroke="{t["text"]}" d="{leave}"/></g></g>'
        f'<g clip-path="url(#wipe)"><path fill="url(#sig)" transform="translate({ox:.1f} {oy:.1f}) scale({k:.5f})" d="{n["d"]}"/></g>'
    )
    # The gradient is in page units, so undo the glyph scale inside the path.
    body = body.replace('id="sig" gradientUnits="userSpaceOnUse"',
                        f'id="sig" gradientUnits="userSpaceOnUse" gradientTransform="scale({1/k:.5f}) translate({-ox:.1f} 0)"')
    return svg(W, round(ty + 62), "Mohamed Hossam, AI engineer and software developer", body, t, css)


def channel(t, name, lines, color, art, css):
    body = (f'<rect width="8" height="176" fill="{color}"/>' + text(name, 40, 66, 36, t["text"], "900")
            + "".join(text(s, 40, 104 + i * 30, 21, t["mute"]) for i, s in enumerate(lines)) + art)
    return svg(W, 176, f"{name}: {' '.join(lines)}", body, t, css, 14)


def shafy(t):
    d = f"M470 112{beat(66)}h20{beat(66)}h20{beat(66)}h20{beat(66)}h60"
    art = (f'<g fill="none" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"><path stroke="{t["sky"]}" opacity=".35" d="{d}"/>'
           f'<path class="s" pathLength="1" stroke="{t["sky"]}" d="{d}"/></g>')
    return channel(t, "SHAFY", ["Healthcare for Egypt: patients,", "doctors, labs and an AI assistant"], t["sky"], art,
                   ".s{stroke-dasharray:.45 1;stroke-dashoffset:0;animation:s 3.2s linear infinite}@keyframes s{from{stroke-dashoffset:.45}to{stroke-dashoffset:-1}}")


def hesba(t):
    rows = "".join(f'<rect x="562" y="{y}" width="{w}" height="7" rx="3.5" fill="{t["ink"]}" opacity=".3"/><rect x="690" y="{y}" width="26" height="7" rx="3.5" fill="{t["ink"]}" opacity=".3"/>'
                   for y, w in ((50, 74), (68, 52), (86, 88)))
    paper = (f'<path d="M546 20H732V150l-11.6-9-11.6 9-11.6-9-11.6 9-11.6-9-11.6 9-11.6-9-11.6 9-11.6-9-11.6 9-11.6-9-11.6 9-11.6-9-11.6 9-11.6-9-12 9Z" fill="{t["paper"]}" stroke="{t["line"]}"/>'
             + rows + f'<path d="M562 106H716" stroke="{t["ink"]}" stroke-dasharray="4 4" opacity=".5"/>'
             + text("Paid", 562, 129, 18, t["ink"], "900") + f'<path d="M700 122l6 6 11-13" fill="none" stroke="#137640" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>')
    art = (f'<clipPath id="slot"><rect x="530" y="34" width="220" height="142"/></clipPath><g clip-path="url(#slot)"><g class="r">{paper}</g></g>'
           f'<rect x="522" y="26" width="234" height="12" rx="6" fill="{t["green"]}"/>')
    return channel(t, "HESBA", ["Cashier and store management,", "for shops and clothing stores"], t["green"], art,
                   ".r{animation:r 6s steps(9,end) infinite}@keyframes r{0%{transform:translateY(-134px)}35%,100%{transform:none}}")


def dine(t):
    xs, out = (520, 640, 760), ""
    out += f'<path d="M520 76H760" stroke="{t["line"]}" stroke-width="4"/>'
    for i, (x, label) in enumerate(zip(xs, ("Table", "Kitchen", "Paid"))):
        out += (f'<circle cx="{x}" cy="76" r="20" fill="{t["bg"]}" stroke="{t["line"]}" stroke-width="4"/>'
                f'<circle class="n n{i}" cx="{x}" cy="76" r="20" fill="none" stroke="{t["amber"]}" stroke-width="4"/>'
                + text(label, x, 128, 20, t["mute"], anchor="middle"))
    out += f'<circle class="o" cx="520" cy="76" r="10" fill="{t["amber"]}"/>'
    return channel(t, "DineNorder", ["Orders, tables, kitchen and", "payments for restaurants in Qatar"], t["amber"], out,
                   ".o{animation:o 6s ease-in-out infinite}@keyframes o{0%,18%{transform:none}32%,52%{transform:translateX(120px)}66%,100%{transform:translateX(240px)}}"
                   ".n{opacity:0}.n0{animation:a 6s infinite}.n1{animation:b 6s infinite}.n2{animation:c 6s infinite}"
                   "@keyframes a{0%,18%{opacity:1}24%,100%{opacity:0}}@keyframes b{0%,26%{opacity:0}32%,52%{opacity:1}58%,100%{opacity:0}}@keyframes c{0%,60%{opacity:0}66%,96%{opacity:1}100%{opacity:0}}")


for theme, t in THEMES.items():
    for name, draw in (("hero", hero), ("shafy", shafy), ("hesba", hesba), ("dinenorder", dine)):
        save(name, theme, draw(t))
