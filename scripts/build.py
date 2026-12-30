"""Draws every fixed picture on the profile README. Run it after changing the words or a clip:

    python scripts/build.py assets

The pictures that follow the contribution graph are drawn hourly by the other scripts here."""
import base64
import math
import os
import sys

from theme import (BLUE, FAINT, FONT, GREEN, HERE, INDIGO, ORANGE, PINK, PURPLE, SOFT, SPRING, TEAL, TEXT, YELLOW, app, drift, esc, glass, glyph, loop, n,
                   panel, rise, save, squircle, text, wallpaper)

OUT = sys.argv[1]
out = lambda name: os.path.join(OUT, name)
W = 900


def b64(path):
    with open(path, "rb") as fh:
        return base64.b64encode(fh.read()).decode()


def wrap(t, width):
    lines = [""]
    for word in t.split():
        if len(lines[-1]) + len(word) + 1 > width:
            lines.append("")
        lines[-1] = (lines[-1] + " " + word).strip()
    return lines


def hero():
    H = 460
    back, edge = panel(W, H, r=40)
    b = [back, '<g clip-path="url(#pc)">', wallpaper(W, H, [(120, 420, 420, 300, BLUE, .75), (720, 60, 430, 300, PURPLE, .6), (820, 430, 360, 250, PINK, .5), (380, -20, 380, 220, TEAL, .35)])]
    # status bar
    b.append(text(44, 44, "India", 15, TEXT, 600))
    bx = W - 44
    b.append(f'<rect x="{bx - 26}" y="32" width="24" height="12.500" rx="4" stroke="#fff" stroke-opacity=".5"/><rect x="{bx - 24}" y="34" width="20" height="8.500" rx="2.300" fill="#fff"/><path d="M{bx - .5} 36.500v3.500" stroke="#fff" stroke-opacity=".5" stroke-width="1.600" stroke-linecap="round"/>')
    for i in range(4):
        b.append(f'<rect x="{bx - 56 + i * 5.500}" y="{41 - i * 2.600}" width="3.500" height="{3.500 + i * 2.600}" rx="1" fill="#fff"/>')
    # the island opens to say what is happening now
    small, wide, h = 120, 372, 38
    wv = f"{small};{small};{wide};{wide};{small};{small}"
    xv = ";".join(n(W / 2 - w / 2) for w in (small, small, wide, wide, small, small))
    kt = 'keyTimes="0;.06;.12;.86;.92;1" calcMode="spline" keySplines="0 0 1 1;.2 .9 .3 1;0 0 1 1;.5 0 .2 1;0 0 1 1"'
    b.append(f'<rect x="{W / 2 - small / 2}" y="20" width="{small}" height="{h}" rx="19" fill="#000"><animate attributeName="width" values="{wv}" {kt} dur="12s" repeatCount="indefinite"/><animate attributeName="x" values="{xv}" {kt} dur="12s" repeatCount="indefinite"/></rect>')
    b.append(f'<g opacity="0"><animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;.11;.15;.84;.87;1" dur="12s" repeatCount="indefinite"/>'
             f'<circle cx="{W / 2 - wide / 2 + 21}" cy="39" r="4.500" fill="{GREEN}">{loop("opacity", [1, .35, 1], 2)}</circle>'
             + text(W / 2 - wide / 2 + 36, 44, "AI Automation Intern at Bizdaftar UK", 14.5, TEXT, 600)
             + "".join(f'<rect x="{W / 2 + wide / 2 - 40 + i * 5}" y="{39 - 5}" width="2.600" height="10" rx="1.300" fill="{GREEN}">{loop("height", [4, 14, 6, 11, 4], 1.1 + i * .17)}{loop("y", [37, 32, 36, 33.5, 37], 1.1 + i * .17)}</rect>' for i in range(4)) + '</g>')
    # words
    b.append(rise(text(56, 176, "Saad Momin", 74, "#fff", 700), .1, 22, .9))
    b.append(rise(text(59, 218, "AI-powered full-stack developer", 27, "#fff", 600), .22, 18, .9))
    b.append(rise(text(59, 254, "I build the model, the API behind it and the app people use.", 17, "#fff", 400, extra=' fill-opacity=".78"'), .34, 16, .9))
    # dock
    keys = ["python", "typescript", "react", "fastapi", "pytorch", "tensorflow", "cloudflare", "n8n"]
    s, g, dx, dy = 50, 12, 56, 340
    b.append(rise(glass(dx, dy, len(keys) * (s + g) - g + 28, s + 28, 27, .16), .4, 40, .9))
    for i, k in enumerate(keys):
        b.append(rise(app(k, dx + 14 + i * (s + g), dy + 14, s), .5 + i * .06, 34, .8))
    # portrait, floating in front of a turning ring
    px, py, ps = 630, 104, 212
    cx, cy = px + ps / 2, py + ps / 2
    face = b64(os.path.join(OUT, "avatar.jpg"))
    b.append(f'<defs><clipPath id="face"><path d="{squircle(px, py, ps)}"/></clipPath><linearGradient id="ring" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{TEAL}"/><stop offset=".5" stop-color="{BLUE}"/><stop offset="1" stop-color="{PINK}"/></linearGradient></defs>')
    ring = f'<ellipse cx="{cx}" cy="{cy}" rx="146" ry="46" stroke="url(#ring)" stroke-width="2.500" transform="rotate(-16 {cx} {cy})"/>'
    path = f"M{cx - 146} {cy}a146 46 0 1 0 292 0a146 46 0 1 0 -292 0"
    b.append(f'<defs><clipPath id="far"><rect x="{cx - 260}" y="{cy - 200}" width="520" height="200" transform="rotate(-16 {cx} {cy})"/></clipPath><clipPath id="near"><rect x="{cx - 260}" y="{cy}" width="520" height="200" transform="rotate(-16 {cx} {cy})"/></clipPath></defs>')
    ball = lambda clip: (f'<g clip-path="url(#{clip})">{ring}<g transform="rotate(-16 {cx} {cy})">'
                         + "".join(f'<circle r="{r}" fill="{c}"><animateMotion dur="{d}s" begin="{-t}s" repeatCount="indefinite" path="{path}"/></circle>' for r, c, d, t in ((8, "#fff", 9, 0), (5.5, TEAL, 9, 4.2), (4, PINK, 9, 6.6))) + '</g></g>')
    b.append(ball("far"))
    b.append(f'<g><path d="{squircle(px - 9, py - 9, ps + 18)}" fill="#fff" fill-opacity=".18" stroke="#fff" stroke-opacity=".3"/>'
             f'<image x="{px}" y="{py}" width="{ps}" height="{ps}" clip-path="url(#face)" href="data:image/jpeg;base64,{face}"/>{drift(["0 0", "0 -7", "0 0"], 7)}</g>')
    b.append(ball("near"))
    b.append(f'<rect x="{W / 2 - 70}" y="{H - 14}" width="140" height="5" rx="2.500" fill="#fff" fill-opacity=".85"/></g>{edge}')
    save(out("hero.svg"), "".join(b), W, H, "Saad Momin, AI-powered full-stack developer")


