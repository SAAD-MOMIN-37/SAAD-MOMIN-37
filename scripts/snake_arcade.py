"""Wraps the Platane/snk snake SVG in an arcade-cabinet game screen.

Adds a HUD with a live SCORE / FOOD counter synced to every cell the snake eats,
a blinking PRESS START screen before the first bite, a GRID CLEARED screen after
the last one, CRT scanlines and a glowing frame.

usage: python scripts/snake_arcade.py <snake.svg> <out.svg> [player]
"""
import re
import sys

src, out = sys.argv[1], sys.argv[2]
player = sys.argv[3] if len(sys.argv) > 3 else "PLAYER"
raw = open(src, encoding="utf-8").read()

m = re.match(r'\s*<svg([^>]*)>(.*)</svg>\s*$', raw, re.S)
attrs, inner = m.group(1), m.group(2)
vb = re.search(r'viewBox="([^"]+)"', attrs).group(1)
_, _, vw, vh = (float(v) for v in vb.split())
dur = int(re.search(r'animation:none (\d+)ms', inner).group(1))

# time (percent of loop) + level of every eaten cell
bites = sorted(
    (float(p), int(lv))
    for p, lv in re.findall(r'@keyframes c[0-9a-z]+\{([\d.]+)%\{fill:var\(--c(\d)\)', inner)
)
total_food = len(bites)
hi_score = sum(lv * 10 for _, lv in bites)

MONO = "'JetBrains Mono','Fira Code',Consolas,'Courier New',monospace"
CYAN, BLUE = "#7DD3FC", "#247BFF"
SW = vw  # snake area width
W = SW + 40
SY = 58  # snake screen top
H = SY + vh + 62


def win(a, b):
    """CSS keyframes body: opacity 1 only inside [a%, b%)."""
    e = 0.001
    parts = ["0%{opacity:0}"]
    if a > 0:
        parts.append(f"{a - e:.3f}%{{opacity:0}}")
    parts.append(f"{a:.3f}%{{opacity:1}}")
    if b < 100:
        parts.append(f"{b - e:.3f}%{{opacity:1}}{b:.3f}%{{opacity:0}}100%{{opacity:0}}")
    else:
        parts.append("100%{opacity:1}")
    if a == 0:
        parts.pop(0)
        parts.insert(0, "0%{opacity:1}")
    return "".join(parts)


css = [f".ar-t{{font-family:{MONO};}}",
       f".ar-s{{opacity:0;animation:none {dur}ms linear infinite}}",
       "@keyframes ar-blink{0%,49%{opacity:1}50%,100%{opacity:0}}",
       ".ar-blink{animation:ar-blink 1.1s steps(1) infinite}",
       "@keyframes ar-scan{0%{transform:translateY(0)}100%{transform:translateY(" + str(int(vh + 10)) + "px)}}",
       ".ar-scan{animation:ar-scan 3.5s linear infinite}",
       "@keyframes ar-pulse{0%,100%{opacity:.55}50%{opacity:1}}",
       ".ar-pulse{animation:ar-pulse 1.4s ease-in-out infinite}"]

# score states: before first bite, after each bite
times = [0.0] + [t for t, _ in bites] + [100.0]
score_nodes = []
score = 0
for i in range(len(times) - 1):
    if i > 0:
        score += bites[i - 1][1] * 10
    a, b = times[i], times[i + 1]
    if b <= a:
        continue
    css.append(f"@keyframes ar-k{i}{{{win(a, b)}}}.ar-k{i}{{animation-name:ar-k{i}}}")
    score_nodes.append(
        f'<text class="ar-t ar-s ar-k{i}" x="{W - 24}" y="35" text-anchor="end" font-size="14" fill="#fff">'
        f'<tspan fill="#8EA3CC">FOOD </tspan>{i:02d}/{total_food:02d}'
        f'<tspan fill="#8EA3CC">   SCORE </tspan><tspan fill="{CYAN}" font-weight="700">{score:05d}</tspan></text>')

first = bites[0][0] if bites else 0
last = bites[-1][0] if bites else 0
css.append(f"@keyframes ar-start{{{win(0, max(first, 0.5))}}}.ar-start{{animation-name:ar-start}}")
css.append(f"@keyframes ar-clear{{{win(min(last + 0.5, 99), 100)}}}.ar-clear{{animation-name:ar-clear}}")

