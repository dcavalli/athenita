#!/usr/bin/env bash
# Create the GitHub labels Athena uses. Safe to rerun: existing labels are left as they are.
# Usage: tools/setup/create-labels.sh [owner/repo]   (default: the repo of the current directory)
set -euo pipefail
repo_args=()
[ $# -ge 1 ] && repo_args=(-R "$1")

existing=$(gh label list ${repo_args[@]+"${repo_args[@]}"} --limit 200 --json name --jq '.[].name')

create() {  # name color description
  if printf '%s\n' "$existing" | grep -qx "$1"; then
    echo "exists:  $1"
  else
    gh label create "$1" ${repo_args[@]+"${repo_args[@]}"} --color "$2" --description "$3" >/dev/null
    echo "created: $1"
  fi
}

create inbox       1D76DB "Source sent to the inbox (shortcut, CLI)"
create video-local FBCA04 "Video waiting for local processing"
create needs-local D93F0B "Source the cloud couldn't read; process on the Mac"
create digest      EDEDED "Athena daily digest"
create duplicate   CFD3D7 "This issue or pull request already exists"
