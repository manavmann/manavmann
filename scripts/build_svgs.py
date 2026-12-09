#!/usr/bin/env python3
"""Build the animated SVG assets for the profile README.

One source of truth for geometry and copy; two palettes (dark / light).
Writes assets/dark/*.svg and assets/light/*.svg.

    python scripts/build_svgs.py

Design: monochrome terminal UI with a restrained teal accent. Transparent
panels sit on GitHub's own canvas in either theme.
Hierarchy comes from weight, scale, letter-spacing and hairlines.

Motion is restrained to three moves:
  DRAW    hairlines stroke themselves in, once, then freeze
  RISE    type fades up a few pixels, staggered, once, then freeze
  SCAN    a single 1px hairline crosses the panel on a long interval

Load-bearing motion (text reveals, rule draws) is SMIL with safe static
defaults, so a renderer that ignores animation shows finished content
rather than blank content. CSS @keyframes are decorative-only.
"""

import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
W = 900

THEMES = {
    # ink = primary marks, mid = secondary, faint = hairlines
    "dark": {"ink": "#e6edf3", "mid": "#9daab8", "faint": "#303d49", "accent": "#5eead4"},
    "light": {"ink": "#17212c", "mid": "#526273", "faint": "#c5d1da", "accent": "#087f78"},
}

MONO = "monospace"
ADV = 0.6  # monospace advance width as a fraction of font-size


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def head(h, defs="", css=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" '
        f'viewBox="0 0 {W} {h}" role="img">\n'
        f"<style>\n"
        f"text{{font-family:{MONO}}}\n"
        f"@keyframes blink{{0%,45%{{opacity:1}}50%,95%{{opacity:0}}100%{{opacity:1}}}}\n"
        f".cur{{animation:blink 1.1s step-end infinite}}\n"
        f"{css}</style>\n{defs}"
    )


def _staged(attr, hidden, shown, delay, dur, splines=False, extra=""):
    """A reveal that holds its hidden state from t=0 rather than using begin=.

    Using begin= would leave the element at its *static* value until the
    animation starts, which paints the finished state for `delay` seconds and
    then snaps to hidden - a visible flash. Holding the hidden value across a
    leading keyTimes segment avoids that while keeping the static attribute at
    the finished value, so no-SMIL renderers still show completed content.
    """
    if delay == 0:
        tag = (f'<animateTransform attributeName="{attr}" type="translate"' if attr == "transform"
               else f'<animate attributeName="{attr}"')
        return f'{tag} values="{hidden};{shown}" dur="{dur:.2f}s" fill="freeze"/>'
    total = delay + dur
    k = (delay / total) if total else 0.0
    tag = ("<animateTransform attributeName=\"%s\" type=\"translate\"" % attr
           if attr == "transform" else "<animate attributeName=\"%s\"" % attr)
    spline = (' calcMode="spline" keySplines="0 0 1 1;0.16 1 0.3 1"' if splines else "")
    return (f'{tag} values="{hidden};{hidden};{shown}" '
            f'keyTimes="0;{k:.4f};1" dur="{total:.2f}s"{spline}{extra} fill="freeze"/>')


def rise(delay, dur=0.6):
    """RISE: fade a node in. Defaults to visible if SMIL is unsupported."""
    return _staged("opacity", "0", "1", delay, dur)


def draw(x1, y1, x2, y2, colour, width=1, delay=0.0, dur=0.9):
    """DRAW: a hairline that strokes itself in. Renders complete without SMIL."""
    length = abs(x2 - x1) + abs(y2 - y1)
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{colour}" '
            f'stroke-width="{width}" stroke-dasharray="{length}">'
            f'{_staged("stroke-dashoffset", str(length), "0", delay, dur)}</line>')