def headings():
    for key, title, sub in [("about", "About", "Who I am and what I use"), ("skills", "Skills", "Sorted the way I work"), ("projects", "Projects", "Six things you can open and try"),
                            ("experience", "Experience", "Three internships so far"), ("award", "Award", "Smart India Hackathon"), ("path", "Where I'm heading", "From models to products in use"),
                            ("activity", "Activity", "Refreshed every hour from GitHub"), ("connect", "Say hello", "LinkedIn, GitHub or email")]:
        for mode, a, c in (("dark", TEXT, "#98989F"), ("light", "#1D1D1F", "#6E6E73")):
            save(out(f"h-{key}-{mode}.svg"), text(8, 60, title, 40, a, 700) + text(9, 88, sub, 17, c, 400), W, 108, title)


def about():
    H, CW, RH = 398, 442, 70
    lists = [
        [("person", BLUE, "Role", "AI-powered full-stack developer"), ("cap", ORANGE, "University of Mumbai, 2023 to 2027", "BEng Computer Science (AI & ML)"), ("case", GREEN, "Now", "AI Automation Intern, Bizdaftar UK"),
         ("pin", PINK, "Based in", "India"), ("heart", PURPLE, "Interests", "Forecasting, NLP, recommenders, AI for logistics")],
        [("code", INDIGO, "Languages", "Python, TypeScript, SQL"), ("stack", BLUE, "Full stack", "React, Vite, FastAPI, Cloudflare"), ("chart", ORANGE, "Machine learning", "scikit-learn, XGBoost, LightGBM, SMOTE"),
         ("chip", "#636366", "Deep learning", "TensorFlow, Keras, PyTorch, LSTM, GRU"), ("bot", TEAL, "Automation", "n8n, AI agents, email workflows")]]
    b = []
    for c, rows in enumerate(lists):
        x = c * (W - CW)
        back, edge = panel(CW, H, x=x, r=32, pid=f"p{c}")
        b.append(back)
        for i, (ic, col, lab, val) in enumerate(rows):
            y = 24 + i * RH
            if i:
                b.append(f'<path d="M{x + 80} {y}H{x + CW - 22}" stroke="#fff" stroke-opacity=".09"/>')
            b.append(rise(app(ic, x + 22, y + 14, 42, (col, col)) + text(x + 80, y + 30, lab, 13.5, SOFT) + text(x + 80, y + 52, val, 15.5, TEXT, 600), .1 + i * .08 + c * .12, 12))
        b.append(edge)
    save(out("about.svg"), "".join(b), W, H, "About Saad: role, education, current work and tools")


