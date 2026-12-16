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
NAVY = "#0F2137"
INK, BODY, MUTED, DIM = "#0F172A", "#334155", "#64748B", "#94A3B8"
CARD, LINE = "#FFFFFF", "#D8DEE9"
TEAL, TEAL_L, TEAL_BG, TEAL_BD = "#0E7C86", "#6CC4CC", "#E6F4F5", "#A8D5D9"
CHIP_BG, CHIP_BD = "#F1F5F9", "#CBD5E1"
GREEN, GREEN_BG, GREEN_BD = "#157F3D", "#E7F6EC", "#9AD4AE"

DEFS = ""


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


def write(name, content):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(content)


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


# ---------------------------------------------------------------- hero
def hero():
    W, H = 1000, 320
    bars = ""
    for i, h in enumerate([55, 90, 72, 125, 100, 150, 132, 178]):
        x = 655 + i * 38
        bars += f'<rect x="{x}" y="{272 - h}" width="24" height="{h}" rx="4" fill="#2B4A6A" opacity="{0.55 + i * 0.06:.2f}"/>'
    line = "M667,205 L705,182 L743,192 L781,146 L819,158 L857,106 L895,118 L933,66"
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="5" fill="{NAVY}" stroke="{TEAL_L}" stroke-width="2.5"/>'
                   for x, y in [(667, 205), (743, 192), (819, 158), (895, 118), (933, 66)])
    body = (
        f'<rect width="{W}" height="{H}" rx="16" fill="{NAVY}"/>'
        f'<rect x="56" y="46" width="268" height="32" rx="16" fill="none" stroke="{TEAL_L}" stroke-opacity="0.6"/>'
        f'<circle cx="76" cy="62" r="5" fill="{TEAL_L}"/>'
        + text(90, 67, "OPEN TO WORK  ·  PUNE, INDIA", 12, TEAL_L, 700, 'letter-spacing="1"')
        + text(56, 146, "Gaurav Nikam", 64, "#FFFFFF", 800)
        + text(56, 196, "Data Analyst", 34, TEAL_L, 700)
        + text(56, 236, "SQL  ·  Python  ·  Power BI  ·  Excel", 19, "#B7C4D6", 500)
        + text(56, 274, "I turn messy data into decisions: dashboards, forecasts and live apps.", 15, "#8196AE")
        + f'<rect x="56" y="292" width="64" height="3" rx="1.5" fill="{TEAL_L}"/>'
        + f'<line x1="640" y1="272" x2="960" y2="272" stroke="#2B4A6A"/>'
        + f'<path d="{line}" fill="none" stroke="{TEAL_L}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>{bars}{dots}'
    )
    write("hero.svg", svg(W, H, body, "Gaurav Nikam, Data Analyst: SQL, Python, Power BI, Excel"))


# ---------------------------------------------------------------- section titles
def section_title(name, label, sub=""):
    W, H = 1000, 48
    body = (f'<rect width="{W}" height="{H}" rx="10" fill="{NAVY}"/>'
            f'<rect x="0" y="0" width="8" height="{H}" rx="4" fill="{TEAL_L}"/>'
            + text(28, 31, label.upper(), 15, "#FFFFFF", 800, 'letter-spacing="2"'))
    write(f"title-{name}.svg", svg(W, H, body, label))


def card(x, y, w, h, r=14):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{CARD}" stroke="{LINE}" stroke-width="1.5"/>'


# ---------------------------------------------------------------- stats
def stats(items):
    W, H = 1000, 164
    cw, gap = 232, 24
    body = ""
    for i, (num, label) in enumerate(items):
        x = i * (cw + gap)
        body += (card(x + 1, 4, cw - 2, H - 8)
                 + f'<rect x="{x + 22}" y="22" width="36" height="4" rx="2" fill="{TEAL}"/>'
                 + text(x + 22, 74, num, 40, INK, 800))
        body += lines_block(x + 22, 102, wrap(label, 28), 13.5, MUTED, 19, 500, 3)[0]
    write("stats.svg", svg(W, H, body, "Impact at a glance"))


# ---------------------------------------------------------------- experience
def experience(items):
    W = 1000
    y, body = 0, ""
    for it in items:
        bl = [wrap(b, 112) for b in it["bullets"]]
        h = 96 + sum(len(l) for l in bl) * 20 + len(bl) * 6 + 18
        body += (card(1, y + 4, W - 2, h - 8)
                 + f'<rect x="1" y="{y + 4}" width="6" height="{h - 8}" rx="3" fill="{TEAL}"/>'
                 + text(28, y + 40, it["role"], 21, INK, 800)
                 + text(28, y + 64, it["org"], 15, TEAL, 600)
                 + text(W - 28, y + 40, it["date"], 13, MUTED, 600, 'text-anchor="end"'))
        tag = it.get("tag")
        if tag:
            c, w = chip(W - 28 - (len(tag) * 7 + 22), y + 50, tag, TEAL_BG, TEAL_BD, TEAL, 11)
            body += c
        yy = y + 96
        for lines in bl:
            body += f'<circle cx="34" cy="{yy - 4}" r="3" fill="{TEAL}"/>'
            for j, l in enumerate(lines):
                body += text(48, yy + j * 20, l, 14, BODY)
            yy += len(lines) * 20 + 6
        y += h + 10
    write("experience.svg", svg(W, y, body, "Experience: VELOOP Rewards intern and Deloitte virtual simulation"))


