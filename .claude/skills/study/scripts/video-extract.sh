#!/usr/bin/env bash
# Extract audio, transcript (mlx-whisper) and contact sheets from a video.
# Usage: video-extract.sh <video.mp4 | URL> <workdir>
set -euo pipefail

src="${1:?usage: video-extract.sh <video|url> <workdir>}"
work="${2:?usage: video-extract.sh <video|url> <workdir>}"
here="$(cd "$(dirname "$0")" && pwd)"
model="${WHISPER_MODEL:-mlx-community/whisper-large-v3-turbo}"

mkdir -p "$work/sheets"

if [[ "$src" =~ ^https?:// ]]; then
  # The trailing /b covers direct video links, which report no height and so match neither filter.
  uvx yt-dlp -f "bv*[height<=720]+ba/b[height<=720]/b" --merge-output-format mp4 -o "$work/video.%(ext)s" "$src"
  video="$work/video.mp4"
else
  video="$src"
fi

duration=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$video")
echo "video: $video (${duration%.*}s)"

ffmpeg -v error -y -i "$video" -vn -ac 1 -ar 16000 "$work/audio.wav"

ffmpeg -v error -y -i "$video" -vf "fps=1/60,scale=640:-1,tile=3x2" -q:v 3 "$work/sheets/overview_%02d.jpg"
echo "sheets: $(ls "$work/sheets" | wc -l | tr -d ' ') (tile k of sheet n = minute (n-1)*6+(k-1))"

uvx --from mlx-whisper mlx_whisper "$work/audio.wav" --model "$model" \
  --output-format all --output-dir "$work" --output-name transcript --verbose False

python3 -I "$here/chunk_transcript.py" "$work/transcript.json" "$work/transcript_min.txt"
rm -f "$work/audio.wav"

echo "done: $work/transcript_min.txt"