def skills():
    H, G = 306, 15
    FW = (W - 4 * G) / 5
    folders = [("Machine learning", ["scikitlearn", "boost", "tree", "pandas", "numpy", "jupyter"], ["Prediction, ensembles,", "tuning, evaluation"], ORANGE),
               ("Deep learning", ["tensorflow", "pytorch", "keras", "eye", "wave", "chip"], ["Vision, time series,", "neural networks"], PINK),
               ("Full stack", ["react", "typescript", "vite", "fastapi", "cloudflare", "github"], ["Front ends, APIs,", "live deployments"], BLUE),
               ("Data and NLP", ["mysql", "python", "chart", "chat", "spark", "googlegemini"], ["Analysis, text search,", "language models"], PURPLE),
               ("Automation", ["n8n", "bot", "gmail", "googlesheets", "streamlit", "googlegemini"], ["Agents, workflows,", "email and sheets"], GREEN)]
    b = []
    for i, (name, keys, lines, col) in enumerate(folders):
        x = i * (FW + G)
        s, g = 40, 10
        m = (FW - 3 * s - 2 * g) / 2
        inner = (f'<defs><linearGradient id="f{i}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{col}" stop-opacity=".5"/><stop offset="1" stop-color="{col}" stop-opacity=".14"/></linearGradient></defs>'
                 f'<rect x="{n(x)}" y="4" width="{n(FW)}" height="{n(FW)}" rx="40" fill="#141417"/><rect x="{n(x + .5)}" y="4.500" width="{n(FW - 1)}" height="{n(FW - 1)}" rx="39.500" fill="url(#f{i})" stroke="#fff" stroke-opacity=".18"/>')
        for k, key in enumerate(keys):
            ax, ay = x + m + k % 3 * (s + g), 4 + (FW - 2 * s - g - 4) / 2 + k // 3 * (s + g + 4)
            inner += f'<g>{app(key, ax, ay, s)}{drift(["0 0", "0 -2.5", "0 0"], 4 + (k * 7 + i * 3) % 5 * .5)}</g>'
        back = text(x + FW / 2, FW + 36, name, 16.5, TEXT, 600, "middle") + "".join(text(x + FW / 2, FW + 60 + j * 19, t, 13.5, SOFT, 400, "middle") for j, t in enumerate(lines))
        b.append(rise(inner + back, .1 + i * .1, 20, .8))
    p, e = panel(W, H - 0, r=36)
    save(out("skills.svg"), f'{p}<g transform="translate(24 22) scale({n((W - 48) / W)})">{"".join(b)}</g>{e}', W, H, "Skills: machine learning, deep learning, full stack, data and NLP, automation")


