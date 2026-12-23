"""Generates the animated glass-chip badge strips and the live-prototype button.

Brand logos come from Simple Icons (CC0) cached in scripts/icons/; the rest are drawn glyphs.
usage: python scripts/badges.py assets
"""
import os
import re
import sys

OUT = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = "'Segoe UI',Ubuntu,'Helvetica Neue',Arial,sans-serif"
CYAN, BLUE = "#7DD3FC", "#247BFF"

GLYPHS = {  # 24x24 stroke glyphs for things without a brand logo
    "n8n": '<circle cx="2.6" cy="12" r="1.9"/><circle cx="8.8" cy="12" r="1.9"/><circle cx="21" cy="7.6" r="1.9"/><circle cx="18.6" cy="16.4" r="1.9"/>'
           '<path d="M4.5 12h2.4M10.7 12H12.6c1 0 1.4-.8 1.6-1.9.2-1.2.7-2.5 2.1-2.5h2.8M12.6 12c1 0 1.4.8 1.6 1.9.2 1.2.7 2.5 2.1 2.5h.4"/>',
    "ai": '<circle cx="5" cy="6" r="2.4"/><circle cx="5" cy="18" r="2.4"/><circle cx="19" cy="12" r="2.6"/><circle cx="12" cy="12" r="2"/>'
          '<path d="M7 7l3.4 3.6M7 17l3.4-3.6M14 12h2.4"/>',
    "data": '<ellipse cx="12" cy="5.5" rx="8" ry="3"/><path d="M4 5.5v13c0 1.7 3.6 3 8 3s8-1.3 8-3v-13M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/>',
    "nlp": '<path d="M4 5h16v10H10l-5 4v-4H4z"/><path d="M8 9h8M8 12h5"/>',
    "cv": '<path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3.2"/>',
    "gen": '<path d="M12 2l2.2 6.3L20.5 10l-6.3 2.2L12 18.5l-2.2-6.3L3.5 10l6.3-1.7z"/><path d="M19 16l.9 2.1 2.1.9-2.1.9L19 22l-.9-2.1L16 19l2.1-.9z"/>',
    "agent": '<rect x="4" y="7" width="16" height="12" rx="3"/><path d="M12 7V3.5M9 12.5v1.5M15 12.5v1.5"/><circle cx="12" cy="3" r="1"/>',
    "auto": '<path d="M13 2L4 14h7l-1 8 9-12h-7z"/>',
    "boost": '<path d="M4 20V14M10 20V9M16 20V4M2 21h20"/><path d="M15 4h4v4" />',
    "tree": '<path d="M12 3v18M12 8l-6 5M12 8l6 5M6 13v5M18 13v5"/><circle cx="12" cy="3" r="1.6"/>',
}


def icon(name, x, y, size=17, color=CYAN):
    s = size / 24
    p = os.path.join(HERE, "icons", f"{name}.svg")
    if os.path.exists(p):
        d = re.search(r'<path d="([^"]+)"', open(p, encoding="utf-8").read()).group(1)
        return f'<path transform="translate({x} {y}) scale({s:.3f})" d="{d}" fill="{color}"/>'
    return (f'<g transform="translate({x} {y}) scale({s:.3f})" stroke="{color}" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round" fill="none">{GLYPHS[name]}</g>')


def text_w(t, size=12.5, ls=1.6):
    return sum(9.2 if c in "MW" else 4.2 if c in "IJ1 ./-" else 8.3 for c in t.upper()) * size / 12.5 + ls * len(t)


