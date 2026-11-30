#!/usr/bin/env python3
"""Odoo 20 employee-form style animated card for the profile README.

Usage: python3 hero.py [username]   -> writes hero.svg
Reads live numbers from stats.json (written by generate.py). Standard library only.
"""
import base64
import json
import sys
import urllib.request
from xml.sax.saxutils import escape as e

from engine import Scene, text_w

USER = sys.argv[1] if len(sys.argv) > 1 else "Phong-Hai"

# ------------------------------------------------------------------ your content (edit freely)
NAME = "Phong"
JOB = "Odoo Developer"
FOCUS = "Odoo modules & business workflows"
TAGS = ["Odoo", "Python", "Django", "Laravel", "PHP", "PostgreSQL"]
EXPERIENCE = [("Now", "Odoo developer", "Building Odoo modules and business workflows"),
              ("Side project", "file-converter", "PDF ⇄ Word, HEIC → JPG"),
              ("Side project", "video-downloader", "Grab videos from anywhere")]
SKILLS = [("Python", "Intermediate", 60), ("HTML", "Intermediate", 60), ("JavaScript", "Intermediate", 50),
          ("CSS", "Intermediate", 50), ("PHP", "Beginner", 30)]
STAGES, STAGE = ["Learning", "Building", "Shipping"], "Building"

# Odoo 20 values measured from a live Odoo 20 instance
C = dict(bg="#f8f9fa", text="#212529", muted="#495057", faint="#6c757d", ph="#adb5bd", white="#ffffff",
         border="#dee2e6", border2="#ced4da", primary="#714B67", link="#017e84", teal_soft="#e6f2f3",
         dot="#1aa7af", hover="#e9ecef")
TAG_STYLES = [("#fbe4d5", "#8a4a1f", "#f2c4a5"), ("#d6f0f5", "#1f6e7d", "#a9dbe5"), ("#ece0f5", "#6b3d8c", "#d4bce6"),
              ("#e0ecd3", "#496b2a", "#c4dbae"), ("#fde2e4", "#a33b4a", "#f6bcc3"), ("#dfe7fb", "#36509c", "#bccbf3")]
LANG_COLORS = {"Python": "#3572A5", "JavaScript": "#f1e05a", "HTML": "#e34c26", "CSS": "#663399", "PHP": "#4F5D95",
               "Blade": "#f7523f", "Less": "#1d365d", "SCSS": "#c6538c", "TypeScript": "#3178c6"}

ICONS = {  # 16x16 line icons
    "Repositories": '<path d="M3 13V3a1.5 1.5 0 0 1 1.5-1.5H13v11H4.5A1.5 1.5 0 0 0 3 14a1.5 1.5 0 0 0 1.5 1.5H13"/>',
    "Stars": '<path d="m8 1.5 2 4.2 4.5.6-3.3 3.1.8 4.5L8 11.8l-4 2.1.8-4.5L1.5 6.3 6 5.7z"/>',
    "Streak": '<path d="M8 15c2.8 0 4.5-2 4.5-4.6 0-2.7-2-4-2.7-6-.7 1.3-1.4 2-2.7 2 0-1.4 0-2.7-1.4-4-.6 2.7-2.6 4-2.6 7.3C3.1 13 5 15 8 15z"/>',
    "Active days": '<rect x="1.5" y="2.5" width="13" height="12" rx="1.5"/><path d="M11 1v3M5 1v3M1.5 6.5h13"/>',
}

try:
    S = json.load(open("stats.json"))
except FileNotFoundError:
    S = {"current_streak": 0, "active_days": 0, "stars": 0, "languages": []}


def avatar_data():
    """Embed the public GitHub avatar (README images can't load external files)."""
    try:
        req = urllib.request.Request(f"https://github.com/{USER}.png?size=224", headers={"User-Agent": "profile-svg"})
        with urllib.request.urlopen(req, timeout=20) as r:
            kind = r.headers.get_content_type() or "image/png"
            return f"data:{kind};base64,{base64.b64encode(r.read()).decode()}"
    except Exception as ex:
        print("avatar unavailable:", ex)
        return None