def books(x, y, s):
    k = s / 48
    return (f'<g transform="translate({n(x)} {n(y)}) scale({n(k)})"><rect x="12" y="13" width="7" height="22" rx="1.800" fill="{YELLOW}"/><rect x="21" y="10" width="7" height="25" rx="1.800" fill="#FF7A66"/>'
            f'<rect x="30" y="13" width="7" height="22" rx="1.800" fill="{TEAL}" transform="rotate(-11 33 24)"/><path d="M10 37.500h29" stroke="#fff" stroke-width="2.600" stroke-linecap="round"/></g>')


def project(name, title, kind, desc, stats, steps, tools, colours, mark, clip, address, live):
    """A project page with the project itself playing in a window (scripts/clips/<clip>.webp)."""
    H, VW, VH, BAR = 492, 556, 313, 40
    accent = colours[0]
    back, edge = panel(W, H, r=40)
    b = [back, f'<g clip-path="url(#pc)">{wallpaper(W, H, [(230, 210, 480, 330, accent, .42), (880, 470, 330, 230, colours[1], .4)], "#121215")}</g>']
    X0 = 22
    b.append(f'<defs><clipPath id="vc"><rect x="{X0}" y="{X0}" width="{VW}" height="{VH + BAR}" rx="24"/></clipPath></defs><g clip-path="url(#vc)"><rect x="{X0}" y="{X0}" width="{VW}" height="{VH + BAR}" fill="#1C1C20"/>'
             f'<image x="{X0}" y="{X0 + BAR}" width="{VW}" height="{VH}" href="data:image/webp;base64,{b64(os.path.join(HERE, "clips", clip + ".webp"))}"/></g>'
             f'<rect x="{X0 + .5}" y="{X0 + .5}" width="{VW - 1}" height="{VH + BAR - 1}" rx="23.500" stroke="#fff" stroke-opacity=".2"/>')
    cx = X0 + VW / 2
    b.append(f'<rect x="{cx - 140}" y="{X0 + 7}" width="280" height="26" rx="13" fill="#fff" fill-opacity=".1"/>' + text(cx, X0 + 24.5, address, 13, "#E3E3E8", 500, "middle"))
    # the project's own page
    X, R = 602, W - 26
    b.append(app(mark, X, 26, 58, colours) if mark != "books" else app("spark", X, 26, 58, colours).split("<g transform")[0] + books(X + 5, 31, 48) + f'<path d="{squircle(X, 26, 58)}" stroke="#fff" stroke-opacity=".16"/>')
    b.append(text(X + 72, 52, title, 23 if len(title) < 15 else 19, TEXT, 700) + text(X + 72, 74, kind, 13.5, SOFT))
    for i, line in enumerate(wrap(desc, 38)):
        b.append(text(X, 112 + i * 21, line, 14.5, "#E3E3E8"))
    top, cw, ch = 184, (R - X) / 2, 62
    b.append(f'<path d="M{X} {top}H{R}M{X} {top + ch}H{R}M{X} {top + 2 * ch}H{R}M{n(X + cw)} {top + 14}v{ch - 28}M{n(X + cw)} {top + ch + 14}v{ch - 28}" stroke="#fff" stroke-opacity=".12"/>')
    for i, (val, lab) in enumerate(stats):
        sx, sy = X + i % 2 * (cw + 16), top + i // 2 * ch
        b.append(rise(text(sx, sy + 31, val, 21, TEXT, 700) + text(sx, sy + 49, lab, 12.5, SOFT), .3 + i * .1, 8))
    b.append(text(X, 340, tools[0], 13.5, "#D1D1D6") + text(X, 360, tools[1], 13.5, "#D1D1D6"))
    # how it works, as a control whose thumb steps along
    sx, sy, sh, sw = X0, 394, 44, W - 2 * X0
    k = len(steps)
    one = (sw - 8) / k
    pos = [sx + 4 + i * one for i in range(k)]
    vals, times = [], []
    for i, p in enumerate(pos):
        vals += [n(p), n(p)]
        times += [i / k, (i + .72) / k]
    vals.append(n(pos[0])); times.append(1)
    ks = ";".join(["0 0 1 1", ".3 0 .1 1"] * k)
    b.append(glass(sx, sy, sw, sh, 22, .08) + f'<rect x="{n(pos[0])}" y="{sy + 4}" width="{n(one)}" height="{sh - 8}" rx="18" fill="#fff" fill-opacity=".2"><animate attributeName="x" values="{";".join(vals)}" keyTimes="{";".join(n(t * 1.0) if t in (0, 1) else f"{t:.4f}" for t in times)}" calcMode="spline" keySplines="{ks}" dur="{k * 1.8:.1f}s" repeatCount="indefinite"/></rect>')
    for i, st in enumerate(steps):
        b.append(text(pos[i] + one / 2, sy + 27.5, st, 13.5, TEXT, 600, "middle"))
    col = GREEN if live else TEAL
    b.append(f'<circle cx="{X0 + 10}" cy="465" r="4" fill="{col}">{loop("opacity", [1, .35, 1], 2.4)}</circle>' + text(X0 + 22, 470, "Live demo below" if live else "Open source", 13.5, SOFT)
             + text(R, 470, "View the code ›", 15, "#4DA3FF", 600, "end") + edge)
    save(out(f"project-{name}.svg"), "".join(b), W, H, f"{title}: {desc}")


