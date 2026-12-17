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
        label = (f"{entry.get('title', name)} ({entry.get('tag', 'work sample')}). {entry.get('description', '')} "
                 f"Business result: {entry.get('key_insight', '').rstrip('.')}. Contribution: {entry.get('role', '').rstrip('.')}. "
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


def dashboard_previews(items):
    # Public screenshots from the actual analysis repositories, not mockups.
    cells = []
    for item in items:
        title = escape(item["title"], quote=True)
        url = escape(item["url"], quote=True)
        cells.append(
            f'<td width="50%" valign="top"><strong>{title}</strong><br/>'
            f'<img src="{url}" width="100%" alt="{title} — screenshot from project repository"/></td>'
        )
    return "<table><tr>" + "".join(cells) + "</tr></table>"


def build_readme(config):
    p = config["profile"]
    social = p["social"]
    links = [("Portfolio", social["portfolio"]), ("LinkedIn", social["linkedin"]),
             ("Email", "mailto:" + p["email"]), ("Kaggle", social["kaggle"])]
    link_row = " &nbsp;·&nbsp; ".join(f'<a href="{escape(url, quote=True)}">{label}</a>' for label, url in links)
    lines = ['<div align="center">', "",
             themed_image("hero", "100%", f"{p['name']}, Data Analyst: SQL, Python, Power BI, Excel"),
             "", f"<p>{link_row}</p>", "", "**[Download resume (PDF)](docs/Gaurav_Nikam_Data_Analyst_Resume.pdf) · [Review six case studies](docs/case-studies.md)**", "", "</div>", "",
             "**MCA graduate (2026) · Data Analyst / Business Intelligence / MIS Reporting**",
             "", "I approach analytics by starting with the business question, validating the data, choosing the right method, and turning results into decisions. My work spans customer retention, retail profitability, e-commerce reporting, product analytics and data quality.",
             "", "**Core toolkit:** SQL (PostgreSQL, SQLite) · Python (Pandas, NumPy) · Power BI & DAX · Excel · Tableau · exploratory data analysis · KPI reporting · data visualization.",
             "", "**Open to:** entry-level Data Analyst, BI Analyst, MIS Analyst and related data/reporting roles. Available to join immediately.", "", "**Analytics approach:** define the decision and KPI → profile and validate data → analyse patterns → communicate findings and limitations → recommend measurable next steps."]
    stats_label = "; ".join(f"{number}: {label}" for number, label in p["stats_cards"])
    section(lines, "impact", "Impact at a glance", themed_image("stats", "100%", stats_label))
    lines += ["*Metrics shown are documented project or assignment results, not claims of employer production impact.*", ""]
    exp_label = " | ".join(f"{e['role']} — {e['org']}, {e['date']}, {e.get('tag','')}. {' '.join(e['bullets'])}" for e in config["experience"])
    section(lines, "experience", "Experience", themed_image("experience", "100%", exp_label))
    overrides = config["project_overrides"]
    veloop = overrides.get("VELOOP-Task01-Data-Analytics")
    if veloop:
        lines += ["**VELOOP work sample — Data readiness & product analytics blueprint**",
                  "", "Reproducible Python/SQL audit, KPI definitions, ERD, 90-field data dictionary, seven dashboard prototypes, QA evidence and stakeholder handoff. Data is simulated assignment material; production measures require authorised sources and owner approval.",
                  "", project_links(veloop.get("repo", "VELOOP-Task01-Data-Analytics"), veloop), ""]
    for i, group in enumerate(config["project_groups"]):
        items = [(n, overrides[n]) for n in group["repos"]]
        section(lines, group["asset"], group["label"], project_grid(items))
        if i == 0 and config.get("project_screenshots"):
            lines += ["**Selected dashboard evidence**", "", dashboard_previews(config["project_screenshots"]), ""]
    capabilities = config["capabilities"]
    skill_label = " | ".join(f"{x['title']}: {x['tools']}. {x['proof']}" for x in capabilities)
    section(lines, "skills", "Technical strengths & evidence", themed_image("capabilities", "100%", skill_label))
    lines += ["<details>", "<summary>Full technical toolkit</summary>", ""]
    lines += [
        "- **Data & BI:** SQL (PostgreSQL / SQLite), Excel, Power BI, DAX, Tableau, ETS forecasting, KPI definition, data quality checks, ERD and data dictionary.",
        "- **Python & visualisation:** Pandas, NumPy, Matplotlib, Seaborn, Jupyter, exploratory data analysis and feature engineering.",
        "- **Machine learning & NLP:** Scikit-learn, Logistic Regression, XGBoost, Random Forest, TF-IDF, classification, model evaluation and pipelines.",
        "- **Engineering & delivery:** Streamlit, FastAPI, Flask, HTML/CSS/JavaScript, SQLAlchemy, Next.js prototypes, pgAdmin, Git/GitHub, GitHub Actions, Vercel, Docker, Playwright; Gemini API and FFmpeg in prototype work.",
        "", "</details>", ""
    ]
    education = "; ".join(f"{e['degree']}, {e['institution']}, {e['year']}, {e['status']}" for e in config["education"])
    section(lines, "education", "Education", themed_image("education", "100%", education))
    lines += ["**Academic foundation:** MCA in computer applications and BBA-CA in business administration with computer applications; MCA capstone LexAI combined NLP, machine learning and web development.", ""]
    certs = config["certifications"]
    featured_names = set(config.get("featured_cert_names", []))
    featured = [c for c in certs if c["name"] in featured_names]
    featured_label = "; ".join(f"{c['name']} — {c['issuer']}, {c['date']}" for c in featured)
    section(lines, "certs", "Certifications & professional learning", themed_image("certs-featured", "100%", featured_label))
    other_certs = [c for c in certs if c["name"] not in featured_names]
    if other_certs:
        lines += ["<details>", f"<summary>View {len(other_certs)} additional courses, credentials and simulations</summary>", ""]
        lines += [f"- {c['name']} — {c['issuer']}, {c['date']}" for c in other_certs]
        lines += ["", "</details>", "", "*DP-203 is preparation training, not a claim of Microsoft exam certification. Virtual job simulations are not employment.*", ""]
    lines += ["[Credential register and verification status](docs/credentials.md)", ""]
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
