# brown-family-kitchen — history

Newest first. One entry per session that changes something. Format is defined in CLAUDE.md.

## 2026-12-28 — rebuild.sh header comment: auto-deploy is scheduled
- Why: BrownRecipesNN prompt; the comment still said auto_deploy.sh was not scheduled. It has run from jason's user crontab every 5 minutes since 2026-12-16.
- Changed: one comment line in rebuild.sh (no code change); HISTORY.md.
- Commits: CookBook-040.
- Follow-ups: none.

## 2026-12-28 — Docs: auto-deploy is scheduled
- Why: BrownRecipesNN prompt; README.md and CLAUDE.md still said auto-deploy was not scheduled. It has run from jason's user crontab every 5 minutes since 2026-12-16 (confirmed with crontab -l).
- Changed: one line each in README.md and CLAUDE.md; HISTORY.md. Nothing else.
- Commits: CookBook-039.
- Follow-ups: the header comment in rebuild.sh still says auto_deploy.sh is "not scheduled until its cron line is installed".

## 2026-12-28 — Add Puff Pastry Danish (Desserts)
- Why: BrownRecipesNN prompt R7K2D9QX; add the family's tried-and-loved raspberry cream cheese danish (source: Simmer And Sage).
- Changed: added docs/recipes/desserts/puff-pastry-danish.md (status tried-loved); Desserts nav entry in mkdocs.yml (after Gluten-Free Coconut Cream Cake); HISTORY.md. Rebuilt site/ (not committed).
- Commits: CookBook-038.
- Follow-ups: none.

## 2026-12-16 — Generate cookies.json and publish it to the cookie exchange site
- Why: BrownRecipesNN prompt; make this repo the single source of the recipe list on cookies.jabatit.com.
- Changed: scripts/generate_cookies_index.py (also writes docs/cookies.json; index.md unchanged); rebuild.sh (after a successful swap, copies it to COOKIES_SITE_DIR, default /var/www/brown-manor-cookies; failure only warns); .gitignore; README.md; CLAUDE.md; HISTORY.md. Ran ./rebuild.sh.
- Commits: CookBook-037.
- Follow-ups: deploy the app.js that reads cookies.json (done outside git). Auto-deploy still not scheduled.

