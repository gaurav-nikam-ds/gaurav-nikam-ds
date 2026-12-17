"""
build_assets.py
Generates the designed SVG graphics used by README.md (hero, section titles,
stat cards, experience cards, project cards, skills, certifications, education,
contact). Everything is read from portfolio.json, so edit that file and re-run:
    python build_assets.py
"""
import json
import os
import re
from xml.sax.saxutils import escape

OUT = "assets"
FONT = "'Segoe UI','Helvetica Neue',Arial,sans-serif"
INK, BODY, MUTED, DIM = "#0F172A", "#334155", "#64748B", "#94A3B8"
CARD, LINE = "#FFFFFF", "#DCE3EC"
DEEP, TEAL = "#064E4B", "#0F766E"
AMBER, AMBER_L = "#F59E0B", "#FCD34D"
# accent sets: main colour, soft background, border
ACC = [
    {"m": "#0F766E", "bg": "#E3F5F1", "bd": "#9ED8CD"},   # teal
    {"m": "#B45309", "bg": "#FEF3D7", "bd": "#F5CC7A"},   # amber
    {"m": "#0369A1", "bg": "#E1F1FB", "bd": "#8CC8EA"},   # sky
    {"m": "#15803D", "bg": "#E2F6E8", "bd": "#8FD3A8"},   # green
]
CHIP_BG, CHIP_BD = "#F1F5F9", "#CBD5E1"
GREEN, GREEN_BG, GREEN_BD = "#15803D", "#E2F6E8", "#8FD3A8"

DEFS = ("<defs><linearGradient id=\"hg\" x1=\"0\" y1=\"0\" x2=\"1\" y2=\"1\">"
        "<stop offset=\"0\" stop-color=\"#042F2E\"/><stop offset=\"0.55\" stop-color=\"#0B5F5A\"/>"
        "<stop offset=\"1\" stop-color=\"#0F766E\"/></linearGradient></defs>")


