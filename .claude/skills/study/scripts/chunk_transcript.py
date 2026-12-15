"""Group Whisper segments into ~60 s blocks with a [mm:ss] timestamp."""
import json
import sys

BLOCK_SECONDS = 60


def stamp(seconds):
    return f"[{int(seconds // 60):02d}:{int(seconds % 60):02d}]"


def main(src, dst):
    with open(src) as f:
        data = json.load(f)

    blocks, text, start = [], "", None
    for seg in data["segments"]:
        if start is None:
            start = seg["start"]
        text += seg["text"]
        if seg["end"] - start >= BLOCK_SECONDS:
            blocks.append(stamp(start) + " " + text.strip())
            text, start = "", None
    if text:
        blocks.append(stamp(start) + " " + text.strip())

    with open(dst, "w") as f:
        f.write("\n\n".join(blocks) + "\n")
    print(f"language: {data.get('language')} | blocks: {len(blocks)}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
