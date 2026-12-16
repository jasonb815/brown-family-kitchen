#!/usr/bin/env python3
"""Generates docs/recipes/cookies/index.md ("The Cookie Book") from the
front matter and recipe-meta table of every other file in that folder.

The output is generated at build time and is not committed (it is
git-ignored). rebuild.sh creates it before every build, so edit this script,
not the page. PyYAML comes with
mkdocs, as in generate_browse_pages.py.

It also writes docs/cookies.json (git-ignored too), the same list as data for
cookies.jabatit.com; rebuild.sh copies it there.
"""
import html
import json
import re
from datetime import datetime, timezone
from pathlib import Path

import yaml

COOKIES_DIR = Path(__file__).resolve().parent.parent / "docs" / "recipes" / "cookies"
OUTPUT = COOKIES_DIR / "index.md"
JSON_OUTPUT = COOKIES_DIR.parent.parent / "cookies.json"
BAKE_LABELS = {"oven": ("Oven", "Oven-baked", "oven-baked"), "no-bake": ("No-bake", "No-bake", "no-bake")}

_FRONTMATTER_RE = re.compile(r"\A---\s*\n(.*?\n)---\s*\n", re.DOTALL)
_META_TABLE_RE = re.compile(r'<div class="recipe-meta"[^>]*>\s*(.*?)</div>', re.DOTALL)

COOKIE_SVG = (
    '<svg class="cookie-hero__art" viewBox="0 0 200 200" aria-hidden="true" focusable="false">'
    '<circle cx="100" cy="100" r="92" fill="#D99A5B"/><circle cx="100" cy="100" r="80" fill="#E5AE72"/>'
    '<g fill="#4A2A1A"><circle cx="68" cy="62" r="13"/><circle cx="128" cy="55" r="10"/>'
    '<circle cx="104" cy="102" r="14"/><circle cx="55" cy="122" r="10"/><circle cx="145" cy="115" r="12"/>'
    '<circle cx="92" cy="152" r="11"/></g></svg>'
)


def meta_table(text):
    """The recipe-meta table as {column heading: value}; blanks and dashes dropped."""
    match = _META_TABLE_RE.search(text)
    if not match:
        return {}
    rows = [
        [cell.strip() for cell in line.strip().strip("|").split("|")]
        for line in match.group(1).splitlines()
        if line.strip().startswith("|")
    ]
    if len(rows) < 3:
        return {}
    return {k: v for k, v in zip(rows[0], rows[2]) if v not in ("", "—", "–", "-")}


def split_source(source):
    """(baker, event). A swap recipe may name no baker yet: just the event."""
    baker, comma, event = str(source or "").partition(",")
    if not comma and re.fullmatch(r"\s*Christmas Cookie Swap \d{4}\s*", baker):
        baker, event = "", baker
    return baker.strip(), event.strip()


def shared_by(source):
    """'First L.' from the source field, never a full name."""
    names = split_source(source)[0].split()
    if not names:
        return None
    return names[0] if len(names) == 1 else f"{names[0]} {names[-1][0]}."


def swap_event(source):
    """(event, year) from "[<First L.>, ]Christmas Cookie Swap <YYYY>".

    The year is the event's trailing 4 digits; without one, both are None.
    """
    event = split_source(source)[1]
    match = re.search(r"(?<!\d)\d{4}$", event)
    return (event, match.group()) if match else (None, None)


def load_cookies():
    cookies = []
    for path in sorted(COOKIES_DIR.glob("*.md")):
        if path.name == OUTPUT.name:
            continue
        text = path.read_text(encoding="utf-8")
        match = _FRONTMATTER_RE.match(text)
        meta = (yaml.safe_load(match.group(1)) if match else None) or {}
        table = meta_table(text)
        bake = meta.get("bake")
        if bake not in BAKE_LABELS:
            print(f"WARNING: {path.name}: no 'bake: oven' or 'bake: no-bake'; it only shows under All.")
            bake = None
        oven = ", ".join(v for v in (table.get("Oven"), table.get("Bake")) if v)
        details = [str(v) for v in (meta.get("yield") or table.get("Makes"), oven) if v]
        event, year = swap_event(meta.get("source"))
        cookies.append({
            "title": meta.get("title") or path.stem.replace("-", " ").title(),
            "slug": path.stem,
            "bake": bake,
            "shared_by": shared_by(meta.get("source")),
            "details": " · ".join(details),
            "event": event,
            "year": year,
            "source": str(meta.get("source") or ""),
        })
    return sorted(cookies, key=lambda c: c["title"].lower())


