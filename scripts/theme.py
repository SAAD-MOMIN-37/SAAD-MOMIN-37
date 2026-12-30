"""The look shared by every picture on the profile: type, system colours, glass panels and app icons.

Everything is plain SVG with SMIL, so it moves inside GitHub's <img> sandbox, where scripts and web fonts are blocked."""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = "-apple-system,BlinkMacSystemFont,'SF Pro Display','Segoe UI Variable Display','Segoe UI',Roboto,'Helvetica Neue',Arial,sans-serif"
BLUE, GREEN, INDIGO, ORANGE, PINK, PURPLE, TEAL, YELLOW, GREY = (
    "#0A84FF", "#30D158", "#5E5CE6", "#FF9F0A", "#FF375F", "#BF5AF2", "#64D2FF", "#FFD60A", "#8E8E93")
TEXT, SOFT, FAINT = "#F5F5F7", "#AEAEB8", "#8E8E99"
SPRING = 'calcMode="spline" keyTimes="0;1" keySplines=".2 .9 .25 1"'


def n(v):
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def esc(t):
    return str(t).replace("&", "&amp;").replace("<", "&lt;")


def text(x, y, t, size=15, fill=TEXT, weight=400, anchor="", extra=""):
    a = f' text-anchor="{anchor}"' if anchor else ""
    track = -.022 if size >= 28 else -.012 if size >= 18 else 0
    ls = f' letter-spacing="{n(size * track)}"' if track else ""
    return f'<text x="{n(x)}" y="{n(y)}" font-family="{FONT}" font-size="{n(size)}" font-weight="{weight}" fill="{fill}"{a}{ls}{extra}>{esc(t)}</text>'


