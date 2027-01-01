"""Draws the parts of the profile that do not change. Run it after editing, then commit the files in assets/.

Every drawing is complete when nothing moves, so it still reads with reduced motion.
"""
from svgkit import GLYPHS, THEMES, beat, save, svg, text, width

W = 840
HEART = "M0 30C-44 2-34-30-14-30-5-30 0-22 0-17 0-22 5-30 14-30 34-30 44 2 0 30Z"


def line(d, color, cls="", w=4, extra=""):
    return (f'<path class="{cls}" pathLength="1" d="{d}" fill="none" stroke="{color}" stroke-width="{w}" '
            f'stroke-linejoin="round" stroke-linecap="round" {extra}/>')


def window(name, start, end, total, move=""):
    """Keyframes that show something from start to end seconds of a loop."""
    a, b = start / total * 100, end / total * 100
    hide = f"opacity:0{';transform:' + move if move else ''}"
    show = f"opacity:1{';transform:none' if move else ''}"
    return (f"@keyframes {name}{{0%,{a:.1f}%{{{hide}}}{min(a + 3, b):.1f}%,{b:.1f}%{{{show}}}"
            f"{min(b + 3, 100):.1f}%,100%{{opacity:0}}}}.{name}{{animation:{name} {total}s infinite}}")


def hero(t):
    n = GLYPHS["name"]
    x0, y0, x1, _ = n["box"]
    k = 420 / (x1 - x0)
    ox, oy = W - 62 - x1 * k, 66 - y0 * k
    (tx, ty), (hx, hy) = [(ox + p[0] * k, oy + p[1] * k) for p in (n["tail"], n["head"])]
    # One pulse enters on the right, lights the name as it is read, and leaves as heartbeats.
    # The outgoing trace is mirrored, because Arabic is written right to left.
    enter = f"M{W} {hy:.1f}H{hx - 3:.1f}"
    leave = f"M0 0h14{beat(74)}h34{beat(74)}h34{beat(74)}h34{beat(74)}h300"
    words = ("AI chatbots", "healthtech", "cashier systems", "mobile apps", "web platforms")
    loop = len(words) * 2.4
    css = (
        ".w{animation:w 2.2s .5s cubic-bezier(.5,0,.3,1) backwards}@keyframes w{from{transform:translateX(480px)}}"
        ".e{stroke-dasharray:1;animation:d .5s linear backwards}"
        ".l{stroke-dasharray:1;animation:d 2s 2.5s ease-out backwards}@keyframes d{from{stroke-dashoffset:1}}"
        ".p{stroke-dasharray:.07 1;stroke-dashoffset:.07;animation:p 6s 4.6s linear infinite}"
        "@keyframes p{0%,28%{stroke-dashoffset:.07}80%,100%{stroke-dashoffset:-1}}"
        ".s{animation:s 6s 4.6s linear infinite}@keyframes s{0%{transform:none}30%,100%{transform:translateX(-640px)}}"
        ".g{opacity:0}.g0{opacity:1}"
    )
    build = text("I build", 40, 160, 22, t["mute"])
    at = 40 + width("I build ", 22)
    for i, word in enumerate(words):
        css += f".g{i}{{animation:g {loop}s {i * 2.4:.1f}s infinite}}"
        build += f'<g class="g g{i}">{text(word, at, 160, 22, t["sky"], "900")}</g>'
    css += "@keyframes g{0%{opacity:0;transform:translateY(8px)}3%,17%{opacity:1;transform:none}20%,100%{opacity:0;transform:translateY(-8px)}}"
    shape = f'transform="translate({ox:.1f} {oy:.1f}) scale({k:.5f})" d="{n["d"]}"'
    body = (
        f'<defs><linearGradient id="sig" gradientUnits="userSpaceOnUse" x1="{W}" x2="{W - 500}" y1="0" y2="0" '
        f'gradientTransform="scale({1 / k:.5f}) translate({-ox:.1f} 0)">'
        f'<stop stop-color="{t["amber"]}"/><stop offset=".5" stop-color="{t["green"]}"/><stop offset="1" stop-color="{t["sky"]}"/></linearGradient>'
        f'<linearGradient id="shine"><stop stop-color="{t["text"]}" stop-opacity="0"/><stop offset=".3" stop-color="{t["text"]}"/><stop offset="1" stop-color="{t["text"]}" stop-opacity="0"/></linearGradient>'
        f'<clipPath id="wipe"><rect class="w" x="{ox + x0 * k - 6:.0f}" y="0" width="480" height="420"/></clipPath>'
        f'<clipPath id="name"><path {shape}/></clipPath></defs>'
        + text("Mohamed Hossam", 40, 84, 40, t["text"], "900")
        + text("AI engineer and software developer", 40, 122, 22, t["mute"]) + build
        + line(enter, t["amber"], "e")
        + f'<g transform="translate({tx:.1f} {ty - 2:.1f}) scale(-1 1)">{line(leave, t["sky"], "l")}{line(leave, t["text"], "p")}</g>'
        f'<g clip-path="url(#wipe)"><path fill="url(#sig)" {shape}/></g>'
        f'<g clip-path="url(#name)"><rect class="s" x="{W + 10}" width="150" height="420" fill="url(#shine)"/></g>'
    )
    return svg(W, round(ty + 52), "Mohamed Hossam, AI engineer and software developer", body, t, css)


