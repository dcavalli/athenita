#!/usr/bin/env bash
# SessionStart: report unfinished setup and how many items are pending in the Athena inbox.
root="${CLAUDE_PROJECT_DIR:-$(pwd)}"
inbox="$root/inbox"
[ -d "$inbox" ] || exit 0
cd "$root" || exit 0  # gh finds the repo from the git remote

# Prints one line while required links or the profile/targets templates are not filled in.
python3 -I "$root/tools/setup/configure.py" check --quiet 2>/dev/null

files=$(find "$inbox" -maxdepth 1 -type f ! -name 'README.md' ! -name 'links.md' ! -name '.DS_Store' | sed "s|$inbox/||")
links=$(grep -E '^- \[ \] ' "$inbox/links.md" 2>/dev/null | sed 's/^- \[ \] //')
videos=$(grep -E '^- \[~\] ' "$inbox/links.md" 2>/dev/null | sed 's/^- \[~\] //')
issues=$(gh issue list --state open --label video-local --json number,title --jq '.[] | "#\(.number) \(.title) [video-local]"' 2>/dev/null; gh issue list --state open --label needs-local --json number,title --jq '.[] | "#\(.number) \(.title) [needs-local]"' 2>/dev/null)

nf=$(printf '%s' "$files" | grep -c . || true)
nl=$(printf '%s' "$links" | grep -c . || true)
nv=$(printf '%s' "$videos" | grep -c . || true)
ni=$(printf '%s' "$issues" | grep -c . || true)
[ "$nf" -eq 0 ] && [ "$nl" -eq 0 ] && [ "$nv" -eq 0 ] && [ "$ni" -eq 0 ] && exit 0

echo "Athena inbox: $nf file(s), $nl link(s) and $((nv + ni)) item(s) waiting for local processing. Offer to run the study skill (/study) to process them."
[ -n "$files" ] && printf '%s\n' "$files" | sed 's/^/  file: /'
[ -n "$links" ] && printf '%s\n' "$links" | sed 's/^/  link: /'
[ -n "$videos" ] && printf '%s\n' "$videos" | sed 's/^/  video (local): /'
[ -n "$issues" ] && printf '%s\n' "$issues" | sed 's/^/  issue (local): /'
exit 0