def projects():
    project("skillforge", "SkillForge", "Developer tool", "9,994 AI-agent skills in one vault, linked into every agent without a second copy.", [("9,994", "skills"), ("12", "domains"), ("0 bytes", "added per agent"), ("40+", "agents linked")],
            ["12 domains", "32 groups", "One link", "No copies", "Catalogue"], ("Python, PowerShell,", "JSON catalogue"), ("#0A84FF", "#0A5CD6"), "stack", "skillforge", "sam-skillforge", False)
    project("toolforge", "toolforge", "Developer tool", "74 hand-picked open-source engines behind those skills: 3D, video, games and more.", [("74", "engines"), ("11", "domains"), ("3D", "video and games"), ("MCP", "servers too")],
            ["3D engines", "Video and audio", "Game back ends", "MCP servers", "Self-hosted"], ("Three.js, FFmpeg, ComfyUI,", "NocoDB and 70 more"), ("#34C759", "#1D8F3C"), "tool", "toolforge", "sam-toolforge", False)
    project("histolens", "HistoLens", "Medical imaging", "Reads a breast biopsy slide in the browser and shows where the model looked.", [("94.9%", "right, new patients"), ("8", "tumour types"), ("On device", "nothing uploaded"), ("Heat map", "for every reading")],
            ["Check the slide", "Five crops", "Neural network", "Verdict", "Heat map"], ("PyTorch, ONNX, React,", "TypeScript, FastAPI"), ("#A259E6", "#6B2FB3"), "lens", "histolens", "histolens.pages.dev", True)
    project("pickshelf", "PickShelf", "Entertainment", "Name a film or series and get five more, with reasons and where to watch in India.", [("40,720", "films"), ("7,658", "series"), ("82%", "of a series found"), ("Free", "JSON API")],
            ["TMDB data", "Text weights", "Ranking", "JSON API", "React app"], ("Python, scikit-learn, React,", "TypeScript, Cloudflare"), ("#2F55C4", "#1F3C88"), "books", "pickshelf", "pickshelf.pages.dev", True)
    project("candlecast", "CandleCast", "Finance", "Charts, a screener and a tested 60-day price range for 3,670 US stocks.", [("3,670", "US companies"), ("60 days", "price range"), ("88 in 100", "times it held"), ("2 models", "LSTM, transformer")],
            ["Prices since 2010", "Indicators", "Two models", "Price range", "React app"], ("TensorFlow, Keras, FastAPI,", "React, TypeScript"), ("#3478F6", "#142B66"), "fan", "candlecast", "candlecast.pages.dev", True)
    project("leadgen", "Lead finder", "AI agent", "Finds people asking for what you sell, scores their intent and saves them to Sheets.", [("0 to 100", "intent score"), ("40+", "gets saved"), ("3 sources", "Reddit, Quora, HN"), ("Free", "tiers only")],
            ["Your customer", "Web search", "Gemini scores", "Drop repeats", "Google Sheets"], ("Python, FastAPI, Gemini,", "Tavily, Google Sheets"), ("#FF9F0A", "#E8590C"), "target", "leadgen", "saad-lead-finder.pages.dev", True)


