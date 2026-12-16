"""Generate the recruiter-facing GitHub README from portfolio.json.

The README uses native Markdown for content, with a theme-aware banner and
action buttons. GitHub's own styling handles text and tables in both modes.
"""
import json
import os
from html import escape
from pathlib import Path

USERNAME = os.environ.get("GITHUB_USERNAME", "gaurav-nikam-ds")
CONFIG_PATH = Path("portfolio.json")
README_PATH = Path("README.md")


def md(text):
    """Escape table delimiters and collapse accidental line breaks."""
    return str(text).replace("|", r"\|").replace("\n", " ")


def themed_image(name, width, label):
    label = escape(label, quote=True)
    return (
        f'<img src="assets/{name}.svg#gh-light-mode-only" width="{width}" alt="{label}"/>'
        f'<img src="assets/{name}-dark.svg#gh-dark-mode-only" width="{width}" alt="{label}"/>'
    )


def action_link(url, kind, label):
    return f'<a href="{escape(url, quote=True)}">{themed_image("button-" + kind, "112", label)}</a>'


def project_links(repo, entry):
    source = action_link(f"https://github.com/{USERNAME}/{repo}", "source", "Source code")
    if entry.get("live_url"):
        return action_link(entry["live_url"], "live", "Live demo") + " " + source
    return source


def project_entry(name, entry):
    title = entry.get("title", name)
    repo = entry.get("repo", name)
    stack = " · ".join(f"`{s}`" for s in entry.get("stack", []))
    return "\n".join([
        f"### {title}",
        "",
        entry.get("description", ""),
        "",
        f"**Result:** {entry.get('key_insight', '')}  ",
        f"**My contribution:** {entry.get('role', '')}  ",
        f"**Tools:** {stack}",
        "",
        project_links(repo, entry),
        "",
    ])


def experience_section(items, overrides):
    lines = ["## Experience", ""]
    for entry in items:
        lines += [f"### {entry['role']} — {entry['org'].replace('  ·  ', ' · ')}",
                  "", f"*{entry['date']} · {'Internship' if entry.get('tag') == 'INTERNSHIP' else 'Virtual job simulation'}*", ""]
        lines.extend(f"- {bullet}" for bullet in entry["bullets"])
        if entry.get("tag") == "INTERNSHIP":
            veloop = overrides.get("VELOOP-Task01-Data-Analytics")
            if veloop:
                lines += ["", project_links(veloop.get("repo", "veloop-task01-data-analytics"), veloop)]
        lines.append("")
    return lines


def build_project_sections(overrides):
    ordered = sorted(overrides.items(), key=lambda kv: kv[1].get("order", 999))
    secondary = {"diabetes-prediction-app", "LexAI"}
    primary = [(name, data) for name, data in ordered if name not in secondary]
    other = [(name, data) for name, data in ordered if name in secondary]
    lines = ["## Featured analytics projects", ""]
    for name, entry in primary:
        lines += [project_entry(name, entry)]
    if other:
        lines += ["## Additional technical projects", ""]
        for name, entry in other:
            lines += [project_entry(name, entry)]
    return lines


def certification_section(items):
    # Put the most relevant qualifications first without losing any other entries.
    priority = {"Associate Data Analyst in SQL", "Introduction to Power BI", "SQL (Basic, Intermediate, Advanced)"}
    featured = [c for c in items if c["name"] in priority]
    other = [c for c in items if c["name"] not in priority]
    lines = ["## Certifications", ""]
    for c in featured:
        lines.append(f"- **{c['name']}** — {c['issuer']}, {c['date']}")
    if other:
        lines += ["", "<details>", f"<summary>View {len(other)} additional certifications and simulations</summary>", ""]
        for c in other:
            lines.append(f"- {c['name']} — {c['issuer']}, {c['date']}")
        lines += ["", "</details>"]
    lines.append("")
    return lines


def build_readme(config):
    p = config["profile"]
    social = p["social"]
    links = [
        ("Portfolio", social["portfolio"]),
        ("LinkedIn", social["linkedin"]),
        ("Email", "mailto:" + p["email"]),
        ("Kaggle", social["kaggle"]),
    ]
    link_row = " &nbsp;·&nbsp; ".join(f'<a href="{escape(url, quote=True)}">{label}</a>' for label, url in links)
    lines = [
        '<div align="center">',
        "",
        themed_image("hero", "100%", f"{p['name']}, Data Analyst: SQL, Python, Power BI, Excel"),
        "",
        f"<p>{link_row}</p>",
        "",
        "</div>",
        "",
        "MCA graduate focused on **e-commerce and business analytics**. I turn raw data into business insights through SQL, Python, Power BI, Excel, dashboards, forecasts and live apps.",
        "",
        "**Open to:** entry-level Data Analyst, BI Analyst or MIS Analyst roles in Pune, Nashik or remote.",
        "",
        "## Impact at a glance",
        "",
    ]
    stats = p["stats_cards"]
    lines += [
        "| " + " | ".join(f"**{md(number)}**" for number, _ in stats) + " |",
        "| " + " | ".join(":---:" for _ in stats) + " |",
        "| " + " | ".join(md(label) for _, label in stats) + " |",
        "",
    ]
    lines += experience_section(config["experience"], config["project_overrides"])
    lines += build_project_sections(config["project_overrides"])
    lines += ["## Technical skills", ""]
    groups = {}
    for skill in config["skills"]:
        groups.setdefault(skill["category"], []).append(skill["name"])
    for category, names in groups.items():
        lines.append(f"- **{category}:** " + " · ".join(names))
    lines += ["", "## Education", ""]
    for e in config["education"]:
        lines += [f"**{e['degree']}**  ", f"{e['institution']} · {e['year']} · {e['status']}", ""]
    lines += certification_section(config["certifications"])
    lines += [
        "## Contact",
        "",
        f"Open to entry-level data and business intelligence opportunities. [Email me](mailto:{p['email']}) · [LinkedIn]({social['linkedin']}) · [Portfolio]({social['portfolio']})",
        "",
    ]
    return "\n".join(lines)


def main():
    # The header and actions are the only custom graphics referenced by README.
    # All text-heavy sections use GitHub-native Markdown for responsive rendering.
    import build_assets
    build_assets.hero()
    build_assets.action_buttons()
    config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    README_PATH.write_text(build_readme(config), encoding="utf-8")
    print("README and theme-aware header/buttons regenerated.")


if __name__ == "__main__":
    main()
