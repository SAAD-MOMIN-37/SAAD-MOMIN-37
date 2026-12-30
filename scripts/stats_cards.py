"""Draws the GitHub numbers as widgets: six counts, three rings for the past year, and a storage bar of languages.

Data comes from the GitHub GraphQL API.

usage: GITHUB_TOKEN=... python scripts/stats_cards.py <username> <out_dir>
"""
import datetime as dt
import json
import math
import os
import sys
import urllib.request

from theme import BLUE, GREEN, INDIGO, ORANGE, PINK, PURPLE, SOFT, SPRING, TEAL, TEXT, YELLOW, app, n, panel, rise, save, text

user, out_dir = sys.argv[1], sys.argv[2]
os.makedirs(out_dir, exist_ok=True)

QUERY = """query($login:String!){user(login:$login){
followers{totalCount}
pullRequests{totalCount} issues{totalCount}
repositoriesContributedTo(contributionTypes:[COMMIT,PULL_REQUEST,ISSUE,REPOSITORY]){totalCount}
repositories(ownerAffiliations:OWNER,isFork:false,first:100,privacy:PUBLIC){totalCount nodes{
 stargazerCount forkCount languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name color}}}}}
contributionsCollection{totalCommitContributions totalPullRequestContributions totalIssueContributions
 totalPullRequestReviewContributions restrictedContributionsCount
 contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"""
req = urllib.request.Request(
    "https://api.github.com/graphql",
    data=json.dumps({"query": QUERY, "variables": {"login": user}}).encode(),
    headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}", "Content-Type": "application/json",
             "User-Agent": "profile-stats-cards"})
U = json.load(urllib.request.urlopen(req))["data"]["user"]
cc = U["contributionsCollection"]
repos = U["repositories"]["nodes"]

W2, H2 = 442, 330
days = [(dt.date.fromisoformat(d["date"]), d["contributionCount"]) for w in cc["contributionCalendar"]["weeks"] for d in w["contributionDays"]]


def streaks():
    longest = run = 0
    for _, c in days:
        run = run + 1 if c else 0
        longest = max(longest, run)
    cur = 0
    for _, c in reversed(days[:-1] if days and not days[-1][1] else days):  # today may still be empty
        if not c:
            break
        cur += 1
    return cur, longest


def numbers():
    langs = {e["node"]["name"] for r in repos for e in r["languages"]["edges"]}
    rows = [("wave", PINK, "Commits, past year", cc["totalCommitContributions"] + cc["restrictedContributionsCount"]),
            ("tree", INDIGO, "Pull requests", U["pullRequests"]["totalCount"]), ("stack", BLUE, "Public repositories", U["repositories"]["totalCount"]),
            ("code", TEAL, "Languages", len(langs)),
            ("spark", ORANGE, "Stars", sum(r["stargazerCount"] for r in repos)), ("chart", GREEN, "On the best day", max(c for _, c in days)),
            ("person", PURPLE, "Follower" if U["followers"]["totalCount"] == 1 else "Followers", U["followers"]["totalCount"]), ("chat", GREEN, "Issues", U["issues"]["totalCount"])]
    rows = [r for r in rows if r[3]][:6]  # a zero says nothing, so the next number takes its place
    back, edge = panel(W2, H2, r=36)
    b = [back]
    for i, (ic, col, lab, val) in enumerate(rows):
        x, y = 26 + i % 2 * 204, 24 + i // 2 * 98
        if i % 2 == 0 and i:
            b.append(f'<path d="M26 {y - 8}H{W2 - 26}" stroke="#fff" stroke-opacity=".09"/>')
        b.append(rise(app(ic, x, y + 8, 40, (col, col)) + text(x + 54, y + 33, f"{val:,}", 28, TEXT, 700) + text(x + 54, y + 54, lab, 13.5, SOFT), .1 + i * .08, 10))
    save(os.path.join(out_dir, "stats.svg"), "".join(b) + edge, W2, H2, "GitHub counts: " + ", ".join(f"{r[2].lower()} {r[3]}" for r in rows))


