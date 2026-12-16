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
BG, CARD, LINE = "#0B1020", "#121A33", "#27315E"
TXT, MUTED, DIM = "#E8EBF7", "#9AA6CC", "#6C78A6"
C1, C2, C3 = "#6366F1", "#A855F7", "#22D3EE"
GREEN = "#34D399"

DEFS = f"""<defs>
<linearGradient id="g" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{C1}"/><stop offset="0.55" stop-color="{C2}"/><stop offset="1" stop-color="{C3}"/></linearGradient>
<linearGradient id="bgh" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0B1020"/><stop offset="0.6" stop-color="#151B3D"/><stop offset="1" stop-color="#241A52"/></linearGradient>
<linearGradient id="v" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{C1}"/><stop offset="1" stop-color="{C3}"/></linearGradient>
</defs>"""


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


def text(x, y, s, size=14, fill=TXT, weight=400, extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" fill="{fill}" '
            f'font-weight="{weight}" {extra}>{escape(s)}</text>')


def lines_block(x, y, lines, size, fill, lh, weight=400, maxlines=None):
    lines = lines[:maxlines] if maxlines else lines
    return "".join(text(x, y + i * lh, l, size, fill, weight) for i, l in enumerate(lines)), len(lines)


def chip(x, y, label, fill="#1B2550", stroke=LINE, color="#C7D0F5", size=12):
    w = int(len(label) * size * 0.58 + 22)
    return (f'<rect x="{x}" y="{y}" width="{w}" height="26" rx="13" fill="{fill}" stroke="{stroke}"/>'
            + text(x + 11, y + 17.5, label, size, color, 500)), w


def write(name, content):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(content)


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


# ---------------------------------------------------------------- hero
def hero():
    W, H = 1000, 330
    bars = ""
    heights = [60, 95, 75, 130, 105, 160, 140, 190]
    for i, h in enumerate(heights):
        x = 655 + i * 38
        bars += f'<rect x="{x}" y="{285 - h}" width="24" height="{h}" rx="6" fill="url(#v)" opacity="{0.35 + i * 0.08:.2f}"/>'
    line = "M655,215 L693,190 L731,200 L769,150 L807,165 L845,110 L883,125 L921,70"
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="5" fill="{BG}" stroke="{C3}" stroke-width="2.5"/>'
                   for x, y in [(655, 215), (731, 200), (807, 165), (883, 125), (921, 70)])
    grid = "".join(f'<circle cx="{40 + i * 40}" cy="{40 + j * 40}" r="1.3" fill="#ffffff" opacity="0.07"/>'
                   for i in range(25) for j in range(8))
    body = (
        f'<rect width="{W}" height="{H}" rx="22" fill="url(#bgh)"/>{grid}'
        f'<circle cx="930" cy="40" r="170" fill="{C2}" opacity="0.10"/><circle cx="60" cy="320" r="150" fill="{C1}" opacity="0.12"/>'
        f'<rect x="56" y="48" width="268" height="32" rx="16" fill="#0F2A2A" stroke="{GREEN}" stroke-opacity="0.5"/>'
        f'<circle cx="76" cy="64" r="5" fill="{GREEN}"/>'
        + text(90, 69, "OPEN TO WORK  ·  PUNE, INDIA", 12, GREEN, 700, 'letter-spacing="1"')
        + text(56, 150, "Gaurav Nikam", 66, "#FFFFFF", 800)
        + text(56, 202, "Data Analyst", 38, "url(#g)", 700)
        + text(56, 242, "SQL  ·  Python  ·  Power BI  ·  Excel", 20, MUTED, 500)
        + text(56, 280, "I turn messy data into decisions: dashboards, forecasts and live apps.", 15, DIM)
        + f'<path d="{line}" fill="none" stroke="{C3}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>{bars}{dots}'
    )
    write("hero.svg", svg(W, H, body, "Gaurav Nikam, Data Analyst: SQL, Python, Power BI, Excel"))


# ---------------------------------------------------------------- section titles
def section_title(name, label, sub=""):
    W, H = 1000, 64
    body = (f'<rect x="0" y="14" width="6" height="36" rx="3" fill="url(#g)"/>'
            + text(22, 40, label, 28, TXT, 800)
            + (text(22 + len(label) * 16.5 + 14, 40, sub, 14, DIM, 500) if sub else "")
            + f'<rect x="0" y="60" width="1000" height="1.5" fill="{LINE}"/>')
    write(f"title-{name}.svg", svg(W, H, body, label))


