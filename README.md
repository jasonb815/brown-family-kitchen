# The Brown Family Kitchen

A durable family recipe system built with Markdown and Material for MkDocs, published at <https://recipes.jabatit.com>.

## How it works

1. Cleaned recipes use `templates/recipe-template.md`.
2. Published recipes live under `docs/recipes/`.
3. The site is built on the server by `./rebuild.sh`. Nothing is built or published by GitHub.

## How the site is published

`./rebuild.sh` pulls, generates the browse pages and the Cookie Book (neither is committed), builds into `.site-new`, and swaps that into `site/`, the folder nginx serves. If the build fails or looks too small, `site/` is left as it was. The previous build stays in `.site-prev`, and the script prints the command to roll back to it.

## cookies.json

`cookies.json` is the list of cookie recipes as data (title, baker, year, type, short detail, slug). `scripts/generate_cookies_index.py` writes it to `docs/cookies.json` (generated and git-ignored), MkDocs publishes it at <https://recipes.jabatit.com/cookies.json>, and after a successful build `./rebuild.sh` copies it to `COOKIES_SITE_DIR` (default `/var/www/brown-manor-cookies`), where Meg's `app.js` on cookies.jabatit.com reads it. A failed copy only prints a warning.

## Add or update a recipe

The usual flow is:

```bash
mkdocs serve
```

Then commit the change to `main`.

## Adding photos

Each recipe can have a "Photos" section at the bottom with the original recipe card, finished-dish photos and preparation-step photos.

1. Drop the originals (HEIC from an iPhone is fine; also JPG/PNG) into `.scratch/incoming/`. This folder is git-ignored, and originals are never committed.
2. Run the helper from the repo root with the project venv:

   ```bash
   source .venv/bin/activate
   python scripts/add_recipe_images.py RECIPE KIND IMAGE [IMAGE ...] [--caption "text"] [--rotate 90|180|270]
   ```

   `RECIPE` is the recipe slug (e.g. `grandpas-chili`) or a path. `KIND` is `card` (original recipe card), `dish` (finished dish) or `step` (preparation steps). `--rotate` turns the image clockwise if it came out sideways.
3. The script converts each photo to a web-ready JPEG (max 1600px, all EXIF/GPS data stripped), saves it under `docs/assets/recipe-images/<slug>/`, and adds it to the recipe. Re-running with the same photo is skipped as a duplicate.
4. Rebuild with `./rebuild.sh`, then commit the new JPEGs and the changed recipe.

The script needs `pip install -r requirements-tools.txt` in the venv (already done on the server).

## Auto-deploy

`scripts/auto_deploy.sh` makes the live site follow GitHub. It fetches `origin/main` and, when there are new commits, fast-forwards and runs `./rebuild.sh`. It is NOT scheduled: it does nothing until the owner installs the cron line.

It refuses to deploy, and changes nothing, if the checkout is not on `main`, a tracked file is modified or staged, or local `main` has commits that GitHub does not. It only reacts to commits that are on GitHub and not yet checked out here, so after committing or pulling on the server, run `./rebuild.sh` yourself.

- Log: `tail -n 20 ~/.local/state/brown-family-kitchen/auto-deploy.log`. It only shows events (deploys, refusals, failures, lock skips), not quiet "up to date" runs.
- Is it running: `cat ~/.local/state/brown-family-kitchen/last-checked` (time, commit and result of the last run that compared with GitHub)
- Output of the last build: `~/.local/state/brown-family-kitchen/last-build.log`
- Last deployed commit: `~/.local/state/brown-family-kitchen/last-deployed-commit`
- Disable (if scheduled with cron): `crontab -l | grep -vF 'scripts/auto_deploy.sh' | crontab -`

If a build fails, the live site keeps the previous version and the script will not retry. Read `last-build.log`, fix the problem, then run `./rebuild.sh`. A manual rebuild and a deploy share one lock, so `./rebuild.sh` refuses to start while a deploy is running.
