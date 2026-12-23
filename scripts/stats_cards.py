"""Renders themed GitHub stats cards (stats + rank ring, streak, top languages).

Replaces the public github-readme-stats / streak-stats cards with self-hosted SVGs in the
profile's navy / blue / cyan theme. Data comes from the GitHub GraphQL API.

usage: GITHUB_TOKEN=... python scripts/stats_cards.py <username> <out_dir>
"""
import datetime as dt
import json
import math
import os
import sys
import urllib.request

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

MONO = "'JetBrains Mono','Fira Code',Consolas,'Courier New',monospace"
FONT = "'Segoe UI',Ubuntu,'Helvetica Neue',Arial,sans-serif"
CYAN, BLUE, BG = "#7DD3FC", "#247BFF", "#070C1A"


def f(v):
    return f"{v:.1f}"


def save(name, w, h, body):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none">{body}</svg>'
    with open(os.path.join(out_dir, name), "w", encoding="utf-8") as fh:
        fh.write(svg)
    print(name, len(svg) // 1024, "KB")


def frame(w, h, label, title):
    return f'''<defs><linearGradient id="bd" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{BLUE}"/><stop offset=".5" stop-color="#1B2B4F"/><stop offset="1" stop-color="{CYAN}"/></linearGradient>
<linearGradient id="sh" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".05"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<filter id="gl" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<clipPath id="cc"><rect x="1.5" y="1.5" width="{w - 3}" height="{h - 3}" rx="18"/></clipPath></defs>
<rect x="1.5" y="1.5" width="{w - 3}" height="{h - 3}" rx="18" fill="{BG}" stroke="url(#bd)" stroke-width="1.5"/>
<g clip-path="url(#cc)"><rect width="160" height="{h}" fill="url(#sh)" transform="skewX(-20)">
<animateTransform attributeName="transform" type="translate" values="-300 0;{w + 300} 0;{w + 300} 0" keyTimes="0;.4;1" dur="8s" repeatCount="indefinite" additive="sum"/></rect></g>
<text x="28" y="40" font-family="{MONO}" font-size="11" fill="{CYAN}" letter-spacing="3">{label}</text>
'''


def fade(i, step=0.12):
    return (f'opacity="0"><animate attributeName="opacity" values="0;1" begin="{0.2 + i * step:.2f}s" dur=".5s" fill="freeze"/>'
            f'<animateTransform attributeName="transform" type="translate" values="-8 0;0 0" begin="{0.2 + i * step:.2f}s" dur=".5s" fill="freeze" additive="sum"/')


# ------------------------------------------------------------------ ICONS (16x16, origin top-left)
def star_pts(cx, cy, ro, ri):
    return " ".join(f"{f(cx + (ro if k % 2 == 0 else ri) * math.sin(k * math.pi / 5))},"
                    f"{f(cy - (ro if k % 2 == 0 else ri) * math.cos(k * math.pi / 5))}" for k in range(10))


ICONS = {
    "commit": f'<circle cx="8" cy="8" r="3.2" stroke="{CYAN}" stroke-width="1.6"/><path d="M0 8h4.8M11.2 8H16" stroke="{CYAN}" stroke-width="1.6"/>',
    "pr": f'<circle cx="4" cy="3" r="2" stroke="{CYAN}" stroke-width="1.5"/><circle cx="4" cy="13" r="2" stroke="{CYAN}" stroke-width="1.5"/>'
          f'<circle cx="12" cy="13" r="2" stroke="{CYAN}" stroke-width="1.5"/><path d="M4 5v6M12 11V6a2 2 0 0 0-2-2H7" stroke="{CYAN}" stroke-width="1.5"/>',
    "issue": f'<circle cx="8" cy="8" r="6.5" stroke="{CYAN}" stroke-width="1.5"/><circle cx="8" cy="8" r="1.8" fill="{CYAN}"/>',
    "star": f'<polygon points="{star_pts(8, 8.6, 7.6, 3.2)}" stroke="{CYAN}" stroke-width="1.4" stroke-linejoin="round"/>',
    "repo": f'<path d="M3 2.5h8.5a1.5 1.5 0 0 1 1.5 1.5v9.5H4.5A1.5 1.5 0 0 1 3 12z" stroke="{CYAN}" stroke-width="1.5"/><path d="M3 12a1.5 1.5 0 0 1 1.5-1.5H13" stroke="{CYAN}" stroke-width="1.5"/>',
    "people": f'<circle cx="8" cy="5" r="3" stroke="{CYAN}" stroke-width="1.5"/><path d="M2.5 15a5.5 5.5 0 0 1 11 0" stroke="{CYAN}" stroke-width="1.5"/>',
}


# ------------------------------------------------------------------ STATS + RANK
def stats_card():
    W, H = 450, 240
    stars = sum(r["stargazerCount"] for r in repos)
    commits = cc["totalCommitContributions"] + cc["restrictedContributionsCount"]
    rows = [("commit", "Commits (last year)", commits), ("pr", "Pull Requests", U["pullRequests"]["totalCount"]),
            ("issue", "Issues", U["issues"]["totalCount"]), ("repo", "Public Repos", U["repositories"]["totalCount"]),
            ("star", "Stars Earned", stars), ("people", "Followers", U["followers"]["totalCount"])]
    score = (commits + 3 * U["pullRequests"]["totalCount"] + 2 * U["issues"]["totalCount"]
             + 2 * cc["totalPullRequestReviewContributions"] + 4 * stars
             + 5 * U["repositoriesContributedTo"]["totalCount"] + 2 * U["repositories"]["totalCount"])
    bands = [(0, "C"), (40, "B"), (90, "B+"), (180, "A"), (350, "A+"), (700, "S")]
    k = max(i for i, (lo, _) in enumerate(bands) if score >= lo)
    grade = bands[k][1]
    lo = bands[k][0]
    hi = bands[k + 1][0] if k + 1 < len(bands) else lo * 2
    prog = min(1, (score - lo) / (hi - lo)) if hi > lo else 1

    b = [frame(W, H, "GITHUB STATS", "Saad's Developer Stats")]
    for i, (ic, label, val) in enumerate(rows):
        y = 92 + i * 23
        b.append(f'<g transform="translate(28 {y - 12})" {fade(i)}><g>{ICONS[ic]}</g>'
                 f'<text x="26" y="12.5" font-family="{FONT}" font-size="13.5" fill="#A8B3CF">{label}</text>'
                 f'<text x="232" y="12.5" text-anchor="end" font-family="{MONO}" font-size="14" font-weight="700" fill="#fff">{val}</text></g>')

    # 3D rank ring: stacked ellipses give a coin/torus thickness, progress arc animates in
    cx, cy, rx, ry = 352, 140, 62, 62
    for d in range(8, 0, -1):
        b.append(f'<circle cx="{cx}" cy="{cy + d}" r="{rx}" stroke="#0E2C70" stroke-opacity="{0.25 + 0.06 * (8 - d):.2f}" stroke-width="10"/>')
    b.append(f'<circle cx="{cx}" cy="{cy}" r="{rx}" stroke="#13213F" stroke-width="10"/>')
    circ = 2 * math.pi * rx
    b.append(f'<circle cx="{cx}" cy="{cy}" r="{rx}" stroke="url(#ring)" stroke-width="10" stroke-linecap="round" '
             f'stroke-dasharray="{f(circ)}" stroke-dashoffset="{f(circ)}" transform="rotate(-90 {cx} {cy})" filter="url(#gl)">'
             f'<animate attributeName="stroke-dashoffset" values="{f(circ)};{f(circ * (1 - prog))}" dur="1.6s" begin=".3s" fill="freeze" '
             f'calcMode="spline" keyTimes="0;1" keySplines=".2 .8 .2 1"/></circle>')
    b.insert(1, f'<defs><linearGradient id="ring" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{CYAN}"/><stop offset="1" stop-color="{BLUE}"/></linearGradient></defs>')
    b.append(f'<circle cx="{cx}" cy="{cy}" r="{rx - 14}" stroke="{CYAN}" stroke-opacity=".35" stroke-dasharray="2 5">'
             f'<animateTransform attributeName="transform" type="rotate" values="0 {cx} {cy};360 {cx} {cy}" dur="18s" repeatCount="indefinite"/></circle>')
    b.append(f'<text x="{cx}" y="{cy + 13}" text-anchor="middle" font-family="{FONT}" font-size="40" font-weight="800" fill="#fff" filter="url(#gl)">{grade}</text>')
    b.append(f'<text x="{cx}" y="{cy + 34}" text-anchor="middle" font-family="{MONO}" font-size="9" fill="#8EA3CC" letter-spacing="2">RANK</text>')

    save("stats.svg", W, H, "".join(b))


# ------------------------------------------------------------------ STREAK
def streak_card():
    W, H = 450, 240
    days = [(dt.date.fromisoformat(d["date"]), d["contributionCount"])
            for w in cc["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    total = cc["contributionCalendar"]["totalContributions"]
    longest, l_start, l_end = 0, None, None
    run, start = 0, None
    for d, c in days:
        if c:
            run, start = run + 1, start if run else d
            if run > longest:
                longest, l_start, l_end = run, start, d
        else:
            run = 0
    seq = days[:-1] if days and days[-1][1] == 0 else days  # today may still be empty
    cur, c_end = 0, None
    for d, c in reversed(seq):
        if not c:
            break
        cur += 1
        c_end = c_end or d
    c_start = c_end - dt.timedelta(days=cur - 1) if cur else None

    def fmt(a, z):
        if not a:
            return "—"
        return a.strftime("%b %d") if a == z else f"{a.strftime('%b %d')} – {z.strftime('%b %d')}"

    b = [frame(W, H, "CONTRIBUTION STREAK", "Consistency Tracker")]
    cols = [(85, str(total), "TOTAL", f"{days[0][0].strftime('%b %Y')} – Now"),
            (W - 85, f"{longest}d", "LONGEST STREAK", fmt(l_start, l_end))]
    for i, (x, v, lab, sub) in enumerate(cols):
        b.append(f'<g {fade(i, .2)}><text x="{x}" y="132" text-anchor="middle" font-family="{FONT}" font-size="30" font-weight="800" fill="#fff">{v}</text>'
                 f'<text x="{x}" y="156" text-anchor="middle" font-family="{MONO}" font-size="10" fill="{CYAN}" letter-spacing="2">{lab}</text>'
                 f'<text x="{x}" y="176" text-anchor="middle" font-family="{FONT}" font-size="11.5" fill="#8EA3CC">{sub}</text></g>')
    for x in (160, W - 160):
        b.append(f'<line x1="{x}" y1="92" x2="{x}" y2="184" stroke="#1B2B4F"/>')
    # center: 3D ring + flame
    cx, cy, r = W / 2, 120, 44
    for d in range(6, 0, -1):
        b.append(f'<circle cx="{cx}" cy="{cy + d}" r="{r}" stroke="#0E2C70" stroke-opacity="{0.3 + 0.08 * (6 - d):.2f}" stroke-width="6"/>')
    b.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" stroke="{BLUE}" stroke-width="6" filter="url(#gl)"/>')
    b.append(f'<circle cx="{cx}" cy="{cy}" r="{r + 10}" stroke="{CYAN}" stroke-opacity=".5"><animate attributeName="r" values="{r + 4};{r + 18}" dur="2s" repeatCount="indefinite"/>'
             f'<animate attributeName="stroke-opacity" values=".6;0" dur="2s" repeatCount="indefinite"/></circle>')
    fy = cy - r - 2
    b.append(f'<g transform="translate({cx} {fy})"><g><animateTransform attributeName="transform" type="scale" values="1 1;1.08 .94;.95 1.06;1 1" dur="1.2s" repeatCount="indefinite"/>'
             f'<path d="M0 -18C7 -10 12 -5 12 3A12 12 0 0 1 -12 3C-12 -3 -8 -6 -6 -12C-4 -6 -2 -4 0 -4C1 -9 -1 -13 0 -18Z" fill="#FF8A3D"/>'
             f'<path d="M0 -6C4 -2 6 1 6 4A6 6 0 0 1 -6 4C-6 0 -3 -2 0 -6Z" fill="#FFD166"/></g></g>')
    b.append(f'<rect x="{cx - 20}" y="{fy - 6}" width="40" height="14" fill="{BG}" opacity="0"/>')
    b.append(f'<text x="{cx}" y="{cy + 10}" text-anchor="middle" font-family="{FONT}" font-size="30" font-weight="800" fill="#fff">{cur}</text>')
    b.append(f'<text x="{cx}" y="{cy + r + 30}" text-anchor="middle" font-family="{MONO}" font-size="10" fill="{CYAN}" letter-spacing="2">CURRENT STREAK</text>')
    b.append(f'<text x="{cx}" y="{cy + r + 48}" text-anchor="middle" font-family="{FONT}" font-size="11.5" fill="#8EA3CC">{fmt(c_start, c_end)}</text>')
    save("streak.svg", W, H, "".join(b))


# ------------------------------------------------------------------ LANGUAGES (isometric 3D bars)
def languages_card():
    W, H = 900, 250
    agg = {}
    for r in repos:
        for e in r["languages"]["edges"]:
            nm = e["node"]["name"]
            a = agg.setdefault(nm, [0, e["node"]["color"] or "#8EA3CC"])
            a[0] += e["size"]
    tot = sum(v[0] for v in agg.values()) or 1
    top = sorted(agg.items(), key=lambda kv: -kv[1][0])[:7]

    b = [frame(W, H, "TOP LANGUAGES", "What I Code In")]

    # stacked share bar
    x = 28
    for i, (nm, (sz, col)) in enumerate(top):
        w = (W - 56) * sz / tot
        b.append(f'<rect x="{f(x)}" y="64" width="{f(max(w - 2, 1.5))}" height="8" rx="3" fill="{col}">'
                 f'<animate attributeName="width" values="0;{f(max(w - 2, 1.5))}" dur="1s" begin="{i * 0.1:.1f}s" fill="freeze"/></rect>')
        x += w
    # isometric bars, sqrt scale so small languages stay visible
    base, maxh, bw, dep = 214, 92, 34, 14
    gap = (W - 56) / len(top)
    for i, (nm, (sz, col)) in enumerate(top):
        pct = 100 * sz / tot
        h = max(8, maxh * math.sqrt(pct / 100) / math.sqrt(100 * top[0][1][0] / tot / 100))
        x0 = 28 + gap * i + 18
        g = [f'<g transform="translate({f(x0)} {base})"><g>'
             f'<animateTransform attributeName="transform" type="scale" values="1 0;1 1" dur=".9s" begin="{0.3 + i * 0.12:.2f}s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".2 .8 .2 1"/>'
             f'<rect x="0" y="{f(-h)}" width="{bw}" height="{f(h)}" fill="{col}" fill-opacity=".85"/>'
             f'<path d="M{bw} {f(-h)}l{dep} {-dep / 2:.1f}v{f(h)}l{-dep} {dep / 2:.1f}z" fill="{col}" fill-opacity=".5"/>'
             f'<path d="M0 {f(-h)}l{dep} {-dep / 2:.1f}h{bw}l{-dep} {dep / 2:.1f}z" fill="#fff" fill-opacity=".35"/>'
             f'<rect x="0" y="{f(-h)}" width="{bw}" height="{f(h)}" fill="url(#bshade)"/></g></g>']
        b += g
        b.append(f'<text x="{f(x0 + bw / 2 + dep / 2)}" y="{f(base - h - 16)}" text-anchor="middle" font-family="{MONO}" font-size="11" font-weight="700" fill="#fff" opacity="0">'
                 f'{pct:.1f}%<animate attributeName="opacity" values="0;1" begin="{1 + i * 0.12:.2f}s" dur=".4s" fill="freeze"/></text>')
        b.append(f'<text x="{f(x0 + bw / 2)}" y="{base + 20}" text-anchor="middle" font-family="{FONT}" font-size="11.5" fill="#A8B3CF">{nm}</text>')
    b.insert(1, '<defs><linearGradient id="bshade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".18"/>'
                '<stop offset="1" stop-color="#000" stop-opacity=".35"/></linearGradient></defs>')
    b.append(f'<path d="M28 {base}H{W - 28}" stroke="#1B2B4F"/>')
    save("languages.svg", W, H, "".join(b))


stats_card()
streak_card()
languages_card()
