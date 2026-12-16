"""Generate the visual, theme-aware profile from portfolio.json.

Section graphics are deliberately unlinked so GitHub can hide its generated
image wrappers using the theme fragments. Clickable action images never have
theme twins inside the same anchor.
"""
import json
import os
from html import escape
from pathlib import Path

USERNAME = os.environ.get("GITHUB_USERNAME", "gaurav-nikam-ds")
CONFIG_PATH = Path("portfolio.json")
README_PATH = Path("README.md")


def themed_image(name, width, label):
    label = escape(label, quote=True)
    return (
        f'<img src="assets/{name}.svg#gh-light-mode-only" width="{width}" alt="{label}"/>'
        f'<img src="assets/{name}-dark.svg#gh-dark-mode-only" width="{width}" alt="{label}"/>'
    )


def action_link(url, kind, label):
    return (f'<a href="{escape(url, quote=True)}">'
            f'<img src="assets/button-{kind}.svg" width="112" alt="{label}"/></a>')


def project_links(repo, entry):
    source = action_link(f"https://github.com/{USERNAME}/{repo}", "source", "Source code")
    if entry.get("live_url"):
        return action_link(entry["live_url"], "live", "Live demo") + " " + source
    return source


def project_grid(items):
    from build_assets import slug
    cells = []
    for name, entry in items:
        repo = entry.get("repo", name)
        label = (f"{entry.get('title', name)}. {entry.get('description', '')} "
                 f"Business result: {entry.get('key_insight', '')}. Contribution: {entry.get('role', '')}. "
                 f"Tools: {', '.join(entry.get('stack', []))}.")
        # Do not wrap the two theme variants in a shared anchor.
        image = themed_image("project-" + slug(name), "100%", label)
        cells.append(f'<td width="50%" valign="top">{image}<p align="center">{project_links(repo, entry)}</p></td>')
    rows = []
    for i in range(0, len(cells), 2):
        row = cells[i:i+2]
        rows.append("<tr>" + "".join(row) + "</tr>")
    return "<table>\n" + "\n".join(rows) + "\n</table>"


def section(lines, asset, label, body=None):
    lines += ["", themed_image("title-" + asset, "100%", label), ""]
    if body:
        lines += [body, ""]


def build_readme(config):
    p = config["profile"]
    social = p["social"]
    links = [("Portfolio", social["portfolio"]), ("LinkedIn", social["linkedin"]),
             ("Email", "mailto:" + p["email"]), ("Kaggle", social["kaggle"])]
    link_row = " &nbsp;·&nbsp; ".join(f'<a href="{escape(url, quote=True)}">{label}</a>' for label, url in links)
    lines = ['<div align="center">', "",
             themed_image("hero", "100%", f"{p['name']}, Data Analyst: SQL, Python, Power BI, Excel"),
             "", f"<p>{link_row}</p>", "", "</div>", "",
             "MCA graduate focused on **e-commerce and business analytics**. I turn raw data into business insights through SQL, Python, Power BI, Excel, dashboards, forecasts and live apps.",
             "", "**Open to:** entry-level Data Analyst, BI Analyst or MIS Analyst roles in Pune, Nashik or remote."]
    stats_label = "; ".join(f"{number}: {label}" for number, label in p["stats_cards"])
    section(lines, "impact", "Impact at a glance", themed_image("stats", "100%", stats_label))
    exp_label = " | ".join(f"{e['role']} — {e['org']}, {e['date']}, {e.get('tag','')}. {' '.join(e['bullets'])}" for e in config["experience"])
    section(lines, "experience", "Experience", themed_image("experience", "100%", exp_label))
    overrides = config["project_overrides"]
    veloop = overrides.get("VELOOP-Task01-Data-Analytics")
    if veloop:
        lines += ["**Internship project:** " + veloop["title"] + " — " + veloop["key_insight"] + ".",
                  "**Tools:** " + " · ".join(veloop["stack"]), "",
                  project_links(veloop.get("repo", "veloop-task01-data-analytics"), veloop), ""]
    ordered = sorted(overrides.items(), key=lambda kv: kv[1].get("order", 999))
    secondary = {"diabetes-prediction-app", "LexAI"}
    primary = [(n, e) for n,e in ordered if n not in secondary and n != "VELOOP-Task01-Data-Analytics"]
    other = [(n,e) for n,e in ordered if n in secondary]
    section(lines, "projects", "Featured analytics projects", project_grid(primary))
    if other:
        section(lines, "additional", "Additional technical projects", project_grid(other))
    groups = {}
    for s in config["skills"]:
        groups.setdefault(s["category"], []).append(s["name"])
    section(lines, "skills", "Technical skills", themed_image("skills", "100%", "; ".join(f"{k}: {', '.join(v)}" for k,v in groups.items())))
    education = "; ".join(f"{e['degree']}, {e['institution']}, {e['year']}, {e['status']}" for e in config["education"])
    section(lines, "education", "Education", themed_image("education", "100%", education))
    certs = config["certifications"]
    featured = "; ".join(f"{c['name']} — {c['issuer']}, {c['date']}" for c in certs[:3])
    section(lines, "certs", "Certifications", themed_image("certs-featured", "100%", featured))
    other_certs = certs[3:]
    if other_certs:
        lines += ["<details>", f"<summary>View {len(other_certs)} additional certifications and simulations</summary>", ""]
        lines += [f"- {c['name']} — {c['issuer']}, {c['date']}" for c in other_certs]
        lines += ["", "</details>", ""]
    lines += ["", themed_image("contact", "100%", "Let's work together — open to Data Analyst, BI Analyst and MIS Analyst roles"), ""]
    return "\n".join(lines)


def main():
    import build_assets
    build_assets.main()
    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    README_PATH.write_text(build_readme(cfg), encoding="utf-8")
    print("README and visual theme assets regenerated.")


if __name__ == "__main__":
    main()