def scan(t, h, dur="13s", begin="2s"):
    """SCAN: one hairline crossing the panel, then a long pause."""
    return (f'<line x1="0" y1="0" x2="0" y2="{h}" stroke="{t["ink"]}" '
            f'stroke-width="1" opacity="0.14">'
            f'<animateTransform attributeName="transform" type="translate" '
            f'values="0 0;{W} 0;{W} 0" keyTimes="0;0.28;1" '
            f'dur="{dur}" begin="{begin}" repeatCount="indefinite"/></line>')


# --------------------------------------------------------------------------
# header
# --------------------------------------------------------------------------

NAME = "Manav Mann"
TAGLINES = [
    "building software from the interface to the infrastructure",
    "interested in systems, intelligence and everything in between",
    "turning complex problems into practical software",
]


def header(t):
    h = 200
    fs = 15
    adv = fs * ADV
    x0 = 40 + 2 * adv
    widths = [len(s) * adv for s in TAGLINES]
    span, n = 6.0, len(TAGLINES)
    total = span * n

    defs = "<defs>"
    for i, wd in enumerate(widths):
        # One reveal / hold / erase window per phrase. Static first phrase remains visible.
        stops = [(0.0, 0), (i*span, 0), (i*span+1.8, wd),
                 (i*span+4.6, wd), (i*span+5.6, 0), (total, 0)]
        unique = dict(stops)
        times = ";".join(f"{k/total:.5f}" for k in unique)
        values = ";".join(f"{v:.0f}" for v in unique.values())
        defs += (f'<clipPath id="t{i}"><rect x="{x0}" y="158" width="{wd if i == 0 else 0:.0f}" height="26">'
                 f'<animate attributeName="width" values="{values}" keyTimes="{times}" '
                 f'dur="{total:.0f}s" repeatCount="indefinite"/></rect></clipPath>')
    defs += "</defs>"

    s = head(h, defs)

    # the name resolves one character at a time
    nfs, nls = 40, 9
    step = nfs * ADV + nls
    for i, ch in enumerate(NAME):
        if ch == " ":
            continue
        s += (f'<text x="{40 + i*step:.1f}" y="70" font-size="{nfs}" font-weight="700" '
              f'fill="{t["ink"]}">{ch}'
              f'{rise(0.05 * i, 0.4)}'
              f'{_staged("transform", "0 9", "0 0", 0.05 * i, 0.5, splines=True)}'
              f"</text>")

    s += draw(40, 92, W - 40, 92, t["faint"], 1, delay=0.5, dur=1.1)
    s += (f'<text x="40" y="118" font-size="14" fill="{t["ink"]}" letter-spacing="0.3">'
          f'Computing Science @ Simon Fraser University — Statistics minor{rise(0.7)}</text>')
    s += (f'<text x="40" y="140" font-size="12.5" fill="{t["mid"]}" letter-spacing="0.3">'
          f'B.Sc. expected May 2028 · Vancouver, BC{rise(0.85)}</text>')

    # the one looping element
    s += f'<text x="40" y="176" font-size="{fs}" fill="{t["accent"]}">${rise(1.0)}</text>'
    # textLength pins the advance width, so the cursor lands exactly at the end
    # of the text whatever monospace face the viewer's platform resolves to.
    for i, tl in enumerate(TAGLINES):
        s += (f'<g clip-path="url(#t{i})"><text x="{x0:.0f}" y="176" font-size="{fs}" '
              f'textLength="{widths[i]:.0f}" lengthAdjust="spacing" '
              f'fill="{t["ink"]}">{esc(tl)}</text></g>')

    kt, vals = ["0"], [f"{x0:.0f}"]
    for i, wd in enumerate(widths):
        b = i * span
        for off, v in ((1.8, x0 + wd), (4.6, x0 + wd), (5.6, x0), (6.0, x0)):
            kt.append(f"{(b+off)/total:.4f}")
            vals.append(f"{v:.0f}")
    kt[-1], vals[-1] = "1", f"{x0:.0f}"
    s += (f'<rect class="cur" y="163" width="9" height="17" fill="{t["accent"]}" x="{x0+widths[0]:.0f}">'
          f'<animate attributeName="x" values="{";".join(vals)}" keyTimes="{";".join(kt)}" '
          f'dur="{total:.0f}s" repeatCount="indefinite"/></rect>')
    s += scan(t, h, dur="15s", begin="2.5s")
    return s + "</svg>"