# ---------------------------------------------------------------- stats
def stats(items):
    W, H = 1000, 170
    cw, gap = 232, 24
    body = ""
    for i, (num, label) in enumerate(items):
        x = i * (cw + gap)
        body += (f'<rect x="{x}" y="4" width="{cw}" height="{H - 8}" rx="18" fill="{CARD}" stroke="{LINE}"/>'
                 f'<rect x="{x}" y="4" width="{cw}" height="5" rx="2.5" fill="url(#g)"/>'
                 + text(x + 22, 72, num, 42, "url(#g)", 800))
        body += lines_block(x + 22, 104, wrap(label, 28), 13.5, MUTED, 19, 500, 3)[0]
    write("stats.svg", svg(W, H, body, "Impact at a glance"))


# ---------------------------------------------------------------- experience
def experience(items):
    W = 1000
    y, body = 0, ""
    for it in items:
        bl = [wrap(b, 112) for b in it["bullets"]]
        h = 96 + sum(len(l) for l in bl) * 20 + len(bl) * 6 + 18
        body += (f'<rect x="0" y="{y + 4}" width="{W}" height="{h - 8}" rx="18" fill="{CARD}" stroke="{LINE}"/>'
                 f'<rect x="0" y="{y + 4}" width="6" height="{h - 8}" rx="3" fill="url(#g)"/>'
                 + text(28, y + 40, it["role"], 21, "#FFFFFF", 800)
                 + text(28, y + 64, it["org"], 15, C3, 600)
                 + text(W - 28, y + 40, it["date"], 13, MUTED, 600, 'text-anchor="end"'))
        tag = it.get("tag")
        if tag:
            c, w = chip(W - 28 - (len(tag) * 7 + 22), y + 50, tag, "#241A52", C2, "#D6C2FF", 11)
            body += c
        yy = y + 96
        for lines in bl:
            body += f'<circle cx="34" cy="{yy - 4}" r="3" fill="{C3}"/>'
            for j, l in enumerate(lines):
                body += text(48, yy + j * 20, l, 14, "#CDD5F2")
            yy += len(lines) * 20 + 6
        y += h + 10
    write("experience.svg", svg(W, y, body, "Experience: VELOOP Rewards intern and Deloitte virtual simulation"))


# ---------------------------------------------------------------- project cards
def project_cards(overrides):
    ordered = sorted(overrides.items(), key=lambda kv: kv[1].get("order", 999))
    for i, (repo, o) in enumerate(ordered, 1):
        W, H = 488, 336
        title = o.get("title", repo)
        body = (f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="20" fill="{CARD}" stroke="{LINE}"/>'
                f'<rect x="24" y="1" width="{W - 48}" height="5" rx="2.5" fill="url(#g)"/>'
                + text(26, 52, f"{i:02d}", 14, DIM, 800, 'letter-spacing="2"'))
        if o.get("live_url"):
            c, w = chip(W - 26 - 66, 30, "LIVE", "#0F2A2A", GREEN, GREEN, 11)
            body += c
        for k, l in enumerate(wrap(title, 30)[:2]):
            body += text(26, 84 + k * 28, l, 23, "#FFFFFF", 800)
        yy = 84 + (len(wrap(title, 30)[:2]) - 1) * 28 + 28
        d, n = lines_block(26, yy, wrap(o.get("description", ""), 58), 13, MUTED, 18, 400, 3)
        body += d
        yy += n * 18 + 14
        body += text(26, yy, "MY ROLE", 10.5, C3, 800, 'letter-spacing="1.5"')
        d, n = lines_block(26, yy + 18, wrap(o.get("role", ""), 62), 13, "#DDE3FA", 18, 500, 3)
        body += d
        yy += 18 + n * 18 + 12
        body += text(26, yy, "RESULT", 10.5, C2, 800, 'letter-spacing="1.5"')
        d, n = lines_block(26, yy + 18, wrap(o.get("key_insight", ""), 62), 13, "#DDE3FA", 18, 500, 3)
        body += d
        x = 26
        for s in o.get("stack", [])[:4]:
            c, w = chip(x, H - 46, s, size=11.5)
            if x + w > W - 20:
                break
            body += c
            x += w + 8
        write(f"project-{slug(repo)}.svg", svg(W, H, body, f"{title}. {o.get('key_insight', '')}"))


