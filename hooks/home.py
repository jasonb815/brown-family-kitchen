"""MkDocs hook: fills the generated parts of the home page (docs/index.md).

The recipe count, the category tiles and the "Recently added" list are
computed from docs/recipes/ at build time, so nothing is typed by hand.
"Newest" means the date git first saw the file; a file that is not
committed yet counts as newest. Ties are ordered by title.
"""
import html
import importlib.util
import subprocess
import time
from pathlib import Path

from mkdocs.utils import meta as meta_utils

_spec = importlib.util.spec_from_file_location("bfk_badges", Path(__file__).with_name("badges.py"))
_badges = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_badges)

# Tile order on the home page; each name is also its CSS tint modifier.
# A category not listed here is appended with the default tint.
TILE_ORDER = ["cookies", "desserts", "soups", "drinks", "beef", "poultry", "snacks"]
RECENT_COUNT = 4


def _added_times(repo_root):
    """{path relative to the repo: unix time git first added it}."""
    try:
        out = subprocess.run(
            ["git", "log", "--no-renames", "--diff-filter=A", "--format=@%ct",
             "--name-only", "--", "docs/recipes"],
            cwd=repo_root, capture_output=True, text=True, check=True,
        ).stdout
    except (OSError, subprocess.CalledProcessError):
        return {}
    added, stamp = {}, 0
    for line in out.splitlines():
        if line.startswith("@"):
            stamp = int(line[1:])
        elif line:
            added[line] = stamp  # log is newest first, so the oldest add wins
    return added


def _recipes(config, files):
    docs_dir = Path(config["docs_dir"])
    added = _added_times(docs_dir.parent)
    now = int(time.time())
    recipes = []
    for f in files.documentation_pages():
        parts = f.src_uri.split("/")
        if len(parts) != 3 or parts[0] != "recipes" or parts[2] == "index.md":
            continue
        _, meta = meta_utils.get_data((docs_dir / f.src_uri).read_text(encoding="utf-8"))
        recipes.append({
            "title": meta.get("title") or Path(parts[2]).stem.replace("-", " ").title(),
            "category": parts[1],
            "status": meta.get("status"),
            "url": f.url,
            "added": added.get(f"{docs_dir.name}/{f.src_uri}", now),
        })
    return sorted(recipes, key=lambda r: r["title"].lower())


def _tiles(recipes, files):
    categories = {}
    for r in recipes:
        categories.setdefault(r["category"], []).append(r)
    order = [c for c in TILE_ORDER if c in categories]
    order += sorted(c for c in categories if c not in TILE_ORDER)
    out = ['<div class="bfk-tiles">']
    for category in order:
        matches = categories[category]
        index = files.get_file_from_path(f"recipes/{category}/index.md")
        # No category landing page yet: open the first recipe, whose
        # sidebar lists the rest of the category.
        url = index.url if index else matches[0]["url"]
        noun = "recipe" if len(matches) == 1 else "recipes"
        out.append(
            f'<a class="bfk-tile bfk-tile--{category}" href="{url}">'
            f'<span class="bfk-tile__count">{len(matches)} {noun}</span>'
            f'<span class="bfk-tile__name">{category.title()}</span></a>'
        )
    out.append("</div>")
    return "\n".join(out)


def _recent(recipes):
    newest = sorted(recipes, key=lambda r: -r["added"])[:RECENT_COUNT]  # stable: ties stay by title
    out = ['<ul class="bfk-recent">']
    for r in newest:
        label = _badges.STATUS_LABELS.get(r["status"])
        pill = f'<span class="recipe-badge recipe-badge--{r["status"]}">{label}</span>' if label else ""
        out.append(
            f'<li><a href="{r["url"]}"><span class="bfk-recent__title">{html.escape(r["title"])}</span>'
            f'<span class="bfk-recent__category">{r["category"].title()}</span>{pill}</a></li>'
        )
    out.append("</ul>")
    return "\n".join(out)


def on_page_markdown(markdown, page, config, files):
    if page.file.src_uri != "index.md":
        return markdown
    recipes = _recipes(config, files)
    return (
        markdown.replace("{{ recipe_count }}", str(len(recipes)))
        .replace("{{ category_tiles }}", _tiles(recipes, files))
        .replace("{{ recent_recipes }}", _recent(recipes))
    )