# --------------------------------------------------------------------------
# section rules
# --------------------------------------------------------------------------

SECTIONS = [("01", "WHOAMI"), ("02", "PROJECTS"),
            ("03", "EXPERIENCE"), ("04", "STACK")]


def section(t, num, label):
    h = 44
    lx = 40 + 3 * 8.4
    tx = lx + (len(label) + 3) * 8.4 + 18
    s = head(h)
    s += (f'<rect x="16" y="16" width="4" height="12" fill="{t["accent"]}">{rise(0.05)}</rect>')
    s += (f'<text x="32" y="27" font-size="13" font-weight="700" letter-spacing="1" '
          f'fill="{t["mid"]}">{num}{rise(0.1)}</text>')
    s += (f'<text x="{lx:.0f}" y="27" font-size="13" font-weight="700" letter-spacing="3.4" '
          f'fill="{t["ink"]}">{label}{rise(0.18)}</text>')
    s += draw(tx, 22, W - 30, 22, t["faint"], 1, delay=0.28, dur=0.9)
    return s + "</svg>"


# --------------------------------------------------------------------------
# whoami
# --------------------------------------------------------------------------

WHOAMI = [
    "Third-year Computing Science student at SFU, minoring in Statistics.",
    "I build across the stack: web applications, data and distributed systems.",
    "Drawn to algorithms, reliable infrastructure and applied machine learning.",
]


def whoami(t):
    h = 124
    s = head(h)
    s += draw(10, 22, 10, h - 22, t["faint"], 2, delay=0.05, dur=0.8)
    for i, ln in enumerate(WHOAMI):
        s += (f'<text x="34" y="{38+i*30}" font-size="14" fill="{t["ink"]}" '
              f'letter-spacing="0.2">{esc(ln)}{rise(0.2 + i * 0.14)}</text>')
    s += scan(t, h, dur="14s", begin="3s")
    return s + "</svg>"


# --------------------------------------------------------------------------
# distributed cluster — a perspective-projected 3D wireframe, no JavaScript
# --------------------------------------------------------------------------