def svg(w, h, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{escape(title)}"><title>{escape(title)}</title>{DEFS}{body}</svg>')


def wrap(text, n):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > n and cur:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        lines.append(cur)
    return lines


def text(x, y, s, size=14, fill=INK, weight=400, extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" fill="{fill}" '
            f'font-weight="{weight}" {extra}>{escape(s)}</text>')


def lines_block(x, y, lines, size, fill, lh, weight=400, maxlines=None):
    lines = lines[:maxlines] if maxlines else lines
    return "".join(text(x, y + i * lh, l, size, fill, weight) for i, l in enumerate(lines)), len(lines)


def chip(x, y, label, fill=CHIP_BG, stroke=CHIP_BD, color=BODY, size=12):
    w = int(len(label) * size * 0.58 + 22)
    return (f'<rect x="{x}" y="{y}" width="{w}" height="26" rx="13" fill="{fill}" stroke="{stroke}"/>'
            + text(x + 11, y + 17.5, label, size, color, 500)), w


# Keep the layout fixed and produce a matched pair of theme assets.
# GitHub's #gh-{light,dark}-mode-only image fragments select the active version.
LIGHT = {
    "#0F172A": "#102D33", "#334155": "#39515B", "#64748B": "#526B74",
    "#DCE3EC": "#CCDCD9", "#064E4B": "#E3F1ED", "#F59E0B": "#0F766E",
    "#E3F5F1": "#E2F2EE", "#9ED8CD": "#C0DCD5",
    "#B45309": "#356761", "#FEF3D7": "#EAF2EF", "#F5CC7A": "#C4D8D0",
    "#0369A1": "#285C70", "#E1F1FB": "#E8F1F4", "#8CC8EA": "#C6DDE4",
    "#15803D": "#286C57", "#E2F6E8": "#E7F2EC", "#8FD3A8": "#C2DCCF",
}
DARK = {
    "#0F172A": "#F0F6FC", "#334155": "#CDD7DF", "#64748B": "#B2C1CB",
    "#DCE3EC": "#46717D", "#064E4B": "#194E58", "#F59E0B": "#5EEAD4",
    "#0F766E": "#5EEAD4", "#E3F5F1": "#1B4546", "#9ED8CD": "#4F7770",
    "#B45309": "#E4C77A", "#FEF3D7": "#514632", "#F5CC7A": "#88744B",
    "#0369A1": "#8CCDE8", "#E1F1FB": "#254B61", "#8CC8EA": "#4B7790",
    "#15803D": "#9BDBB4", "#E2F6E8": "#254936", "#8FD3A8": "#54836A",
}


def theme_svg(name, content, theme):
    if name == "hero.svg" and theme == "dark":
        return content  # retain the original dark hero exactly
    palette = LIGHT if theme == "light" else DARK
    surface = "#F8FAFC" if theme == "light" else "#193843"
    content = re.sub(r'(<rect\b[^>]*?fill=")#FFFFFF(")',
                     lambda m: m[1] + surface + m[2], content)
    if theme == "light" and name.startswith("title-"):
        content = content.replace('fill="#FFFFFF"', 'fill="#164E49"')
    if name in {"hero.svg", "contact.svg"}:
        if theme == "light":
            # Soft mint gradient, high-contrast dark typography and teal chart.
            gradient = {"#042F2E": "#EAF5F1", "#0B5F5A": "#DCECE7", "#0F766E": "#CFE5DF"}
            extra = {"#FFFFFF": "#164E49", "#CDEBE7": "#39515B",
                     "#FCD34D": "#0F766E", "#F59E0B": "#0F766E",
                     "#9CCFC9": "#426761", "#0A3F3C": "#D8ECE5",
                     "#2FA39A": "#398E82", "#0B5F5A": "#164E49"}
        else:
            gradient = {"#042F2E": "#19262B", "#0B5F5A": "#20373B", "#0F766E": "#234748"}
            extra = {"#CDEBE7": "#D1E5E1", "#FCD34D": "#5EEAD4"}
        content = re.sub(r'stop-color="(#[0-9A-F]{6})"',
                         lambda m: 'stop-color="' + gradient.get(m[1], m[1]) + '"', content)
        palette = {**palette, **extra}
    else:
        # Retain neutral gradient definitions in cards; they are not used as fills.
        content = re.sub(r'stop-color="(#[0-9A-F]{6})"',
                         lambda m: 'stop-color="' + m[1].lower() + '"', content)
    return re.sub(r'#[0-9A-F]{6}\b', lambda m: palette.get(m[0], m[0]), content)


def write_raw(name, content):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(content)


def write(name, content):
    write_raw(name, theme_svg(name, content, "light"))
    write_raw(name.replace(".svg", "-dark.svg"), theme_svg(name, content, "dark"))


def action_buttons():
    options = [
        ("source", "Source code", "#34545F", "#63838B", "#FFFFFF",
         '<path d="m11 13-4 4 4 4m8-8 4 4-4 4m-3-10-2 12"/>'),
        ("live", "Live demo", "#0F766E", "#2D958A", "#FFFFFF",
         '<path d="M11 12H7v11h11v-4M15 11h8v8M23 11l-11 11"/>'),
    ]
    for name, label, bg, border, color, icon in options:
        body = (f'<rect x=".75" y=".75" width="132.5" height="32.5" rx="8" fill="{bg}" stroke="{border}" stroke-width="1.5"/>'
                + f'<g fill="none" stroke="{color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" transform="translate(3 0)">{icon}</g>'
                + text(34, 22, label, 13, color, 700))
        write_raw(f"button-{name}.svg", svg(134, 34, body, label))


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


# ---------------------------------------------------------------- hero
def hero():
    W, H = 1000, 320
    bars = ""
    for i, h in enumerate([55, 90, 72, 125, 100, 150, 132, 178]):
        x = 655 + i * 38
        col = AMBER if i == 7 else "#2FA39A"
        op = 1 if i == 7 else 0.35 + i * 0.07
        bars += f'<rect x="{x}" y="{272 - h}" width="24" height="{h}" rx="4" fill="{col}" opacity="{op:.2f}"/>'
    line = "M667,205 L705,182 L743,192 L781,146 L819,158 L857,106 L895,118 L933,66"
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="5" fill="#0B5F5A" stroke="{AMBER_L}" stroke-width="2.5"/>'
                   for x, y in [(667, 205), (743, 192), (819, 158), (895, 118), (933, 66)])
    body = (
        f'<rect width="{W}" height="{H}" rx="16" fill="url(#hg)"/>'
        f'<rect x="56" y="46" width="268" height="32" rx="16" fill="#0A3F3C" stroke="{AMBER_L}" stroke-opacity="0.7"/>'
        f'<circle cx="76" cy="62" r="5" fill="{AMBER_L}"/>'
        + text(90, 67, "OPEN TO WORK  ·  ENTRY LEVEL", 12, AMBER_L, 700, 'letter-spacing="1"')
        + text(56, 146, "Gaurav Nikam", 64, "#FFFFFF", 800)
        + text(56, 196, "Data Analyst", 34, AMBER_L, 700)
        + text(56, 236, "SQL  ·  Python  ·  Power BI  ·  Excel", 19, "#CDEBE7", 500)
        + text(56, 274, "Business questions  →  clean data  →  decisions.", 15, "#9CCFC9")
        + f'<rect x="56" y="292" width="64" height="3" rx="1.5" fill="{AMBER}"/>'
        + f'<line x1="640" y1="272" x2="960" y2="272" stroke="#2FA39A" stroke-opacity="0.5"/>'
        + f'<path d="{line}" fill="none" stroke="{AMBER_L}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>{bars}{dots}'
    )
    write("hero.svg", svg(W, H, body, "Gaurav Nikam, Data Analyst: SQL, Python, Power BI, Excel"))


