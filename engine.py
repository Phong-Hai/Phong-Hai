"""Tiny engine for animated 'teammate cursors build it' SVGs (pure CSS, works in GitHub READMEs)."""
from xml.sax.saxutils import escape

MATES = {"Maya": "#ff6b8b", "Leo": "#5ce1a6", "Iris": "#7cb8ff", "Theo": "#ffc857"}
TRAVEL, DRAG = 0.45, 0.55
CURSOR_PATH = "M1 1 L1 18 L5.5 13.8 L8.6 21 L11.6 19.7 L8.6 12.6 L15 12.6 Z"


def text_w(s, size, k=0.58):
    return len(s) * size * k


class Scene:
    def __init__(self, W, H, loop=12.0, fade=(10.4, 11.0), title="", label=""):
        self.W, self.H, self.loop = W, H, loop
        self.fade0, self.fade1 = fade
        self.title, self.label = title, label
        self.steps, self.css, self.defs, self.static = [], [], [], []
        self.start_pos = {"Maya": (W * .2, H + 60), "Leo": (W * .45, H + 60),
                          "Iris": (W * .7, H + 60), "Theo": (W + 60, H * .5)}

    def pct(self, t):
        return f"{max(0.0, min(100.0, t / self.loop * 100)):.3f}%"

    def add(self, mate, x, y, w, h, start, kind, svg, chars=0, dur=None, box=True):
        """mate=None -> appears/types without a cursor. kind: 'type' or 'block'."""
        self.steps.append(dict(mate=mate, x=x, y=y, w=w, h=h, start=start, kind=kind,
                               svg=svg, chars=chars, dur=dur, box=box and mate is not None))

    def fixed(self, svg):
        """Always-visible background elements."""
        self.static.append(svg)

    def render(self, style=""):
        css, boxes, body = self.css, [], []
        p = self.pct
        for i, s in enumerate(self.steps):
            if s["mate"]:
                d0 = s["start"] + TRAVEL
                d1 = d0 + DRAG
            else:
                d0 = d1 = s["start"]
            dur = s["dur"] if s["dur"] is not None else (
                min(1.3, 0.04 * s["chars"]) if s["kind"] == "type" else 0.35)
            c1 = d1 + dur
            if s["box"]:
                c = MATES[s["mate"]]
                css.append(f"@keyframes b{i}{{0%,{p(d0)}{{transform:scale(0);opacity:0}}{p(d0+0.01)}{{opacity:1}}"
                           f"{p(d1)}{{transform:scale(1);opacity:1}}{p(c1+0.35)},100%{{transform:scale(1);opacity:0}}}}"
                           f".b{i}{{animation:b{i} {self.loop}s infinite;animation-timing-function:ease-in-out}}")
                boxes.append(f'<g transform="translate({s["x"]:.0f},{s["y"]:.0f})">'
                             f'<rect class="sel b{i}" width="{s["w"]:.0f}" height="{s["h"]:.0f}" stroke="{c}" fill="{c}" fill-opacity=".1"/></g>')
            css.append(f"@keyframes c{i}{{0%,{p(d1 - 0.05)}{{opacity:0}}{p(d1 + (0.25 if s['mate'] else 0.05))},{p(self.fade0)}{{opacity:1}}"
                       f"{p(self.fade1)},100%{{opacity:0}}}}.c{i}{{animation:c{i} {self.loop}s infinite}}")
            if s["kind"] == "type":
                n = max(1, s["chars"])
                css.append(f"@keyframes t{i}{{0%,{p(d1)}{{transform:scaleX(0);animation-timing-function:steps({n})}}"
                           f"{p(c1)},100%{{transform:scaleX(1)}}}}"
                           f".t{i}{{transform-box:fill-box;transform-origin:0 0;animation:t{i} {self.loop}s infinite}}")
                self.defs.append(f'<clipPath id="k{i}"><rect class="t{i}" x="{s["x"]:.0f}" y="{s["y"]-6:.0f}" '
                                 f'width="{s["w"]+12:.0f}" height="{s["h"]+12:.0f}"/></clipPath>')
                body.append(f'<g class="c{i}" clip-path="url(#k{i})">{s["svg"]}</g>')
            else:
                body.append(f'<g class="c{i}">{s["svg"]}</g>')

        cursors = []
        for name, color in MATES.items():
            mine = [s for s in self.steps if s["mate"] == name]
            if not mine:
                continue
            sx, sy = self.start_pos[name]
            pts = [(0, sx, sy)]
            for s in mine:
                pts.append((s["start"], pts[-1][1], pts[-1][2]))
                pts.append((s["start"] + TRAVEL, s["x"], s["y"]))
                pts.append((s["start"] + TRAVEL + DRAG, s["x"] + s["w"], s["y"] + s["h"]))
            lt, lx, ly = pts[-1]
            lx, ly = min(lx - 24, self.W - 90), min(ly - 12, self.H - 40)
            pts += [(lt + 0.8, lx, ly), (self.fade0, lx, ly), (self.fade1 + 0.3, sx, sy), (self.loop, sx, sy)]
            frames, last = [], -1
            for t, x, y in pts:
                if t <= last:
                    continue
                last = t
                frames.append(f"{p(t)}{{transform:translate({x:.0f}px,{y:.0f}px);"
                              f"animation-timing-function:cubic-bezier(.6,0,.3,1)}}")
            css.append(f"@keyframes m{name}{{{''.join(frames)}}}.cur{name}{{animation:m{name} {self.loop}s infinite}}")
            lw = len(name) * 7 + 16
            cursors.append(f'<g class="cur{name}"><path d="{CURSOR_PATH}" fill="{color}" stroke="#000" '
                           f'stroke-width="1.3" stroke-linejoin="round"/><rect x="15" y="17" width="{lw}" height="18" '
                           f'rx="9" fill="{color}"/><text x="{15 + lw/2:.0f}" y="30" class="tag">{name}</text></g>')

        return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{self.W}" height="{self.H}" viewBox="0 0 {self.W} {self.H}" role="img" aria-label="{escape(self.label)}">
<title>{escape(self.title)}</title>
<style>
text{{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif}}
.mono{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}}
.tag{{font-size:11px;font-weight:700;fill:#000;text-anchor:middle}}
.sel{{stroke-width:1.5;vector-effect:non-scaling-stroke;transform-box:fill-box;transform-origin:0 0}}
{style}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.sel,[class^=cur]{{display:none}}}}
{''.join(css)}
</style>
<defs>{''.join(self.defs)}</defs>
{''.join(self.static)}
{''.join(body)}
{''.join(boxes)}
{''.join(cursors)}
</svg>
'''