def cluster(t):
    h, frames = 290, 48
    s = head(h)
    # A coordinator and four storage replicas; illustrative, not a live system.
    centers = [(0,0,0),(-1.55,.85,-.95),(1.55,.85,-.95),
               (1.55,-.85,.95),(-1.55,-.85,.95)]
    half = .34
    corners = [(x*half,y*half,z*half) for x in (-1,1) for y in (-1,1) for z in (-1,1)]
    edges = [(i,j) for i,p in enumerate(corners) for j,q in enumerate(corners)
             if i<j and sum(a!=b for a,b in zip(p,q))==1]
    def project(v, f):
        x,y,z=v
        a=2*math.pi*f/frames
        c,si=math.cos(a),math.sin(a)
        x,z=x*c+z*si,-x*si+z*c
        ct,st=math.cos(-.27),math.sin(-.27)
        y,z=y*ct-z*st,y*st+z*ct
        k=330/(z+5.2)
        return 450+x*k, 132-y*k
    def pt(p): return f"{p[0]:.2f},{p[1]:.2f}"
    def path(points): return "M"+"L".join(pt(p) for p in points)
    def paths_for(f):
        ps=[project(c,f) for c in centers]
        links="".join(path([ps[0],p]) for p in ps[1:])
        cubes=[]
        for cx,cy,cz in centers:
            points=[project((cx+x,cy+y,cz+z),f) for x,y,z in corners]
            cubes.append("".join(path([points[i],points[j]]) for i,j in edges))
        return [links,*cubes]
    frames_data=[paths_for(f) for f in range(frames+1)]
    kt=";".join(f"{f/frames:.6f}" for f in range(frames+1))
    for i in range(6):
        ds=[frame[i] for frame in frames_data]
        color=t["faint"] if i==0 else t["accent"] if i==1 else t["ink"]
        s+=(f'<path d="{ds[0]}" fill="none" stroke="{color}" stroke-width="{1.3 if i else 1.5}" '
            f'stroke-linejoin="round" stroke-linecap="round">'
            f'<animate attributeName="d" values="{";".join(ds)}" keyTimes="{kt}" dur="18s" repeatCount="indefinite"/></path>')
    # Pulses travel from the coordinator to each replica, using precomputed frames.
    for idx in range(1,5):
        points=[]
        for f in range(frames+1):
            a=project(centers[0],f); b=project(centers[idx],f)
            r=((f/frames*3+(idx-1)/4)%1)
            points.append((a[0]+(b[0]-a[0])*r,a[1]+(b[1]-a[1])*r))
        xs=";".join(f"{p[0]:.2f}" for p in points); ys=";".join(f"{p[1]:.2f}" for p in points)
        s+=(f'<circle cx="{points[0][0]:.2f}" cy="{points[0][1]:.2f}" r="3" fill="{t["accent"]}">'
            f'<animate attributeName="cx" values="{xs}" keyTimes="{kt}" dur="18s" repeatCount="indefinite"/>'
            f'<animate attributeName="cy" values="{ys}" keyTimes="{kt}" dur="18s" repeatCount="indefinite"/></circle>')
    s+=f'<text x="450" y="20" text-anchor="middle" font-size="10.5" letter-spacing="2.5" fill="{t["mid"]}">DISTRIBUTED SYSTEMS / 01</text>'
    s+=f'<circle cx="315" cy="257" r="3.5" fill="{t["accent"]}"/><text x="327" y="261" font-size="11" fill="{t["mid"]}">COORDINATOR</text>'
    s+=f'<circle cx="470" cy="257" r="3.5" fill="{t["ink"]}"/><text x="482" y="261" font-size="11" fill="{t["mid"]}">REPLICA NODES</text>'
    return s+"</svg>"

# --------------------------------------------------------------------------
# projects
# --------------------------------------------------------------------------

PROJECTS = [
    ("Calo", "TypeScript / Node.js / PostgreSQL",
     "Calendar synchronization for Canvas coursework.",
     "Canvas API integration, encrypted credentials and calendar feeds."),
    ("Quarry", "Go / Docker / SQLite",
     "Distributed CI/CD execution with dependency-aware scheduling.",
     "Worker leases, attempt fencing and cursor-based job logs."),
    ("Shardwell", "Go / Docker / Distributed systems",
     "Object storage with rendezvous hashing and replicated writes.",
     "Checksums, quorum writes and recovery from node failures."),
    ("Delay-Aware Transit Planner", "Python / LightGBM / GTFS-RT",
     "Predicts Metro Vancouver bus delays using transit and weather data.",
     "Quantile forecasting, A* routing and Monte Carlo simulation."),
]


def projects(t):
    h, step = 364, 84
    s = head(h)
    for i, (name, tag, l1, l2) in enumerate(PROJECTS):
        y = 28 + i * step
        d = 0.15 + i * 0.13
        s += (f'<rect x="24" y="{y-14}" width="2" height="62" fill="{t["ink"]}">'
              f'{_staged("height", "0", "62", d, 0.6, splines=True)}</rect>')
        s += (f'<text x="42" y="{y}" font-size="15.5" font-weight="700" letter-spacing="0.3" '
              f'fill="{t["ink"]}">{esc(name)}{rise(d)}</text>')
        s += (f'<text x="42" y="{y+20}" font-size="11.5" letter-spacing="1.2" '
              f'fill="{t["mid"]}">{esc(tag.upper())}{rise(d+0.07)}</text>')
        s += (f'<text x="42" y="{y+40}" font-size="13" fill="{t["ink"]}">{esc(l1)}{rise(d+0.13)}</text>')
        s += (f'<text x="42" y="{y+58}" font-size="13" fill="{t["mid"]}">{esc(l2)}{rise(d+0.18)}</text>')
    s += draw(10, 22, 10, h - 22, t["faint"], 2, delay=0.05, dur=1)
    s += scan(t, h, dur="16s", begin="3.5s")
    return s + "</svg>"