def rings():
    """Each ring is a real share: of the year's days, of its weeks, and of the best streak."""
    weeks = cc["contributionCalendar"]["weeks"]
    year = days[-365:]
    active = sum(1 for _, c in year if c)
    wk = sum(1 for w in weeks if any(d["contributionCount"] for d in w["contributionDays"]))
    cur, best = streaks()
    data = [("Active days", f"{active}", f"of {len(year)}", active / max(len(year), 1), PINK, "#FF7A9A"), ("Active weeks", f"{wk}", f"of {len(weeks)}", wk / max(len(weeks), 1), "#7BE000", "#C8FF3D"),
            ("Streak now", f"{cur}", f"days, best {best}", cur / max(best, 1), "#00C7E8", "#7DF1FF")]
    back, edge = panel(W2, H2, r=36)
    cx, cy, sw = 146, H2 / 2, 25
    b = [back]
    for i, (lab, val, sub, share, c1, c2) in enumerate(data):
        r = 104 - i * (sw + 4)
        circ = 2 * math.pi * r
        off = circ * (1 - min(max(share, .012), 1))
        b.append(f'<defs><linearGradient id="r{i}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{c2}"/><stop offset="1" stop-color="{c1}"/></linearGradient></defs>'
                 f'<circle cx="{cx}" cy="{cy}" r="{r}" stroke="{c1}" stroke-opacity=".2" stroke-width="{sw}"/>'
                 f'<circle cx="{cx}" cy="{cy}" r="{r}" stroke="url(#r{i})" stroke-width="{sw}" stroke-linecap="round" stroke-dasharray="{n(circ)}" stroke-dashoffset="{n(off)}" transform="rotate(-90 {cx} {cy})">'
                 f'<animate attributeName="stroke-dashoffset" values="{n(circ)};{n(off)}" dur="1.8s" begin="0s" fill="freeze" {SPRING}/></circle>')
        y = 72 + i * 82
        b.append(rise(text(286, y, lab, 15, c2, 600) + text(286, y + 31, val, 28, TEXT, 700) + text(286, y + 50, sub, 13.5, SOFT), .3 + i * .12, 10))
    save(os.path.join(out_dir, "streak.svg"), "".join(b) + edge, W2, H2, f"{active} active days, {wk} active weeks, current streak {cur} days, best {best}")


def languages():
    W, H = 900, 236
    agg = {}
    for r in repos:
        for e in r["languages"]["edges"]:
            a = agg.setdefault(e["node"]["name"], [0, e["node"]["color"] or "#8E8E93"])
            a[0] += e["size"]
    tot = sum(v[0] for v in agg.values()) or 1
    top = sorted(((k, v[0], v[1]) for k, v in agg.items()), key=lambda t: -t[1])[:7]
    rest = tot - sum(t[1] for t in top)
    if rest > 0:
        top.append(("Other", rest, "#636366"))
    back, edge = panel(W, H, r=36)
    b = [back, text(30, 48, "Languages", 20, TEXT, 700), text(W - 30, 48, f"{len(agg)} across {len(repos)} public repositories", 14.5, SOFT, 400, "end")]
    x, full = 30, W - 60
    b.append(f'<defs><clipPath id="bar"><rect x="30" y="68" width="{full}" height="40" rx="13"/></clipPath><clipPath id="grow"><rect x="30" y="60" width="{full}" height="60"><animate attributeName="width" values="0;{full}" dur="1.4s" fill="freeze" {SPRING}/></rect></clipPath></defs>'
             f'<rect x="30" y="68" width="{full}" height="40" rx="13" fill="#2C2C2E"/><g clip-path="url(#grow)"><g clip-path="url(#bar)">')
    for nm, sz, col in top:
        w = full * sz / tot
        b.append(f'<rect x="{n(x)}" y="68" width="{n(max(w - 2, 1.5))}" height="40" fill="{col}"/>')
        x += w
    b.append("</g></g>")
    for i, (nm, sz, col) in enumerate(top):
        lx, ly = 30 + i % 4 * 214, 144 + i // 4 * 48
        pct = 100 * sz / tot
        b.append(rise(f'<circle cx="{lx + 7}" cy="{ly - 4}" r="6.5" fill="{col}" stroke="#fff" stroke-opacity=".25"/>' + text(lx + 24, ly + 1, nm, 15.5, TEXT, 600)
                      + text(lx + 24, ly + 20, f"{pct:.1f}%" if pct >= .1 else "under 0.1%", 13.5, SOFT), .5 + i * .06, 8))
    save(os.path.join(out_dir, "languages.svg"), "".join(b) + edge, W, H, "Languages by code size: " + ", ".join(f"{t[0]} {100 * t[1] / tot:.1f}%" for t in top))


numbers()
rings()
languages()