# ---------------------------------------------------------------- section titles
def section_title(name, label, sub=""):
    W, H = 1000, 48
    body = (f'<rect width="{W}" height="{H}" rx="10" fill="{DEEP}"/>'
            f'<rect x="0" y="0" width="8" height="{H}" rx="4" fill="{AMBER}"/>'
            + text(28, 31, label.upper(), 15, "#FFFFFF", 800, 'letter-spacing="2"'))
    write(f"title-{name}.svg", svg(W, H, body, label))


def card(x, y, w, h, r=14, fill=CARD, stroke=LINE):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'


# ---------------------------------------------------------------- stats
def stats(items):
    W, H = 1000, 164
    cw, gap = 232, 24
    body = ""
    for i, (num, label) in enumerate(items):
        a = ACC[i % 4]
        x = i * (cw + gap)
        body += (card(x + 1, 4, cw - 2, H - 8, 14, a["bg"], a["bd"])
                 + f'<rect x="{x + 22}" y="22" width="36" height="4" rx="2" fill="{a["m"]}"/>'
                 + text(x + 22, 74, num, 40, a["m"], 800))
        body += lines_block(x + 22, 102, wrap(label, 28), 13.5, BODY, 19, 500, 3)[0]
    write("stats.svg", svg(W, H, body, "Impact at a glance"))


# ---------------------------------------------------------------- experience
def experience(items):
    W = 1000
    y, body = 0, ""
    for n, it in enumerate(items):
        a = ACC[[0, 1][n % 2]]
        bl = [wrap(b, 112) for b in it["bullets"]]
        h = 96 + sum(len(l) for l in bl) * 20 + len(bl) * 6 + 18
        body += (card(1, y + 4, W - 2, h - 8)
                 + f'<rect x="1" y="{y + 4}" width="6" height="{h - 8}" rx="3" fill="{a["m"]}"/>'
                 + text(28, y + 40, it["role"], 21, INK, 800)
                 + text(28, y + 64, it["org"], 15, a["m"], 700)
                 + text(W - 28, y + 40, it["date"], 13, MUTED, 600, 'text-anchor="end"'))
        tag = it.get("tag")
        if tag:
            c, w = chip(W - 28 - (len(tag) * 7 + 22), y + 50, tag, a["bg"], a["bd"], a["m"], 11)
            body += c
        yy = y + 96
        for lines in bl:
            body += f'<circle cx="34" cy="{yy - 4}" r="3" fill="{a["m"]}"/>'
            for j, l in enumerate(lines):
                body += text(48, yy + j * 20, l, 14, BODY)
            yy += len(lines) * 20 + 6
        y += h + 10
    write("experience.svg", svg(W, y, body, "Experience: VELOOP Rewards intern and Deloitte virtual simulation"))


