#!/bin/sh
# Push main of every repository of the organization that has commits GitHub does not, the site first. The repositories
# are the checkouts beside this one whose origin belongs to the organization; any other checkout is left alone.
#
#   sh scripts/push_all.sh              push them one after another
#   sh scripts/push_all.sh --wait       push the site, wait until it is deployed, then push the rest: for a change to a
#                                       shared file that the parts or the projects need (the bar, the frame, the styles)
#   sh scripts/push_all.sh --dry-run    only say what would be pushed
#
# Each repository's own pre-push checks run. A push that fails is reported at the end and does not stop the others,
# except with --wait, where nothing else is pushed until the site is deployed.
ORG=Quantum-Research-Center
wait= dry=
for option; do
    case $option in
        --wait) wait=1 ;;
        --dry-run) dry=1 ;;
        *) echo "Unknown option: $option (use --wait or --dry-run)" >&2; exit 2 ;;
    esac
done

site=$(cd "$(dirname "$0")/.." && pwd) || exit 1
cd "$site/.." || exit 1
failed= pushed=0

push() {  # push <folder>, if it is the organization's and has something to push
    git -C "$1" remote get-url origin 2>/dev/null | grep -q "[/:]$ORG/" || return 0
    name=$(basename "$1")
    ahead=$(git -C "$1" rev-list --count origin/main..main 2>/dev/null) || {
        echo "== $name: no main branch on both sides, skipped"; failed="$failed $name"; return 1; }
    [ "$ahead" -gt 0 ] || return 0
    if [ -n "$dry" ]; then
        echo "== $name: $ahead to push"
        git -C "$1" log --format='     %h %s' origin/main..main
        return 0
    fi
    echo "== $name: pushing $ahead"
    if git -C "$1" push origin main; then pushed=$((pushed + 1)); else failed="$failed $name"; return 1; fi
}

if push "$site"; then
    if [ -n "$wait" ] && [ -z "$dry" ]; then
        python3 "$site/scripts/status.py" --wait || { echo "The site is not deployed, so nothing else was pushed."; exit 1; }
    fi
elif [ -n "$wait" ]; then
    echo "The site was not pushed, so nothing else was."
    exit 1
fi
for folder in */; do
    folder=$PWD/${folder%/}
    [ "$folder" = "$site" ] || push "$folder"
done

[ -n "$dry" ] && exit 0
[ -z "$failed" ] || { echo "$pushed pushed. NOT PUSHED:$failed"; exit 1; }
echo "$pushed pushed."