# --------------------------------------------------------------------------
# experience
# --------------------------------------------------------------------------

EXPERIENCE = [
    ("SFU Blueprint", "Software Developer / May 2025–Present",
     "Building web applications, collaborating with teams and improving software quality."),
    ("Lunar Client", "Software Engineer Intern / May–Aug 2025",
     "Software engineering across application features, tooling and performance."),
]


def experience(t):
    h = 192
    s = head(h)
    for i, (org, role, line) in enumerate(EXPERIENCE):
        y = 36 + i * 88
        d = 0.15 + i * 0.18
        s += (f'<rect x="24" y="{y-14}" width="2" height="60" fill="{t["ink"]}">'
              f'{_staged("height", "0", "60", d, 0.6, splines=True)}</rect>')
        s += (f'<text x="42" y="{y}" font-size="15.5" font-weight="700" letter-spacing="0.3" '
              f'fill="{t["ink"]}">{esc(org)}{rise(d)}</text>')
        s += (f'<text x="42" y="{y+20}" font-size="11.5" letter-spacing="1.2" '
              f'fill="{t["mid"]}">{esc(role.upper())}{rise(d+0.07)}</text>')
        s += (f'<text x="42" y="{y+42}" font-size="13" fill="{t["ink"]}">{esc(line)}{rise(d+0.13)}</text>')
        # a quiet marker for "this is live"
        s += (f'<circle cx="{W-34}" cy="{y-5}" r="3.5" fill="{t["accent"] if i == 0 else t["mid"]}">'
              f'<animate attributeName="opacity" values="1;0.25;1" dur="2.6s" '
              f'begin="{i*0.5:.1f}s" repeatCount="indefinite"/></circle>')
        s += (f'<text x="{W-46}" y="{y-1}" font-size="10.5" letter-spacing="1.4" '
              f'fill="{t["mid"]}" text-anchor="end">{"CURRENT" if i == 0 else "PAST"}{rise(d+0.2)}</text>')
    s += draw(10, 22, 10, h - 22, t["faint"], 2, delay=0.05, dur=0.9)
    s += scan(t, h, dur="15s", begin="4s")
    return s + "</svg>"


# --------------------------------------------------------------------------
# stack
# --------------------------------------------------------------------------

STACK = [
    ("Languages", "Python · Go · Java · C · C++ · TypeScript · JavaScript · SQL · HTML/CSS"),
    ("Frontend & application development", "React · Vue · Tailwind CSS · Qt · Streamlit"),
    ("Backend & APIs", "Node.js · Django · Hono · REST · OAuth · Drizzle ORM · HTTP"),
    ("Databases & data engineering", "PostgreSQL · SQLite · DuckDB · PyArrow · pandas · Protobuf"),
    ("AI / ML & scientific computing", "NumPy · scikit-learn · LightGBM · Matplotlib · Folium"),
    ("Infrastructure & developer tools", "Docker · Docker Compose · Linux · Git · GitHub Actions · Prometheus · Bash"),
    ("Testing & engineering practices", "pytest · Vitest · Go testing · Integration tests · Fault injection · CI/CD"),
    ("Systems & CS foundations", "Distributed systems · Data structures · Algorithms · Computer systems"),
    ("Math & AI foundations", "Statistics · Linear algebra · Probability · Graph search · Reinforcement learning"),
]