def card():
    W, H = 900, 610
    sc = Scene(W, H, loop=14, fade=(12.4, 13.0), title=f"{NAME} — Developers",
               label=f"{NAME}'s profile shown as an Odoo 20 employee record, filled in by animated cursors")
    F = []  # fixed chrome

    # page + navbar (transparent in Odoo 20)
    F.append(f'<rect width="{W}" height="{H}" rx="10" fill="{C["bg"]}" stroke="{C["border"]}"/>')
    F.append('<g transform="translate(14,10)"><circle cx="8" cy="7" r="4" fill="#714B67"/><circle cx="16.5" cy="8" r="3.2" fill="#1AD3BB"/>'
             '<path d="M1.5 20c.6-4.4 3.3-7 6.5-7s5.9 2.6 6.5 7z" fill="#E46E78"/><path d="M12.5 20c.5-3.6 2.2-5.7 4.3-5.7s3.8 2.1 4.3 5.7z" fill="#F9A825"/></g>')
    F.append(f'<text x="44" y="28" class="brand">Developers</text>')
    F.append(f'<rect x="138" y="11" width="56" height="24" rx="6" fill="{C["hover"]}"/>')
    for x, m in [(146, "Profile"), (206, "Projects")]:
        F.append(f'<text x="{x}" y="28" class="t14">{m}</text>')
    F.append(f'<text x="{W-120}" y="28" class="t14">@{e(USER)}</text>')

    # control panel: Follow + breadcrumb + joined smart buttons
    F.append(f'<rect x="12" y="50" width="58" height="28" rx="6" fill="#fff" stroke="{C["primary"]}"/>'
             f'<text x="41" y="69" class="btnc" fill="{C["primary"]}">Follow</text>'
             f'<text x="80" y="61" class="t13" fill="{C["link"]}">Developers</text><text x="80" y="76" class="t14">{e(NAME)}</text>')
    smart = [("Repositories", str(S.get("public_repos", "—")) if "public_repos" in S else None),
             ("Stars", str(S.get("stars", 0))), ("Streak", f'{S.get("current_streak", 0)} days'), ("Active days", str(S.get("active_days", 0)))]
    smart = [(l, v) for l, v in smart if v is not None]
    bw = 104
    sx0 = W - 12 - bw * len(smart)
    sc.add("Theo", sx0, 47, bw * len(smart), 34, 0.3, "block",
           f'<rect x="{sx0}" y="47" width="{bw*len(smart)}" height="34" rx="6" fill="#fff" stroke="{C["border2"]}"/>'
           + "".join(f'<line x1="{sx0+i*bw}" y1="47" x2="{sx0+i*bw}" y2="81" stroke="{C["border2"]}"/>' for i in range(1, len(smart)))
           + "".join(f'<g transform="translate({sx0+i*bw+10},56)" fill="none" stroke="{C["muted"]}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">{ICONS[l]}</g>'
                     f'<text x="{sx0+i*bw+32}" y="61" class="sv">{e(v)}</text><text x="{sx0+i*bw+32}" y="75" class="t12">{e(l)}</text>'
                     for i, (l, v) in enumerate(smart)))

    # status bar row
    sc.add("Maya", 12, 90, 96, 28, 0.6, "block",
           f'<rect x="12" y="90" width="96" height="28" rx="6" fill="{C["primary"]}"/><text x="60" y="109" class="btnc" fill="#fff">View source</text>')
    seg_w = 84
    gx = W - 12 - seg_w * len(STAGES)
    stage_svg = f'<rect x="{gx}" y="90" width="{seg_w*len(STAGES)}" height="28" rx="6" fill="#fff" stroke="{C["border2"]}"/>'
    for i, s in enumerate(STAGES):
        x = gx + i * seg_w
        if i:
            stage_svg += f'<line x1="{x}" y1="90" x2="{x}" y2="118" stroke="{C["border2"]}"/>'
        if s == STAGE:
            stage_svg += (f'<rect x="{x+1}" y="91" width="{seg_w-2}" height="26" fill="{C["teal_soft"]}"/>'
                          f'<rect x="{x+1}" y="115" width="{seg_w-2}" height="2" fill="{C["link"]}"/>')
        stage_svg += f'<text x="{x+seg_w/2}" y="108.5" class="seg{" on" if s == STAGE else ""}">{s}</text>'
    sc.add("Iris", gx, 90, seg_w * len(STAGES), 28, 0.9, "block", stage_svg)

    # sheet
    shx, shy, shw, shh = 12, 128, W - 24, H - 140
    F.append(f'<rect x="{shx}" y="{shy}" width="{shw}" height="{shh}" rx="8" fill="#fff" stroke="{C["border"]}"/>')

    # avatar
    ax, ay, asz = shx + 20, shy + 22, 104
    av = avatar_data()
    clip = f'<clipPath id="avc"><rect x="{ax}" y="{ay}" width="{asz}" height="{asz}" rx="6"/></clipPath>'
    av_svg = (f'<image href="{av}" x="{ax}" y="{ay}" width="{asz}" height="{asz}" clip-path="url(#avc)" preserveAspectRatio="xMidYMid slice"/>'
              if av else f'<rect x="{ax}" y="{ay}" width="{asz}" height="{asz}" rx="6" fill="{C["primary"]}"/>'
                         f'<text x="{ax+asz/2}" y="{ay+66}" class="avt">{e(NAME[0])}</text>')
    sc.defs.append(clip)
    sc.add("Maya", ax, ay, asz, asz, 1.3, "block",
           av_svg + f'<circle cx="{ax-1}" cy="{ay+12}" r="6" fill="#f59e0b" stroke="#fff" stroke-width="2"/>')

    # name, job, lines
    nx = ax + asz + 16
    sc.add(None, nx, ay - 2, text_w(NAME, 33.6, .6), 40, 2.1, "type",
           f'<text x="{nx}" y="{ay+30}" class="h1">{e(NAME)}</text>', len(NAME), dur=0.4)
    sc.add(None, nx, ay + 38, text_w(JOB, 15, .55), 20, 2.6, "type",
           f'<text x="{nx}" y="{ay+53}" class="job">{e(JOB)}</text>', len(JOB), dur=0.5)
    lines = [(f"@{USER}", C["link"]), (FOCUS, C["text"])]
    for i, (txt, col) in enumerate(lines):
        y = ay + 78 + i * 22
        F.append(f'<circle cx="{nx+6}" cy="{y-4}" r="5" fill="none" stroke="{C["muted"]}" stroke-width="1.5"/>')
        sc.add(None, nx + 20, y - 15, text_w(txt, 14, .55), 20, 3.0 + i * 0.5, "type",
               f'<text x="{nx+20}" y="{y}" class="t14" fill="{col}">{e(txt)}</text>', len(txt), dur=0.5)
    # tags
    ty = ay + 122
    F.append(f'<path d="M{nx+1} {ty-9} h6 l5 5 -6 6 -5 -5z" fill="none" stroke="{C["muted"]}" stroke-width="1.5" stroke-linejoin="round"/>')
    cx = nx + 20
    for i, t in enumerate(TAGS):
        bg, fg, bd = TAG_STYLES[i % len(TAG_STYLES)]
        tw = text_w(t, 12, .58) + 16
        sc.add(["Leo", "Iris", "Theo", "Maya"][i % 4], cx, ty - 14, tw, 20, 4.0 + i * 0.25, "block",
               f'<rect x="{cx:.0f}" y="{ty-14}" width="{tw:.0f}" height="20" rx="10" fill="{bg}" stroke="{bd}"/>'
               f'<text x="{cx+tw/2:.0f}" y="{ty}" class="tag" fill="{fg}">{e(t)}</text>')
        cx += tw + 4
    # ribbon
    rbx = shx + shw - 20 - 120
    sc.add("Leo", rbx, ay, 120, 26, 1.8, "block",
           f'<rect x="{rbx}" y="{ay}" width="120" height="26" rx="13" fill="#fff" stroke="#22c55e"/>'
           f'<text x="{rbx+60}" y="{ay+17.5}" class="rib">Odoo Developer</text>')

    # notebook
    nby = shy + 182
    F.append(f'<line x1="{shx}" y1="{nby+36}" x2="{shx+shw}" y2="{nby+36}" stroke="{C["border"]}"/>')
    tx = shx + 20
    for i, t in enumerate(["Resume", "Work", "Stats", "Contacts", "About"]):
        tw = text_w(t, 14, .56) + 32
        if i == 0:
            F.append(f'<path d="M{tx} {nby+37} v-30 a6 6 0 0 1 6 -6 h{tw-12} a6 6 0 0 1 6 6 v30" fill="#fff" stroke="{C["border"]}"/>'
                     f'<path d="M{tx+1} {nby+7} a6 6 0 0 1 6 -6 h{tw-14} a6 6 0 0 1 6 6" fill="none" stroke="{C["primary"]}" stroke-width="1.5"/>')
        else:
            F.append(f'<path d="M{tx} {nby+36} v-30 a6 6 0 0 1 6 -6 h{tw-12} a6 6 0 0 1 6 6 v30" fill="{C["bg"]}" stroke="{C["border"]}"/>')
        F.append(f'<text x="{tx+tw/2:.0f}" y="{nby+24}" class="tab{" on" if i == 0 else ""}">{t}</text>')
        tx += tw - 1

    # resume timeline (left column)
    lx, ly = shx + 20, nby + 66
    F.append(f'<text x="{lx}" y="{ly}" class="rtype">Experience</text>')
    F.append(f'<line x1="{lx+4}" y1="{ly+12}" x2="{lx+4}" y2="{ly+12+len(EXPERIENCE)*62-24}" stroke="{C["border2"]}"/>')
    for i, (when, title, desc) in enumerate(EXPERIENCE):
        y = ly + 28 + i * 62
        sc.add(["Iris", "Theo", "Leo"][i % 3], lx, y - 12, 380, 50, 5.2 + i * 0.5, "block",
               f'<circle cx="{lx+4}" cy="{y-4}" r="4.5" fill="{C["dot"]}"/>'
               f'<text x="{lx+18}" y="{y}" class="when">{e(when)}</text>'
               f'<text x="{lx+18}" y="{y+18}" class="ttl">{e(title)}</text>'
               f'<text x="{lx+18}" y="{y+34}" class="t13" fill="{C["muted"]}">{e(desc)}</text>')

    # skills table (right column) — real language share
    rx, rw = shx + shw / 2 + 10, shw / 2 - 30
    F.append(f'<text x="{rx}" y="{ly-6}" class="sep">SKILLS</text><line x1="{rx}" y1="{ly}" x2="{rx+rw}" y2="{ly}" stroke="{C["border"]}"/>')
    F.append(f'<text x="{rx+8}" y="{ly+22}" class="th">Skill</text><text x="{rx+rw*0.38}" y="{ly+22}" class="th">Level</text>'
             f'<line x1="{rx}" y1="{ly+31}" x2="{rx+rw}" y2="{ly+31}" stroke="{C["border"]}"/>')
    for i, (skill, lvl, pct) in enumerate(SKILLS[:5]):
        y = ly + 56 + i * 31
        bx = rx + rw * 0.66
        sc.add(["Maya", "Leo", "Iris", "Theo", "Maya"][i], rx, y - 16, rw, 26, 6.2 + i * 0.35, "block",
               f'<text x="{rx+8}" y="{y}" class="t14">{e(skill)}</text>'
               f'<text x="{rx+rw*0.38}" y="{y}" class="t14">{e(lvl)}</text>'
               f'<rect x="{bx}" y="{y-8}" width="80" height="7" rx="3.5" fill="{C["hover"]}"/>'
               f'<rect x="{bx}" y="{y-8}" width="{80*pct/100:.1f}" height="7" rx="3.5" fill="{C["primary"]}"/>'
               f'<text x="{rx+rw-4}" y="{y}" class="pct">{pct} %</text>'
               f'<line x1="{rx}" y1="{y+10}" x2="{rx+rw}" y2="{y+10}" stroke="{C["border"]}"/>')

    for f in F:
        sc.fixed(f)
    return sc.render(style=f"""
text{{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Helvetica Neue",Ubuntu,"Noto Sans",Arial,sans-serif}}
text:not([fill]){{fill:{C["text"]}}}
.brand{{font-size:16.8px}} .t14{{font-size:14px}} .t13{{font-size:13px}} .t12{{font-size:12px}}
.btnc{{font-size:13.5px;font-weight:500;text-anchor:middle}}
.sv{{font-size:12px;font-weight:500;fill:{C["primary"]}}}
.seg{{font-size:13px;text-anchor:middle}} .seg.on{{fill:{C["link"]};font-weight:600}}
.h1{{font-size:33.6px;font-weight:500;fill:#000}}
.job{{font-size:15px;fill:{C["muted"]}}}
.tag{{font-size:12px;text-anchor:middle}}
.rib{{font-size:13px;fill:#15803d;text-anchor:middle}}
.tab{{font-size:14px;text-anchor:middle}} .tab.on{{fill:{C["primary"]}}}
.rtype{{font-size:15px;font-weight:700}}
.when{{font-size:12px;font-weight:600}}
.ttl{{font-size:16px;font-weight:500}}
.sep{{font-size:13px;font-weight:700;fill:{C["muted"]}}}
.th{{font-size:14px;font-weight:700}}
.pct{{font-size:12px;font-weight:700;text-anchor:end}}
.avt{{font-size:46px;fill:#fff;text-anchor:middle}}
""")


if __name__ == "__main__":
    with open("hero.svg", "w", encoding="utf-8") as f:
        f.write(card())
    print("wrote hero.svg")