def panel(t, h, name, lines, color, art, css, alt=""):
    body = (f'<rect width="8" height="{h}" fill="{color}"/>' + text(name, 40, 66, 36, t["text"], "900")
            + "".join(text(s, 40, 104 + i * 30, 21, t["mute"]) for i, s in enumerate(lines)) + art)
    return svg(W, h, alt or f"{name}: {' '.join(lines)}", body, t, css, 14)


def applab(t):
    """Where he worked: a sample chat with Botaina, and one beat for each of the 16 months."""
    total, out, css = 14, "", ""
    chat = ((True, ["Can I visit the campus?"], .6), (False, ["Yes. Qatar National Library", "is a good first stop."], 3),
            (True, ["Who built you?"], 5.4), (False, ["I'm Qatar Foundation's assistant,", "built with AppLab Qatar."], 7.8))
    y = 50
    for i, (asks, rows, at) in enumerate(chat):
        w = max(width(r, 18) for r in rows) + 32
        h = 16 + 24 * len(rows)
        x = W - 40 - w if asks else 440
        fill, ink = (t["amber"], "#071330") if asks else (t["line"], t["text"])
        out += (f'<g class="m{i}"><rect x="{x:.0f}" y="{y}" width="{w:.0f}" height="{h}" rx="16" fill="{fill}"/>'
                + "".join(text(r, x + 16, y + 26 + j * 24, 18, ink) for j, r in enumerate(rows)) + "</g>")
        css += window(f"m{i}", at, total - .6, total, "translateY(10px)")
        if not asks:  # typing dots, only while she is thinking
            out += f'<g class="t t{i}"><rect x="440" y="{y}" width="68" height="36" rx="16" fill="{t["line"]}"/>' + "".join(
                f'<circle class="dot" style="animation-delay:{j * .15}s" cx="{460 + j * 14}" cy="{y + 18}" r="4" fill="{t["text"]}"/>' for j in range(3)) + "</g>"
            css += window(f"t{i}", at - 1.5, at - .4, total)
        y += h + 10
    css += ".t{opacity:0}.dot{animation:dot .9s infinite}@keyframes dot{0%,60%,100%{transform:none}30%{transform:translateY(-5px)}}"
    step = (W - 80) / 16
    d = "M40 338" + f"h{step / 2 - 5:.2f}l2 3 3-35 3 39 2-7h{step / 2 - 5:.2f}" * 16
    css += ".b{stroke-dasharray:1;animation:b 14s linear infinite}@keyframes b{0%{stroke-dashoffset:1}60%,100%{stroke-dashoffset:0}}"
    out += (text("Sample chat with Botaina", 440, 34, 17, t["mute"])
            + line(d, t["line"], "", 3) + line(d, t["amber"], "b", 3)
            + text("March 2024", 40, 372, 18, t["mute"]) + text("16 months, 16 beats", W / 2, 372, 18, t["text"], "900", "middle")
            + text("July 2025", W - 40, 372, 18, t["mute"], anchor="end"))
    return panel(t, 394, "AppLab Qatar", ["Software Engineer, Doha", "", "I worked on Botaina, Qatar", "Foundation's public chatbot"], t["amber"], out, css,
                 "AppLab Qatar: Software Engineer in Doha, March 2024 to July 2025. I worked on Botaina, Qatar Foundation's public chatbot.")