def save(path, body, w, h, label=""):
    title = f"<title>{esc(label)}</title>" if label else ""
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none">{title}{body}</svg>'
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(svg)
    print(os.path.basename(path), len(svg) // 1024, "KB")


def rise(inner, begin=0.0, dy=14, dur=.7):
    """Settles into place the way a widget does."""
    return (f'<g opacity="0"><animate attributeName="opacity" values="0;1" dur="{dur * .7:.2f}s" begin="{begin:.2f}s" fill="freeze"/>'
            f'<animateTransform attributeName="transform" type="translate" values="0 {dy};0 0" dur="{dur}s" begin="{begin:.2f}s" fill="freeze" {SPRING}/>{inner}</g>')


def loop(attr, vals, dur, begin=0.0):
    k = len(vals) - 1
    kt = ";".join(n(i / k) for i in range(k + 1))
    return (f'<animate attributeName="{attr}" values="{";".join(map(str, vals))}" dur="{dur}s" begin="{begin}s" repeatCount="indefinite" '
            f'calcMode="spline" keyTimes="{kt}" keySplines="{";".join([".45 0 .55 1"] * k)}"/>')


def drift(moves, dur):
    k = len(moves) - 1
    kt = ";".join(n(i / k) for i in range(k + 1))
    return (f'<animateTransform attributeName="transform" type="translate" values="{";".join(moves)}" dur="{dur}s" repeatCount="indefinite" '
            f'calcMode="spline" keyTimes="{kt}" keySplines="{";".join([".45 0 .55 1"] * k)}"/>')


def squircle(x, y, s):
    """The continuous-corner shape of an app icon."""
    r, m = s * .5, s * .045
    x0, y0, x1, y1, cx, cy = x, y, x + s, y + s, x + r, y + r
    return (f"M{n(cx)} {n(y0)}C{n(x1 - m)} {n(y0)} {n(x1)} {n(y0 + m)} {n(x1)} {n(cy)}S{n(x1 - m)} {n(y1)} {n(cx)} {n(y1)}"
            f"S{n(x0)} {n(y1 - m)} {n(x0)} {n(cy)}S{n(x0 + m)} {n(y0)} {n(cx)} {n(y0)}z")


def panel(w, h, x=0, y=0, r=30, fill="#141417", pid="p"):
    """A dark glass sheet: one flat tone, a light edge that is brightest at the top."""
    return (f'<defs><linearGradient id="{pid}e" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".26"/>'
            f'<stop offset=".35" stop-color="#fff" stop-opacity=".08"/><stop offset="1" stop-color="#fff" stop-opacity=".1"/></linearGradient>'
            f'<clipPath id="{pid}c"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}"/></clipPath></defs>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}"/>'), (
            f'<rect x="{x + .5}" y="{y + .5}" width="{w - 1}" height="{h - 1}" rx="{r - .5}" stroke="url(#{pid}e)"/>')


def glass(x, y, w, h, r, o=.1):
    return (f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" rx="{n(r)}" fill="#fff" fill-opacity="{o}"/>'
            f'<rect x="{n(x + .5)}" y="{n(y + .5)}" width="{n(w - 1)}" height="{n(h - 1)}" rx="{n(r - .5)}" stroke="#fff" stroke-opacity=".14"/>')


def wallpaper(w, h, blobs, base="#07070D"):
    """Slow pools of colour, as on a lock screen. Blurring would cost frames, so soft gradients do the work."""
    out = [f'<rect width="{w}" height="{h}" fill="{base}"/>']
    for i, (cx, cy, rx, ry, col, o) in enumerate(blobs):
        a, b = 40 + i * 14, 26 + i * 8
        out.append(f'<defs><radialGradient id="w{i}"><stop offset="0" stop-color="{col}" stop-opacity="{o}"/><stop offset=".45" stop-color="{col}" stop-opacity="{n(o * .5)}"/>'
                   f'<stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient></defs>'
                   f'<g><ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="url(#w{i})"/>'
                   + drift(["0 0", f"{a if i % 2 else -a} {b}", f"{-a // 2} {-b}", "0 0"], 16 + i * 4) + '</g>')
    return "".join(out)


LINES = {  # drawn on a 24 grid, for things without a logo
    "boost": '<path d="M5 19v-6M12 19V9M19 19V5"/>', "tree": '<path d="M12 21v-6M12 15l-5-4M12 15l5-4"/><circle cx="6" cy="9" r="2.4"/><circle cx="18" cy="9" r="2.4"/><circle cx="12" cy="5" r="2.4"/><path d="M12 7.4V15"/>',
    "eye": '<path d="M2.5 12S6 5.5 12 5.5 21.5 12 21.5 12 18 18.5 12 18.5 2.5 12 2.5 12z"/><circle cx="12" cy="12" r="2.8"/>',
    "wave": '<path d="M2.5 14l4-6 4 9 4-12 3 7h4"/>', "chip": '<rect x="6.5" y="6.5" width="11" height="11" rx="2.5"/><path d="M10 3v3.5M14 3v3.5M10 17.5V21M14 17.5V21M3 10h3.5M3 14h3.5M17.5 10H21M17.5 14H21"/>',
    "chat": '<path d="M4 5.5h16v10.500h-9L6.500 20v-4H4z"/><path d="M8 9.500h8M8 12.500h5"/>', "spark": '<path d="M12 3c.8 5.500 3.500 8.200 9 9-5.500.8-8.200 3.500-9 9-.8-5.500-3.500-8.200-9-9 5.500-.8 8.200-3.500 9-9z"/>',
    "chart": '<path d="M4 4v16h16"/><path d="M7.500 15l4-5 3 3L20 7"/>', "bot": '<rect x="4" y="8" width="16" height="11" rx="4"/><path d="M12 8V4.500M9 13v.5M15 13v.5"/>',
    "person": '<circle cx="12" cy="8" r="3.800"/><path d="M4.500 20.500c.6-4 3.600-6 7.500-6s6.900 2 7.500 6"/>', "cap": '<path d="M2.500 9.500L12 5l9.500 4.500L12 14z"/><path d="M6.500 11.500V16c1.500 1.500 3.300 2.200 5.500 2.200s4-.7 5.500-2.200v-4.500M21.500 9.500V15"/>',
    "case": '<rect x="3.500" y="7.500" width="17" height="12" rx="2.800"/><path d="M9 7.500V5.500h6v2M3.500 12.500h17"/>', "pin": '<path d="M12 21.500s7-6.300 7-11.700a7 7 0 1 0-14 0c0 5.400 7 11.700 7 11.700z"/><circle cx="12" cy="9.800" r="2.500"/>',
    "heart": '<path d="M12 20S3.500 15 3.500 9.200C3.500 6.500 5.500 4.700 7.900 4.700c1.800 0 3.300 1 4.100 2.600.8-1.600 2.300-2.600 4.100-2.600 2.400 0 4.400 1.800 4.400 4.500C20.500 15 12 20 12 20z"/>',
    "code": '<path d="M8.500 7l-5 5 5 5M15.500 7l5 5-5 5"/>', "stack": '<path d="M12 3.500l9 4.700-9 4.700-9-4.700zM3.500 12.500l8.500 4.400 8.500-4.400M3.500 16.500l8.500 4.400 8.500-4.400"/>',
    "tool": '<path d="M20.300 6.900l-3.600 3.600-3.200-3.200 3.600-3.600a5.500 5.500 0 0 0-7.300 6.900l-6.500 6.500a2.260 2.260 0 0 0 3.200 3.200l6.500-6.500a5.500 5.500 0 0 0 7.300-6.900z"/>',
    "lens": '<circle cx="12" cy="12" r="8.500"/><circle cx="12" cy="12" r="3.600" fill="#fff"/>', "target": '<circle cx="12" cy="12" r="8.500"/><circle cx="12" cy="12" r="4.300"/><circle cx="12" cy="12" r=".8" fill="#fff"/>',
    "fan": '<path d="M2.500 14l3-4 3 3 3.500-3"/><path d="M12 10l9.500-6v14z" fill="#fff" fill-opacity=".5"/>', "rocket": '<path d="M12 3c4 2.500 5.500 6.500 4.500 11h-9C6.500 9.500 8 5.500 12 3zM7.500 14L5 18.500l4-1M16.500 14l2.500 4.500-4-1M12 17.500V21"/><circle cx="12" cy="9.500" r="1.600"/>',
}

TILE = {  # what each app icon is painted with
    "python": ("#3B78A8", "#2B5B84"), "typescript": ("#3B8AE0", "#2A66AC"), "react": ("#20303A", "#10181E"), "fastapi": ("#12B09A", "#04806F"), "pytorch": ("#FF6B47", "#DE3F1F"),
    "tensorflow": ("#FF9A2E", "#EE6A00"), "cloudflare": ("#FF9A3D", "#EE6F12"), "n8n": ("#F2688C", "#D93A66"), "vite": ("#8F6BFF", "#6040E0"), "scikitlearn": ("#FFB04D", "#F08A1D"), "pandas": ("#3A2C8F", "#150458"),
    "numpy": ("#4D9BE0", "#2F6FB5"), "jupyter": ("#FF9152", "#EA6420"), "keras": ("#E5383B", "#B80C10"), "mysql": ("#3E7FA6", "#24597A"), "googlegemini": ("#6D9BFF", "#7A5AF0"), "gmail": ("#FF6F61", "#E03A2C"),
    "googlesheets": ("#3BC77A", "#168C4A"), "streamlit": ("#FF6B6B", "#E03B3B"), "github": ("#3A3F47", "#1B1F24"), "linkedin": ("#2B8AE0", "#0A5CB0"), "threedotjs": ("#4A4A50", "#1D1D20"),
}
KINDS = {"boost": ("#2FA5E8", "#1673B8"), "tree": ("#6CCB5F", "#3A9A3A"), "eye": ("#5E5CE6", "#3E3BC0"), "wave": ("#FF5C7A", "#E02A50"), "chip": ("#7A7A82", "#4A4A52"), "chat": ("#4CD964", "#23A640"),
         "spark": ("#C06BFF", "#8A3AE0"), "chart": ("#FFB02E", "#F08300"), "bot": ("#40B8FF", "#0A74E0")}
_seen = [0]


def glyph(key, x, y, s, fill="#fff"):
    path = os.path.join(HERE, "icons", key + ".svg")
    if os.path.exists(path):
        d = re.search(r'<path d="([^"]+)"', open(path, encoding="utf-8").read()).group(1)
        return f'<path transform="translate({n(x)} {n(y)}) scale({s / 24:.4f})" d="{d}" fill="{fill}"/>'
    return (f'<g transform="translate({n(x)} {n(y)}) scale({s / 24:.4f})" stroke="{fill}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">{LINES[key]}</g>')


def app(key, x, y, s, colours=None):
    """An app icon: a painted squircle with a white mark."""
    a, b = colours or TILE.get(key) or KINDS.get(key) or ("#55555C", "#2C2C31")
    _seen[0] += 1
    g = f"a{_seen[0]}"
    shape = squircle(x, y, s)
    m = s * .24
    mark = "#61DAFB" if key == "react" else "#fff"
    return (f'<defs><linearGradient id="{g}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient></defs>'
            f'<path d="{shape}" fill="url(#{g})"/>{glyph(key, x + m, y + m, s - 2 * m, mark)}<path d="{shape}" stroke="#fff" stroke-opacity=".16"/>')