def card(c):
    parts = []
    if c["bake"]:
        parts.append(f'<span class="cookie-card__type">{BAKE_LABELS[c["bake"]][0]}</span>')
    parts.append(f'<span class="cookie-card__title">{html.escape(c["title"])}</span>')
    if c["shared_by"]:
        parts.append(f'<span class="cookie-card__by">Shared by {html.escape(c["shared_by"])}</span>')
    if c["event"]:
        parts.append(f'<span class="cookie-card__event">{html.escape(c["event"])}</span>')
    if c["details"]:
        parts.append(f'<span class="cookie-card__details">{html.escape(c["details"])}</span>')
    return (
        f'<a class="cookie-card cookie-card--{c["bake"] or "unknown"}" data-bake="{c["bake"] or "unknown"}" '
        f'data-year="{c["year"] or "unknown"}" '
        f'href="{c["slug"]}/">{"".join(parts)}</a>'
    )


def filter_row(group, aria_label, chips, label=None):
    """One row of filter chips; the first chip starts selected."""
    return [
        f'<div class="cookie-filter" data-group="{group}" role="group" aria-label="{aria_label}" hidden>',
        *([f'<span class="cookie-filter__label">{label}</span>'] if label else []),
        *(
            f'<button type="button" data-filter="{key}" aria-pressed="{"true" if key == "all" else "false"}">'
            f"{text} ({n})</button>"
            for key, text, n in chips
        ),
        "</div>",
    ]


def render(cookies):
    counts = {k: sum(1 for c in cookies if c["bake"] == k) for k in BAKE_LABELS}
    pills = [f"{len(cookies)} recipes"] + [f"{counts[k]} {BAKE_LABELS[k][2]}" for k in BAKE_LABELS]
    chips = [("all", "All", len(cookies))] + [(k, BAKE_LABELS[k][1], counts[k]) for k in BAKE_LABELS]
    years = sorted({c["year"] for c in cookies if c["year"]})
    year_chips = [("all", "All years", len(cookies))] + [
        (y, y, sum(1 for c in cookies if c["year"] == y)) for y in years
    ]
    lines = [
        "---",
        "# GENERATED by scripts/generate_cookies_index.py -- do not edit by hand.",
        "title: The Cookie Book",
        "hide:",
        "  - toc",
        "---",
        "",
        '<div class="cookie-hero">',
        '<div class="cookie-hero__text">',
        '<p class="cookie-hero__kicker">Christmas cookie swap recipes</p>',
        '<h1 id="the-cookie-book">The Cookie Book</h1>',
        '<p class="cookie-hero__tagline">All Cookies, No Brake.</p>',
        "<p>Oven cookies, no-bake treats, bars and a very good peppermint bark, shared at our Christmas cookie swaps.</p>",
        '<p class="cookie-hero__pills">' + "".join(f"<span>{p}</span>" for p in pills) + "</p>",
        "</div>",
        COOKIE_SVG,
        "</div>",
        "",
        *filter_row("bake", "Filter cookie recipes", chips),
        *(filter_row("year", "Filter by swap year", year_chips, "Swap year") if years else []),
        "",
        '<div class="cookie-grid">',
        *(card(c) for c in cookies),
        "</div>",
        "",
    ]
    return "\n".join(lines)


def natural_key(title):
    """Case-insensitive, with runs of digits compared as numbers."""
    return [int(part) if part.isdigit() else part for part in re.split(r"(\d+)", title.lower())]


def json_entry(c):
    """Only what the Cookie Book card already shows; never notes or ingredients."""
    baker = re.match(r"(.*?),\s*Christmas Cookie Swap", c["source"])
    year = re.search(r"Christmas Cookie Swap (\d{4})(?!\d)", c["source"])
    if not year:
        print(f"WARNING: {c['slug']}.md: no swap year in 'source'; cookies.json gets year \"\".")
    return {
        "title": c["title"],
        "baker": baker.group(1).strip() if baker else "",
        "year": year.group(1) if year else "",
        "type": BAKE_LABELS[c["bake"]][1] if c["bake"] else "",
        "detail": c["details"],
        "slug": c["slug"],
    }


def render_json(cookies):
    data = {
        "generated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "count": len(cookies),
        "recipes": [json_entry(c) for c in sorted(cookies, key=lambda c: natural_key(c["title"]))],
    }
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def main():
    cookies = load_cookies()
    OUTPUT.write_text(render(cookies), encoding="utf-8")
    JSON_OUTPUT.write_text(render_json(cookies), encoding="utf-8")
    print(f"Generated the Cookie Book from {len(cookies)} recipe(s).")


if __name__ == "__main__":
    main()