def experience():
    H, G = 300, 16
    CW = (W - 2 * G) / 3
    jobs = [("Aug to Oct 2025", "Acmegrade", "Machine Learning Intern", ["Supervised and", "unsupervised models,", "data prep to deployment"], ("#5E5CE6", "#3634A3"), "chart"),
            ("Jul to Aug 2026", "Saiket Systems", "Data Science Intern", ["Customer churn", "prediction, analysis", "and data preparation"], ("#0A84FF", "#0055B8"), "wave"),
            ("Since Dec 2026", "Bizdaftar UK", "AI Automation Intern", ["Lead-generation system,", "email automation and", "an AI branding agent"], ("#30B65A", "#13713A"), "bot")]
    b = []
    for i, (when, firm, role, lines, col, ic) in enumerate(jobs):
        x, y = i * (CW + G), 44 - i * 20
        h = 252
        c = (f'<defs><linearGradient id="j{i}" x1="0" y1="0" x2=".6" y2="1"><stop offset="0" stop-color="{col[0]}"/><stop offset="1" stop-color="{col[1]}"/></linearGradient><linearGradient id="k{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".5"/><stop offset=".4" stop-color="#fff" stop-opacity=".12"/></linearGradient></defs>'
             f'<rect x="{n(x)}" y="{y}" width="{n(CW)}" height="{h}" rx="32" fill="url(#j{i})"/><rect x="{n(x + .5)}" y="{y + .5}" width="{n(CW - 1)}" height="{h - 1}" rx="31.500" stroke="url(#k{i})"/>'
             f'<circle cx="{n(x + CW - 43)}" cy="{y + 43}" r="21" fill="#fff" fill-opacity=".2"/>{glyph(ic, x + CW - 55, y + 31, 24)}')
        if i == 2:
            c += f'<circle cx="{n(x + 30)}" cy="{y + 38}" r="4.500" fill="#fff">{loop("opacity", [1, .3, 1], 2)}</circle>'
        c += text(x + (43 if i == 2 else 25), y + 43, when, 14.5, "#fff", 600) + text(x + 25, y + 104, firm, 26, "#fff", 700) + text(x + 25, y + 129, role, 15, "#fff", 600)
        c += "".join(text(x + 25, y + 172 + j * 22, t, 15, "#fff", 400, extra=' fill-opacity=".9"') for j, t in enumerate(lines))
        b.append(rise(c, .1 + i * .16, 36, .9))
    save(out("experience.svg"), "".join(b), W, H, "Internships at Acmegrade, Saiket Systems and Bizdaftar UK")


