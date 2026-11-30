#!/usr/bin/env python3
"""Build an animated SVG where teammate cursors assemble a live GitHub profile card.

Usage:  python3 generate.py <github-username> [output.svg]
Set GITHUB_TOKEN to avoid API rate limits (the GitHub Action does this automatically).
Standard library only.
"""
import json
import os
import sys
import re
import urllib.request
from collections import Counter
from datetime import date, datetime
from xml.sax.saxutils import escape

USER = sys.argv[1] if len(sys.argv) > 1 else "Phong-Hai"
OUT = sys.argv[2] if len(sys.argv) > 2 else "profile.svg"

# ---------------------------------------------------------------- data
def api(path):
    req = urllib.request.Request(f"https://api.github.com{path}",
                                 headers={"Accept": "application/vnd.github+json",
                                          "User-Agent": "profile-svg-generator"})
    if os.environ.get("GITHUB_TOKEN"):
        req.add_header("Authorization", f"Bearer {os.environ['GITHUB_TOKEN']}")
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)

user = api(f"/users/{USER}")
repos = [r for r in api(f"/users/{USER}/repos?per_page=100&sort=pushed")
         if not r["fork"] and r["name"].lower() != USER.lower()]

stars = sum(r["stargazers_count"] for r in repos)
langs = Counter(r["language"] for r in repos if r["language"])
top_langs = [l for l, _ in langs.most_common(3)]
since = user["created_at"][:4]
display_name = user.get("name") or USER
last_push = max((r["pushed_at"] for r in repos), default=user["updated_at"])

def month(iso):
    return datetime.strptime(iso[:10], "%Y-%m-%d").strftime("%b %Y")

# contribution calendar (the same public data shown on the profile page)
def contributions():
    req = urllib.request.Request(f"https://github.com/users/{USER}/contributions",
                                 headers={"User-Agent": "Mozilla/5.0 profile-svg-generator"})
    with urllib.request.urlopen(req, timeout=20) as r:
        page = r.read().decode("utf-8", "replace")
    cells = re.findall(r'data-date="([\d-]+)" id="(contribution-day-component-[\d-]+)" data-level="(\d)"', page)
    tips = dict(re.findall(r'<tool-tip[^>]*for="(contribution-day-component-[\d-]+)"[^>]*>([^<]*)</tool-tip>', page))
    days = []
    for d, cid, lvl in sorted(cells):
        m = re.match(r"([\d,]+) contribution", tips.get(cid, ""))
        days.append((date.fromisoformat(d), int(m.group(1).replace(",", "")) if m else 0, int(lvl)))
    return days

try:
    days = contributions()
except Exception as e:          # never let a scraping hiccup break the whole card
    print("contribution data unavailable:", e)
    days = []

total_contrib = sum(c for _, c, _ in days)
def streaks(days):
    longest = run = 0
    best = (None, None)
    start = None
    for d, c, _ in days:
        if c:
            run += 1
            start = start or d
            if run > longest:
                longest, best = run, (start, d)
        else:
            run, start = 0, None
    # current streak: count back from today (today may still be empty)
    cur = 0
    seq = list(reversed(days))
    if seq and seq[0][1] == 0:
        seq = seq[1:]
    for _, c, _ in seq:
        if not c:
            break
        cur += 1
    return cur, longest, best
cur_streak, long_streak, long_range = streaks(days)

def short(d):
    return d.strftime("%b %d").replace(" 0", " ")

def span(a, b):
    if a == b:
        return short(a)
    if a.month == b.month and a.year == b.year:
        return f"{short(a)}–{b.day}"
    return f"{short(a)}–{short(b)}"

LANG_COLORS = {"Python": "#3572A5", "JavaScript": "#f1e05a", "TypeScript": "#3178c6",
               "HTML": "#e34c26", "CSS": "#663399", "PHP": "#4F5D95", "Blade": "#f7523f",
               "Java": "#b07219", "C#": "#178600", "C++": "#f34b7d", "Go": "#00ADD8",
               "Rust": "#dea584", "Vue": "#41b883", "Shell": "#89e051", "Less": "#1d365d", "SCSS": "#c6538c"}

# ---------------------------------------------------------------- timeline
W, H = 900, 410
LOOP = 12.0                 # seconds for one full build + hold + fade
FADE0, FADE1 = 10.4, 11.0   # everything fades out here, then the loop restarts
TRAVEL, DRAG = 0.45, 0.55