## 2026-12-16 — site_url, README cleanup, quieter auto-deploy log
- Why: BrownRecipesNN prompt; links pointed at the old GitHub Pages address, the README named files that do not exist, and "up to date" lines would have crowded events out of the log.
- Changed: mkdocs.yml (site_url is https://recipes.jabatit.com/); README.md (removed recipe-inbox/, CONTRIBUTING.md and validate_recipes.py references; last-checked in Auto-deploy); scripts/auto_deploy.sh (no "up to date" log line; writes ~/.local/state/brown-family-kitchen/last-checked); HISTORY.md. Rebuilt site/ (not committed).
- Commits: CookBook-036.
- Follow-ups: auto-deploy still not scheduled.

## 2026-12-16 — Hazelnut vanilla to teaspoons; allergy warnings on Molly's and the PB bars
- Why: BrownRecipesNN prompt; settle the vanilla amount and warn about two allergen traps.
- Changed: hazelnut-crescent-cookies.md (1 1/2 tsp, note reworded); mollys-gluten-dairy-free-chocolate-peppermint-oreo-cookies.md (dairy warning and note); gluten-free-peanut-butter-bars.md (certified gluten-free oats warning and note); HISTORY.md. Rebuilt site/ (not committed).
- Commits: CookBook-035.
- Follow-ups: none.

## 2026-12-16 — Safer deploys (temp-dir build and swap, shared lock, generated index untracked)
- Why: BrownRecipesNN prompt; a failed build used to empty the live site, a manual rebuild could overlap a deploy, and a rebuild could leave the tracked Cookie Book page modified.
- Changed: rebuild.sh (builds into .site-new, checks it, swaps into site/, keeps .site-prev; takes .git/auto_deploy.lock); scripts/auto_deploy.sh (tells rebuild.sh it holds the lock; failure message); docs/recipes/cookies/index.md untracked and git-ignored; .gitignore; generator header comment; README.md and CLAUDE.md (no GitHub Actions publishing; auto-deploy is not scheduled); HISTORY.md. Ran ./rebuild.sh once.
- Commits: CookBook-034.
- Follow-ups: auto-deploy still not scheduled. mkdocs.yml site_url still points at GitHub Pages. README still mentions recipe-inbox/, CONTRIBUTING.md and scripts/validate_recipes.py, which do not exist.

## 2026-12-16 — Complete the Hazelnut Crescent Cookies recipe
- Why: BrownRecipesNN prompt; the full recipe replaces the card that stopped partway through the directions.
- Changed: docs/recipes/cookies/hazelnut-crescent-cookies.md (copied unchanged from hazelnut-update.zip, checksum verified); regenerated docs/recipes/cookies/index.md (yield and bake time on the card); HISTORY.md. Rebuilt site/ (not committed).
- Commits: CookBook-033.
- Follow-ups: ask Grandma B. whether the vanilla is 1 1/2 tablespoons (card) or teaspoons (printed recipe).

## 2026-12-16 — Auto-deploy script (not yet scheduled)
- Why: BrownRecipesNN prompt; the live site should follow GitHub automatically.
- Changed: added scripts/auto_deploy.sh (fetch, fast-forward only, ./rebuild.sh; locked and logged); "Auto-deploy" section in README.md; HISTORY.md. No timer or cron entry installed; site/ not rebuilt.
- Commits: CookBook-032.
- Follow-ups: Jason to approve the schedule. A failed build leaves site/ empty (mkdocs cleans it first) and is not retried; consider building into a temp directory and swapping. rebuild.sh has no lock, so a manual rebuild can overlap an automatic one. When scheduled, update the "no automation" notes in CLAUDE.md and rebuild.sh.

## 2026-12-15 — Credit bakers on the seven Christmas Cookie Swap 2026 recipes
- Why: BrownRecipesNN prompt; Jason supplied the bakers.
- Changed: `source` line, baker note and footer in the 7 cookie recipes from CookBook-030 (Caleigh, Alissa C., Sarah J., Granny H., Grandma B., Molly B., Leeann J.); regenerated docs/recipes/cookies/index.md; HISTORY.md. Rebuilt site/ (not committed).
- Commits: CookBook-031.
- Follow-ups: Caleigh has no last initial yet. The card gaps noted in the CookBook-030 entry are still open.

## 2026-12-15 — Add seven Christmas Cookie Swap 2026 recipes
- Why: BrownRecipesNN prompt; add the 2026 swap recipes, supplied in ~/.scratch/incoming/cookie-swap-2026-recipes-v2.zip.
- Changed: added 7 files under docs/recipes/cookies/ (copied unchanged; checksums verified); 7 Cookies nav entries in mkdocs.yml (alphabetical by title); scripts/generate_cookies_index.py (a `source` with no baker, just the swap name and year, gives no "Shared by" and still gets its year) and its output docs/recipes/cookies/index.md; HISTORY.md. Rebuilt site/ and browse pages (not committed).
- Commits: CookBook-030.
- Follow-ups: bakers still to be supplied for all 7. Gaps in the cards as noted in each recipe: hazelnut crescent directions stop partway through step 2; fudgy crinkle lists no cocoa and one sugar amount has no unit; peanut butter bars lack two amounts, pan size and yield.

## 2026-12-13 — Cookie swap year in source + year filter on Cookie Book
- Why: BrownRecipesNN prompt; record which year's swap each cookie came from and filter the Cookie Book by it.
- Changed: `source` line of the 13 cookie recipes ("<First L.>, Christmas Cookie Swap 2025"); scripts/generate_cookies_index.py (reads event and year, "Swap year" chip row, event on each card) and its output docs/recipes/cookies/index.md; docs/javascripts/cookies-filter.js (year and bake filters combine); docs/stylesheets/extra.css (chip row label and spacing, card event text); templates/recipe-template.md (convention comment); HISTORY.md. Rebuilt site/ and browse pages (not committed).
- Commits: CookBook-029.
- Follow-ups: a new swap's recipes need the same `source` pattern; its year chip then appears by itself.

## 2026-12-13 — Chicken chili steps 4-5 wording
- Why: BrownRecipesNN prompt; give a doneness temperature and name the right blender.
- Changed: docs/recipes/soups/creamy-white-chicken-chili.md (step 4 adds 165°F in the thickest part; step 5 says immersion blender in the pot); HISTORY.md. Rebuilt site/ (not committed).
- Commits: CookBook-028.
- Follow-ups: none.

## 2026-12-13 — Creamy White Chicken Chili: cook the chicken in the soup
- Why: BrownRecipesNN prompt; the recipe should follow Jason's method (raw chicken cooked in the simmering soup, shredded, added back).
- Changed: docs/recipes/soups/creamy-white-chicken-chili.md (first ingredient now raw, trimmed chicken; Directions replaced with nine steps; one family note replaced with two); HISTORY.md. Rebuilt site/ (not committed).
- Commits: CookBook-027.
- Follow-ups: none.

## 2026-12-13 — Add Creamy White Chicken Chili (Soups)
- Why: BrownRecipesNN prompt to add Meg's white chicken chili, a family favorite.
- Changed: added docs/recipes/soups/creamy-white-chicken-chili.md (status in-rotation, faves true, source Meg B.); Soups nav entry in mkdocs.yml (first in the section); HISTORY.md. Rebuilt site/ and browse pages (not committed).
- Commits: CookBook-026.
- Follow-ups: the handout does not say how to cook the chicken.

## 2026-12-11 — Fresh Market look + The Cookie Book landing page
- Why: BrownRecipesNN prompt to restyle the whole site and give Cookies its own landing page.
- Changed: docs/stylesheets/extra.css (new look, light and slate); mkdocs.yml (Plus Jakarta Sans, custom palette, navigation.indexes, home hook, cookies filter JS, Cookies index in nav); docs/index.md (hero, category tiles, recently added); hooks/home.py (new: computes home counts, tiles and newest recipes); scripts/generate_cookies_index.py (new) and its committed output docs/recipes/cookies/index.md; docs/javascripts/cookies-filter.js (new); rebuild.sh (runs the cookies generator); scripts/generate_browse_pages.py (skips index.md so it is not counted as a recipe); `bake:` front matter added to the 13 cookie recipes (no wording changes); HISTORY.md.
- Commits: CookBook-025.
- Follow-ups: categories other than Cookies have no landing page, so their home tiles open the first recipe. A new cookie needs `bake: oven|no-bake`, a nav entry, and the regenerated index.md committed.

## 2026-11-26 — Alton Brown's Brined Turkey: tried-loved, Thanksgiving 2026 notes
- Why: BrownRecipesNN prompt; Jason cooked the turkey for Thanksgiving 2026 and loved it.
- Changed: docs/recipes/poultry/alton-browns-brined-turkey.md (status new -> tried-loved; "Added to the cookbook to try." replaced by four Thanksgiving 2026 notes on the triple brine batch, two turkeys in 5-gallon buckets, 18+ hour brine, 3-hour rack dry; nothing else touched); HISTORY.md. Rebuilt site/ and browse pages (not committed). By Status now: New 20, Tried Once – Loved 1, Family Recipe 1.
- Commits: CookBook-024.
- Follow-ups: none.

## 2026-11-26 — Add 13 Christmas cookie swap recipes (new Cookies category)
- Why: BrownRecipesNN prompt to add the Christmas cookie swap recipes, supplied pre-formatted in ~/.scratch/incoming/cookie-swap-recipes.zip.
- Changed: added 13 files under docs/recipes/cookies/ (copied byte-for-byte; sha256 of each matched the prompt's list and the zip's SHA256SUMS, before and after copying); new Cookies nav section between Beef and Desserts in mkdocs.yml; HISTORY.md. Rebuilt site/ and browse pages (not committed); browse generator now reports 22 recipes, all 13 new ones under Browse > By Status > "New — Never Tried".
- Commits: 80e8a0c (CookBook-022, recipes + nav), CookBook-023 (this HISTORY entry; it missed CookBook-022 because of a tooling slip, and main is never force-pushed).
- Follow-ups: 4 recipes have no amounts in the swap version (100 Grands, Mimi's Peppermint Bark, Mini Pecan Pie Bites, Sweet Potato Cheesecake Squares); fill in quantities when the full recipes arrive. Zip and extraction folder left in ~/.scratch (incoming/ and cookie-extract/).

## 2026-11-24 — Add Chocolate Delight (Desserts)
- Why: BrownRecipesNN prompt to add Christy Shaw's Chocolate Delight to the Desserts category.
- Changed: added docs/recipes/desserts/chocolate-delight.md (verbatim from the prompt); Desserts nav entry in mkdocs.yml (before Gluten-Free Coconut Cream Cake); HISTORY.md. Rebuilt site/ and browse pages (not committed). Recipe appears under Browse > By Status > "New — Never Tried".
- Commits: CookBook-021.
- Follow-ups: none.

## 2026-11-24 — Fix truncated Shopping List in Alton Brown's Brined Turkey
- Why: BrownRecipesNN prompt; the recipe ended with an empty "###" under Shopping List and had no source footer.
- Changed: docs/recipes/poultry/alton-browns-brined-turkey.md (Shopping List contents, Supplies, source footer restored; nothing above it touched); HISTORY.md. Rebuilt site/ (not committed).
- Commits: CookBook-020.
- Follow-ups: none.

## 2026-11-24 — Add Alton Brown's Brined Turkey (new Poultry category)
- Why: BrownRecipesNN prompt to add Alton Brown's Brined Turkey under a new Poultry category.
- Changed: added docs/recipes/poultry/alton-browns-brined-turkey.md (verbatim from the prompt); new Poultry nav section between Drinks and Snacks in mkdocs.yml; HISTORY.md. Rebuilt site/ and browse pages (not committed). hooks/badges.py and scripts/generate_browse_pages.py have no hardcoded category list.
- Commits: CookBook-019.
- Follow-ups: recipe file ends with an empty "### " heading under "## Shopping List" (as supplied); fill in or remove.

## 2026-11-14 — Grandpa's Chili recipe card photos
- Why: attach the two photos of Grandpa's handwritten recipe card (front and back) to the recipe.
- Changed: docs/recipes/soups/grandpas-chili.md (new "## Photos / ### Recipe Card" section, added by scripts/add_recipe_images.py); docs/assets/recipe-images/grandpas-chili/grandpas-chili-card-01.jpg and -02.jpg; HISTORY.md. Originals (HEIC) stay in ~/.scratch/incoming/, not committed. First pass came out sideways; redone with --rotate 270, and the sideways JPEGs were quarantined.
- Commits: CookBook-018.
- Follow-ups: none.

## 2026-11-14 — Recipe image support
- Why: BrownRecipesNN prompt; let recipes carry photos of the original card, the finished dish and prep steps.
- Changed: added scripts/add_recipe_images.py (HEIC/JPG/PNG -> stripped, <=1600px JPEG + "## Photos" figures) and requirements-tools.txt (pillow, pillow-heif); enabled mkdocs-glightbox (pinned in requirements.txt, plugin in mkdocs.yml); figure/figcaption rules in docs/stylesheets/extra.css; *.heic/*.heif in .gitignore; "Adding photos" in README.md; comment in templates/recipe-template.md. No real recipe was given photos.
- Commits: CookBook-017.
- Follow-ups: Jason adds the Grandpa's Chili card photos (originals go in .scratch/incoming/). glightbox adds one extra search-index entry per page (page title).

## 2026-11-14 — Add Grandpa's Chili
- Why: BrownRecipesNN prompt to add Grandpa's handwritten chili recipe (Michael Brown, Sr.).
- Changed: added docs/recipes/soups/grandpas-chili.md; added nav entry under Soups in mkdocs.yml; HISTORY.md. Rebuilt site/ (not committed).
- Commits: CookBook-016.
- Follow-ups: none.

## 2026-10-22 — Baseline applied
- Why: standardize layout and tooling across the droplet (hub Phase C1 batch).
- Changed: added CLAUDE.md and HISTORY.md; .gitignore gained the baseline lines. README.md already existed and was kept.
- Checked: 17 tracked files, no credential-like names, no key patterns in files or history.
- Commits: CookBook-015.
- Follow-ups: none.
