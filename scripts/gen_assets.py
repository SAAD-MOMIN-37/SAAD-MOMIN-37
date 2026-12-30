"""Generates the animated pseudo-3D SVG assets for the GitHub profile README.
All 3D shapes are real 3D points projected per keyframe and animated with SMIL,
so they render inside GitHub's <img> sandbox (no JS needed)."""
import math, random, os, re, sys, base64

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
random.seed(37)

FONT = "'Segoe UI',Ubuntu,'Helvetica Neue',Arial,sans-serif"
MONO = "'JetBrains Mono','Fira Code',Consolas,'Courier New',monospace"
BG, BLUE, CYAN = "#070B16", "#247BFF", "#7DD3FC"


def n(v):
    s = "%.1f" % v
    if s.endswith(".0"):
        s = s[:-2]
    return "0" if s == "-0" else s


def save(name, body, w, h):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
           f'viewBox="0 0 {w} {h}" fill="none">{body}</svg>')
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as fh:
        fh.write(svg)
    print(name, len(svg) // 1024, "KB")


KT = ' keyTimes="0;.5;.6;1"'


def beg(v):
    return ' begin="%ss"' % (v if isinstance(v, str) else n(v))


def anim(attr, vals, dur, extra=""):
    return f'<animate attributeName="{attr}" values="{";".join(vals)}" dur="{dur}s" repeatCount="indefinite"{extra}/>'


def chip(x, y, text, accent, size=12, h=26):
    w = len(text) * size * 0.62 + 24
    return (f'<rect x="{n(x)}" y="{y}" width="{n(w)}" height="{h}" rx="{h/2}" fill="#0F1B36" '
            f'stroke="{accent}" stroke-opacity=".55"/>'
            f'<text x="{n(x + w/2)}" y="{y + h/2 + size*0.36}" text-anchor="middle" font-family="{MONO}" '
            f'font-size="{size}" fill="#DCE7FF">{text}</text>'), w


# ---------------------------------------------------------------- HERO
def hero():
    W, H = 1200, 400
    b = [f'''<defs>
<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#04060E"/><stop offset=".7" stop-color="#081633"/><stop offset="1" stop-color="#0B1D45"/></linearGradient>
<radialGradient id="glow" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{BLUE}" stop-opacity=".45"/><stop offset="1" stop-color="{BLUE}" stop-opacity="0"/></radialGradient>
<radialGradient id="core" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#fff"/><stop offset=".3" stop-color="{CYAN}"/><stop offset="1" stop-color="{BLUE}" stop-opacity="0"/></radialGradient>
<linearGradient id="name" x1="70" y1="0" x2="560" y2="0" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#FFFFFF"/><stop offset=".55" stop-color="{CYAN}"/><stop offset="1" stop-color="{BLUE}"/></linearGradient>
<linearGradient id="shine" x1="0" y1="0" x2="160" y2="0" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".9"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
<animateTransform attributeName="gradientTransform" type="translate" values="-200 0;800 0;800 0" keyTimes="0;.45;1" dur="5s" repeatCount="indefinite"/></linearGradient>
<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff" stop-opacity="1"/></linearGradient>
<mask id="floorMask"><rect x="0" y="292" width="{W}" height="{H-292}" fill="url(#fade)"/></mask>
<clipPath id="frame"><rect width="{W}" height="{H}" rx="22"/></clipPath>
</defs>
<g clip-path="url(#frame)">
<rect width="{W}" height="{H}" fill="url(#bg)"/>''']

    # stars
    for _ in range(55):
        x, y = random.uniform(0, W), random.uniform(0, 280)
        r = random.choice([0.6, 0.9, 1.2, 1.5])
        d = random.uniform(2, 6)
        b.append(f'<circle cx="{n(x)}" cy="{n(y)}" r="{r}" fill="#CFE6FF">'
                 f'{anim("opacity", ["0.1", "0.9", "0.1"], n(d), beg(random.uniform(0, 4)))}</circle>')

    # perspective floor
    hz, vx = 292, 900
    g = [f'<g mask="url(#floorMask)" stroke="{BLUE}" stroke-width="1">']
    for i in range(-16, 17):
        g.append(f'<line x1="{vx}" y1="{hz}" x2="{vx + i * 140}" y2="{H}" stroke-opacity=".55"/>')
    F = 12
    for k in range(10):
        vals = []
        for fr in range(F + 1):
            z = 1 + k - fr / F
            y = hz + 108 / z if z > 0.05 else 800
            vals.append(n(min(y, 800)))
        g.append(f'<line x1="0" x2="{W}" y1="{vals[0]}" y2="{vals[0]}" stroke-opacity=".6">'
                 f'{anim("y1", vals, 2)}{anim("y2", vals, 2)}</line>')
    g.append("</g>")
    b += g
    b.append(f'<line x1="0" y1="{hz}" x2="{W}" y2="{hz}" stroke="{CYAN}" stroke-opacity=".35"/>')

    # rotating neural sphere
    cx, cy, R = 905, 172, 138
    b.append(f'<ellipse cx="{cx}" cy="{hz + 30}" rx="190" ry="26" fill="url(#glow)"/>')
    b.append(f'<circle cx="{cx}" cy="{cy}" r="230" fill="url(#glow)" opacity=".55"/>')
    N = 46
    pts = []
    for i in range(N):
        y = 1 - 2 * (i + 0.5) / N
        r = math.sqrt(1 - y * y)
        t = i * math.pi * (3 - math.sqrt(5))
        pts.append((r * math.cos(t), y, r * math.sin(t)))
    edges = set()
    for i, p in enumerate(pts):
        ds = sorted(range(N), key=lambda j: sum((p[a] - pts[j][a]) ** 2 for a in range(3)))
        for j in ds[1:4]:
            edges.add((min(i, j), max(i, j)))
    F, DUR, tilt = 48, 20, 0.38

    def proj(p, a):
        x, y, z = p
        x, z = x * math.cos(a) + z * math.sin(a), -x * math.sin(a) + z * math.cos(a)
        y, z = y * math.cos(tilt) - z * math.sin(tilt), y * math.sin(tilt) + z * math.cos(tilt)
        s = 3.4 / (3.4 - z)
        return cx + R * x * s, cy - R * y * s, z, s

    frames = [[proj(p, 2 * math.pi * f / F) for p in pts] for f in range(F + 1)]
    for (i, j) in sorted(edges):
        ds = [f"M{n(fr[i][0])} {n(fr[i][1])}L{n(fr[j][0])} {n(fr[j][1])}" for fr in frames]
        op = [n(0.06 + 0.55 * ((fr[i][2] + fr[j][2]) / 2 + 1) / 2) for fr in frames]
        b.append(f'<path d="{ds[0]}" stroke="{CYAN}" stroke-width="1">{anim("d", ds, DUR)}'
                 f'{anim("stroke-opacity", op, DUR)}</path>')
    for i in range(N):
        cxs = [n(fr[i][0]) for fr in frames]
        cys = [n(fr[i][1]) for fr in frames]
        rs = [n((1.6 + 2.2 * (fr[i][2] + 1) / 2) * fr[i][3]) for fr in frames]
        op = [n(0.25 + 0.75 * (fr[i][2] + 1) / 2) for fr in frames]
        col = "#FFFFFF" if i % 5 == 0 else CYAN
        b.append(f'<circle cx="{cxs[0]}" cy="{cys[0]}" r="{rs[0]}" fill="{col}">'
                 f'{anim("cx", cxs, DUR)}{anim("cy", cys, DUR)}{anim("r", rs, DUR)}{anim("opacity", op, DUR)}</circle>')
    # orbits: back layer (full ellipse, hidden behind the face where they cross it)
    orbits = [(196, 50, -14, 7, CYAN), (176, 40, 22, 9, BLUE)]

    def orbit(rx, ry):
        return (f"M{cx - rx} {cy}a{rx} {ry} 0 1 0 {2 * rx} 0a{rx} {ry} 0 1 0 {-2 * rx} 0",
                f"M{cx - rx} {cy}a{rx} {ry} 0 0 0 {2 * rx} 0")

    for rx, ry, rot, d, col in orbits:
        full, _ = orbit(rx, ry)
        b.append(f'<g transform="rotate({rot} {cx} {cy})"><path d="{full}" stroke="{col}" stroke-opacity=".3" stroke-dasharray="3 6"/>'
                 f'<circle r="4.5" fill="{col}"><animateMotion dur="{d}s" repeatCount="indefinite" path="{full}"/></circle></g>')

    # holographic avatar
    with open(os.path.join(OUT, "avatar.jpg"), "rb") as fh:
        img = base64.b64encode(fh.read()).decode()
    FR = 94
    TICKS, SATS = "", ""
    for k in range(72):
        t = 2 * math.pi * k / 72
        big = k % 6 == 0
        r2 = FR + (27 if big else 23)
        TICKS += (f'<line x1="{n(cx + (FR + 19) * math.cos(t))}" y1="{n(cy + (FR + 19) * math.sin(t))}" '
                  f'x2="{n(cx + r2 * math.cos(t))}" y2="{n(cy + r2 * math.sin(t))}" stroke="{CYAN}" '
                  f'stroke-opacity="{".8" if big else ".3"}" stroke-width="{1.6 if big else 1}"/>')
    for t in (0.3, 2.4, 4.5):
        SATS += f'<circle cx="{n(cx + (FR + 34) * math.cos(t))}" cy="{n(cy + (FR + 34) * math.sin(t))}" r="3" fill="{CYAN}"/>'
    b.append(f'''<defs><clipPath id="face"><circle cx="{cx}" cy="{cy}" r="{FR}"/></clipPath>
<linearGradient id="ring" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{CYAN}"/><stop offset=".5" stop-color="{BLUE}"/><stop offset="1" stop-color="#8B5CF6"/></linearGradient>
<linearGradient id="tint" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BLUE}" stop-opacity="0"/><stop offset="1" stop-color="{BLUE}" stop-opacity=".18"/></linearGradient>
<linearGradient id="scanbar" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{CYAN}" stop-opacity="0"/><stop offset="1" stop-color="{CYAN}" stop-opacity=".22"/></linearGradient>
<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1.2" fill="#000" fill-opacity=".1"/></pattern></defs>
<circle cx="{cx}" cy="{cy}" r="{FR + 40}" fill="url(#glow)"/>
<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -5;0 0" dur="5s" repeatCount="indefinite" calcMode="spline" keyTimes="0;.5;1" keySplines=".45 0 .55 1;.45 0 .55 1"/>
<g>{TICKS}
<animateTransform attributeName="transform" type="rotate" values="0 {cx} {cy};360 {cx} {cy}" dur="60s" repeatCount="indefinite"/></g>
<circle cx="{cx}" cy="{cy}" r="{FR + 34}" stroke="{BLUE}" stroke-opacity=".45" stroke-dasharray="1 7" fill="none">
<animateTransform attributeName="transform" type="rotate" values="360 {cx} {cy};0 {cx} {cy}" dur="30s" repeatCount="indefinite"/></circle>
<circle cx="{cx}" cy="{cy}" r="{FR + 10}" stroke="#1B2B4F" stroke-width="3" fill="none"/>
<circle cx="{cx}" cy="{cy}" r="{FR + 10}" stroke="url(#ring)" stroke-width="3.5" stroke-linecap="round" fill="none" stroke-dasharray="{n(2 * math.pi * (FR + 10) * 0.28)} {n(2 * math.pi * (FR + 10) * 0.72)}">
<animateTransform attributeName="transform" type="rotate" values="0 {cx} {cy};360 {cx} {cy}" dur="4s" repeatCount="indefinite"/></circle>
<circle cx="{cx}" cy="{cy}" r="{FR + 10}" stroke="{CYAN}" stroke-width="3.5" stroke-linecap="round" fill="none" stroke-opacity=".5" stroke-dasharray="{n(2 * math.pi * (FR + 10) * 0.08)} {n(2 * math.pi * (FR + 10) * 0.92)}">
<animateTransform attributeName="transform" type="rotate" values="180 {cx} {cy};-180 {cx} {cy}" dur="6s" repeatCount="indefinite"/></circle>
<g>{SATS}
<animateTransform attributeName="transform" type="rotate" values="0 {cx} {cy};-360 {cx} {cy}" dur="30s" repeatCount="indefinite"/></g>
<circle cx="{cx}" cy="{cy}" r="{FR + 3}" fill="{BG}" stroke="{CYAN}" stroke-opacity=".35"/>
<g clip-path="url(#face)">
<image href="data:image/jpeg;base64,{img}" x="{cx - FR}" y="{cy - FR}" width="{2 * FR}" height="{2 * FR}" preserveAspectRatio="xMidYMid slice"/>
<rect x="{cx - FR}" y="{cy - FR}" width="{2 * FR}" height="{2 * FR}" fill="url(#tint)"/>
<rect x="{cx - FR}" y="{cy - FR}" width="{2 * FR}" height="{2 * FR}" fill="url(#scan)"/>
<rect x="{cx - FR}" y="{cy - FR - 40}" width="{2 * FR}" height="40" fill="url(#scanbar)">
<animate attributeName="y" values="{cy - FR - 40};{cy + FR}" dur="3.2s" repeatCount="indefinite"/></rect>
</g></g>''')
    # HUD corner brackets around the avatar
    q, L = FR + 42, 18
    for sx, sy in [(-1, -1), (1, -1), (1, 1), (-1, 1)]:
        x0, y0 = cx + sx * q, cy + sy * q
        b.append(f'<path d="M{x0} {y0 - sy * L}V{y0}H{x0 - sx * L}" stroke="{CYAN}" stroke-width="2" stroke-opacity=".8">'
                 f'{anim("stroke-opacity", ["0.3", "0.9", "0.3"], 2.6)}</path>')
    # orbits: front layer (lower arc drawn over the face, dot visible only on that half)
    for rx, ry, rot, d, col in orbits:
        full, front = orbit(rx, ry)
        b.append(f'<g transform="rotate({rot} {cx} {cy})"><path d="{front}" stroke="{col}" stroke-opacity=".55" stroke-dasharray="3 6"/>'
                 f'<circle r="5" fill="{col}"><animateMotion dur="{d}s" repeatCount="indefinite" path="{full}"/>'
                 f'<animate attributeName="opacity" values="1;0" keyTimes="0;.5" calcMode="discrete" dur="{d}s" repeatCount="indefinite"/></circle>'
                 f'<circle r="12" fill="{col}" opacity=".25"><animateMotion dur="{d}s" repeatCount="indefinite" path="{full}"/>'
                 f'<animate attributeName="opacity" values=".25;0" keyTimes="0;.5" calcMode="discrete" dur="{d}s" repeatCount="indefinite"/></circle></g>')

    # left text block
    b.append(f'<text x="72" y="104" font-family="{MONO}" font-size="15" fill="{CYAN}" letter-spacing="2">&lt;hello world, i\'m /&gt;</text>')
    for i in range(9, 0, -1):
        b.append(f'<text x="{n(70 + i * 0.7)}" y="{n(188 + i * 0.9)}" font-family="{FONT}" font-size="78" font-weight="800" '
                 f'fill="#0E2C70" fill-opacity="{n(0.35 + 0.07 * (9 - i))}">SAAD MOMIN</text>')
    b.append(f'<text x="70" y="188" font-family="{FONT}" font-size="78" font-weight="800" fill="url(#name)">SAAD MOMIN</text>')
    b.append(f'<text x="70" y="188" font-family="{FONT}" font-size="78" font-weight="800" fill="url(#shine)" opacity=".55">SAAD MOMIN</text>')
    b.append(f'<text x="73" y="230" font-family="{FONT}" font-size="19" font-weight="600" fill="{CYAN}" letter-spacing="4">AI-POWERED FULL-STACK DEVELOPER</text>')
    b.append(f'<text x="73" y="263" font-family="{MONO}" font-size="14.5" fill="#9FB3D9">Turning data into intelligent solutions'
             f'<tspan fill="{CYAN}">▌{anim("opacity", ["1", "1", "0", "0"], 1.1)}</tspan></text>')
    x = 73
    for t in ["Machine Learning", "Deep Learning", "NLP", "Generative AI"]:
        s, w = chip(x, 290, t, BLUE)
        b.append(s)
        x += w + 10
    b.append(f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="22" stroke="{BLUE}" stroke-opacity=".45"/></g>')
    save("hero.svg", "".join(b), W, H)


# ---------------------------------------------------------------- DIVIDER
def divider():
    W, H = 900, 24
    body = f'''<defs><linearGradient id="l" x1="0" x2="1"><stop offset="0" stop-color="{BLUE}" stop-opacity="0"/><stop offset=".5" stop-color="{CYAN}"/><stop offset="1" stop-color="{BLUE}" stop-opacity="0"/></linearGradient>
<radialGradient id="d" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#fff"/><stop offset=".35" stop-color="{CYAN}"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></radialGradient></defs>
<rect x="0" y="11" width="{W}" height="2" fill="url(#l)" opacity=".7"/>
<ellipse cx="0" cy="12" rx="60" ry="5" fill="url(#d)"><animate attributeName="cx" values="-60;960" dur="4s" repeatCount="indefinite"/></ellipse>'''
    save("divider.svg", body, W, H)


# ---------------------------------------------------------------- PROJECT CARDS
def card_frame(W, H, accent):
    return f'''<defs><linearGradient id="bd" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{accent}"/><stop offset=".5" stop-color="#1B2B4F"/><stop offset="1" stop-color="{CYAN}"/></linearGradient>
<linearGradient id="cbg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0A1022"/><stop offset="1" stop-color="#060A15"/></linearGradient>
<linearGradient id="sh" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".06"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<clipPath id="cc"><rect x="1.5" y="1.5" width="{W-3}" height="{H-3}" rx="18"/></clipPath></defs>
<rect x="1.5" y="1.5" width="{W-3}" height="{H-3}" rx="18" fill="url(#cbg)" stroke="url(#bd)" stroke-width="1.5"/>
<g clip-path="url(#cc)"><rect x="0" y="0" width="220" height="{H}" fill="url(#sh)" transform="skewX(-20)">
<animateTransform attributeName="transform" type="translate" values="-300 0;1100 0;1100 0" keyTimes="0;.4;1" dur="7s" repeatCount="indefinite" additive="sum"/></rect></g>
<rect x="16" y="16" width="250" height="{H-32}" rx="12" fill="#081127" stroke="#1B2B4F"/>'''


ICON_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "icons")
PGLYPH = {
    "nlp": '<path d="M4 5h16v10H10l-5 4v-4H4z"/><path d="M8 9h8M8 12h5"/>',
    "boost": '<path d="M4 20V14M10 20V9M16 20V4M2 21h20"/>',
    "search": '<circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5L21 21"/>',
    "vec": '<path d="M4 20L20 4M20 4h-6M20 4v6"/><path d="M4 20l6-14"/>',
}


def picon(key, x, y, size=14, color=CYAN):
    s = size / 24
    p = os.path.join(ICON_DIR, f"{key}.svg")
    if os.path.exists(p):
        d = re.search(r'<path d="([^"]+)"', open(p, encoding="utf-8").read()).group(1)
        return f'<path transform="translate({n(x)} {n(y)}) scale({s:.3f})" d="{d}" fill="{color}"/>'
    return (f'<g transform="translate({n(x)} {n(y)}) scale({s:.3f})" stroke="{color}" stroke-width="2.2" '
            f'stroke-linecap="round" stroke-linejoin="round" fill="none">{PGLYPH[key]}</g>')


PKT = ' keyTimes="0;.8;.85;1"'


def card(fname, idx, title, desc, stats, steps, logos, accent, visual, caption, overlay="", live=False):
    W, H = 900, 312
    b = [f'''<defs><linearGradient id="bd" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{accent}"/><stop offset=".5" stop-color="#1B2B4F"/><stop offset="1" stop-color="{CYAN}"/></linearGradient>
<linearGradient id="cbg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0A1022"/><stop offset="1" stop-color="#060A15"/></linearGradient>
<linearGradient id="sh" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".05"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<radialGradient id="pglow" cx=".5" cy=".45" r=".6"><stop offset="0" stop-color="{accent}" stop-opacity=".22"/><stop offset="1" stop-color="{accent}" stop-opacity="0"/></radialGradient>
<pattern id="pgrid" width="18" height="18" patternUnits="userSpaceOnUse"><path d="M18 0H0V18" stroke="#13213F"/></pattern>
<clipPath id="cc"><rect x="1.5" y="1.5" width="{W - 3}" height="{H - 3}" rx="18"/></clipPath>
<clipPath id="pc"><rect x="16" y="16" width="270" height="{H - 32}" rx="14"/></clipPath></defs>
<rect x="1.5" y="1.5" width="{W - 3}" height="{H - 3}" rx="18" fill="url(#cbg)" stroke="url(#bd)" stroke-width="1.5"/>
<g clip-path="url(#cc)"><rect x="0" y="0" width="240" height="{H}" fill="url(#sh)" transform="skewX(-20)">
<animateTransform attributeName="transform" type="translate" values="-300 0;1100 0;1100 0" keyTimes="0;.4;1" dur="8s" repeatCount="indefinite" additive="sum"/></rect></g>
<rect x="1.5" y="1.5" width="{W - 3}" height="{H - 3}" rx="18" stroke="{accent}" stroke-width="2.2" pathLength="1000" stroke-dasharray="70 930" stroke-linecap="round"><animate attributeName="stroke-dashoffset" values="1000;0" dur="7s" begin="{idx * 1.3:.1f}s" repeatCount="indefinite"/></rect>
<text x="{W - 24}" y="{H - 40}" text-anchor="end" font-family="{FONT}" font-size="170" font-weight="900" fill="{accent}" fill-opacity=".045">{idx:02d}</text>
<rect x="16" y="16" width="270" height="{H - 32}" rx="14" fill="#081127"/>
<g clip-path="url(#pc)"><rect x="16" y="16" width="270" height="{H - 32}" fill="url(#pgrid)" opacity=".7"/><rect x="16" y="16" width="270" height="{H - 32}" fill="url(#pglow)"/></g>
<rect x="16" y="16" width="270" height="{H - 32}" rx="14" stroke="{accent}" stroke-opacity=".35"/>''']
    for (px, py, sx, sy) in [(24, 24, 1, 1), (278, 24, -1, 1), (24, H - 24, 1, -1), (278, H - 24, -1, -1)]:
        b.append(f'<path d="M{px} {py + 12 * sy}V{py}H{px + 12 * sx}" stroke="{CYAN}" stroke-width="1.6" opacity=".7"/>')
    b.append(f'<g transform="translate(26 34)">{visual}{overlay}</g>'
             f'<text x="151" y="{H - 30}" text-anchor="middle" font-family="{MONO}" font-size="10" fill="{CYAN}" letter-spacing="2" opacity=".85">{caption}</text>')
    X, RW = 312, 566
    b.append(f'<text x="{X}" y="46" font-family="{MONO}" font-size="12" fill="{accent}" letter-spacing="3">PROJECT {idx:02d}</text>')
    tag, tcol = ("LIVE DEMO", "#34D399") if live else ("OPEN SOURCE", CYAN)
    tw = len(tag) * 7.4 + 34
    tx = W - 24 - tw
    b.append(f'<rect x="{n(tx)}" y="30" width="{n(tw)}" height="22" rx="11" fill="{tcol}" fill-opacity=".1" stroke="{tcol}" stroke-opacity=".55"/>'
             f'<circle cx="{n(tx + 13)}" cy="41" r="3.5" fill="{tcol}">{anim("opacity", ["1", "0.25", "1"], 1.4)}</circle>'
             f'<text x="{n(tx + 23)}" y="45.5" font-family="{MONO}" font-size="11" fill="{tcol}" letter-spacing="1.5">{tag}</text>')
    b.append(f'<text x="{X}" y="82" font-family="{FONT}" font-size="28" font-weight="800" fill="#FFFFFF">{title}</text>')
    b.append(f'<text x="{X}" y="107" font-family="{FONT}" font-size="14" fill="#A8B3CF">{desc}</text>')
    # stat tiles
    SW = (RW - 3 * 10) / 4
    for i, (val, lab) in enumerate(stats):
        sx = X + i * (SW + 10)
        d = .3 + i * .15
        b.append(f'<g opacity="0"><animate attributeName="opacity" values="0;1" dur=".4s" begin="{d:.2f}s" fill="freeze"/>'
                 f'<animateTransform attributeName="transform" type="translate" values="0 8;0 0" dur=".4s" begin="{d:.2f}s" fill="freeze"/>'
                 f'<rect x="{n(sx)}" y="122" width="{n(SW)}" height="52" rx="10" fill="#0C1730" stroke="#1E3566"/>'
                 f'<rect x="{n(sx)}" y="133" width="3" height="30" rx="1.5" fill="{accent}"/>'
                 f'<text x="{n(sx + 14)}" y="149" font-family="{FONT}" font-size="18" font-weight="800" fill="#fff">{val}</text>'
                 f'<text x="{n(sx + 14)}" y="165" font-family="{MONO}" font-size="8.6" fill="#7C8AA8" letter-spacing=".8">{lab}</text></g>')
    # animated pipeline
    PW, GAP, PY, D = 104, 11.5, 188, 5
    cxs = [X + i * (PW + GAP) + PW / 2 for i in range(len(steps))]
    b.append(f'<path d="M{n(cxs[0])} {PY + 14}H{n(cxs[-1])}" stroke="{accent}" stroke-opacity=".35" stroke-width="1.5" stroke-dasharray="4 5">'
             f'<animate attributeName="stroke-dashoffset" values="18;0" dur="1s" repeatCount="indefinite"/></path>')
    b.append(f'<circle r="4.5" fill="#fff"><animateMotion path="M{n(cxs[0])} {PY + 14}H{n(cxs[-1])}" keyPoints="0;1;1" keyTimes="0;.8;1" '
             f'calcMode="linear" dur="{D}s" repeatCount="indefinite"/>{anim("opacity", ["1", "1", "0", "0"], D, PKT)}</circle>')
    for i, st in enumerate(steps):
        x = X + i * (PW + GAP)
        t = 0.8 * i / (len(steps) - 1)
        kt = f"0;{max(t - .001, 0):.3f};{t:.3f};{min(t + .14, .999):.3f};1"
        b.append(f'<rect x="{n(x)}" y="{PY}" width="{PW}" height="28" rx="8" fill="#0C1730" stroke="{accent}" stroke-opacity=".45"/>'
                 f'<rect x="{n(x)}" y="{PY}" width="{PW}" height="28" rx="8" fill="{accent}" fill-opacity="0" stroke="{CYAN}" stroke-opacity="0">'
                 f'<animate attributeName="fill-opacity" values="0;0;.28;0;0" keyTimes="{kt}" dur="{D}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="stroke-opacity" values="0;0;1;0;0" keyTimes="{kt}" dur="{D}s" repeatCount="indefinite"/></rect>'
                 f'<text x="{n(x + PW / 2)}" y="{PY + 18}" text-anchor="middle" font-family="{MONO}" font-size="9.3" fill="#DCE7FF" letter-spacing=".6">{st}</text>')
    # tech logos + CTA
    x = X
    for label, key in logos:
        w = len(label) * 6.6 + 40
        b.append(f'<rect x="{n(x)}" y="234" width="{n(w)}" height="28" rx="14" fill="#0F1B36" stroke="#1E3566"/>'
                 f'{picon(key, x + 10, 241, 14)}'
                 f'<text x="{n(x + 30)}" y="252.5" font-family="{FONT}" font-size="11.5" font-weight="600" fill="#DCE7FF">{label}</text>')
        x += w + 8
    b.append(f'<path d="M{X} 278H{W - 24}" stroke="#1B2B4F"/>'
             f'<text x="{X}" y="297" font-family="{MONO}" font-size="10.5" fill="#5B6B91" letter-spacing="1">github.com/SAAD-MOMIN-37</text>'
             f'<text x="{W - 24}" y="297" text-anchor="end" font-family="{MONO}" font-size="12" font-weight="700" fill="{CYAN}" letter-spacing="2">'
             f'VIEW CODE<tspan dx="6">→<animate attributeName="dx" values="6;12;6" dur="1.4s" repeatCount="indefinite"/></tspan></text>')
    save(fname, "".join(b), W, H)


def cancer_overlay():
    return (f'<rect x="0" y="14" width="250" height="2.5" fill="{CYAN}" opacity=".8">'
            f'<animate attributeName="y" values="14;176;14" dur="4s" repeatCount="indefinite"/></rect>'
            f'<rect x="0" y="0" width="250" height="16" fill="{CYAN}" opacity=".08">'
            f'<animate attributeName="y" values="0;162;0" dur="4s" repeatCount="indefinite"/></rect>'
            f'<rect x="30" y="196" width="190" height="8" rx="4" fill="#FF6B9D"/>'
            f'<rect x="30" y="196" width="120" height="8" rx="4" fill="{CYAN}">'
            f'<animate attributeName="width" values="60;150;110;140;60" dur="6s" repeatCount="indefinite"/></rect>'
            f'<text x="30" y="219" font-family="{MONO}" font-size="8.5" fill="{CYAN}" letter-spacing="1">BENIGN</text>'
            f'<text x="220" y="219" text-anchor="end" font-family="{MONO}" font-size="8.5" fill="#FF6B9D" letter-spacing="1">MALIGNANT</text>')


def stock_overlay():
    return (f'<rect x="166" y="22" width="74" height="150" fill="#FF6B9D" fill-opacity=".07" stroke="#FF6B9D" stroke-opacity=".35" stroke-dasharray="3 4"/>'
            f'<text x="203" y="16" text-anchor="middle" font-family="{MONO}" font-size="8.5" fill="#FF6B9D" letter-spacing="1">FORECAST</text>'
            f'<path d="M30 200H220" stroke="#1E3566" stroke-width="4" stroke-linecap="round"/>'
            f'<path d="M30 200H150" stroke="{BLUE}" stroke-width="4" stroke-linecap="round">'
            f'<animate attributeName="d" values="M30 200H80;M30 200H200;M30 200H80" dur="6s" repeatCount="indefinite"/></path>'
            f'<circle cy="200" r="6" fill="#fff" stroke="{BLUE}" stroke-width="2"><animate attributeName="cx" values="80;200;80" dur="6s" repeatCount="indefinite"/></circle>'
            f'<text x="30" y="219" font-family="{MONO}" font-size="8.5" fill="#7C8AA8" letter-spacing="1">HORIZON</text>'
            f'<text x="220" y="219" text-anchor="end" font-family="{MONO}" font-size="8.5" fill="#7C8AA8" letter-spacing="1">DAYS →</text>')


def leadgen_overlay():
    return (f'<path d="M30 86H220" stroke="#34D399" stroke-dasharray="5 4" stroke-width="1.4"/>'
            f'<text x="222" y="82" text-anchor="end" font-family="{MONO}" font-size="8.5" fill="#34D399" letter-spacing="1">SCORE ≥ 40</text>'
            f'<defs><linearGradient id="sc" x1="0" x2="1"><stop offset="0" stop-color="#5B6B91"/><stop offset=".4" stop-color="#5B6B91"/><stop offset=".4" stop-color="#34D399"/><stop offset="1" stop-color="{CYAN}"/></linearGradient></defs>'
            f'<rect x="30" y="196" width="190" height="8" rx="4" fill="url(#sc)"/>'
            f'<path d="M106 191v18" stroke="#fff" stroke-width="2"/>'
            f'<circle cy="200" r="5" fill="#fff"><animate attributeName="cx" values="40;210;150;60;40" dur="7s" repeatCount="indefinite"/></circle>'
            f'<text x="30" y="219" font-family="{MONO}" font-size="8.5" fill="#7C8AA8" letter-spacing="1">0</text>'
            f'<text x="106" y="219" text-anchor="middle" font-family="{MONO}" font-size="8.5" fill="#34D399" letter-spacing="1">40</text>'
            f'<text x="220" y="219" text-anchor="end" font-family="{MONO}" font-size="8.5" fill="#7C8AA8" letter-spacing="1">100</text>')


def movie_overlay():
    out = [f'<text x="125" y="186" text-anchor="middle" font-family="{MONO}" font-size="8.5" fill="#8B5CF6" letter-spacing="2">TOP 5 MATCHES</text>']
    for i in range(5):
        x = 45 + i * 34
        out.append(f'<rect x="{x}" y="194" width="26" height="30" rx="4" fill="#8B5CF6" fill-opacity=".12" stroke="#8B5CF6" stroke-opacity=".5">'
                   f'{anim("fill-opacity", ["0.12", "0.6", "0.12"], 3, beg(i * .4))}</rect>'
                   f'<text x="{x + 13}" y="214" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="800" fill="#fff">{i + 1}</text>')
    return "".join(out)


def funnel_visual():
    out = [f'<defs><radialGradient id="fg" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{CYAN}" stop-opacity=".5"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></radialGradient></defs>']
    rings = [(28, 92, 12), (58, 70, 10), (86, 48, 8), (110, 26, 6)]
    out.append(f'<path d="M{125 - 92} 28L{125 - 26} 110M{125 + 92} 28L{125 + 26} 110" stroke="{BLUE}" stroke-opacity=".5"/>')
    for k, (y, rx, ry) in enumerate(rings):
        out.append(f'<ellipse cx="125" cy="{y}" rx="{rx}" ry="{ry}" stroke="{CYAN if k == 0 else BLUE}" stroke-opacity="{.9 - k * .15:.2f}" fill="{BLUE}" fill-opacity=".06">'
                   f'{anim("stroke-opacity", ["0.3", "0.9", "0.3"], 2.4, beg(k * .3))}</ellipse>')
    rnd = random.Random(11)
    for i in range(16):
        x0 = 125 + rnd.uniform(-80, 80)
        good = i % 3 == 0
        row = (i // 3) % 4
        end = f"L125 122L{n(125 + (row - 1.5) * 4)} {138 + row * 9}" if good else "L125 116"
        d = f"M{n(x0)} 10Q{n(x0 * .4 + 75)} 70 125 112{end}"
        dur, bg = rnd.uniform(2.6, 3.6), rnd.uniform(0, 3.5)
        col = CYAN if good else "#5B6B91"
        out.append(f'<circle r="{3.4 if good else 2.4}" fill="{col}"><animateMotion path="{d}" dur="{n(dur)}s" begin="{n(bg)}s" repeatCount="indefinite"/>'
                   f'{anim("opacity", ["0", "1", "1", "0"] if not good else ["0", "1", "1", "1"], n(dur), beg(bg))}</circle>')
    # google-sheets-like output grid
    out.append(f'<rect x="70" y="132" width="110" height="40" rx="5" fill="#0C1730" stroke="#34D399" stroke-opacity=".6"/>')
    for r in range(4):
        y = 136 + r * 9
        out.append(f'<rect x="74" y="{y}" width="102" height="7" rx="2" fill="#34D399" fill-opacity=".08">'
                   f'{anim("fill-opacity", ["0.08", "0.6", "0.08"], 3.2, beg(r * .8))}</rect>'
                   f'<path d="M100 {y}v7M140 {y}v7" stroke="#0C1730"/>')
    out.append(f'<circle cx="125" cy="116" r="16" fill="url(#fg)">{anim("r", ["12", "20", "12"], 1.6)}</circle>')
    return "".join(out)


def dna_visual():
    F, DUR, out = 40, 7, []
    pairs = 12
    frames = []
    for f in range(F + 1):
        rot = 2 * math.pi * f / F
        row = []
        for i in range(pairs):
            y = 24 + i * 12.5
            for s in range(2):
                a = i * 0.55 + rot + s * math.pi
                row.append((125 + 52 * math.cos(a), y, math.sin(a)))
        frames.append(row)
    for i in range(pairs):
        x1 = [n(fr[2 * i][0]) for fr in frames]
        x2 = [n(fr[2 * i + 1][0]) for fr in frames]
        y = n(frames[0][2 * i][1])
        out.append(f'<line x1="{x1[0]}" x2="{x2[0]}" y1="{y}" y2="{y}" stroke="#5B6B91" stroke-opacity=".6">'
                   f'{anim("x1", x1, DUR)}{anim("x2", x2, DUR)}</line>')
    for k in range(pairs * 2):
        col = "#FF6B9D" if k % 2 == 0 else CYAN
        xs = [n(fr[k][0]) for fr in frames]
        rs = [n(2.4 + 2.8 * (fr[k][2] + 1) / 2) for fr in frames]
        op = [n(0.3 + 0.7 * (fr[k][2] + 1) / 2) for fr in frames]
        out.append(f'<circle cx="{xs[0]}" cy="{n(frames[0][k][1])}" r="{rs[0]}" fill="{col}">'
                   f'{anim("cx", xs, DUR)}{anim("r", rs, DUR)}{anim("opacity", op, DUR)}</circle>')
    return "".join(out)


def stock_visual():
    out = []
    for gy in range(30, 171, 28):
        out.append(f'<line x1="14" x2="236" y1="{gy}" y2="{gy}" stroke="#1B2B4F" stroke-dasharray="2 4"/>')
    hs = [40, 58, 46, 70, 62, 84, 76, 98, 90, 112]
    base = 166
    for i, h in enumerate(hs):
        x, w, d = 22 + i * 21, 12, 6
        top = base - h
        out.append(f'<g opacity=".85">{anim("opacity", ["0.45", "0.95", "0.45"], 3, beg(i * 0.25))}'
                   f'<rect x="{x}" y="{top}" width="{w}" height="{h}" fill="{BLUE}" fill-opacity=".55"/>'
                   f'<path d="M{x + w} {top}l{d} -{d / 1.5:.1f}v{h}l-{d} {d / 1.5:.1f}z" fill="#123A8C"/>'
                   f'<path d="M{x} {top}l{d} -{d / 1.5:.1f}h{w}l-{d} {d / 1.5:.1f}z" fill="{CYAN}" fill-opacity=".7"/></g>')
    ys = [140, 128, 134, 112, 118, 96, 102, 80, 86, 62, 70, 50, 56, 34]
    pts = [(18 + i * 16.5, y) for i, y in enumerate(ys)]
    split = 9
    hist = "M" + "L".join(f"{n(x)} {n(y)}" for x, y in pts[:split + 1])
    pred = "M" + "L".join(f"{n(x)} {n(y)}" for x, y in pts[split:])
    full = "M" + "L".join(f"{n(x)} {n(y)}" for x, y in pts)
    L = sum(math.dist(pts[i], pts[i + 1]) for i in range(split))
    out.append(f'<path d="{hist}" stroke="{CYAN}" stroke-width="2.5" stroke-linejoin="round" stroke-dasharray="{n(L)}" stroke-dashoffset="{n(L)}">'
               f'<animate attributeName="stroke-dashoffset" values="{n(L)};0;0" keyTimes="0;.5;1" dur="5s" repeatCount="indefinite"/></path>')
    out.append(f'<path d="{pred}" stroke="#FF6B9D" stroke-width="2.5" stroke-dasharray="5 4">'
               f'{anim("opacity", ["0", "0", "1", "1"], 5, KT)}</path>')
    out.append(f'<circle r="5" fill="#fff"><animateMotion dur="5s" repeatCount="indefinite" path="{full}"/></circle>'
               f'<circle r="12" fill="{CYAN}" opacity=".25"><animateMotion dur="5s" repeatCount="indefinite" path="{full}"/></circle>')
    return "".join(out)


def movie_visual():
    out = []
    F, DUR, cx, cy, R, d = 48, 12, 125, 88, 72, 330
    cols = ["#247BFF", "#8B5CF6", "#FF6B9D", "#7DD3FC", "#22C55E", "#F59E0B"]
    M = 6
    out.append(f'<defs>' + "".join(
        f'<linearGradient id="p{j}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c}"/><stop offset="1" stop-color="#0A1022"/></linearGradient>'
        for j, c in enumerate(cols)) + '</defs>')
    out.append(f'<ellipse cx="{cx}" cy="{cy + 52}" rx="88" ry="14" stroke="{CYAN}" stroke-opacity=".25"/>')
    for j in range(M):
        pts_v, op_v = [], []
        for f in range(F + 1):
            phi = 2 * math.pi * (j / M + f / F)
            px, pz = R * math.sin(phi), R * math.cos(phi)
            tx, tz = math.cos(phi), -math.sin(phi)
            corners = []
            for sx, sy in [(-1, 1), (1, 1), (1, -1), (-1, -1)]:
                x = px + tx * 22 * sx
                z = pz + tz * 22 * sx
                y = 32 * sy
                s = d / (d - z)
                corners.append(f"{n(cx + x * s)},{n(cy - y * s)}")
            pts_v.append(" ".join(corners))
            op_v.append(n(0.15 + 0.85 * (pz / R + 1) / 2))
        out.append(f'<polygon points="{pts_v[0]}" fill="url(#p{j})" stroke="{cols[j]}" stroke-width="1">'
                   f'{anim("points", pts_v, DUR)}{anim("opacity", op_v, DUR)}</polygon>')
    return "".join(out)


# ---------------------------------------------------------------- ABOUT: ANIMATED CODE EDITOR
def about():
    K, C, A, O, S, M, F = "#C792EA", CYAN, "#DCE7FF", "#89DDFF", "#9ECBFF", "#5B6B91", "#82AAFF"
    L = [
        [("class ", K), ("Saad", C), (":", O)],
        [("    role          ", A), ("= ", O), ('"AI/ML Engineer"', S)],
        [("    education     ", A), ("= ", O), ('"BEng CSE (AI &amp; ML) · University of Mumbai · 2023 – 2027"', S)],
        [("    location      ", A), ("= ", O), ('"India"', S)],
        [("    now           ", A), ("= ", O), ('"AI Automation Intern @ Bizdaftar UK"', S)],
        [],
        [("    interests     ", A), ("= [", O), ('"Time-series forecasting"', S), (", ", O), ('"NLP &amp; recommenders"', S), (",", O)],
        [("                     ", A), ('"Ensemble learning"', S), (", ", O), ('"AI for logistics"', S), (", ", O), ('"AI automation"', S), ("]", O)],
        [("    languages     ", A), ("= [", O), ('"Python"', S), (", ", O), ('"SQL"', S), ("]", O)],
        [("    ml            ", A), ("= [", O), ('"Scikit-learn"', S), (", ", O), ('"XGBoost"', S), (", ", O), ('"LightGBM"', S), (", ", O), ('"SMOTE"', S), ("]", O)],
        [("    deep_learning ", A), ("= [", O), ('"TensorFlow"', S), (", ", O), ('"Keras"', S), (", ", O), ('"PyTorch"', S), (", ", O), ('"LSTM"', S), (", ", O), ('"GRU"', S), ("]", O)],
        [("    automation    ", A), ("= [", O), ('"n8n"', S), (", ", O), ('"AI agents"', S), (", ", O), ('"Email automation"', S), ("]", O)],
        [],
        [("    def ", K), ("mindset", F), ("(", O), ("self", K), ("):", O)],
        [("        return ", K), ('"Build → Evaluate → Deploy"', S)],
    ]
    LH, TOP, GX = 21, 74, 66
    W = 900
    H = TOP + len(L) * LH + 52
    b = [f'''<defs><linearGradient id="ed" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{BLUE}"/><stop offset=".5" stop-color="#1B2B4F"/><stop offset="1" stop-color="{CYAN}"/></linearGradient>
<linearGradient id="hl" x1="0" x2="1"><stop offset="0" stop-color="{BLUE}" stop-opacity=".22"/><stop offset="1" stop-color="{BLUE}" stop-opacity="0"/></linearGradient></defs>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="16" fill="#0A0F1F" stroke="url(#ed)" stroke-width="1.5"/>
<path d="M1 46V17a16 16 0 0 1 16-16h{W - 34}a16 16 0 0 1 16 16v29z" fill="#0E1530"/>
<path d="M1 46H{W - 1}" stroke="#1B2B4F"/>
<circle cx="24" cy="24" r="6" fill="#FF5F57"/><circle cx="44" cy="24" r="6" fill="#FEBC2E"/><circle cx="64" cy="24" r="6" fill="#28C840"/>
<rect x="92" y="10" width="128" height="36" rx="8" fill="#0A0F1F"/><path d="M92 46h128" stroke="#0A0F1F" stroke-width="2"/>
<rect x="92" y="10" width="128" height="2" fill="{CYAN}"/>
{_pyicon(104, 20)}<text x="126" y="33" font-family="{MONO}" font-size="12.5" fill="#DCE7FF">saad.py</text>
<text x="240" y="33" font-family="{MONO}" font-size="12.5" fill="#5B6B91">profile.md</text>
<text x="{W - 24}" y="33" text-anchor="end" font-family="{MONO}" font-size="11" fill="#5B6B91" letter-spacing="1">PYTHON 3.11 · UTF-8</text>
<rect x="0" y="{H - 30}" width="{W}" height="1" fill="#1B2B4F"/>''']
    step = 0.22
    for i, line in enumerate(L):
        y = TOP + i * LH
        t = 0.3 + i * step
        b.append(f'<text x="{GX - 22}" y="{y}" text-anchor="end" font-family="{MONO}" font-size="12" fill="#33415E">{i + 1}</text>')
        if not line:
            continue
        spans = "".join(f'<tspan fill="{c}">{tx}</tspan>' for tx, c in line)
        b.append(f'<text x="{GX}" y="{y}" font-family="{MONO}" font-size="13.5" xml:space="preserve" opacity="0">{spans}'
                 f'<animate attributeName="opacity" values="0;1" dur=".25s" begin="{t:.2f}s" fill="freeze"/></text>')
    # current-line highlight + caret walking down as lines appear, then parking on the last line
    ys = [TOP + i * LH for i in range(len(L))]
    last_t = 0.3 + (len(L) - 1) * step
    vals = ";".join(n(y - 15) for y in ys)
    kts = ";".join(f"{(0.3 + i * step) / (last_t + .3):.3f}" for i in range(len(L)))
    b.append(f'<rect x="{GX - 8}" y="{ys[0] - 15}" width="{W - GX - 10}" height="{LH}" fill="url(#hl)">'
             f'<animate attributeName="y" values="{ys[0] - 15};{vals}" keyTimes="0;{kts}" dur="{last_t + .3:.2f}s" calcMode="discrete" fill="freeze"/></rect>')
    end_x = GX + len('        return "Build → Evaluate → Deploy"') * 7.4 + 6
    b.append(f'<rect x="{n(end_x)}" y="{ys[-1] - 13}" width="8" height="17" fill="{CYAN}" opacity="0">'
             f'<animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;.01;.5;.51;1" dur="1s" begin="{last_t + .3:.2f}s" repeatCount="indefinite"/></rect>')
    # status bar
    b.append(f'<circle cx="20" cy="{H - 15}" r="4" fill="#34D399">{anim("opacity", ["1", "0.3", "1"], 1.6)}</circle>'
             f'<text x="32" y="{H - 11}" font-family="{MONO}" font-size="11" fill="#7C8AA8">main · ready to build</text>'
             f'<text x="{W - 20}" y="{H - 11}" text-anchor="end" font-family="{MONO}" font-size="11" fill="#7C8AA8">Ln {len(L)}, Col 43 · Spaces: 4</text>')
    save("about.svg", "".join(b), W, H)


def _pyicon(x, y):
    p = os.path.join(ICON_DIR, "python.svg")
    d = re.search(r'<path d="([^"]+)"', open(p, encoding="utf-8").read()).group(1)
    return f'<path transform="translate({x} {y}) scale(.6)" d="{d}" fill="#FEBC2E"/>'


# ---------------------------------------------------------------- SKILL MATRIX
def skills():
    W, H = 900, 300
    cols = [
        ("MACHINE LEARNING", "boost", "#FF6B9D", ["Predictive Modelling", "Scikit-learn · XGBoost", "LightGBM · Ensembles", "Feature Engineering", "Evaluation · Tuning · SMOTE"]),
        ("DEEP LEARNING", "tensorflow", BLUE, ["TensorFlow · Keras", "PyTorch", "Neural Networks", "Computer Vision", "LSTM · GRU · Time-Series"]),
        ("DATA &amp; NLP", "nlp", "#8B5CF6", ["Pandas · NumPy · SQL", "EDA · Statistics", "Data Visualisation", "TF-IDF · Cosine Similarity", "NLP · GenAI / LLMs"]),
        ("AUTOMATION", "n8nglyph", "#34D399", ["n8n Workflows", "AI Agents", "Email Automation", "Streamlit · Jupyter", "Git · GitHub · VS Code"]),
    ]
    PW, G = 207, 12
    b = [f'<defs><linearGradient id="pg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#101C3A"/><stop offset="1" stop-color="#080D1C"/></linearGradient></defs>']
    for i, (title, ic, col, items) in enumerate(cols):
        x = 6 + i * (PW + G)
        d = .15 + i * .18
        b.append(f'<g opacity="0"><animate attributeName="opacity" values="0;1" dur=".5s" begin="{d:.2f}s" fill="freeze"/>'
                 f'<animateTransform attributeName="transform" type="translate" values="0 18;0 0" dur=".5s" begin="{d:.2f}s" fill="freeze"/>'
                 # 3D slab: side + bottom faces under the panel
                 f'<path d="M{x + PW} {14}l8 8v{H - 36}l-8 8z" fill="{col}" fill-opacity=".18"/>'
                 f'<path d="M{x} {H - 6}l8 8h{PW}l-8-8z" fill="{col}" fill-opacity=".12" transform="translate(0 -8)"/>'
                 f'<rect x="{x}" y="6" width="{PW}" height="{H - 20}" rx="14" fill="url(#pg)" stroke="{col}" stroke-opacity=".45"/>'
                 f'<rect x="{x + 18}" y="6" width="{PW - 36}" height="3" rx="1.5" fill="{col}">'
                 f'{anim("opacity", ["0.4", "1", "0.4"], 2.4, beg(i * .6))}</rect>'
                 f'<circle cx="{x + 34}" cy="44" r="18" fill="{col}" fill-opacity=".14" stroke="{col}" stroke-opacity=".5"/>')
        if ic == "n8nglyph":
            b.append(f'<g transform="translate({x + 22} {32}) scale(1)" stroke="{col}" stroke-width="2" fill="none" stroke-linecap="round">'
                     '<circle cx="2.6" cy="12" r="1.9"/><circle cx="8.8" cy="12" r="1.9"/><circle cx="21" cy="7.6" r="1.9"/><circle cx="18.6" cy="16.4" r="1.9"/>'
                     '<path d="M4.5 12h2.4M10.7 12H12.6c1 0 1.4-.8 1.6-1.9.2-1.2.7-2.5 2.1-2.5h2.8M12.6 12c1 0 1.4.8 1.6 1.9.2 1.2.7 2.5 2.1 2.5h.4"/></g>')
        else:
            b.append(picon(ic, x + 23, 33, 22, col))
        b.append(f'<text x="{x + 62}" y="49" font-family="{FONT}" font-size="12" font-weight="800" fill="#fff" letter-spacing=".6">{title}</text>'
                 f'<path d="M{x + 18} 76H{x + PW - 18}" stroke="#1E3566"/>')
        for k, it in enumerate(items):
            y = 106 + k * 34
            dd = d + .35 + k * .1
            b.append(f'<g opacity="0"><animate attributeName="opacity" values="0;1" dur=".35s" begin="{dd:.2f}s" fill="freeze"/>'
                     f'<rect x="{x + 18}" y="{y - 9}" width="6" height="6" rx="1.5" fill="{col}" transform="rotate(45 {x + 21} {y - 6})"/>'
                     f'<text x="{x + 34}" y="{y - 1}" font-family="{FONT}" font-size="13" fill="#C9D4EC">{it}</text></g>')
        b.append('</g>')
    save("skills.svg", "".join(b), W, H)


# ---------------------------------------------------------------- SECTION HEADERS
def section_headers():
    items = ["WHO I AM", "WHAT I WORK WITH", "FEATURED PROJECTS", "EXPERIENCE", "ACHIEVEMENTS",
             "CURRENT DIRECTION", "GITHUB ACTIVITY", "3D CONTRIBUTION CITY", "LET'S CONNECT"]
    W, H = 900, 70
    for i, t in enumerate(items, 1):
        tw = sum(19 if c in "MW" else 8 if c in "I '" else 15.2 for c in t) + 1.8 * len(t)
        lx = 118 + tw + 22
        b = [f'''<defs><linearGradient id="hn" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{CYAN}"/><stop offset="1" stop-color="{BLUE}"/></linearGradient>
<linearGradient id="hl" x1="{n(lx)}" y1="0" x2="{W}" y2="0" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{CYAN}" stop-opacity=".9"/><stop offset="1" stop-color="{BLUE}" stop-opacity="0"/></linearGradient></defs>''']
        # extruded 3D number
        for k in range(5, 0, -1):
            b.append(f'<text x="{6 + k}" y="{52 + k}" font-family="{FONT}" font-size="46" font-weight="900" fill="#0F2A66" fill-opacity="{.25 + .1 * (5 - k)}">{i:02d}</text>')
        b.append(f'<text x="6" y="52" font-family="{FONT}" font-size="46" font-weight="900" fill="url(#hn)">{i:02d}</text>')
        b.append(f'<path d="M96 18v38" stroke="#1E3566" stroke-width="2"/>')
        b.append(f'<text x="118" y="46" font-family="{FONT}" font-size="22" font-weight="800" fill="#FFFFFF" letter-spacing="1.8">{t.replace("&", "&amp;")}</text>')
        b.append(f'<path d="M{n(lx)} 38H{W - 4}" stroke="url(#hl)" stroke-width="2"/>'
                 f'<circle cy="38" r="3.5" fill="#fff"><animate attributeName="cx" values="{n(lx)};{W - 40};{n(lx)}" dur="6s" repeatCount="indefinite"/>'
                 f'{anim("opacity", ["1", "0.2", "1"], 6)}</circle>'
                 f'<rect x="{n(lx)}" y="34" width="8" height="8" fill="{CYAN}" transform="rotate(45 {n(lx + 4)} 38)"/>')
        save(f"h{i:02d}.svg", "".join(b), W, H)


# ---------------------------------------------------------------- TIMELINE
def timeline():
    """Career staircase: each role is a floating card over a glowing isometric pedestal; a comet climbs the steps."""
    W, H = 900, 370
    items = [(152, 318, "AUG 2025 — OCT 2025", "Machine Learning Intern", "Acmegrade",
              ["Supervised &amp; unsupervised ML", "preprocessing → deployment"], BLUE, "01"),
             (450, 270, "JUL 2026 — AUG 2026", "Data Science Intern", "Saiket Systems",
              ["Customer churn prediction", "EDA &amp; data preprocessing"], "#4FA3FF", "02"),
             (748, 222, "DEC 2026 — PRESENT", "AI Automation Intern", "Bizdaftar UK",
              ["Lead-gen system · email automation", "AI CMO branding agent"], CYAN, "03")]
    HW, HD, TH = 118, 24, 18          # pedestal half-width, half-depth, thickness
    b = [f'''<defs><radialGradient id="eg" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{CYAN}" stop-opacity=".35"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></radialGradient>
<linearGradient id="beam" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#34D399" stop-opacity=".35"/><stop offset="1" stop-color="#34D399" stop-opacity="0"/></linearGradient>
<linearGradient id="cardg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#111E3D"/><stop offset="1" stop-color="#0A1226"/></linearGradient>
<pattern id="egrid" width="30" height="30" patternUnits="userSpaceOnUse"><path d="M30 0H0V30" stroke="#13213F" stroke-width="1"/></pattern>
<clipPath id="ecl"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18"/></clipPath></defs>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="#070C1A"/>
<g clip-path="url(#ecl)"><g transform="translate(450 300) scale(1 .35) rotate(45)" opacity=".7"><rect x="-700" y="-700" width="1400" height="1400" fill="url(#egrid)"/></g>
<rect x="0" y="0" width="{W}" height="120" fill="#070C1A" opacity=".75"/></g>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" stroke="#1B2B4F"/>''']
    # climbing path between pedestals
    pts = [(x, y) for x, y, *_ in items]
    d = f"M{pts[0][0]} {pts[0][1]}"
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        mx = (x1 + x2) / 2
        d += f"C{n(mx)} {y1} {n(mx)} {y2} {x2} {y2}"
    b.append(f'<path d="{d}" stroke="{BLUE}" stroke-opacity=".5" stroke-width="2" stroke-dasharray="6 8">'
             f'<animate attributeName="stroke-dashoffset" values="28;0" dur="1.2s" repeatCount="indefinite"/></path>')
    for k, (x, y, date, role, comp, desc, col, idx) in enumerate(items):
        now = k == len(items) - 1
        pc = "#34D399" if now else col
        # pedestal: glow, side faces, top face, pulsing rim
        b.append(f'<ellipse cx="{x}" cy="{y + 10}" rx="{HW + 30}" ry="{HD + 16}" fill="url(#eg)" opacity="{.9 if now else .5}"/>')
        b.append(f'<path d="M{x - HW} {y}L{x} {y + HD}V{y + HD + TH}L{x - HW} {y + TH}z" fill="{pc}" fill-opacity=".22"/>'
                 f'<path d="M{x + HW} {y}L{x} {y + HD}V{y + HD + TH}L{x + HW} {y + TH}z" fill="{pc}" fill-opacity=".12"/>'
                 f'<path d="M{x - HW} {y}L{x} {y - HD}L{x + HW} {y}L{x} {y + HD}z" fill="#0E1A36" stroke="{pc}" stroke-width="1.6"/>')
        b.append(f'<path d="M{x - HW + 26} {y}L{x} {y - HD + 5.3}L{x + HW - 26} {y}L{x} {y + HD - 5.3}z" stroke="{pc}" stroke-opacity=".6">'
                 f'{anim("stroke-opacity", ["0.15", "0.9", "0.15"], 2.4, beg(k * .5))}</path>')
        b.append(f'<text x="{x}" y="{y + 5}" text-anchor="middle" font-family="{FONT}" font-size="15" font-weight="900" fill="{pc}" '
                 f'transform="translate({x} {y}) scale(1 .5) translate({-x} {-y})" letter-spacing="3">{idx}</text>')
        if now:
            b.append(f'<path d="M{x - 70} {y}L{x - 70} {y - 190}H{x + 70}V{y}z" fill="url(#beam)">{anim("opacity", ["0.5", "1", "0.5"], 2.2)}</path>')
            rnd = random.Random(5)
            for p in range(9):
                px = x + rnd.uniform(-60, 60)
                dur, bg = rnd.uniform(2, 3.4), rnd.uniform(0, 3)
                b.append(f'<circle cx="{n(px)}" r="{n(rnd.uniform(1.2, 2.4))}" fill="#34D399">'
                         f'<animate attributeName="cy" values="{y};{y - 170}" dur="{n(dur)}s" begin="{n(bg)}s" repeatCount="indefinite"/>'
                         f'<animate attributeName="opacity" values="0;1;0" dur="{n(dur)}s" begin="{n(bg)}s" repeatCount="indefinite"/></circle>')
        # floating card
        CW, CH = 248, 132
        cx0, cy0 = x - CW / 2, y - HD - 28 - CH
        dl = .2 + k * .25
        b.append(f'<g opacity="0"><animate attributeName="opacity" values="0;1" dur=".5s" begin="{dl:.2f}s" fill="freeze"/>'
                 f'<animateTransform attributeName="transform" type="translate" values="0 0;0 -5;0 0" dur="4s" begin="{k * .7:.1f}s" repeatCount="indefinite"/>'
                 f'<path d="M{x} {cy0 + CH}V{y - HD + 6}" stroke="{pc}" stroke-opacity=".5" stroke-dasharray="2 4"/>'
                 f'<rect x="{n(cx0)}" y="{n(cy0)}" width="{CW}" height="{CH}" rx="14" fill="url(#cardg)" stroke="{pc}" stroke-opacity=".6"/>'
                 f'<rect x="{n(cx0 + 18)}" y="{n(cy0)}" width="{CW - 36}" height="2.5" rx="1.2" fill="{pc}"/>'
                 f'<text x="{n(cx0 + 18)}" y="{n(cy0 + 27)}" font-family="{MONO}" font-size="10.5" fill="{pc}" letter-spacing="1.6">{date}</text>')
        if now:
            b.append(f'<rect x="{n(cx0 + CW - 66)}" y="{n(cy0 + 14)}" width="50" height="18" rx="9" fill="#34D399" fill-opacity=".15" stroke="#34D399" stroke-opacity=".7"/>'
                     f'<circle cx="{n(cx0 + CW - 55)}" cy="{n(cy0 + 23)}" r="3" fill="#34D399">{anim("opacity", ["1", "0.25", "1"], 1.2)}</circle>'
                     f'<text x="{n(cx0 + CW - 47)}" y="{n(cy0 + 27)}" font-family="{MONO}" font-size="9.5" font-weight="700" fill="#34D399" letter-spacing="1">NOW</text>')
        b.append(f'<text x="{n(cx0 + 18)}" y="{n(cy0 + 54)}" font-family="{FONT}" font-size="18" font-weight="800" fill="#fff">{comp}</text>'
                 f'<text x="{n(cx0 + 18)}" y="{n(cy0 + 74)}" font-family="{FONT}" font-size="13" font-weight="600" fill="{col}">{role}</text>'
                 f'<path d="M{n(cx0 + 18)} {n(cy0 + 86)}H{n(cx0 + CW - 18)}" stroke="#1E3566"/>')
        for i, l in enumerate(desc):
            b.append(f'<text x="{n(cx0 + 18)}" y="{n(cy0 + 104 + i * 17)}" font-family="{FONT}" font-size="12" fill="#A8B3CF">› {l}</text>')
        b.append('</g>')
    # comet climbing the career path, pausing at the top
    b.append(f'<circle r="14" fill="{CYAN}" opacity=".22"><animateMotion path="{d}" keyPoints="0;1;1" keyTimes="0;.75;1" calcMode="linear" dur="6s" repeatCount="indefinite"/></circle>'
             f'<circle r="5" fill="#fff"><animateMotion path="{d}" keyPoints="0;1;1" keyTimes="0;.75;1" calcMode="linear" dur="6s" repeatCount="indefinite"/></circle>')
    save("experience.svg", "".join(b), W, H)


# ---------------------------------------------------------------- ACHIEVEMENT
def achievement():
    """3D flipping silver medal with ribbon, laurels, light rays and confetti; unlock-style info panel."""
    W, H = 900, 260
    MX, MY, R, T = 165, 150, 58, 7      # medal centre, radius, thickness
    b = [f'''<defs>
<linearGradient id="sv" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#F8FAFC"/><stop offset=".45" stop-color="#A9B4C6"/><stop offset=".55" stop-color="#E2E8F0"/><stop offset="1" stop-color="#6B7790"/></linearGradient>
<linearGradient id="se" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#5B6680"/><stop offset=".5" stop-color="#9AA6BC"/><stop offset="1" stop-color="#46516A"/></linearGradient>
<linearGradient id="ab" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#E2E8F0" stop-opacity=".7"/><stop offset=".5" stop-color="#1B2B4F"/><stop offset="1" stop-color="{BLUE}"/></linearGradient>
<linearGradient id="shim" x1="0" y1="0" x2="1" y2="0" gradientUnits="objectBoundingBox"><stop offset="0" stop-color="#C7D2E3"/><stop offset=".42" stop-color="#C7D2E3"/><stop offset=".5" stop-color="#FFFFFF"/><stop offset=".58" stop-color="#C7D2E3"/><stop offset="1" stop-color="#C7D2E3"/>
<animateTransform attributeName="gradientTransform" type="translate" values="-1 0;1 0;1 0" keyTimes="0;.45;1" dur="4s" repeatCount="indefinite"/></linearGradient>
<linearGradient id="bar" x1="0" x2="1"><stop offset="0" stop-color="{BLUE}"/><stop offset="1" stop-color="{CYAN}"/></linearGradient>
<radialGradient id="ag" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{CYAN}" stop-opacity=".35"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></radialGradient>
<radialGradient id="ray" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#E2E8F0" stop-opacity=".22"/><stop offset="1" stop-color="#E2E8F0" stop-opacity="0"/></radialGradient>
<pattern id="adots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="11" cy="11" r="1" fill="#16264A"/></pattern>
<clipPath id="card"><rect x="1.5" y="1.5" width="{W - 3}" height="{H - 3}" rx="18"/></clipPath></defs>
<rect x="1.5" y="1.5" width="{W - 3}" height="{H - 3}" rx="18" fill="#070C1A"/>
<rect x="1.5" y="1.5" width="{W - 3}" height="{H - 3}" rx="18" fill="url(#adots)" opacity=".6"/>
<rect x="1.5" y="1.5" width="{W - 3}" height="{H - 3}" rx="18" stroke="url(#ab)" stroke-width="1.5"/>
<rect x="1.5" y="1.5" width="{W - 3}" height="{H - 3}" rx="18" stroke="{CYAN}" stroke-width="2.5" pathLength="1000" stroke-dasharray="90 910" stroke-linecap="round">
<animate attributeName="stroke-dashoffset" values="1000;0" dur="6s" repeatCount="indefinite"/></rect>''']
    b.append('<g clip-path="url(#card)">')
    # rotating light rays
    rays = "".join(f'<path d="M0 0L{n(230 * math.cos(math.radians(a - 6)))} {n(230 * math.sin(math.radians(a - 6)))}'
                   f'L{n(230 * math.cos(math.radians(a + 6)))} {n(230 * math.sin(math.radians(a + 6)))}z"/>' for a in range(0, 360, 30))
    b.append(f'<g transform="translate({MX} {MY})" fill="url(#ray)"><g>{rays}'
             f'<animateTransform attributeName="transform" type="rotate" values="0;360" dur="30s" repeatCount="indefinite"/></g></g>')
    b.append(f'<circle cx="{MX}" cy="{MY}" r="110" fill="url(#ag)"/>')
    # confetti
    rnd = random.Random(26)
    for i in range(22):
        x = rnd.uniform(20, 310)
        c = rnd.choice([CYAN, BLUE, "#FFFFFF", "#A9B4C6"])
        w, h = rnd.uniform(3, 6), rnd.uniform(6, 10)
        d, bg = rnd.uniform(4, 7), rnd.uniform(0, 6)
        sway = rnd.uniform(-25, 25)
        b.append(f'<rect x="{n(-w / 2)}" y="{n(-h / 2)}" width="{n(w)}" height="{n(h)}" rx="1" fill="{c}" opacity=".85">'
                 f'<animateMotion path="M{n(x)} -10q{n(sway)} 130 0 {H + 20}" dur="{n(d)}s" begin="{n(bg)}s" repeatCount="indefinite" rotate="auto"/>'
                 f'<animateTransform attributeName="transform" type="rotate" values="0;360" dur="{n(rnd.uniform(1, 2.5))}s" repeatCount="indefinite"/></rect>')
    b.append('</g>')
    # ribbon
    b.append(f'<path d="M{MX - 40} 8l26 0 22 {MY - R - 8}-22 6z" fill="{BLUE}"/><path d="M{MX + 40} 8l-26 0-22 {MY - R - 8} 22 6z" fill="#123A8C"/>'
             f'<path d="M{MX - 14} 8h28l-14 {MY - R - 6}z" fill="{CYAN}" opacity=".35"/>')
    # laurel wreath: two branches hugging the lower rim, leaves tangent to the arc
    rr = R + 17
    for side in (-1, 1):
        a0, a1 = math.radians(90 + side * 14), math.radians(90 + side * 140)
        b.append(f'<path d="M{n(MX + rr * math.cos(a0))} {n(MY + rr * math.sin(a0))}A{rr} {rr} 0 0 {1 if side > 0 else 0} '
                 f'{n(MX + rr * math.cos(a1))} {n(MY + rr * math.sin(a1))}" stroke="#94A3B8" stroke-width="1.6" stroke-linecap="round"/>')
        for k in range(7):
            phi = 90 + side * (22 + k * 19)          # degrees, y-down; starts near bottom, climbs the side
            for tilt, off in ((32, 4), (-32, -4)):
                f = math.radians(phi)
                lx, ly = MX + (rr + off) * math.cos(f), MY + (rr + off) * math.sin(f)
                rot = phi + 90 + side * tilt
                b.append(f'<ellipse cx="{n(lx)}" cy="{n(ly)}" rx="8.5" ry="3.4" transform="rotate({n(rot)} {n(lx)} {n(ly)})" '
                         f'fill="{"#E2E8F0" if off > 0 else "#94A3B8"}" opacity="0">'
                         f'<animate attributeName="opacity" values="0;.9" dur=".3s" begin="{n(.2 + k * .08)}s" fill="freeze"/></ellipse>')
    # 3D coin: thickness slices + face; flip keyframes from a real Y rotation
    N = 25
    ths = [i * 360 / (N - 1) for i in range(N)]
    flip = [t for t in ths]
    kt = ";".join(n(0.45 * i / (N - 1)) for i in range(N)) + ";1"

    def vals(f):
        return ";".join(f(math.radians(t)) for t in flip) + ";" + f(0)
    sl = 6
    for s in range(sl, 0, -1):
        fr = s / sl
        b.append(f'<g transform="translate({MX} {MY})"><g><circle r="{R}" fill="url(#se)"/>'
                 f'<animateTransform attributeName="transform" type="translate" values="{vals(lambda a: n(-math.sin(a) * T * fr) + " 0")}" keyTimes="{kt}" dur="7s" repeatCount="indefinite"/>'
                 f'<animateTransform attributeName="transform" type="scale" additive="sum" values="{vals(lambda a: "%.3f 1" % max(abs(math.cos(a)), .02))}" keyTimes="{kt}" dur="7s" repeatCount="indefinite"/></g></g>')
    b.append(f'<g transform="translate({MX} {MY})"><g>'
             f'<animateTransform attributeName="transform" type="scale" values="{vals(lambda a: "%.3f 1" % max(abs(math.cos(a)), .02))}" keyTimes="{kt}" dur="7s" repeatCount="indefinite"/>'
             f'<circle r="{R}" fill="url(#sv)"/><circle r="{R - 10}" stroke="#fff" stroke-opacity=".6" stroke-dasharray="2 3"/>'
             f'<circle r="{R - 4}" stroke="#6B7790" stroke-opacity=".5"/>'
             f'<text y="20" text-anchor="middle" font-family="{FONT}" font-size="60" font-weight="800" fill="#334155">2</text>'
             f'<text y="38" text-anchor="middle" font-family="{MONO}" font-size="8.5" fill="#334155" letter-spacing="2">SIH 2026</text>'
             f'<ellipse cx="-22" cy="-30" rx="18" ry="8" fill="#fff" opacity=".45" transform="rotate(-30 -22 -30)"/></g></g>')
    # sparkles
    for (x, y, s, d) in [(62, 70, 7, 0), (262, 64, 9, .7), (270, 200, 6, 1.4), (58, 210, 8, 2.1), (230, 238, 5, 1)]:
        b.append(f'<path d="M{x} {y - s}Q{x} {y} {x + s} {y}Q{x} {y} {x} {y + s}Q{x} {y} {x - s} {y}Q{x} {y} {x} {y - s}z" fill="#E2E8F0">'
                 f'{anim("opacity", ["0", "1", "0"], 2.4, beg(d))}</path>')
    # info panel
    X = 340
    b.append(f'<path d="M{X} 40l7-12h12l7 12-13 9z" fill="{CYAN}" opacity=".9"/>'
             f'<text x="{X + 30}" y="45" font-family="{MONO}" font-size="12" fill="{CYAN}" letter-spacing="3">ACHIEVEMENT UNLOCKED</text>')
    b.append(f'<rect x="{X + 230}" y="35" width="150" height="8" rx="4" fill="#0F1B36" stroke="#1B2B4F"/>'
             f'<rect x="{X + 230}" y="35" width="0" height="8" rx="4" fill="url(#bar)"><animate attributeName="width" values="0;150" dur="1.6s" begin=".3s" fill="freeze"/></rect>'
             f'<text x="{X + 388}" y="44" font-family="{MONO}" font-size="10" fill="#fff" opacity="0">100%<animate attributeName="opacity" values="0;1" dur=".3s" begin="1.9s" fill="freeze"/></text>')
    b.append(f'<text x="{X}" y="98" font-family="{FONT}" font-size="42" font-weight="800" fill="url(#shim)">1st Runner-Up</text>')
    b.append(f'<text x="{X}" y="128" font-family="{FONT}" font-size="17" font-weight="600" fill="{CYAN}">Smart India Hackathon · Internal 2026</text>')
    b.append(f'<text x="{X}" y="152" font-family="{FONT}" font-size="14" fill="#A8B3CF">AI Smart Logistics &amp; Accessibility Intelligence · NER</text>')
    tiles = [("RANK", "#2", "#E2E8F0"), ("PROBLEM ID", "SIH26002", CYAN), ("PROTOTYPE", "LIVE", "#34D399")]
    tx = X
    for i, (lab, val, col) in enumerate(tiles):
        tw = 160
        b.append(f'<g opacity="0"><animate attributeName="opacity" values="0;1" dur=".4s" begin="{n(.6 + i * .2)}s" fill="freeze"/>'
                 f'<rect x="{tx}" y="172" width="{tw}" height="56" rx="12" fill="#0C1730" stroke="#1E3566"/>'
                 f'<rect x="{tx}" y="172" width="3" height="56" rx="1.5" fill="{col}"/>'
                 f'<text x="{tx + 16}" y="193" font-family="{MONO}" font-size="9.5" fill="#7C8AA8" letter-spacing="2">{lab}</text>'
                 f'<text x="{tx + 16}" y="216" font-family="{FONT}" font-size="18" font-weight="800" fill="{col}">{val}</text>')
        if lab == "PROTOTYPE":
            b.append(f'<circle cx="{tx + 70}" cy="210" r="4" fill="#34D399">{anim("opacity", ["1", "0.2", "1"], 1.4)}</circle>'
                     f'<circle cx="{tx + 70}" cy="210" r="4" stroke="#34D399">{anim("r", ["4", "10"], 1.4)}{anim("stroke-opacity", ["0.8", "0"], 1.4)}</circle>')
        b.append('</g>')
        tx += tw + 12
    save("achievement.svg", "".join(b), W, H)


# ---------------------------------------------------------------- DIRECTION: NEURAL ROADMAP
def direction():
    """A neural network whose layers are the learning path; signals flow toward Production AI."""
    W, H = 900, 300
    names = ["MACHINE LEARNING", "DEEP LEARNING", "NLP + LLMS", "GENERATIVE AI", "PRODUCTION AI"]
    counts = [4, 5, 5, 4, 1]
    cols = ["#1A55C4", "#247BFF", "#4FA3FF", "#7DD3FC", "#FFFFFF"]
    xs = [110, 280, 450, 620, 790]
    cy = 128
    nodes = [[(x, cy + (k - (c - 1) / 2) * 44) for k in range(c)] for x, c in zip(xs, counts)]
    b = [f'''<defs><radialGradient id="ng" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{CYAN}" stop-opacity=".55"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></radialGradient>
<radialGradient id="pk" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#fff"/><stop offset=".4" stop-color="{CYAN}"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></radialGradient>
<pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="11" cy="11" r="1" fill="#1B2B4F"/></pattern></defs>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="#070C1A" stroke="#1B2B4F"/>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="url(#dots)"/>
<circle cx="{xs[-1]}" cy="{cy}" r="120" fill="url(#ng)"/>''']
    # static weights
    for L in range(4):
        for (x1, y1) in nodes[L]:
            for (x2, y2) in nodes[L + 1]:
                b.append(f'<path d="M{x1} {n(y1)}L{x2} {n(y2)}" stroke="#1E3566" stroke-opacity=".7"/>')
    # active signal paths
    rnd = random.Random(7)
    for p in range(12):
        pts = [rnd.choice(col) for col in nodes]
        d = "M" + "L".join(f"{x} {n(y)}" for x, y in pts)
        dur, b0 = rnd.uniform(3, 4.5), rnd.uniform(0, 4)
        b.append(f'<path d="{d}" stroke="{CYAN}" stroke-opacity=".28" stroke-width="1.4" stroke-dasharray="6 12">'
                 f'<animate attributeName="stroke-dashoffset" values="36;0" dur="1.2s" repeatCount="indefinite"/></path>')
        b.append(f'<circle r="9" fill="url(#pk)"><animateMotion dur="{n(dur)}s" begin="{n(b0)}s" repeatCount="indefinite" path="{d}"/></circle>')
    # neurons
    for L, layer in enumerate(nodes[:-1]):
        for k, (x, y) in enumerate(layer):
            d0 = (L * 0.45 + k * 0.17) % 2.4
            b.append(f'<circle cx="{x}" cy="{n(y)}" r="9" stroke="{cols[L]}" stroke-opacity=".6" fill="none">'
                     f'{anim("r", ["9", "20"], 2.4, beg(d0))}{anim("stroke-opacity", ["0.7", "0"], 2.4, beg(d0))}</circle>'
                     f'<circle cx="{x}" cy="{n(y)}" r="9" fill="#0B1530" stroke="{cols[L]}" stroke-width="2"/>'
                     f'<circle cx="{x}" cy="{n(y)}" r="3.5" fill="{cols[L]}">{anim("opacity", ["0.4", "1", "0.4"], 2.4, beg(d0))}</circle>')
    # output neuron
    X, Y = xs[-1], cy
    b.append(f'<circle cx="{X}" cy="{Y}" r="38" stroke="{CYAN}" stroke-opacity=".6" stroke-width="1.5" stroke-dasharray="14 8" fill="none">'
             f'<animateTransform attributeName="transform" type="rotate" values="0 {X} {Y};360 {X} {Y}" dur="12s" repeatCount="indefinite"/></circle>'
             f'<circle cx="{X}" cy="{Y}" r="26" fill="#0B1530" stroke="#fff" stroke-width="2.5"/>'
             f'<circle cx="{X}" cy="{Y}" r="14" fill="url(#pk)">{anim("r", ["11", "17", "11"], 2)}</circle>')
    # layer labels
    for L, (x, name) in enumerate(zip(xs, names)):
        last = L == 4
        b.append(f'<text x="{x}" y="{H - 38}" text-anchor="middle" font-family="{MONO}" font-size="10" fill="{cols[L] if not last else CYAN}" letter-spacing="2">0{L + 1}</text>'
                 f'<text x="{x}" y="{H - 20}" text-anchor="middle" font-family="{FONT}" font-size="13" font-weight="700" fill="#fff" letter-spacing="1">{name}</text>')
    b.append(f'<path d="M{xs[0]} {H - 58}H{xs[-1]}" stroke="url(#lineg)" stroke-width="2"/>')
    b.append(f'<circle r="4" fill="#fff"><animateMotion dur="5s" repeatCount="indefinite" path="M{xs[0]} {H - 58}H{xs[-1]}"/></circle>')
    b.insert(1, f'<defs><linearGradient id="lineg" x1="0" x2="1"><stop offset="0" stop-color="{BLUE}" stop-opacity=".2"/><stop offset="1" stop-color="{CYAN}"/></linearGradient></defs>')
    save("direction.svg", "".join(b), W, H)


hero()
divider()
card("project-cancer.svg", 3, "HistoLens",
     "Reads a biopsy slide in the browser: benign or malignant, tumour type, and a heat map.",
     [("94.9%", "NEW-PATIENT ACC."), ("8", "TUMOUR TYPES"), ("IN-BROWSER", "ONNX / WASM"), ("HEAT MAP", "MODEL EVIDENCE")],
     ["ASK FIRST", "GUARD CHECK", "5 CROPS", "CNN READ", "HEAT MAP"],
     [("PyTorch", "pytorch"), ("Python", "python"), ("FastAPI", "fastapi"), ("React", "react"), ("TypeScript", "typescript")],
     "#FF6B9D", dna_visual(), "BIOPSY SLIDE READER", cancer_overlay(), live=True)
card("project-stock.svg", 5, "CandleCast",
     "Candlestick charts, a screener and a calibrated 60-day price range for 3,670 US stocks.",
     [("3,670", "US COMPANIES"), ("60-DAY", "PRICE RANGE"), ("88 / 100", "RANGE HELD"), ("LSTM+TF", "ENSEMBLE")],
     ["PRICES 2010+", "INDICATORS", "LSTM + TRANSFORMER", "SCREENER", "REACT UI"],
     [("TensorFlow", "tensorflow"), ("Keras", "keras"), ("FastAPI", "fastapi"), ("React", "react"), ("TypeScript", "typescript")],
     BLUE, stock_visual(), "60-DAY PRICE RANGE", stock_overlay(), live=True)
card("project-leadgen.svg", 6, "AI Lead Generation Agent",
     "Finds high-intent buyers on the web, scores them with Gemini and saves leads to Sheets.",
     [("0–100", "INTENT SCORE"), ("≥ 40", "LEAD THRESHOLD"), ("3", "REDDIT · QUORA · HN"), ("FREE", "TIER STACK")],
     ["ICP QUERY", "TAVILY SEARCH", "GEMINI SCORE", "DEDUPE ≥ 40", "SHEETS / CSV"],
     [("Python", "python"), ("Gemini", "googlegemini"), ("Tavily", "search"), ("Google Sheets", "googlesheets"), ("Streamlit", "streamlit")],
     "#34D399", funnel_visual(), "AI SALES AGENT", leadgen_overlay())
card("project-movie.svg", 4, "PickShelf",
     "Name a film and get five more, each with the reasons and where to watch it in India.",
     [("40,720", "FILMS, 1874 TO 2026"), ("5", "KINDS OF CLUE"), ("82%", "OF A SERIES FOUND"), ("LIVE", "WHERE TO WATCH")],
     ["TMDB API", "TF-IDF", "RANKING", "JSON API", "REACT UI"],
     [("Python", "python"), ("Scikit-learn", "scikitlearn"), ("FastAPI", "fastapi"), ("React", "react"), ("TypeScript", "typescript")],
     "#8B5CF6", movie_visual(), "CONTENT-BASED RECS", movie_overlay(), live=True)
card("project-skillforge.svg", 1, "SAM SkillForge",
     "A curated vault of 9,994 AI-agent skills, linked into every agent with zero-duplicate junctions.",
     [("9,994", "UNIQUE SKILLS"), ("12", "DOMAINS"), ("0 BYTES", "PER AGENT"), ("40+", "AGENTS LINKED")],
     ["12 DOMAINS", "32 SUBCATS", "mklink /J", "0 DUPLICATES", "CATALOG.JSON"],
     [("Python", "python"), ("GitHub", "github"), ("TypeScript", "typescript"), ("React", "react"), ("Vite", "vite")],
     BLUE, dna_visual(), "AGENT SKILL VAULT", "", live=False)
card("project-toolforge.svg", 2, "sam-toolforge",
     "74 hand-picked open-source engines behind the skills: 3D, video, game, MCP and self-hosted apps.",
     [("74", "CURATED TOOLS"), ("11", "DOMAINS"), ("3D · VIDEO", "GAME · MCP"), ("OPEN", "SOURCE")],
     ["3D ENGINES", "VIDEO / AUDIO", "GAME BACKENDS", "MCP SERVERS", "SELF-HOSTED"],
     [("Three.js", "threedotjs"), ("React", "react"), ("TypeScript", "typescript"), ("Vite", "vite"), ("Python", "python")],
     "#34D399", funnel_visual(), "OPEN-SOURCE ENGINES", "", live=False)
about()
skills()
section_headers()
timeline()
achievement()
direction()