def stack(t):
    step = 46
    h = 32 + len(STACK) * step
    s = head(h)
    for i, (cat, items) in enumerate(STACK):
        y = 32 + i * step
        d = 0.15 + i * 0.12
        s += (f'<text x="34" y="{y}" font-size="11" letter-spacing="1.8" font-weight="700" '
              f'fill="{t["mid"]}">{esc(cat.upper())}{rise(d)}</text>')
        s += (f'<text x="34" y="{y+21}" font-size="13" fill="{t["ink"]}">{esc(items)}{rise(d+0.09)}</text>')
        if i < len(STACK) - 1:
            s += draw(34, y + 32, W - 30, y + 32, t["faint"], 1, delay=d + 0.16, dur=0.7)
    s += draw(10, 18, 10, h - 20, t["faint"], 2, delay=0.05, dur=0.9)
    s += scan(t, h, dur="14s", begin="4.5s")
    return s + "</svg>"


# --------------------------------------------------------------------------
# footer
# --------------------------------------------------------------------------

def footer(t):
    h = 76
    s = head(h)
    s += draw(0, 1, W, 1, t["faint"], 1, delay=0.05, dur=1.1)
    s += (f'<circle cx="26" cy="42" r="4" fill="{t["ink"]}">'
          f'<animate attributeName="opacity" values="1;0.2;1" dur="2.4s" repeatCount="indefinite"/></circle>')
    s += (f'<text x="44" y="46" font-size="13" fill="{t["ink"]}">'
          f'always building. always learning. open to software co-ops.{rise(0.3)}</text>')

    # a quiet activity meter — decorative, not live telemetry
    bars = [8, 16, 26, 18, 11, 22, 14, 24, 10]
    for i, bh in enumerate(bars):
        x = W - 34 - (len(bars) - i) * 9
        lo = max(4, bh * 0.35)
        s += (f'<rect x="{x}" y="{42-bh/2:.0f}" width="3" height="{bh}" fill="{t["ink"]}" '
              f'opacity="0.75">'
              f'<animate attributeName="height" values="{bh};{lo:.0f};{bh}" dur="1.8s" '
              f'begin="{i*0.13:.2f}s" repeatCount="indefinite"/>'
              f'<animate attributeName="y" values="{42-bh/2:.0f};{42-lo/2:.0f};{42-bh/2:.0f}" '
              f'dur="1.8s" begin="{i*0.13:.2f}s" repeatCount="indefinite"/></rect>')
    return s + "</svg>"


# --------------------------------------------------------------------------

def link_badge(theme, label):
    dark = theme == "dark"
    fg, bg = ("#ffffff", "#000000") if dark else ("#171717", "#ffffff")
    width = 20 + len(label) * 8
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="23" '
            f'viewBox="0 0 {width} 23" role="img" aria-label="{label}">'
            f'<rect width="{width}" height="23" fill="{bg}"/>'
            f'<text x="{width/2}" y="15.5" fill="{fg}" font-family="Arial, sans-serif" '
            f'font-size="12" text-anchor="middle">{label}</text></svg>')


def build():
    written = []
    for theme, t in THEMES.items():
        out = ROOT / "assets" / theme
        out.mkdir(parents=True, exist_ok=True)
        files = {
            "header-v1.svg": header(t),
            "whoami.svg": whoami(t),
            "cluster.svg": cluster(t),
            "projects.svg": projects(t),
            "experience.svg": experience(t),
            "stack.svg": stack(t),
            "footer.svg": footer(t),
        }
        for label in ("LINKEDIN", "EMAIL", "GITHUB"):
            files[f"link-{label.lower()}.svg"] = link_badge(theme, label)
        for num, label in SECTIONS:
            files[f"s{num}.svg"] = section(t, num, label)
        for name, body in files.items():
            (out / name).write_text(body, encoding="utf-8")
            written.append(f"assets/{theme}/{name}")
    return written


if __name__ == "__main__":
    for p in sorted(build()):
        print(f"  wrote {p}")