def award():
    H, MX, MY, R = 300, 200, 158, 78
    back, edge = panel(W, H, r=40)
    b = [back, f'<g clip-path="url(#pc)">{wallpaper(W, H, [(200, 160, 330, 250, "#9FB4D8", .5), (860, 20, 360, 220, BLUE, .4)], "#101014")}</g>'
         '<defs><linearGradient id="sv" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FDFDFE"/><stop offset=".45" stop-color="#B9C0CC"/><stop offset=".55" stop-color="#E9ECF1"/><stop offset="1" stop-color="#7F8897"/></linearGradient>'
         '<linearGradient id="rim" x1="0" x2="1"><stop offset="0" stop-color="#5E6675"/><stop offset=".5" stop-color="#C9CFD9"/><stop offset="1" stop-color="#5E6675"/></linearGradient></defs>']
    # a medal that turns: a stack of discs shifted by the sine of the angle gives it a real edge
    F, D, T = 48, 9, 11
    ang = [2 * math.pi * i / F for i in range(F + 1)]
    kt = ";".join(f"{i / F:.4f}" for i in range(F + 1))
    sc = ";".join(f"{max(abs(math.cos(a)), .015):.3f} 1" for a in ang)
    turn = f'<animateTransform attributeName="transform" type="scale" values="{sc}" keyTimes="{kt}" dur="{D}s" repeatCount="indefinite"/>'
    b.append(f'<path d="M{MX - 34} -4h26l22 92h-26z" fill="{BLUE}"/><path d="M{MX + 34} -4h-26l-22 92h26z" fill="#fff" fill-opacity=".92"/><path d="M{MX + 34} -4h-13l-22 92h13z" fill="{PINK}"/>')
    for s in range(T, 0, -1):
        side = ";".join(f"{n(-math.sin(a) * (1 if math.cos(a) >= 0 else -1) * s)} 0" for a in ang)
        b.append(f'<g transform="translate({MX} {MY})"><g><animateTransform attributeName="transform" type="translate" values="{side}" keyTimes="{kt}" dur="{D}s" repeatCount="indefinite"/><g><circle r="{R}" fill="url(#rim)"/>{turn}</g></g></g>')
    b.append(f'<g transform="translate({MX} {MY})"><g><circle r="{R}" fill="url(#sv)"/><circle r="{R - 9}" stroke="#7F8897" stroke-opacity=".6" stroke-width="1.500"/><text y="23" text-anchor="middle" font-family="{FONT}" font-size="70" font-weight="700" fill="#4A5262">2</text>'
             + text(0, 47, "SIH 2026", 11.5, "#4A5262", 600, "middle") + turn + '</g></g>')
    X = 370
    b.append(rise(text(X, 92, "1st Runner-Up", 46, TEXT, 700) + text(X, 124, "Smart India Hackathon, internal round 2026", 18, "#E3E3E8", 600), .1, 16, .8))
    b.append(rise(text(X, 156, "AI Smart Logistics & Accessibility Intelligence, NER", 15.5, SOFT), .2, 14, .8))
    for i, (v, l) in enumerate([("2nd", "place"), ("SIH26002", "problem"), ("Live", "prototype")]):
        x = X + [0, 118, 296][i]
        b.append(rise(text(x, 222, v, 25, TEXT, 700) + text(x, 244, l, 13.5, SOFT), .3 + i * .1, 10))
        if i:
            b.append(f'<path d="M{x - 24} 200v42" stroke="#fff" stroke-opacity=".16"/>')
    save(out("award.svg"), "".join(b) + edge, W, H, "1st Runner-Up, Smart India Hackathon internal round 2026")


