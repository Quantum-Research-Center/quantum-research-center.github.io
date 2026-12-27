#!/bin/sh
# Every check the site must pass before it is pushed. GitHub only builds and deploys,
# so whatever reaches main has to have passed this script on the pushing machine.
# Install it once as the pre-push hook, so a failing push never leaves this machine:
#   ln -s ../../scripts/check_all.sh .git/hooks/pre-push
# Run it by hand with `sh scripts/check_all.sh`; skip it once with `git push --no-verify`.
set -e
cd "$(git rev-parse --show-toplevel)"

# git runs pre-push hooks with GIT_DIR and friends set; the tests start git commands of their own.
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE

# A tree that already passed (with nothing uncommitted) is not checked again: a remote with two push
# URLs runs this hook once per URL, and a retried push would otherwise repeat the whole run.
stamp="$(git rev-parse --git-path check_all.passed)"
tree=$(git rev-parse 'HEAD^{tree}')
clean() { [ -z "$(git status --porcelain)" ]; }
if clean && [ "$(cat "$stamp" 2>/dev/null)" = "$tree" ]; then
    echo "Already checked: this commit passed every check."
    exit 0
fi

log=$(mktemp)
before=$(mktemp)
trap 'rm -f "$log" "$before"' EXIT

step() {
    printf '%s ... ' "$1"
    shift
    if "$@" >"$log" 2>&1; then
        echo ok
    else
        echo FAILED
        tail -n 40 "$log"
        exit 1
    fi
}

git status --porcelain >"$before"
step "Build the site" python3 scripts/build_all.py --publish _site
step "Build output stays out of the repository" sh -c "git status --porcelain | diff '$before' -"
step "Links resolve and every page is reachable" python3 scripts/check_site.py
step "The published copy is complete" python3 scripts/check_site.py _site
step "Component manifests name only places on the map" python3 scripts/components.py check
step "Links between the site and the linked parts resolve" python3 scripts/check_parts.py
step "Tests" python3 scripts/run_tests.py

# Remember the pass only when the checked files were exactly the commit.
if clean; then echo "$tree" >"$stamp"; fi
