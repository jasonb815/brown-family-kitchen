#!/usr/bin/env bash
# Rebuild helper for The Brown Family Kitchen site. Run by hand, or by
# scripts/auto_deploy.sh (which is not scheduled until its cron line is installed).
# Usage: ./rebuild.sh
#
# The site is built into .site-new and only swapped into site/ (which nginx
# serves) if the build succeeds. The previous site is kept in .site-prev.
# After a swap, cookies.json is copied to COOKIES_SITE_DIR (cookies.jabatit.com).
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")"

COOKIES_SITE_DIR=${COOKIES_SITE_DIR:-/var/www/brown-manor-cookies}

# Same lock as scripts/auto_deploy.sh, which already holds it when it calls us.
if [ "${AUTO_DEPLOY_LOCK_HELD:-}" != 1 ]; then
    exec 9>.git/auto_deploy.lock
    if ! flock -n 9; then
        echo "rebuild: another rebuild or deploy is running (.git/auto_deploy.lock is held). Nothing was changed; try again shortly." >&2
        exit 1
    fi
fi

git pull
source .venv/bin/activate
python3 scripts/generate_browse_pages.py
python3 scripts/generate_cookies_index.py

# .site-new and .site-prev are git-ignored build output; only they are ever removed.
rm -rf .site-new
build_log=.git/rebuild-mkdocs.log
if ! mkdocs build -d .site-new >"$build_log" 2>&1; then
    tail -n 30 "$build_log" >&2
    echo "rebuild: BUILD FAILED. The live site/ was not touched. Full output: $build_log" >&2
    exit 1
fi
cat "$build_log"

if [ ! -f .site-new/index.html ]; then
    echo "rebuild: NOT SWAPPED: .site-new has no index.html. The live site/ was not touched." >&2
    exit 1
fi
new_count=$(find .site-new -type f | wc -l)
if [ -d site ]; then
    old_count=$(find site -type f | wc -l)
    if [ $((new_count * 100)) -lt $((old_count * 80)) ]; then
        echo "rebuild: NOT SWAPPED: .site-new has $new_count files, under 80% of the $old_count in site/. The live site/ was not touched." >&2
        exit 1
    fi
fi

# Swap. Nothing slow goes between the two moves.
if [ -d site ]; then
    rm -rf .site-prev
    start=$(date +%s%N)
    mv -T site .site-prev
else
    start=$(date +%s%N)
fi
if ! mv -T .site-new site; then
    if [ -d .site-prev ] && [ ! -e site ]; then
        mv -T .site-prev site
    fi
    echo "rebuild: SWAP FAILED. The previous site was put back." >&2
    exit 1
fi
end=$(date +%s%N)

echo "rebuild: site/ updated ($new_count files; swap took under $(((end - start) / 1000000 + 1)) ms)."
if [ -d .site-prev ]; then
    echo "rebuild: to roll back one step: cd $PWD && rm -rf .site-new && mv -T site .site-new && mv -T .site-prev site"
fi

# Publish cookies.json to the cookie exchange site. The new site is already
# live, so a problem here only warns. Nothing else there is touched.
publish_cookies_json() {
    local tmp
    [ -f site/cookies.json ] || { echo "site/cookies.json is missing"; return 1; }
    [ -d "$COOKIES_SITE_DIR" ] && [ -w "$COOKIES_SITE_DIR" ] || { echo "$COOKIES_SITE_DIR is missing or not writable"; return 1; }
    tmp=$(mktemp "$COOKIES_SITE_DIR/.cookies.json.XXXXXX") || return 1
    if cp site/cookies.json "$tmp" && chmod 644 "$tmp" && mv -fT "$tmp" "$COOKIES_SITE_DIR/cookies.json"; then
        return 0
    fi
    rm -f "$tmp"
    return 1
}

if publish_cookies_json; then
    echo "rebuild: cookies.json published to $COOKIES_SITE_DIR."
else
    echo "rebuild: WARNING: cookies.json was NOT published to $COOKIES_SITE_DIR; the recipe site was updated anyway." >&2
fi
