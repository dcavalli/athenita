#!/usr/bin/env bash
# Extract full-resolution frames at the given seconds.
# Usage: video-frames.sh <video> <outdir> <sec1> [sec2 ...]
set -euo pipefail

video="${1:?usage: video-frames.sh <video> <outdir> <sec...>}"
out="${2:?usage: video-frames.sh <video> <outdir> <sec...>}"
shift 2
mkdir -p "$out"

for t in "$@"; do
  ffmpeg -v error -y -ss "$t" -i "$video" -frames:v 1 -q:v 2 "$out/k_$(printf '%05d' "$t").jpg"
done
ls "$out"
