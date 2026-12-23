"""Renders the last year of contributions as an isometric neon 'contribution city'.

Every day is a tile; days with contributions rise as glowing towers in a wave, the
tallest days pulse with a beacon. Replaces the third-party 3D contribution graph.

usage: GITHUB_TOKEN=... python scripts/contrib_city.py <username> <out.svg>
"""
import json
import math
import os
import sys
import urllib.request

user, out = sys.argv[1], sys.argv[2]
QUERY = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{date contributionCount weekday}}}}}}"""
req = urllib.request.Request(
    "https://api.github.com/graphql",
    data=json.dumps({"query": QUERY, "variables": {"login": user}}).encode(),
    headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}", "Content-Type": "application/json",
             "User-Agent": "profile-contrib-city"})
cal = json.load(urllib.request.urlopen(req))["data"]["user"]["contributionsCollection"]["contributionCalendar"]
weeks = cal["weeks"]
total = cal["totalContributions"]
cells = [(w, d["weekday"], d["contributionCount"]) for w, wk in enumerate(weeks) for d in wk["contributionDays"]]
maxc = max(c for *_, c in cells) or 1
best = sorted((c for *_, c in cells if c), reverse=True)

MONO = "'JetBrains Mono','Fira Code',Consolas,'Courier New',monospace"
FONT = "'Segoe UI',Ubuntu,'Helvetica Neue',Arial,sans-serif"
CYAN, BLUE = "#7DD3FC", "#247BFF"
W, H = 900, 440
S = 13.2                     # tile size
CX, CY = math.cos(math.radians(30)) * S, 0.3 * S
OX, OY = 92, 145             # origin (week 0, day 0)
TILE = 0.86                  # tile footprint (gap between tiles)

# level palettes (top, left, right)
LV = [("#13213F", "#0C1730", "#0A1226"), ("#1A4FB0", "#123A8C", "#0E2C70"),
      ("#247BFF", "#1A55C4", "#123A8C"), ("#4FA3FF", "#2F7BE0", "#1A55C4"), ("#9BE3FF", "#5BB4EC", "#3A8FD6")]


def level(c):
    if not c:
        return 0
    r = c / maxc
    return 1 if r <= .25 else 2 if r <= .5 else 3 if r <= .75 else 4


def p(w, d):
    """iso projection of grid point (week, day) on the ground."""
    return OX + (w - d) * CX + 7 * CX, OY + (w + d) * CY


def f(v):
    return f"{v:.1f}"


b = [f'''<defs>
<linearGradient id="bd" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{BLUE}"/><stop offset=".5" stop-color="#1B2B4F"/><stop offset="1" stop-color="{CYAN}"/></linearGradient>
<radialGradient id="floor" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{BLUE}" stop-opacity=".28"/><stop offset="1" stop-color="{BLUE}" stop-opacity="0"/></radialGradient>
<radialGradient id="beam" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#fff"/><stop offset=".35" stop-color="{CYAN}"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></radialGradient>
<linearGradient id="ray" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{CYAN}" stop-opacity=".7"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></linearGradient>
<filter id="gl" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
</defs>
<rect x="1.5" y="1.5" width="{W - 3}" height="{H - 3}" rx="18" fill="#070C1A" stroke="url(#bd)" stroke-width="1.5"/>''']
cx0, cy0 = p(len(weeks) / 2, 3.5)
b.append(f'<ellipse cx="{f(cx0)}" cy="{f(cy0 + 10)}" rx="440" ry="150" fill="url(#floor)"/>')

# ground plate edge (gives the city a slab to stand on)
c1, c2, c3, c4 = p(0, 0), p(len(weeks), 0), p(len(weeks), 7), p(0, 7)
b.append(f'<path d="M{f(c4[0])} {f(c4[1])}L{f(c3[0])} {f(c3[1])}L{f(c3[0])} {f(c3[1] + 8)}L{f(c4[0])} {f(c4[1] + 8)}Z" fill="#0C1730"/>'
         f'<path d="M{f(c3[0])} {f(c3[1])}L{f(c2[0])} {f(c2[1])}L{f(c2[0])} {f(c2[1] + 8)}L{f(c3[0])} {f(c3[1] + 8)}Z" fill="#0A1226"/>'
         f'<path d="M{f(c1[0])} {f(c1[1])}L{f(c2[0])} {f(c2[1])}L{f(c3[0])} {f(c3[1])}L{f(c4[0])} {f(c4[1])}Z" fill="#0A1430" stroke="{CYAN}" stroke-opacity=".25"/>')

beacons = []
top_counts = set(best[:3])
for w, d, c in sorted(cells, key=lambda t: (t[0] + t[1], t[0])):
    lv = level(c)
    top, left, right = LV[lv]
    m = (1 - TILE) / 2
    a, bb, cc, dd = p(w + m, d + m), p(w + 1 - m, d + m), p(w + 1 - m, d + 1 - m), p(w + m, d + 1 - m)
    h = 2 if not c else 5 + 50 * math.sqrt(c / maxc)
    # faces drawn relative to the tile base, inside a group that scales up from the ground
    def face(pts, fill, op=1):
        return f'<path d="M' + "L".join(f"{f(x)} {f(y)}" for x, y in pts) + f'Z" fill="{fill}" fill-opacity="{op}"/>'
    lf = face([dd, cc, (cc[0], cc[1] - h), (dd[0], dd[1] - h)], left)
    rf = face([cc, bb, (bb[0], bb[1] - h), (cc[0], cc[1] - h)], right)
    tp = face([(x, y - h) for x, y in (a, bb, cc, dd)], top)
    if not c:
        b.append(lf + rf + tp)
        continue
    bx, by = cc
    delay = 0.3 + w * 0.035
    b.append(f'<g transform="translate({f(bx)} {f(by)})"><g><animateTransform attributeName="transform" type="scale" values="1 0;1 1.12;1 1" keyTimes="0;.75;1" '
             f'dur=".9s" begin="{delay:.2f}s" fill="freeze"/><g transform="translate({f(-bx)} {f(-by)})">'
             f'{lf}{rf}{tp}</g></g></g>')
    if c in top_counts and len(beacons) < 3:
        tx, ty = (a[0] + cc[0]) / 2, (a[1] + cc[1]) / 2 - h
        beacons.append((tx, ty, c, delay))

for tx, ty, c, delay in beacons:
    b.append(f'<g opacity="0"><animate attributeName="opacity" values="0;1" begin="{delay + .9:.2f}s" dur=".4s" fill="freeze"/>'
             f'<rect x="{f(tx - 1.5)}" y="{f(ty - 46)}" width="3" height="46" fill="url(#ray)"/>'
             f'<circle cx="{f(tx)}" cy="{f(ty)}" r="7" fill="url(#beam)"><animate attributeName="r" values="5;10;5" dur="1.8s" repeatCount="indefinite"/></circle>'
             f'<text x="{f(tx)}" y="{f(ty - 52)}" text-anchor="middle" font-family="{MONO}" font-size="10" font-weight="700" fill="#fff">{c}</text></g>')

# minimal HUD
b.append(f'<text x="30" y="44" font-family="{MONO}" font-size="11" fill="{CYAN}" letter-spacing="3">CONTRIBUTION CITY</text>')
b.append(f'<text x="30" y="74" font-family="{FONT}" font-size="26" font-weight="800" fill="#fff">{total}<tspan font-size="13" font-weight="400" fill="#8EA3CC"> contributions · last 12 months</tspan></text>')
lx = W - 74 - 5 * 18
b.append(f'<text x="{lx - 8}" y="{H - 24}" text-anchor="end" font-family="{MONO}" font-size="9.5" fill="#5B6B91" letter-spacing="1.5">LESS</text>')
for i in range(5):
    b.append(f'<rect x="{lx + i * 18}" y="{H - 34}" width="13" height="13" rx="3" fill="{LV[i][0]}"/>')
b.append(f'<text x="{lx + 5 * 18 + 4}" y="{H - 24}" font-family="{MONO}" font-size="9.5" fill="#5B6B91" letter-spacing="1.5">MORE</text>')

svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" fill="none">{"".join(b)}</svg>'
open(out, "w", encoding="utf-8").write(svg)
print(f"{out}: {total} contributions, max/day {maxc}, {len(svg) // 1024} KB")