def shafy(t):
    parts, d, labels = ("Patients", "Doctors", "Assistant", "Labs"), "M436 104", ""
    css = ".s{stroke-dasharray:1;animation:s 7s linear infinite}@keyframes s{0%{stroke-dashoffset:1}60%,100%{stroke-dashoffset:0}}"
    for i, p in enumerate(parts):
        d += f"h13.5{beat(66)}h13.5"
        at = .2 + 7 * .6 * (i + .5) / 4
        labels += text(p, 486 + i * 91, 152, 18, t["mute"], anchor="middle") + f'<g class="k{i}">{text(p, 486 + i * 91, 152, 18, t["sky"], anchor="middle")}</g>'
        css += window(f"k{i}", at, 6.7, 7)
    art = line(d, t["line"]) + line(d, t["sky"], "s") + labels
    return panel(t, 176, "SHAFY", ["Healthcare for Egypt: it connects", "patients and runs the clinic"], t["sky"], art, css,
                 "SHAFY: healthcare for Egypt. It connects patients and runs the clinic, with apps for patients, doctors and labs, and an AI assistant.")


def hesba(t):
    rows, y = "", 58
    for s in ("Point of sale", "Inventory", "Suppliers", "Financial reports"):
        rows += text(s, 540, y, 17, t["ink"]) + f'<path d="M736 {y - 6}l5 5 9-11" fill="none" stroke="#137640" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
        y += 25
    teeth = "l-10.75-9-10.75 9" * 12
    paper = (f'<path d="M514 -6H772V192{teeth}Z" fill="{t["paper"]}" stroke="{t["line"]}"/>' + rows
             + f'<path d="M540 144H748" stroke="{t["ink"]}" stroke-dasharray="4 4" opacity=".5"/>'
             + text("One system, whole shop", 540, 169, 17, t["ink"], "900"))
    art = (f'<clipPath id="slot"><rect x="500" y="32" width="290" height="188"/></clipPath><g clip-path="url(#slot)"><g class="r">{paper}</g></g>'
           f'<rect x="496" y="24" width="294" height="12" rx="6" fill="{t["green"]}"/><circle class="led" cx="776" cy="30" r="3" fill="{t["bg"]}"/>')
    css = (".r{animation:r 8s steps(14,end) infinite}@keyframes r{0%{transform:translateY(-172px)}40%,100%{transform:none}}"
           ".led{animation:led .5s steps(2) infinite}@keyframes led{to{opacity:0}}")
    return panel(t, 212, "HESBA", ["Cashier and store management", "in two editions: point of sale", "and clothing stores"], t["green"], art, css)