MATES = {"Maya": "#ff6b8b", "Leo": "#5ce1a6", "Iris": "#7cb8ff", "Theo": "#ffc857"}
START_POS = {"Maya": (200, H + 60), "Leo": (420, H + 60), "Iris": (640, H + 60), "Theo": (960, 300)}
extra_css = []

def pct(t):
    return f"{max(0.0, min(100.0, t / LOOP * 100)):.3f}%"

def text_w(s, size, k=0.58):
    return len(s) * size * k

steps = []   # dicts: mate, x, y, w, h, start, kind ("type"|"block"), svg, chars

def add(mate, x, y, w, h, start, kind, svg, chars=0):
    steps.append(dict(mate=mate, x=x, y=y, w=w, h=h, start=start, kind=kind, svg=svg, chars=chars))

# ---- only stats GitHub's own profile page doesn't already show ----

# language share by bytes across public repos
lang_bytes = Counter()
for r in repos:
    try:
        lang_bytes.update(api(f"/repos/{r['full_name']}/languages"))
    except Exception as e:
        print("languages unavailable for", r["name"], e)
lang_total = sum(lang_bytes.values())
lang_share = [(l, b / lang_total) for l, b in lang_bytes.most_common()] if lang_total else []
if len(lang_share) > 5:
    lang_share = lang_share[:5] + [("Other", sum(p for _, p in lang_share[5:]))]

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
by_weekday = Counter()
for d, c, _ in days:
    by_weekday[d.weekday()] += c
busiest = WEEKDAYS[by_weekday.most_common(1)[0][0]] if total_contrib else "—"
best_day = max(days, key=lambda x: x[1]) if days else None
active_days = sum(1 for _, c, _ in days if c)

# title
title_txt = "MY CODING, BY THE NUMBERS"
add("Maya", 40, 32, text_w(title_txt, 30, 0.72) + 10, 40, 0.3, "type",
    f'<text x="44" y="62" class="title">{escape(title_txt)}</text>', len(title_txt))

# stat row
stat_w, stat_h, stat_y = 190, 100, 96
def plural(n, word):
    return f"{n} {word}{'s' * (n != 1)}"
stats = [
    ("Current streak", plural(cur_streak, "day"), "days in a row, up to today"),
    ("Longest streak", plural(long_streak, "day"), span(*long_range) if long_range[0] else "—"),
    ("Active days", str(active_days), f"of the last {len(days)} days" if days else "—"),
    ("Stars earned", str(stars), f"across {plural(len(repos), 'repo')}"),
]
for i, ((label, value, sub), mate, t) in enumerate(zip(stats, ["Leo", "Iris", "Theo", "Maya"], [1.0, 1.3, 1.6, 1.9])):
    x = 40 + i * (stat_w + 20)
    svg = (f'<rect x="{x}" y="{stat_y}" width="{stat_w}" height="{stat_h}" rx="12" class="panel"/>'
           f'<text x="{x+18}" y="{stat_y+30}" class="small">{escape(label)}</text>'
           f'<text x="{x+18}" y="{stat_y+64}" class="big">{escape(value)}</text>'
           f'<text x="{x+18}" y="{stat_y+86}" class="tiny">{escape(sub)}</text>')
    add(mate, x, stat_y, stat_w, stat_h, t, "block", svg)

# languages panel: stacked bar + legend
lp_x, lp_y, lp_w, lp_h = 40, 216, 540, 130
parts = [f'<rect x="{lp_x}" y="{lp_y}" width="{lp_w}" height="{lp_h}" rx="12" class="panel"/>',
         f'<text x="{lp_x+18}" y="{lp_y+30}" class="small">Languages I write (by code size)</text>']
bx, bw = lp_x + 18, lp_w - 36
cx = bx
for j, (l, p) in enumerate(lang_share):
    w = bw * p
    parts.append(f'<rect x="{cx:.1f}" y="{lp_y+46}" width="{max(w - 2, 1):.1f}" height="12" rx="3" '
                 f'fill="{LANG_COLORS.get(l, "#8a8f99")}"/>')
    cx += w