cx, cy = W / 2, SY + vh / 2
body = f'''<defs>
<linearGradient id="ar-bd" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{BLUE}"/><stop offset=".5" stop-color="#1B2B4F"/><stop offset="1" stop-color="{CYAN}"/></linearGradient>
<pattern id="ar-lines" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#fff" fill-opacity=".035"/></pattern>
<linearGradient id="ar-sb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{CYAN}" stop-opacity="0"/><stop offset="1" stop-color="{CYAN}" stop-opacity=".08"/></linearGradient>
<clipPath id="ar-scr"><rect x="12" y="{SY - 8}" width="{W - 24}" height="{vh + 16}" rx="12"/></clipPath>
</defs>
<style>{"".join(css)}</style>
<rect x="1.5" y="1.5" width="{W - 3}" height="{H - 3}" rx="20" fill="#070B16" stroke="url(#ar-bd)" stroke-width="1.5"/>
<circle class="ar-blink" cx="30" cy="30" r="5" fill="#FF6B9D"/>
<text class="ar-t" x="44" y="35" font-size="15" font-weight="700" fill="#fff" letter-spacing="2">SNAKE<tspan fill="{CYAN}">.AI</tspan></text>
<text class="ar-t" x="{cx}" y="35" text-anchor="middle" font-size="12" fill="#8EA3CC" letter-spacing="2">PLAYER 1 · <tspan fill="#fff">{player}</tspan></text>
{"".join(score_nodes)}
<rect x="12" y="{SY - 8}" width="{W - 24}" height="{vh + 16}" rx="12" fill="#050913" stroke="#1B2B4F"/>
<svg x="20" y="{SY}" width="{vw}" height="{vh}" viewBox="{vb}">{inner}</svg>
<g clip-path="url(#ar-scr)" pointer-events="none">
<rect x="12" y="{SY - 8}" width="{W - 24}" height="{vh + 16}" fill="url(#ar-lines)"/>
<rect class="ar-scan" x="12" y="{SY - 40}" width="{W - 24}" height="34" fill="url(#ar-sb)"/>
</g>
<g class="ar-s ar-start">
<rect x="{cx - 150}" y="{cy - 34}" width="300" height="60" rx="10" fill="#070B16" fill-opacity=".85" stroke="{CYAN}" stroke-opacity=".6"/>
<text class="ar-t ar-blink" x="{cx}" y="{cy + 5}" text-anchor="middle" font-size="20" font-weight="700" fill="{CYAN}" letter-spacing="4">▶ PRESS START</text>
</g>
<g class="ar-s ar-clear">
<rect x="{cx - 180}" y="{cy - 40}" width="360" height="72" rx="10" fill="#070B16" fill-opacity=".88" stroke="{CYAN}"/>
<text class="ar-t ar-pulse" x="{cx}" y="{cy - 6}" text-anchor="middle" font-size="22" font-weight="800" fill="#fff" letter-spacing="3">★ GRID CLEARED ★</text>
<text class="ar-t" x="{cx}" y="{cy + 18}" text-anchor="middle" font-size="13" fill="{CYAN}" letter-spacing="2">FINAL SCORE {hi_score:05d}</text>
</g>
<text class="ar-t" x="24" y="{H - 22}" font-size="12" fill="#5B6B91" letter-spacing="2">◀ ▲ ▼ ▶  <tspan fill="#8EA3CC">AI AUTOPILOT</tspan></text>
<text class="ar-t" x="{cx}" y="{H - 22}" text-anchor="middle" font-size="12" fill="#5B6B91" letter-spacing="2">LEVEL <tspan fill="#fff">CONTRIBUTIONS</tspan></text>
<text class="ar-t" x="{W - 24}" y="{H - 22}" text-anchor="end" font-size="12" fill="#5B6B91" letter-spacing="2">HI-SCORE <tspan fill="{CYAN}">{hi_score:05d}</tspan></text>'''

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:g}" height="{H:g}" '
       f'viewBox="0 0 {W:g} {H:g}" fill="none">{body}</svg>')
open(out, "w", encoding="utf-8").write(svg)
print(f"{out}: {total_food} food, hi-score {hi_score}, loop {dur}ms, {len(svg)//1024} KB")
