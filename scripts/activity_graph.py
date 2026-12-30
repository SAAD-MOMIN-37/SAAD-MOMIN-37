"""Draws the year's contributions as a line that traces itself, in the style of a stock chart.

Fetches the last year of contributions from the GitHub GraphQL API and writes an SVG
with weekly totals, the best week and the main numbers.

usage: GITHUB_TOKEN=... python scripts/activity_graph.py <username> <out.svg>
"""
import datetime as dt
import json
import os
import sys
import urllib.request

from theme import FAINT, GREEN, SOFT, SPRING, TEXT, panel, rise, save, text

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

W, H = 900, 390
X0, X1, Y0, Y1 = 32, 832, 170, 330  # chart box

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
area = f"{line}L{f(X1)} {Y1}L{X0} {Y1}Z"
back, edge = panel(W, H, r=36)
b = [back, f'''<defs><linearGradient id="ar" x1="0" y1="{Y0}" x2="0" y2="{Y1}" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{GREEN}" stop-opacity=".5"/><stop offset="1" stop-color="{GREEN}" stop-opacity="0"/></linearGradient>
<clipPath id="reveal"><rect x="0" y="0" width="{W}" height="{H}"><animate attributeName="width" values="0;{W}" dur="2.2s" fill="freeze" {SPRING}/></rect></clipPath></defs>''',
     text(32, 60, f"{total:,}", 46, TEXT, 700), text(33, 86, "contributions in the past year", 15, SOFT)]
for k, (lab, val) in enumerate([("Active days", active), ("Best day", best_day[1]), ("Streak now", f"{cur} days"), ("Best streak", f"{longest} days")]):
    x = 440 + k * 112
    b.append(rise(text(x, 52, val, 21, TEXT, 700) + text(x, 74, lab, 13.5, SOFT), .2 + k * .08, 8))
b.append(f'<path d="M32 112H{W - 32}" stroke="#fff" stroke-opacity=".1"/>')
for k in range(5):
    y = Y1 - (Y1 - Y0) * k / 4
    b.append(f'<path d="M{X0} {f(y)}H{X1}" stroke="#fff" stroke-opacity="{.16 if not k else .07}"/>' + text(W - 32, y + 4.5, step * k, 13, FAINT, 400, "end"))
last_m = None
for i, w in enumerate(weeks):
    m = dt.date.fromisoformat(w[0][0]).strftime("%b")
    nxt = [j for j in range(i + 1, n) if dt.date.fromisoformat(weeks[j][0][0]).strftime("%b") != m]
    if m != last_m and i < n - 2 and (not nxt or nxt[0] - i >= 3):
        b.append(text(px[i], Y1 + 26, m, 13, FAINT, 400, "" if i < 2 else "middle"))
        last_m = m
peak = max(range(n), key=lambda i: weekly[i])
b.append(f'<g clip-path="url(#reveal)"><path d="{area}" fill="url(#ar)"/><path d="{line}" stroke="{GREEN}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></g>')
b.append(f'<circle r="4.5" fill="#fff" fill-opacity="0"><animate attributeName="fill-opacity" values="0;1" dur=".3s" begin="2.2s" fill="freeze"/><animateMotion dur="9s" begin="2.2s" repeatCount="indefinite" path="{line}"/></circle>')
if weekly[peak]:
    x, y = px[peak], py[peak]
    bx = min(max(x, X0 + 74), X1 - 74)
    day = dt.date.fromisoformat(weeks[peak][0][0])
    b.append(rise(f'<path d="M{f(x)} {f(y)}V{Y1}" stroke="#fff" stroke-opacity=".35"/><rect x="{f(bx - 74)}" y="{f(y - 40)}" width="148" height="28" rx="14" fill="#3A3A3C"/>'
                  + text(bx, y - 21, f"{weekly[peak]}, week of {day.day} {day:%b}", 13, TEXT, 600, "middle")
                  + f'<circle cx="{f(x)}" cy="{f(y)}" r="6" stroke="{GREEN}"><animate attributeName="r" values="6;20" dur="2s" repeatCount="indefinite"/><animate attributeName="stroke-opacity" values=".9;0" dur="2s" repeatCount="indefinite"/></circle>'
                  f'<circle cx="{f(x)}" cy="{f(y)}" r="6" fill="{GREEN}" stroke="#fff" stroke-width="2.5"/>', 1.6, 8))
b.append(text(W - 32, H - 18, f"Weekly totals, updated {dt.date.today().day} {dt.date.today():%b %Y}", 12.5, FAINT, 400, "end"))
save(out, "".join(b) + edge, W, H, f"{total} contributions in the past year, by week")