# ---------------------------------------------------------------- project cards
def project_cards(overrides):
    ordered = sorted(overrides.items(), key=lambda kv: kv[1].get("order", 999))
    for i, (repo, o) in enumerate(ordered):
        a = ACC[i % 4]
        W, H = 488, 368
        title = o.get("title", repo)
        body = (card(1, 1, W - 2, H - 2, 16)
                + f'<rect x="22" y="1" width="{W - 44}" height="5" rx="2.5" fill="{a["m"]}"/>')
        body += text(24, 30, o.get("tag", "WORK SAMPLE"), 10.5, a["m"], 800, 'letter-spacing="1.3"')
        title_lines = wrap(title, 32)
        for k, line in enumerate(title_lines):
            body += text(24, 58 + k * 25, line, 22, INK, 800)
        y = 58 + (len(title_lines) - 1) * 25 + 28
        block, n = lines_block(24, y, wrap(o.get("description", ""), 62), 13, MUTED, 17, 400)
        body += block
        y += (n - 1) * 17 + 26
        body += text(24, y, "RESULT / EVIDENCE", 10.5, a["m"], 800, 'letter-spacing="1.2"')
        block, n = lines_block(24, y + 18, wrap(o.get("key_insight", ""), 61), 13, INK, 17, 700)
        body += block
        y += 18 + (n - 1) * 17 + 28
        body += text(24, y, "CONTRIBUTION", 10.5, a["m"], 800, 'letter-spacing="1.2"')
        block, n = lines_block(24, y + 18, wrap(o.get("role", ""), 62), 13, BODY, 17, 500)
        body += block
        x = 24
        for skill in o.get("stack", []):
            c, width = chip(x, H - 42, skill, a["bg"], a["bd"], a["m"], 11.5)
            if x + width > W - 20:
                break
            body += c
            x += width + 8
        if y + 18 + (n - 1)*17 > H - 48:
            raise ValueError(f"Project card text exceeds its layout: {repo}")
        write(f"project-{slug(repo)}.svg", svg(W, H, body, f"{title}. {o.get('key_insight', '')}"))


# ---------------------------------------------------------------- skills
def skills(groups):
    W = 1000
    y, body = 0, ""
    for n, (cat, names) in enumerate(groups):
        a = ACC[n % 4]
        body += (card(1, y + 3, W - 2, 64, 12)
                 + f'<rect x="1" y="{y + 3}" width="6" height="64" rx="3" fill="{a["m"]}"/>'
                 + text(26, y + 41, cat, 14, a["m"], 800))
        x = 230
        for nm in names:
            c, w = chip(x, y + 22, nm, a["bg"], a["bd"], a["m"], 12.5)
            body += c
            x += w + 10
        y += 74
    write("skills.svg", svg(W, y, body, "Skills: " + "; ".join(f"{c}: {', '.join(n)}" for c, n in groups)))

def capabilities(items):
    W, row_h = 1000, 116
    body = ""
    for i, item in enumerate(items):
        a = ACC[i % 4]
        y = i * row_h
        body += card(1, y + 3, W - 2, row_h - 9, 12)
        body += f'<rect x="1" y="{y+3}" width="6" height="{row_h-9}" rx="3" fill="{a["m"]}"/>'
        body += text(25, y + 31, item["title"], 17, INK, 800)
        body += text(25, y + 55, item["tools"], 13.5, a["m"], 700)
        body += lines_block(25, y + 80, wrap(item["proof"], 130), 13.5, BODY, 17, 500)[0]
    label = " | ".join(f'{x["title"]}: {x["tools"]}. {x["proof"]}' for x in items)
    write("capabilities.svg", svg(W, row_h*len(items), body, label))