def strip(fname, items, max_w=880, accent=BLUE):
    H, GAP, PAD = 40, 10, 6
    chips = []
    for label, ic in items:
        chips.append((label, ic, 16 + 17 + 9 + text_w(label) + 16))
    rows, row, w = [], [], 0
    for c in chips:
        if row and w + GAP + c[2] > max_w:
            rows.append(row)
            row, w = [], 0
        w += (GAP if row else 0) + c[2]
        row.append(c)
    rows.append(row)
    W = max(sum(c[2] for c in r) + GAP * (len(r) - 1) for r in rows) + 2 * PAD
    Ht = len(rows) * H + (len(rows) - 1) * GAP + 2 * PAD
    b = [f'''<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#13244A"/><stop offset="1" stop-color="#0A1226"/></linearGradient>
<linearGradient id="bd" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{CYAN}" stop-opacity=".9"/><stop offset=".5" stop-color="{accent}" stop-opacity=".35"/><stop offset="1" stop-color="{CYAN}" stop-opacity=".7"/></linearGradient>
<linearGradient id="sh" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".22"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>''']
    k = 0
    for ri, r in enumerate(rows):
        rw = sum(c[2] for c in r) + GAP * (len(r) - 1)
        x = (W - rw) / 2
        y = PAD + ri * (H + GAP)
        for label, ic, cw in r:
            delay = k * 0.08
            sweep = 2.5 + (k % 5) * 0.7
            b.append(f'<g opacity="0" transform="translate({x:.1f} {y})">'
                     f'<animate attributeName="opacity" values="0;1" begin="{delay:.2f}s" dur=".45s" fill="freeze"/>'
                     f'<animateTransform attributeName="transform" type="translate" values="{x:.1f} {y + 8};{x:.1f} {y}" begin="{delay:.2f}s" dur=".45s" fill="freeze"/>'
                     f'<clipPath id="c{k}"><rect width="{cw:.1f}" height="{H}" rx="{H / 2}"/></clipPath>'
                     f'<rect x=".6" y=".6" width="{cw - 1.2:.1f}" height="{H - 1.2}" rx="{H / 2 - .6}" fill="url(#g)" stroke="url(#bd)" stroke-width="1.2"/>'
                     f'<rect x="10" y="1.5" width="{cw - 20:.1f}" height="1" fill="#fff" fill-opacity=".18"/>'
                     f'{icon(ic, 16, (H - 17) / 2)}'
                     f'<text x="{16 + 17 + 9}" y="{H / 2 + 4.5}" font-family="{FONT}" font-size="12.5" font-weight="700" fill="#EAF2FF" letter-spacing="1.6">{label.upper()}</text>'
                     f'<g clip-path="url(#c{k})"><rect x="-60" y="0" width="50" height="{H}" fill="url(#sh)" transform="skewX(-20)">'
                     f'<animate attributeName="x" values="-60;{cw + 60:.0f};{cw + 60:.0f}" keyTimes="0;.35;1" dur="{sweep:.1f}s" begin="{1 + delay:.2f}s" repeatCount="indefinite"/></rect></g></g>')
            x += cw + GAP
            k += 1
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{Ht}" viewBox="0 0 {W:.0f} {Ht}" fill="none">{"".join(b)}</svg>'
    open(os.path.join(OUT, fname), "w", encoding="utf-8").write(svg)
    print(fname, f"{W:.0f}x{Ht}", len(rows), "rows")


def prototype_button():
    W, H = 400, 72
    bx, by, bw, bh = 10, 10, W - 20, H - 20
    body = f'''<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="0" spreadMethod="reflect"><stop offset="0" stop-color="{BLUE}"/><stop offset=".5" stop-color="#4FA3FF"/><stop offset="1" stop-color="{BLUE}"/>
<animateTransform attributeName="gradientTransform" type="translate" values="-1 0;1 0" dur="4s" repeatCount="indefinite"/></linearGradient>
<linearGradient id="sh" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".45"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<filter id="gl" x="-20%" y="-60%" width="140%" height="220%"><feGaussianBlur stdDeviation="6"/></filter>
<clipPath id="cp"><rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="{bh / 2}"/></clipPath></defs>
<rect x="{bx + 10}" y="{by + 6}" width="{bw - 20}" height="{bh - 4}" rx="{bh / 2}" fill="{BLUE}" filter="url(#gl)">
<animate attributeName="opacity" values=".35;.8;.35" dur="2.6s" repeatCount="indefinite"/></rect>
<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="{bh / 2}" fill="url(#bg)" stroke="{CYAN}" stroke-width="1.2"/>
<rect x="{bx + 18}" y="{by + 2}" width="{bw - 36}" height="1.2" fill="#fff" fill-opacity=".45"/>
<g clip-path="url(#cp)"><rect x="-80" y="0" width="70" height="{H}" fill="url(#sh)" transform="skewX(-20)">
<animate attributeName="x" values="-80;{W + 80};{W + 80}" keyTimes="0;.4;1" dur="3.5s" repeatCount="indefinite"/></rect></g>
<circle cx="{bx + 30}" cy="{H / 2}" r="5" fill="#22C55E"/><circle cx="{bx + 30}" cy="{H / 2}" r="5" fill="none" stroke="#22C55E" stroke-width="2">
<animate attributeName="r" values="5;12" dur="1.6s" repeatCount="indefinite"/><animate attributeName="opacity" values="1;0" dur="1.6s" repeatCount="indefinite"/></circle>
{icon("vercel", bx + 48, H / 2 - 8, 16, "#fff")}
<text x="{bx + 74}" y="{H / 2 + 5}" font-family="{FONT}" font-size="15" font-weight="800" fill="#fff" letter-spacing="2">VIEW LIVE PROTOTYPE</text>
<g><animateTransform attributeName="transform" type="translate" values="0 0;6 0;0 0" dur="1.2s" repeatCount="indefinite"/>
<path d="M{bx + bw - 44} {H / 2}h18M{bx + bw - 33} {H / 2 - 7}l7 7-7 7" stroke="#fff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></g>'''
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" fill="none">{body}</svg>'
    open(os.path.join(OUT, "btn-prototype.svg"), "w", encoding="utf-8").write(svg)
    print("btn-prototype.svg")