# ---------------------------------------------------------------- skills
def skills(groups):
    W = 1000
    y, body = 0, ""
    for cat, names in groups:
        body += (f'<rect x="0" y="{y + 3}" width="{W}" height="64" rx="16" fill="{CARD}" stroke="{LINE}"/>'
                 + text(24, y + 41, cat, 14, C3, 800, 'letter-spacing="0.5"'))
        x = 230
        for n in names:
            c, w = chip(x, y + 22, n, size=12.5)
            body += c
            x += w + 10
        y += 74
    write("skills.svg", svg(W, y, body, "Skills: " + "; ".join(f"{c}: {', '.join(n)}" for c, n in groups)))


# ---------------------------------------------------------------- certs
ISS = {"DataCamp": "#34D399", "HackerRank": "#22C55E", "IBM": "#6366F1", "Google": "#F59E0B", "Forage": "#A855F7"}


def certs(items):
    W, colw = 1000, 488
    rows = (len(items) + 1) // 2
    H = rows * 62 + 4
    body = ""
    for i, c in enumerate(items):
        col, row = i % 2, i // 2
        x, y = col * (colw + 24), row * 62 + 4
        color = ISS.get(c["issuer"], C1)
        name = c["name"] if len(c["name"]) <= 52 else c["name"][:50] + "…"
        body += (f'<rect x="{x}" y="{y}" width="{colw}" height="54" rx="14" fill="{CARD}" stroke="{LINE}"/>'
                 f'<rect x="{x}" y="{y + 12}" width="4" height="30" rx="2" fill="{color}"/>'
                 + text(x + 22, y + 24, name, 14, "#FFFFFF", 700)
                 + text(x + 22, y + 43, f'{c["issuer"]}  ·  {c["date"]}', 12, MUTED, 500))
    write("certs.svg", svg(W, H, body, "Certifications: " + "; ".join(f'{c["name"]} ({c["issuer"]}, {c["date"]})' for c in items)))


# ---------------------------------------------------------------- education
def education(items):
    W, colw, H = 1000, 488, 118
    body = ""
    for i, e in enumerate(items[:2]):
        x = i * (colw + 24)
        deg = e["degree"].split("—")[0].strip()
        full = e["degree"].split("—")[-1].strip()
        body += (f'<rect x="{x}" y="4" width="{colw}" height="{H - 8}" rx="18" fill="{CARD}" stroke="{LINE}"/>'
                 f'<rect x="{x}" y="4" width="{colw}" height="5" rx="2.5" fill="url(#g)"/>'
                 + text(x + 24, 44, deg, 24, "#FFFFFF", 800)
                 + text(x + colw - 24, 42, e["year"], 13, MUTED, 600, 'text-anchor="end"')
                 + text(x + 24, 68, full[:58], 13, "#CDD5F2", 500)
                 + text(x + 24, 90, e["institution"][:62], 13, C3, 600))
    write("education.svg", svg(W, H, body, "Education: " + "; ".join(f'{e["degree"]}, {e["institution"]}, {e["year"]}' for e in items)))


# ---------------------------------------------------------------- contact
def contact():
    W, H = 1000, 150
    body = (f'<rect width="{W}" height="{H}" rx="22" fill="url(#bgh)"/>'
            f'<circle cx="900" cy="30" r="130" fill="{C2}" opacity="0.14"/>'
            + text(40, 62, "Let's work together", 32, "#FFFFFF", 800)
            + text(40, 96, "Open to entry-level Data Analyst, BI Analyst and MIS Analyst roles", 16, MUTED, 500)
            + text(40, 124, "gauravnikam072@gmail.com   ·   linkedin.com/in/gaurav-nikam-ds   ·   gauravnikam.vercel.app", 14, C3, 600))
    write("contact.svg", svg(W, H, body, "Contact: gauravnikam072@gmail.com, linkedin.com/in/gaurav-nikam-ds"))


def main():
    cfg = json.load(open("portfolio.json", encoding="utf-8"))
    hero()
    for n, l in [("impact", "Impact at a glance"), ("about", "About me"), ("experience", "Experience"),
                 ("projects", "Featured projects"), ("skills", "Skills"), ("certs", "Certifications"),
                 ("education", "Education")]:
        section_title(n, l)
    stats(cfg["profile"]["stats_cards"])
    experience(cfg["experience"])
    project_cards(cfg["project_overrides"])
    groups = {}
    for s in cfg["skills"]:
        groups.setdefault(s["category"], []).append(s["name"])
    skills(list(groups.items()))
    certs(cfg["certifications"])
    education(cfg["education"])
    contact()
    print("✅ assets/ regenerated")


if __name__ == "__main__":
    main()