def dine(t):
    """An order leaves its table, is cooked, and comes back paid."""
    T, out, css = 9, "", ""
    for i in range(6):
        x, y = 466 + i % 3 * 52, 56 + i // 3 * 52
        out += f'<rect x="{x - 17}" y="{y - 17}" width="34" height="34" rx="9" fill="{t["bg"]}" stroke="{t["line"]}" stroke-width="4"/>'
    out += f'<rect class="on" x="501" y="91" width="34" height="34" rx="9" fill="none" stroke="{t["amber"]}" stroke-width="4"/>'
    out += f'<path d="M588 108H648M716 108H764" stroke="{t["line"]}" stroke-width="4" stroke-dasharray="1 10" stroke-linecap="round"/>'
    # Pot with steam.
    out += (f'<g fill="none" stroke="{t["text"]}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round">'
            f'<path d="M662 96H706V114Q706 126 694 126H674Q662 126 662 114ZM654 100H662M706 100H714"/><path class="lid" d="M660 88H708M684 88V82"/></g>')
    for i, x in enumerate((672, 684, 696)):
        out += f'<path class="st" style="animation-delay:{i * .3}s" d="M{x} 72q-6-8 0-16t0-16" fill="none" stroke="{t["mute"]}" stroke-width="3" stroke-linecap="round"/>'
    out += (f'<circle cx="786" cy="108" r="20" fill="{t["bg"]}" stroke="{t["line"]}" stroke-width="4"/><g class="ok"><circle cx="786" cy="108" r="20" fill="{t["green"]}"/>'
            f'<path d="M777 108l6 7 12-14" fill="none" stroke="{t["bg"]}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></g>'
            f'<g class="o"><rect x="509" y="96" width="18" height="24" rx="3" fill="{t["amber"]}"/><path d="M513 103h10M513 109h7" stroke="#071330" stroke-width="2"/></g>')
    for s, x in (("Tables", 518), ("Kitchen", 684), ("Paid", 786)):
        out += text(s, x, 158, 18, t["mute"], anchor="middle")
    css += (f".o{{animation:o {T}s ease-in-out infinite}}@keyframes o{{0%{{opacity:0;transform:scale(.4)}}5%,15%{{opacity:1;transform:none}}"
            "30%{opacity:1;transform:translateX(166px)}34%,56%{opacity:0;transform:translateX(166px)}60%{opacity:1;transform:translateX(166px)}"
            "70%{opacity:1;transform:translateX(262px)}74%,100%{opacity:0;transform:translateX(268px)}}.o{transform-origin:518px 108px}"
            + window("on", .1, 6.4, T) + window("ok", 6.4, 8.7, T)
            + f".st{{animation:st 1.4s infinite}}@keyframes st{{0%{{opacity:0;transform:translateY(8px)}}50%{{opacity:.9}}100%{{opacity:0;transform:translateY(-8px)}}}}"
            f".lid{{animation:lid {T}s infinite}}@keyframes lid{{0%,34%,40%,46%,52%,58%,100%{{transform:none}}37%,43%,49%,55%{{transform:translateY(-5px)}}}}")
    return panel(t, 184, "DineNorder", ["Orders, tables, kitchen and", "payments for restaurants in Qatar"], t["amber"], out, css)