def connect_button(fname, label, ic, sub, accent):
    W, H = 250, 70
    body = f'''<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#13244A"/><stop offset="1" stop-color="#0A1226"/></linearGradient>
<linearGradient id="bd" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{accent}"/><stop offset=".5" stop-color="#1B2B4F"/><stop offset="1" stop-color="{CYAN}"/></linearGradient>
<linearGradient id="sh" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".2"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<radialGradient id="ig" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{accent}" stop-opacity=".55"/><stop offset="1" stop-color="{accent}" stop-opacity="0"/></radialGradient>
<clipPath id="cp"><rect x="5" y="5" width="{W - 10}" height="{H - 10}" rx="16"/></clipPath></defs>
<rect x="5.6" y="5.6" width="{W - 11.2}" height="{H - 11.2}" rx="15.4" fill="url(#g)" stroke="url(#bd)" stroke-width="1.4"/>
<circle cx="38" cy="{H / 2}" r="24" fill="url(#ig)"><animate attributeName="r" values="18;26;18" dur="2.8s" repeatCount="indefinite"/></circle>
<circle cx="38" cy="{H / 2}" r="16" fill="#0B1530" stroke="{accent}" stroke-width="1.4"/>
{icon(ic, 29, H / 2 - 9, 18, "#fff")}
<text x="66" y="{H / 2 - 2}" font-family="{FONT}" font-size="15" font-weight="800" fill="#fff" letter-spacing="2">{label}</text>
<text x="66" y="{H / 2 + 15}" font-family="{FONT}" font-size="11" fill="#8EA3CC">{sub}</text>
<g><animateTransform attributeName="transform" type="translate" values="0 0;4 0;0 0" dur="1.4s" repeatCount="indefinite"/>
<path d="M{W - 36} {H / 2}h12M{W - 29} {H / 2 - 5}l5 5-5 5" stroke="{CYAN}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></g>
<g clip-path="url(#cp)"><rect x="-70" y="0" width="60" height="{H}" fill="url(#sh)" transform="skewX(-20)">
<animate attributeName="x" values="-70;{W + 70};{W + 70}" keyTimes="0;.4;1" dur="4s" repeatCount="indefinite"/></rect></g>'''
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" fill="none">{body}</svg>'
    open(os.path.join(OUT, fname), "w", encoding="utf-8").write(svg)
    print(fname)


def footer():
    import math, random
    rnd = random.Random(9)
    W, H = 900, 230

    def wave(amp, length, phase, base):
        pts = [f"{x} {base + amp * math.sin(2 * math.pi * x / length + phase):.1f}" for x in range(0, W + 1, 20)]
        return f"M0 {H}L" + "L".join(pts) + f"L{W} {H}Z"

    b = [f'''<defs><linearGradient id="w1" x1="0" x2="1"><stop offset="0" stop-color="#0A1226"/><stop offset="1" stop-color="{BLUE}"/></linearGradient>
<linearGradient id="w2" x1="0" x2="1"><stop offset="0" stop-color="{BLUE}" stop-opacity=".35"/><stop offset="1" stop-color="#0A1226" stop-opacity=".2"/></linearGradient>
<linearGradient id="tx" x1="0" x2="1"><stop offset="0" stop-color="#fff"/><stop offset=".5" stop-color="{CYAN}"/><stop offset="1" stop-color="{BLUE}"/></linearGradient>
<linearGradient id="shn" x1="0" y1="0" x2="120" y2="0" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".9"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
<animateTransform attributeName="gradientTransform" type="translate" values="100 0;800 0;800 0" keyTimes="0;.5;1" dur="5s" repeatCount="indefinite"/></linearGradient>
<clipPath id="fc"><rect width="{W}" height="{H}" rx="20"/></clipPath></defs>
<g clip-path="url(#fc)">''']
    for _ in range(26):
        x, r, d = rnd.uniform(20, W - 20), rnd.choice([1, 1.4, 2]), rnd.uniform(4, 9)
        b.append(f'<circle cx="{x:.0f}" cy="{H}" r="{r}" fill="{CYAN}"><animate attributeName="cy" values="{H};40" dur="{d:.1f}s" begin="{rnd.uniform(0, 6):.1f}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="opacity" values="0;.8;0" dur="{d:.1f}s" begin="{rnd.uniform(0, 6):.1f}s" repeatCount="indefinite"/></circle>')
    for amp, length, base, fill, dur in [(12, 450, 178, "url(#w2)", 7), (9, 600, 190, "url(#w1)", 9)]:
        frames = [wave(amp, length, 2 * math.pi * k / 6, base) for k in range(7)]
        b.append(f'<path d="{frames[0]}" fill="{fill}"><animate attributeName="d" values="{";".join(frames)}" dur="{dur}s" repeatCount="indefinite"/></path>')
    t = "BUILD · EVALUATE · DEPLOY"
    for i in range(6, 0, -1):
        b.append(f'<text x="{W / 2 + i * 0.7:.1f}" y="{98 + i * 0.8:.1f}" text-anchor="middle" font-family="{FONT}" font-size="40" font-weight="800" letter-spacing="4" fill="#0E2C70" fill-opacity="{0.4 + 0.08 * (6 - i):.2f}">{t}</text>')
    b.append(f'<text x="{W / 2}" y="98" text-anchor="middle" font-family="{FONT}" font-size="40" font-weight="800" letter-spacing="4" fill="url(#tx)">{t}</text>')
    b.append(f'<text x="{W / 2}" y="98" text-anchor="middle" font-family="{FONT}" font-size="40" font-weight="800" letter-spacing="4" fill="url(#shn)" opacity=".5">{t}</text>')
    b.append(f'<text x="{W / 2}" y="132" text-anchor="middle" font-family="{FONT}" font-size="15" fill="#A8B3CF" letter-spacing="1">Turning data into intelligent solutions</text>')
    b.append("</g>")
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" fill="none">{"".join(b)}</svg>'
    open(os.path.join(OUT, "footer.svg"), "w", encoding="utf-8").write(svg)
    print("footer.svg")