for j, (l, p) in enumerate(lang_share):
    lx = bx + (j % 3) * 170
    ly = lp_y + 84 + (j // 3) * 24
    parts.append(f'<circle cx="{lx+5}" cy="{ly-4}" r="5" fill="{LANG_COLORS.get(l, "#8a8f99")}"/>'
                 f'<text x="{lx+16}" y="{ly}" class="leg">{escape(l)} <tspan class="tiny">{p*100:.1f}%</tspan></text>')
if not lang_share:
    parts.append(f'<text x="{bx}" y="{lp_y+80}" class="tiny">no language data yet</text>')
add("Iris", lp_x, lp_y, lp_w, lp_h, 2.6, "block", "".join(parts))

# habits panel
hp_x, hp_y, hp_w, hp_h = 600, 216, 260, 130
best_txt = f"{best_day[1]} on {short(best_day[0])}" if best_day and best_day[1] else "—"
svg = (f'<rect x="{hp_x}" y="{hp_y}" width="{hp_w}" height="{hp_h}" rx="12" class="panel"/>'
       f'<text x="{hp_x+18}" y="{hp_y+30}" class="small">Busiest weekday</text>'
       f'<text x="{hp_x+18}" y="{hp_y+58}" class="mid">{escape(busiest)}</text>'
       f'<text x="{hp_x+18}" y="{hp_y+88}" class="small">Most contributions in a day</text>'
       f'<text x="{hp_x+18}" y="{hp_y+114}" class="mid">{escape(best_txt)}</text>')
add("Theo", hp_x, hp_y, hp_w, hp_h, 3.0, "block", svg)

# footer
foot_txt = f"auto-updated every 6 hours from public GitHub data"
add("Leo", 40, 366, text_w(foot_txt, 13) + 10, 22, 3.8, "type",
    f'<text x="44" y="382" class="foot">{escape(foot_txt)}</text>', len(foot_txt))

# ---------------------------------------------------------------- render
css, defs, body, boxes = [], [], [], []

for i, s in enumerate(steps):
    c = MATES[s["mate"]]
    d0 = s["start"] + TRAVEL
    d1 = d0 + DRAG
    c1 = d1 + (min(1.3, 0.04 * s["chars"]) if s["kind"] == "type" else 0.35)
    # selection box: grows from top-left during the drag, fades after content lands
    css.append(f"@keyframes b{i}{{0%,{pct(d0)}{{transform:scale(0);opacity:0}}"
               f"{pct(d0+0.01)}{{opacity:1}}"
               f"{pct(d1)}{{transform:scale(1);opacity:1}}"
               f"{pct(c1+0.35)},100%{{transform:scale(1);opacity:0}}}}"
               f".b{i}{{animation:b{i} {LOOP}s infinite;animation-timing-function:ease-in-out}}")
    boxes.append(f'<g transform="translate({s["x"]:.0f},{s["y"]:.0f})">'
                 f'<rect class="sel b{i}" width="{s["w"]:.0f}" height="{s["h"]:.0f}" stroke="{c}" fill="{c}" fill-opacity=".1"/>'
                 f'<g class="b{i}" style="transform-origin:{s["w"]:.0f}px {s["h"]:.0f}px">'
                 f'<rect x="{s["w"]-62:.0f}" y="{s["h"]+4:.0f}" width="62" height="15" rx="3" fill="{c}"/>'
                 f'<text x="{s["w"]-31:.0f}" y="{s["h"]+15:.0f}" class="dim">{s["w"]:.0f}×{s["h"]:.0f}</text></g></g>')
    # content
    css.append(f"@keyframes c{i}{{0%,{pct(d1 - 0.05)}{{opacity:0}}{pct(d1+0.25)},{pct(FADE0)}{{opacity:1}}"
               f"{pct(FADE1)},100%{{opacity:0}}}}.c{i}{{animation:c{i} {LOOP}s infinite}}")
    if s["kind"] == "type":
        n = max(1, s["chars"])
        css.append(f"@keyframes t{i}{{0%,{pct(d1)}{{transform:scaleX(0);animation-timing-function:steps({n})}}"
                   f"{pct(c1)},100%{{transform:scaleX(1)}}}}"
                   f".t{i}{{transform-box:fill-box;transform-origin:0 0;animation:t{i} {LOOP}s infinite}}")
        defs.append(f'<clipPath id="k{i}"><rect class="t{i}" x="{s["x"]:.0f}" y="{s["y"]-6:.0f}" '
                    f'width="{s["w"]+20:.0f}" height="{s["h"]+12:.0f}"/></clipPath>')
        body.append(f'<g class="c{i}" clip-path="url(#k{i})">{s["svg"]}</g>')
    else:
        body.append(f'<g class="c{i}">{s["svg"]}</g>')

# cursors: waypoint keyframes
cursor_svg = []
for name, color in MATES.items():
    sx, sy = START_POS[name]
    pts = [(0, sx, sy)]
    for s in [s for s in steps if s["mate"] == name]:
        px, py = pts[-1][1], pts[-1][2]
        pts.append((s["start"], px, py))
        pts.append((s["start"] + TRAVEL, s["x"], s["y"]))
        pts.append((s["start"] + TRAVEL + DRAG, s["x"] + s["w"], s["y"] + s["h"]))
    # after the last job, drift slightly inward so the name tag stays inside the card
    lt, lx, ly = pts[-1]
    lx, ly = min(lx - 30, W - 90), min(ly - 14, H - 40)
    pts += [(lt + 0.8, lx, ly), (FADE0, lx, ly), (FADE1 + 0.3, sx, sy), (LOOP, sx, sy)]
    frames, last_t = [], -1
    for t, x, y in pts:
        if t <= last_t:
            continue
        last_t = t
        frames.append(f"{pct(t)}{{transform:translate({x:.0f}px,{y:.0f}px);animation-timing-function:cubic-bezier(.6,0,.3,1)}}")
    css.append(f"@keyframes m{name}{{{''.join(frames)}}}.m{name}{{animation:m{name} {LOOP}s infinite}}")
    lw = len(name) * 7 + 16
    cursor_svg.append(
        f'<g class="m{name}"><path d="M1 1 L1 18 L5.5 13.8 L8.6 21 L11.6 19.7 L8.6 12.6 L15 12.6 Z" '
        f'fill="{color}" stroke="#000" stroke-width="1.3" stroke-linejoin="round"/>'
        f'<rect x="15" y="17" width="{lw}" height="18" rx="9" fill="{color}"/>'
        f'<text x="{15 + lw/2:.0f}" y="30" class="tag">{name}</text></g>')

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(display_name)} GitHub profile, assembled by animated cursors">
<title>{escape(display_name)} on GitHub</title>
<style>
text{{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif}}
.name{{font-size:58px;font-weight:900;fill:#ecebe8;letter-spacing:-1.5px}}
.sub{{font-size:17px;fill:#a3a8b2}}
.repo{{font-size:17px;font-weight:700;fill:#ecebe8}}
.muted{{font-size:13px;fill:#8a8f99}}
.small{{font-size:12.5px;fill:#8a8f99}}
.title{{font-size:30px;font-weight:900;fill:#ecebe8;letter-spacing:-.5px}}
.tiny{{font-size:11.5px;fill:#6b707a}}
.leg{{font-size:13px;fill:#c9ccd2}}
.mid{{font-size:22px;font-weight:800;fill:#ecebe8;letter-spacing:-.5px}}
.big{{font-size:34px;font-weight:800;fill:#ecebe8;letter-spacing:-1px}}
.foot{{font-size:13px;fill:#6b707a;font-family:ui-monospace,SFMono-Regular,Menlo,monospace}}
.dim{{font-size:9.5px;font-weight:700;fill:#000;text-anchor:middle;font-family:ui-monospace,Menlo,monospace}}
.tag{{font-size:11px;font-weight:700;fill:#000;text-anchor:middle}}
.panel{{fill:#14161b;stroke:#262a33}}
.sel{{stroke-width:1.5;vector-effect:non-scaling-stroke;transform-box:fill-box;transform-origin:0 0}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.sel,[class^=m],[class^=b]{{display:none}}}}
{''.join(css)}
{''.join(extra_css)}
</style>
<defs>
<pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="1" fill="#ffffff12"/></pattern>
{''.join(defs)}
</defs>
<rect width="{W}" height="{H}" rx="18" fill="#0b0c0f"/>
<rect width="{W}" height="{H}" rx="18" fill="url(#dots)"/>
{''.join(body)}
{''.join(boxes)}
{''.join(cursor_svg)}
</svg>
'''

with open(OUT, "w", encoding="utf-8") as f:
    f.write(svg)
print(f"wrote {OUT}: {len(repos)} repos, {stars} stars, langs={top_langs}")

# share live numbers with hero.py
with open("stats.json", "w", encoding="utf-8") as f:
    json.dump({"current_streak": cur_streak, "longest_streak": long_streak, "active_days": active_days,
               "days": len(days), "busiest_weekday": busiest, "stars": stars,
               "public_repos": user["public_repos"], "followers": user["followers"],
               "languages": [[l, round(p, 4)] for l, p in lang_share]}, f, indent=1)
