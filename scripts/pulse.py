"""Redraws the two live traces from GitHub data: a year of contributions, and the visitors who left a beat.

Visitors are read from the issues titled "Beat" on every run, so nothing is lost if two people arrive together.
Only the username is used. Issue titles and text never reach the drawing.
"""
import json
import os
import re
import sys
import urllib.request

from svgkit import THEMES, save, svg, text, width

OWNER, REPO = os.environ.get("GITHUB_REPOSITORY", "mohamedhossam237/mohamedhossam237").split("/")
W = 840
QUERY = """query($owner:String!,$repo:String!){
  user(login:$owner){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount}}}}}
  repository(owner:$owner,name:$repo){issues(last:100,orderBy:{field:CREATED_AT,direction:ASC}){nodes{title author{login}}}}
}"""


def fetch():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": QUERY, "variables": {"owner": OWNER, "repo": REPO}}).encode(),
        {"Authorization": f"bearer {os.environ['GH_TOKEN']}", "Content-Type": "application/json", "User-Agent": "profile-pulse"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if data.get("errors"):
        sys.exit(f"GitHub API error: {data['errors']}")
    return data["data"]


def visitors(issues, limit=6):
    """The latest visitors, oldest first, each person once."""
    seen = []
    for i in reversed(issues):
        login = (i.get("author") or {}).get("login", "")
        if i["title"].strip().lower() == "beat" and re.fullmatch(r"[A-Za-z0-9-]{1,39}", login) and login not in seen:
            seen.append(login)
    return seen[:limit][::-1]


def spike(h):
    return f"l2 {h*.08:.1f} 3 {-h*1.08:.1f} 3 {h*1.2:.1f} 2 {-h*.2:.1f}"


def activity(t, total, weeks):
    step, top = (W - 80) / len(weeks), max(weeks) or 1
    d = "M40 150" + "".join((spike(14 + 76 * n / top) if n else "h10") + f"h{step-10:.2f}" for n in weeks)
    label = f"{total:,} contribution{'' if total == 1 else 's'} in the last year"
    body = (text(label, 40, 46, 24, t["text"], "900")
            + f'<path class="d" pathLength="1" d="{d}" fill="none" stroke="{t["green"]}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/>'
            + text("A year ago", 40, 198, 18, t["mute"]) + text("This week", W - 40, 198, 18, t["mute"], anchor="end"))
    return svg(W, 220, f"{label}. Each spike is one week.", body, t,
               ".d{stroke-dasharray:1;animation:d 3s ease-out backwards}@keyframes d{from{stroke-dashoffset:1}}", 14)


def guests(t, names):
    css = ".g{stroke-dasharray:1;animation:g 2.5s ease-out backwards}@keyframes g{from{stroke-dashoffset:1}}"
    if names:
        gap = (W - 80) / len(names)
        d = "M40 104" + "".join(f"h{gap/2-5:.1f}{spike(56)}h{gap/2-5:.1f}" for _ in names)
        labels = ""
        for i, n in enumerate(names):
            shown = n
            while width(shown, 17) > min(gap, 300) - 12:
                shown = shown.rstrip(".")[:-1] + ".."
            labels += text(shown, 40 + gap * (i + .5), 148, 17, t["text"], anchor="middle")
        alt = "Latest visitors: " + ", ".join(names)
    else:
        d, labels, alt = "M40 104H800", text("No beats yet. Yours can be the first.", W / 2, 148, 20, t["mute"], anchor="middle"), "No visitor beats yet"
    body = f'<path class="g" pathLength="1" d="{d}" fill="none" stroke="{t["sky"]}" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"/>{labels}'
    return svg(W, 176, alt, body, t, css, 14)


def main():
    data = fetch()
    cal = data["user"]["contributionsCollection"]["contributionCalendar"]
    weeks = [sum(x["contributionCount"] for x in w["contributionDays"]) for w in cal["weeks"]]
    names = visitors(data["repository"]["issues"]["nodes"])
    for theme, t in THEMES.items():
        save("activity", theme, activity(t, cal["totalContributions"], weeks))
        save("visitors", theme, guests(t, names))
    print(f"{cal['totalContributions']} contributions, {len(names)} visitors")


if __name__ == "__main__":
    main()