def path():
    H = 236
    back, edge = panel(W, H, r=36)
    stops = [("boost", "Machine", "learning", (ORANGE, "#E07A00")), ("chip", "Deep", "learning", (PINK, "#D1184A")), ("chat", "Language", "models", (PURPLE, "#8A35C9")), ("spark", "Generative", "AI", (BLUE, "#0A5CD6")), ("rocket", "AI products", "in use", (GREEN, "#1A9A44"))]
    xs = [90 + i * 180 for i in range(5)]
    y, s, D = 88, 72, 10
    b = [back, f'<path d="M{xs[0]} {y}H{xs[-1]}" stroke="#fff" stroke-opacity=".12" stroke-width="6" stroke-linecap="round"/>'
         f'<defs><linearGradient id="go" x1="{xs[0]}" x2="{xs[-1]}" y1="0" y2="0" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{ORANGE}"/><stop offset=".25" stop-color="{PINK}"/><stop offset=".5" stop-color="{PURPLE}"/><stop offset=".75" stop-color="{BLUE}"/><stop offset="1" stop-color="{GREEN}"/></linearGradient></defs>'
         f'<rect x="{xs[0]}" y="{y - 3}" width="720" height="6" rx="3" fill="url(#go)"><animate attributeName="width" values="0;180;180;360;360;540;540;720;720" keyTimes="0;.12;.2;.32;.4;.52;.6;.72;1" dur="{D}s" repeatCount="indefinite" calcMode="spline" keySplines="{";".join([".3 0 .1 1", "0 0 1 1"] * 4)}"/></rect>']
    for i, (ic, a, c, col) in enumerate(stops):
        t = [.0, .1, .3, .5, .7][i]
        pop = f'<animateTransform attributeName="transform" type="translate" values="0 0;0 0;0 -9;0 0;0 0" keyTimes="0;{t + .001:.3f};{t + .05:.3f};{t + .12:.3f};1" dur="{D}s" repeatCount="indefinite"/>'
        b.append(rise(f'<g>{app(ic, xs[i] - s / 2, y - s / 2, s, col)}{pop}</g>' + text(xs[i], 160, a, 16.5, TEXT, 600, "middle") + text(xs[i], 181, c, 16.5, TEXT, 600, "middle"), .1 + i * .1, 16))
    save(out("path.svg"), "".join(b) + edge, W, H, "Machine learning, deep learning, language models, generative AI, AI products in use")


def buttons():
    def pill(name, label, w, a, c):
        save(out(name), f'<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{c}"/></linearGradient></defs>'
             f'<rect x="1" y="1" width="{w - 2}" height="50" rx="25" fill="url(#g)"/><rect x="1.500" y="1.500" width="{w - 3}" height="49" rx="24.500" stroke="#fff" stroke-opacity=".28"/>' + text(w / 2, 32, label, 17, "#fff", 600, "middle"), w, 52, label)
    pill("btn-demo.svg", "Open the live demo", 214, "#2B95FF", "#0A78EE")
    pill("btn-prototype.svg", "Open the prototype", 214, "#2B95FF", "#0A78EE")
    for name, key, label, sub, col in [("linkedin", "linkedin", "LinkedIn", "Let's connect", None), ("github", "github", "GitHub", "See the code", None), ("email", "gmail", "Email", "Write to me", ("#3FA0FF", "#0A6CF0"))]:
        w, h = 290, 84
        back, edge = panel(w, h, r=28)
        save(out(f"btn-{name}.svg"), back + app(key, 18, 17, 50, col) + text(84, 40, label, 18, TEXT, 600) + text(84, 61, sub, 14, SOFT) + text(w - 26, 51, "›", 26, FAINT, 400, "middle") + edge, w, h, f"{label}: {sub}")


def footer():
    H = 230
    back, edge = panel(W, H, r=40)
    b = [back, '<g clip-path="url(#pc)">', wallpaper(W, H, [(160, 230, 420, 230, PINK, .5), (520, -10, 420, 220, BLUE, .65), (820, 230, 380, 220, PURPLE, .6)])]
    for i, w in enumerate(["Build.", "Evaluate.", "Deploy."]):
        b.append(rise(text([243, 427, 634][i], 124, w, 50, "#fff", 700, "middle"), .15 + i * .22, 20, .9))
    b.append(text(W / 2, 162, "Thanks for scrolling this far.", 16.5, "#fff", 400, "middle", ' fill-opacity=".8"'))
    b.append(f'<rect x="{W / 2 - 70}" y="{H - 16}" width="140" height="5" rx="2.500" fill="#fff" fill-opacity=".85"/></g>{edge}')
    save(out("footer.svg"), "".join(b), W, H, "Build. Evaluate. Deploy.")


for draw in (hero, headings, about, skills, projects, experience, award, path, buttons, footer):
    draw()
