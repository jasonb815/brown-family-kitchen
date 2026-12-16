#!/usr/bin/env bash
# Deploys origin/main to the live site when it has new commits.
# Meant to be run on a timer; see "Auto-deploy" in README.md.
#
# Git commands used here: fetch, merge --ff-only, rev-parse, status, log.
#
# Environment (for testing):
#   DEPLOY_CMD  command run after a fast-forward (default ./rebuild.sh)
#   STATE_DIR   log directory (default ~/.local/state/brown-family-kitchen)
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/.."

DEPLOY_CMD=${DEPLOY_CMD:-./rebuild.sh}
STATE_DIR=${STATE_DIR:-$HOME/.local/state/brown-family-kitchen}
LOG=$STATE_DIR/auto-deploy.log
BUILD_LOG=$STATE_DIR/last-build.log
LAST_DEPLOYED=$STATE_DIR/last-deployed-commit
LAST_CHECKED=$STATE_DIR/last-checked
LOCK=.git/auto_deploy.lock
LOG_LINES=500
FETCH_TIMEOUT=60
export GIT_TERMINAL_PROMPT=0

logged=0
checked_hash= # set once HEAD has been compared with origin/main

log() {
    logged=1
    printf '%s %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$*" >>"$LOG"
    if [ "$(wc -l <"$LOG")" -gt "$LOG_LINES" ]; then
        tail -n "$LOG_LINES" "$LOG" >"$LOG.tmp"
        mv "$LOG.tmp" "$LOG"
    fi
}

# One line, overwritten by every run that gets as far as comparing.
checked() {
    [ -n "$checked_hash" ] || return 0
    printf '%s %s %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$checked_hash" "$*" >"$LAST_CHECKED.tmp"
    mv "$LAST_CHECKED.tmp" "$LAST_CHECKED"
}

fail() {
    log "$*"
    checked "$*"
    printf 'auto_deploy: %s\n' "$*" >&2
    exit 1
}

# An unexpected error (set -e) still leaves one line in the log.
on_exit() {
    local rc=$?
    if [ "$rc" -ne 0 ] && [ "$logged" -eq 0 ]; then
        log "ERROR unexpected exit status $rc"
        checked "ERROR unexpected exit status $rc"
    fi
}

mkdir -p "$STATE_DIR"
trap on_exit EXIT

# rebuild.sh takes this same lock, so a manual rebuild and a deploy never overlap.
exec 9>"$LOCK"
if ! flock -n 9; then
    log "skipped: another run holds the lock"
    exit 0
fi

if ! out=$(timeout "$FETCH_TIMEOUT" git fetch --quiet origin main 2>&1); then
    fail "ERROR git fetch failed: ${out//$'\n'/ | }"
fi

head=$(git rev-parse HEAD)
remote=$(git rev-parse origin/main)

checked_hash=$head

if [ "$head" = "$remote" ]; then
    checked "up to date"
    exit 0
fi

branch=$(git rev-parse --abbrev-ref HEAD)
[ "$branch" = main ] || fail "REFUSED: on branch '$branch', not main"

dirty=$(git status --porcelain --untracked-files=no)
[ -z "$dirty" ] || fail "REFUSED: tracked files modified or staged: ${dirty//$'\n'/ | }"

ahead=$(git log --oneline origin/main..HEAD)
[ -z "$ahead" ] || fail "REFUSED: local main has commits origin/main does not: ${ahead//$'\n'/ | }"

if ! out=$(git merge --ff-only --quiet origin/main 2>&1); then
    fail "ERROR fast-forward failed: ${out//$'\n'/ | }"
fi

checked_hash=$remote

if ! AUTO_DEPLOY_LOCK_HELD=1 "$DEPLOY_CMD" >"$BUILD_LOG" 2>&1; then
    last=$(tail -n 8 "$BUILD_LOG")
    fail "DEPLOY FAILED ${head:0:7} -> ${remote:0:7}: the live site is probably STALE (rebuild.sh only swaps in a good build). Not retried. Full output in $BUILD_LOG. Tail: ${last//$'\n'/ | }"
fi

# rebuild.sh pulls again, so record what is checked out now.
new=$(git rev-parse HEAD)
printf '%s\n' "$new" >"$LAST_DEPLOYED"
log "deployed ${head:0:7} -> ${new:0:7}"
checked_hash=$new
checked "deployed ${head:0:7} -> ${new:0:7}"

dirty=$(git status --porcelain --untracked-files=no)
if [ -n "$dirty" ]; then
    log "WARNING the build left tracked files modified, so the next deploy will be refused: ${dirty//$'\n'/ | }"
fi
