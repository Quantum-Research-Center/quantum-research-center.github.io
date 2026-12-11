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
step "Course reader quality checks" python3 education/checks/check_courses.py
step "Tests" python3 -m unittest discover -s tests