def demo_button():
    W, H = 220, 46
    b = [f'''<defs><linearGradient id="dg" x1="0" y1="0" x2="1" y2="0" spreadMethod="reflect"><stop offset="0" stop-color="#0E3B2E"/><stop offset=".5" stop-color="#0F5132"/><stop offset="1" stop-color="#0E3B2E"/>
<animateTransform attributeName="gradientTransform" type="translate" values="0 0;1 0" dur="3s" repeatCount="indefinite"/></linearGradient></defs>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="{H / 2 - 1}" fill="url(#dg)" stroke="#34D399" stroke-opacity=".8"/>
<circle cx="26" cy="{H / 2}" r="5" fill="#34D399"><animate attributeName="opacity" values="1;.3;1" dur="1.4s" repeatCount="indefinite"/></circle>
<circle cx="26" cy="{H / 2}" r="5" stroke="#34D399"><animate attributeName="r" values="5;12" dur="1.4s" repeatCount="indefinite"/><animate attributeName="stroke-opacity" values=".8;0" dur="1.4s" repeatCount="indefinite"/></circle>
<text x="44" y="{H / 2 + 5}" font-family="{FONT}" font-size="14" font-weight="800" fill="#ECFDF5" letter-spacing="2.5">TRY LIVE DEMO</text>
<path d="M188 {H / 2 - 6}l7 6-7 6" stroke="#34D399" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><animateTransform attributeName="transform" type="translate" values="0 0;5 0;0 0" dur="1.4s" repeatCount="indefinite"/></path>''']
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" fill="none">{"".join(b)}</svg>'
    open(os.path.join(OUT, "btn-demo.svg"), "w", encoding="utf-8").write(svg)
    print("btn-demo.svg")


strip("badges-hero.svg", [("Python", "python"), ("SQL", "mysql"), ("AI / ML", "ai"), ("Data Science", "data"),
                          ("Deep Learning", "tensorflow")])
strip("badges-stack.svg", [("Scikit-learn", "scikitlearn"), ("XGBoost", "boost"), ("LightGBM", "tree"), ("Keras", "keras"),
                           ("Pandas", "pandas"), ("NumPy", "numpy"), ("Jupyter", "jupyter"), ("Streamlit", "streamlit"),
                           ("NLP", "nlp"), ("Computer Vision", "cv"), ("GenAI / LLMs", "gen"), ("AI Agents", "agent"), ("n8n", "n8n"),
                           ("Automation", "auto")])
prototype_button()
demo_button()
connect_button("btn-linkedin.svg", "LINKEDIN", "linkedin", "Let's connect professionally", "#0A66C2")
connect_button("btn-github.svg", "GITHUB", "github", "Explore my repositories", BLUE)
connect_button("btn-email.svg", "EMAIL", "gmail", "Drop me a message", CYAN)
footer()
