"""Renders a custom animated 3D-ribbon contribution activity graph.

Fetches the last year of contributions from the GitHub GraphQL API and writes an SVG
with weekly totals as an extruded glowing ribbon, line-draw animation and stats.

usage: GITHUB_TOKEN=... python scripts/activity_graph.py <username> <out.svg>
"""
import datetime as dt
import json
import os
import sys
import urllib.request

user, out = sys.argv[1], sys.argv[2]
QUERY = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{date contributionCount}}}}}}"""
req = urllib.request.Request(
    "https://api.github.com/graphql",
    data=json.dumps({"query": QUERY, "variables": {"login": user}}).encode(),
    headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}", "Content-Type": "application/json",
             "User-Agent": "profile-activity-graph"})
cal = json.load(urllib.request.urlopen(req))["data"]["user"]["contributionsCollection"]["contributionCalendar"]
weeks = [[(d["date"], d["contributionCount"]) for d in w["contributionDays"]] for w in cal["weeks"]]
days = [d for w in weeks for d in w]
total = cal["totalContributions"]
weekly = [sum(c for _, c in w) for w in weeks]

# stats
active = sum(1 for _, c in days if c)
best_day = max(days, key=lambda d: d[1])
longest = run = 0
for _, c in days:
    run = run + 1 if c else 0
    longest = max(longest, run)
cur = 0
seq = [c for _, c in days]
if seq and seq[-1] == 0:
    seq = seq[:-1]  # today not counted yet
for c in reversed(seq):
    if not c:
        break
    cur += 1

MONO = "'JetBrains Mono','Fira Code',Consolas,'Courier New',monospace"
FONT = "'Segoe UI',Ubuntu,'Helvetica Neue',Arial,sans-serif"
CYAN, BLUE = "#7DD3FC", "#247BFF"
W, H = 900, 360
X0, X1, Y0, Y1 = 64, 858, 140, 300  # chart box
DX, DY = 12, -12                    # ribbon extrusion

top = max(weekly) or 1
step = max(1, -(-top // 4))
ymax = step * 4
n = len(weekly)
px = [X0 + (X1 - X0) * i / (n - 1) for i in range(n)]
py = [Y1 - (Y1 - Y0) * v / ymax for v in weekly]


def f(v):
    return f"{v:.1f}"


def smooth(xs, ys, ox=0.0, oy=0.0):
    pts = [(x + ox, y + oy) for x, y in zip(xs, ys)]
    d = f"M{f(pts[0][0])} {f(pts[0][1])}"
    for i in range(len(pts) - 1):
        p0 = pts[i - 1] if i else pts[i]
        p1, p2 = pts[i], pts[i + 1]
        p3 = pts[i + 2] if i + 2 < len(pts) else p2
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, min(Y1 + oy, p1[1] + (p2[1] - p0[1]) / 6))
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, min(Y1 + oy, p2[1] - (p3[1] - p1[1]) / 6))
        d += f"C{f(c1[0])} {f(c1[1])} {f(c2[0])} {f(c2[1])} {f(p2[0])} {f(p2[1])}"
    return d


line = smooth(px, py)
back = smooth(px, py, DX, DY)
area = f"{line}L{f(X1)} {Y1}L{X0} {Y1}Z"
back_area = f"{back}L{f(X1 + DX)} {Y1 + DY}L{X0 + DX} {Y1 + DY}Z"

b = [f'''<defs>
<linearGradient id="bd" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{BLUE}"/><stop offset=".5" stop-color="#1B2B4F"/><stop offset="1" stop-color="{CYAN}"/></linearGradient>
<linearGradient id="ar" x1="0" y1="{Y0}" x2="0" y2="{Y1}" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{CYAN}" stop-opacity=".55"/><stop offset="1" stop-color="{BLUE}" stop-opacity="0"/></linearGradient>
<linearGradient id="ln" x1="0" x2="1"><stop offset="0" stop-color="{BLUE}"/><stop offset=".6" stop-color="{CYAN}"/><stop offset="1" stop-color="#fff"/></linearGradient>
<filter id="gl" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<clipPath id="reveal"><rect x="0" y="0" width="0" height="{H}"><animate attributeName="width" values="0;{W}" dur="2.4s" fill="freeze"/></rect></clipPath>
</defs>
<rect x="1.5" y="1.5" width="{W - 3}" height="{H - 3}" rx="18" fill="#070C1A" stroke="url(#bd)" stroke-width="1.5"/>
<text x="32" y="46" font-family="{MONO}" font-size="12" fill="{CYAN}" letter-spacing="3">CONTRIBUTION ACTIVITY</text>
<text x="32" y="80" font-family="{FONT}" font-size="26" font-weight="700" fill="#fff">{total} contributions <tspan font-size="15" font-weight="400" fill="#8EA3CC">in the last year</tspan></text>''']

stats = [("ACTIVE DAYS", active), ("BEST DAY", best_day[1]), ("STREAK", f"{cur}d"), ("LONGEST", f"{longest}d")]
sx = W - 32
for label, val in reversed(stats):
    b.append(f'<text x="{sx}" y="50" text-anchor="end" font-family="{FONT}" font-size="22" font-weight="700" fill="#fff">{val}</text>'
             f'<text x="{sx}" y="72" text-anchor="end" font-family="{MONO}" font-size="10" fill="#8EA3CC" letter-spacing="1.5">{label}</text>')
    sx -= 108

# grid (drawn in the extruded "back plane" too for depth)
for k in range(5):
    y = Y1 - (Y1 - Y0) * k / 4
    b.append(f'<path d="M{X0} {f(y)}l{DX} {DY}H{X1 + DX}" stroke="#1B2B4F" stroke-dasharray="2 5"/>'
             f'<text x="{X0 - 10}" y="{f(y + 4)}" text-anchor="end" font-family="{MONO}" font-size="10" fill="#5B6B91">{step * k}</text>')
last_m = None
for i, w in enumerate(weeks):
    m = dt.date.fromisoformat(w[0][0]).strftime("%b")
    nxt = [j for j in range(i + 1, n) if dt.date.fromisoformat(weeks[j][0][0]).strftime("%b") != m]
    if m != last_m and i < n - 2 and (not nxt or nxt[0] - i >= 3):
        b.append(f'<text x="{f(px[i])}" y="{Y1 + 22}" text-anchor="middle" font-family="{MONO}" font-size="10" fill="#5B6B91">{m}</text>')
        last_m = m
b.append(f'<text x="{W - 32}" y="{H - 14}" text-anchor="end" font-family="{MONO}" font-size="9" fill="#3E4C6E" letter-spacing="1.5">WEEKLY TOTALS · UPDATED {dt.date.today().isoformat()}</text>')

# ribbon: back face, side "walls" at peaks, front face
b.append(f'<g clip-path="url(#reveal)">')
b.append(f'<path d="{back_area}" fill="#0E2C70" fill-opacity=".55"/><path d="{back}" stroke="#1A55C4" stroke-width="2"/>')
for i in range(n):
    if weekly[i]:
        b.append(f'<path d="M{f(px[i])} {f(py[i])}l{DX} {DY}" stroke="{CYAN}" stroke-opacity=".35"/>')
b.append(f'<path d="{area}" fill="url(#ar)"/>')
b.append(f'<path d="{line}" stroke="url(#ln)" stroke-width="3" stroke-linecap="round" filter="url(#gl)"/>')
peak = max(range(n), key=lambda i: weekly[i])
for i in range(n):
    if weekly[i]:
        r = 5 if i == peak else 3.5
        b.append(f'<circle cx="{f(px[i])}" cy="{f(py[i])}" r="{r}" fill="#fff" stroke="{CYAN}" stroke-width="2"/>')
b.append("</g>")
if weekly[peak]:
    b.append(f'<g transform="translate({f(px[peak])} {f(py[peak] - 22)})" opacity="0"><animate attributeName="opacity" values="0;1" begin="2.2s" dur=".5s" fill="freeze"/>'
             f'<rect x="-38" y="-14" width="76" height="22" rx="11" fill="#0F1B36" stroke="{CYAN}"/>'
             f'<text y="1.5" text-anchor="middle" font-family="{MONO}" font-size="10.5" fill="#fff">PEAK {weekly[peak]}</text></g>'
             f'<circle cx="{f(px[peak])}" cy="{f(py[peak])}" r="6" stroke="{CYAN}" fill="none">'
             f'<animate attributeName="r" values="6;20" dur="1.8s" repeatCount="indefinite"/>'
             f'<animate attributeName="opacity" values="1;0" dur="1.8s" repeatCount="indefinite"/></circle>')
# comet riding the ribbon
b.append(f'<circle r="5" fill="#fff" filter="url(#gl)"><animateMotion dur="7s" begin="2.4s" repeatCount="indefinite" path="{line}"/></circle>')

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" fill="none">'
       + "".join(b) + "</svg>")
open(out, "w", encoding="utf-8").write(svg)
print(f"{out}: total {total}, weeks {n}, peak week {weekly[peak]}, streak {cur}, longest {longest}")