def thread(t):
    """Four health projects, each with its own signal, meet in SHAFY and the thesis."""
    sine = "q11-20 22 0t22 0" * 4
    leads = (
        ("Basirah", "Voice guide for the blind", t["amber"], "h14" + "v-8h10v8h12v-15h10v15h12v-22h10v22h12" + "h14v-22h10v22h12v-15h10v15h12v-8h10v8h12"),
        ("QUCGM", "Diabetes hand band", t["green"], "c20 0 24-22 44-22s26 32 48 30 28-34 48-30 22 22 36 22"),
        ("IEpilepsy", "Seizure alerts", "#FF6B85" if t["bg"] == "#071330" else "#D42C4C", "h12" + "l4-9 5 15 5-25 6 38 5-29 5 15 5-5" * 4 + "h14"),
        ("Rayig", "Student mood and stress", t["sky"], sine),
    )
    T, out, css = 6, "", ".f{stroke-dasharray:.16 1;stroke-dashoffset:.16}"
    for i, (name, about, color, d) in enumerate(leads):
        y = 52 + i * 70
        d = f"M310 {y}{d}L494 {y}C548 {y} 540 157 588 157"
        out += (text(name, 40, y - 2, 22, t["text"], "900") + text(about, 40, y + 22, 18, t["mute"])
                + line(d, color, "", 3, 'opacity=".4"') + line(d, color, f"f f{i}", 4))
        css += f".f{i}{{animation:f {T}s {i * .25}s ease-in infinite}}"
    css += ("@keyframes f{0%{stroke-dashoffset:.16}45%,100%{stroke-dashoffset:-1}}"
            f".h{{animation:h {T}s infinite}}@keyframes h{{0%,40%,58%,100%{{transform:scale(1)}}44%,53%{{transform:scale(1.22)}}48%{{transform:scale(1.02)}}}}"
            f".x{{stroke-dasharray:.3 1;stroke-dashoffset:.3;animation:x {T}s infinite}}@keyframes x{{0%,52%{{stroke-dashoffset:.3}}80%,100%{{stroke-dashoffset:-1}}}}"
            f".ring{{opacity:0;animation:ring {T}s infinite}}@keyframes ring{{0%,44%{{opacity:0;transform:scale(.8)}}48%{{opacity:.8}}75%,100%{{opacity:0;transform:scale(1.9)}}}}")
    go = "M660 157H752"
    out += (f'<g transform="translate(624 157)"><circle class="ring" r="36" fill="none" stroke="#FF4D6D" stroke-width="3"/>'
            f'<circle r="44" fill="{t["bg"]}"/><path class="h" d="{HEART}" fill="#FF4D6D"/></g>'
            + text("SHAFY", 624, 228, 24, t["text"], "900", "middle") + text("my platform", 624, 252, 18, t["mute"], anchor="middle")
            + line(go, t["line"]) + line(go, "#FF4D6D", "x")
            # A page for the thesis.
            + f'<path d="M760 132H782L794 144V184H760Z" fill="{t["paper"]}" stroke="{t["line"]}" stroke-width="2"/><path d="M767 152h20M767 161h20M767 170h13" stroke="{t["ink"]}" stroke-width="2.5" opacity=".6"/>'
            + text("Thesis", 776, 228, 24, t["text"], "900", "middle") + text("in progress", 776, 252, 18, t["mute"], anchor="middle"))
    return svg(W, 300, "Four health projects, Basirah, QUCGM, IEpilepsy and Rayig, lead to SHAFY and a master's thesis on AI in medicine", out, t, css, 14)


def tools(t):
    """Two belts of tools, strung on a heartbeat line."""
    rows = ((("LLMs", "OpenAI", "LangChain", "Fine-tuning", "Azure Cognitive Search", "Machine learning", "Copilot Studio", "Python", "Pandas", "SQL", "Power BI"), t["sky"], -1),
            (("Next.js", "React", "TypeScript", "Node.js", "Vue.js", "Three.js", "GraphQL", "Flutter", "React Native", "Firebase", "Microsoft Azure", "Figma"), t["green"], 1))
    out, css = "", ""
    for i, (names, color, way) in enumerate(rows):
        x, y, row = 0, 58 + i * 58, ""
        for n in names:
            row += text(n, x, y, 24, t["text"], "900")
            x += width(n, 24, "900") + 14
            row += f'<path d="M{x:.1f} {y - 8}h10l3 3 5-20 5 26 4-9h10" fill="none" stroke="{color}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/>'
            x += 51
        a, b = ("0", f"-{x:.1f}px") if way < 0 else (f"-{x:.1f}px", "0")
        out += f'<g class="r{i}"><g id="row{i}">{row}</g><use href="#row{i}" x="{x:.1f}"/></g>'
        css += f".r{i}{{animation:r{i} {x / 38:.0f}s linear infinite}}@keyframes r{i}{{from{{transform:translateX({a})}}to{{transform:translateX({b})}}}}"
    fade = (f'<defs><linearGradient id="fade"><stop stop-color="{t["bg"]}"/><stop offset=".1" stop-color="{t["bg"]}" stop-opacity="0"/>'
            f'<stop offset=".9" stop-color="{t["bg"]}" stop-opacity="0"/><stop offset="1" stop-color="{t["bg"]}"/></linearGradient></defs><rect width="{W}" height="148" fill="url(#fade)"/>')
    return svg(W, 148, "Tools: " + ", ".join(rows[0][0] + rows[1][0]), out + fade, t, css, 14)


if __name__ == "__main__":
    for theme, t in THEMES.items():
        for name, draw in (("hero", hero), ("applab", applab), ("shafy", shafy), ("hesba", hesba),
                           ("dinenorder", dine), ("thread", thread), ("tools", tools)):
            save(name, theme, draw(t))