# ---------------------------------------------------------------- project cards
def project_cards(overrides):
    ordered = sorted(overrides.items(), key=lambda kv: kv[1].get("order", 999))
    for i, (repo, o) in enumerate(ordered, 1):
        W, H = 488, 336
        title = o.get("title", repo)
        body = (card(1, 1, W - 2, H - 2, 16)
                + f'<rect x="24" y="1" width="{W - 48}" height="4" rx="2" fill="{TEAL}"/>'
                + text(26, 52, f"{i:02d}", 14, DIM, 800, 'letter-spacing="2"'))
        if o.get("live_url"):
            c, w = chip(W - 26 - 66, 30, "LIVE", GREEN_BG, GREEN_BD, GREEN, 11)
            body += c
        for k, l in enumerate(wrap(title, 30)[:2]):
            body += text(26, 84 + k * 28, l, 23, INK, 800)
        yy = 84 + (len(wrap(title, 30)[:2]) - 1) * 28 + 28
        d, n = lines_block(26, yy, wrap(o.get("description", ""), 58), 13, MUTED, 18, 400, 3)
        body += d
        yy += n * 18 + 14
        body += text(26, yy, "MY ROLE", 10.5, TEAL, 800, 'letter-spacing="1.5"')
        d, n = lines_block(26, yy + 18, wrap(o.get("role", ""), 62), 13, BODY, 18, 500, 3)
        body += d
        yy += 18 + n * 18 + 12
        body += text(26, yy, "RESULT", 10.5, NAVY, 800, 'letter-spacing="1.5"')
        d, n = lines_block(26, yy + 18, wrap(o.get("key_insight", ""), 62), 13, INK, 18, 600, 3)
        body += d
        x = 26
        for s_ in o.get("stack", [])[:4]:
            c, w = chip(x, H - 46, s_, size=11.5)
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
        body += card(1, y + 3, W - 2, 64, 12) + text(24, y + 41, cat, 14, TEAL, 800)
        x = 230
        for n in names:
            c, w = chip(x, y + 22, n, size=12.5)
            body += c
            x += w + 10
        y += 74
    write("skills.svg", svg(W, y, body, "Skills: " + "; ".join(f"{c}: {', '.join(n)}" for c, n in groups)))


# ---------------------------------------------------------------- certs
def certs(items):
    W, colw = 1000, 488
    rows = (len(items) + 1) // 2
    H = rows * 62 + 4
    body = ""
    for i, c in enumerate(items):
        col, row = i % 2, i // 2
        x, y = col * (colw + 24), row * 62 + 4
        name = c["name"] if len(c["name"]) <= 52 else c["name"][:50] + "…"
        body += (card(x + 1, y, colw - 2, 54, 10)
                 + f'<rect x="{x + 1}" y="{y + 12}" width="4" height="30" rx="2" fill="{TEAL}"/>'
                 + text(x + 22, y + 24, name, 14, INK, 700)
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
        body += (card(x + 1, 4, colw - 2, H - 8)
                 + f'<rect x="{x + 24}" y="4" width="{colw - 48}" height="4" rx="2" fill="{TEAL}"/>'
                 + text(x + 24, 44, deg, 24, INK, 800)
                 + text(x + colw - 24, 42, e["year"], 13, MUTED, 600, 'text-anchor="end"')
                 + text(x + 24, 68, full[:58], 13, BODY, 500)
                 + text(x + 24, 90, e["institution"][:62], 13, TEAL, 600))
    write("education.svg", svg(W, H, body, "Education: " + "; ".join(f'{e["degree"]}, {e["institution"]}, {e["year"]}' for e in items)))


# ---------------------------------------------------------------- contact
def contact():
    W, H = 1000, 140
    body = (f'<rect width="{W}" height="{H}" rx="16" fill="{NAVY}"/>'
            f'<rect x="40" y="30" width="48" height="4" rx="2" fill="{TEAL_L}"/>'
            + text(40, 70, "Let's work together", 30, "#FFFFFF", 800)
            + text(40, 98, "Open to entry-level Data Analyst, BI Analyst and MIS Analyst roles", 15, "#B7C4D6", 500)
            + text(40, 124, "gauravnikam072@gmail.com   ·   linkedin.com/in/gaurav-nikam-ds   ·   gauravnikam.vercel.app", 13.5, TEAL_L, 600))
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