# ---------------------------------------------------------------- certs
def certs(items, asset="certs.svg"):
    W, colw = 1000, 488
    rows = (len(items) + 1) // 2
    H = rows * 62 + 4
    body = ""
    issuers = []
    for c in items:
        if c["issuer"] not in issuers:
            issuers.append(c["issuer"])
    for i, c in enumerate(items):
        a = ACC[issuers.index(c["issuer"]) % 4]
        col, row = i % 2, i // 2
        x, y = col * (colw + 24), row * 62 + 4
        name = c["name"] if len(c["name"]) <= 52 else c["name"][:50] + "…"
        body += (card(x + 1, y, colw - 2, 54, 10)
                 + f'<rect x="{x + 1}" y="{y + 10}" width="5" height="34" rx="2.5" fill="{a["m"]}"/>'
                 + text(x + 22, y + 24, name, 14, INK, 700)
                 + text(x + 22, y + 43, f'{c["issuer"]}  ·  {c["date"]}', 12, a["m"], 600))
    write(asset, svg(W, H, body, "Certifications: " + "; ".join(f'{c["name"]} ({c["issuer"]}, {c["date"]})' for c in items)))


# ---------------------------------------------------------------- education
def education(items):
    W, colw, H = 1000, 488, 118
    body = ""
    for i, e in enumerate(items[:2]):
        a = ACC[i % 2]
        x = i * (colw + 24)
        deg = e["degree"].split("—")[0].strip()
        full = e["degree"].split("—")[-1].strip()
        body += (card(x + 1, 4, colw - 2, H - 8, 14, a["bg"], a["bd"])
                 + text(x + 24, 44, deg, 24, INK, 800)
                 + text(x + colw - 24, 42, e["year"], 13, a["m"], 700, 'text-anchor="end"')
                 + text(x + 24, 68, full[:58], 13, BODY, 500)
                 + text(x + 24, 90, e["institution"][:62], 13, a["m"], 700))
    write("education.svg", svg(W, H, body, "Education: " + "; ".join(f'{e["degree"]}, {e["institution"]}, {e["year"]}' for e in items)))


# ---------------------------------------------------------------- contact
def contact():
    W, H = 1000, 112
    body = (f'<rect width="{W}" height="{H}" rx="16" fill="url(#hg)"/>'
            f'<rect x="40" y="30" width="48" height="4" rx="2" fill="{AMBER}"/>'
            + text(40, 70, "Let's work together", 30, "#FFFFFF", 800)
            + text(40, 94, "Open to entry-level Data Analyst, BI Analyst and MIS Analyst roles", 15, "#CDEBE7", 500))
    write("contact.svg", svg(W, H, body, "Contact: gauravnikam072@gmail.com, linkedin.com/in/gaurav-nikam-ds"))


def main():
    cfg = json.load(open("portfolio.json", encoding="utf-8"))
    hero()
    for n, l in [("impact", "Impact at a glance"), ("about", "About me"), ("experience", "Experience"),
                 ("projects", "Featured analytics case studies"), ("research", "Applied analysis & continuous practice"), ("additional", "Predictive analytics & NLP applications"), ("engineering", "Additional product engineering"), ("skills", "Technical strengths & evidence"), ("certs", "Certifications & professional learning"),
                 ("education", "Education")]:
        section_title(n, l)
    stats(cfg["profile"]["stats_cards"])
    experience(cfg["experience"])
    project_cards(cfg["project_overrides"])
    groups = {}
    for s in cfg["skills"]:
        groups.setdefault(s["category"], []).append(s["name"])
    skills(list(groups.items()))
    if cfg.get("capabilities"):
        capabilities(cfg["capabilities"])
    certs(cfg["certifications"])
    featured = set(cfg.get("featured_cert_names", []))
    certs([item for item in cfg["certifications"] if item["name"] in featured], "certs-featured.svg")
    education(cfg["education"])
    contact()
    action_buttons()
    print("✅ assets/ regenerated")


if __name__ == "__main__":
    main()
