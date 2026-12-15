# Guide: video

Claude doesn't watch video. It reads the **transcript** (audio → Whisper) and **frames** (images). For talks with a shared screen, the screen often holds more detail than the speech.

## In the cloud (scheduled routine): don't process

The pipeline depends on mlx-whisper, which requires Apple Silicon. In the cloud:

1. Read only the title, channel and description of the video page (WebFetch) and estimate **adherence**.
2. Adherence ≤ 1: reject it like any other source (`[-]` + benchmark + registry).
3. Otherwise, open an issue on this repository with the `video-local` label, the title `Video to process locally: <title>` and, in the body, the URL, the estimated adherence with its reason, and the instruction "On the Mac, at the Athena root: /study". (If the video came from an `inbox` issue, swap that issue's label instead of opening a new one; see `SKILL.md`.)
   - **In the cloud, use the environment's GitHub MCP tools.** `gh` doesn't authenticate there (confirmed on 2026-10-29).
   - Locally, use `gh`: `gh issue create --label video-local --title ... --body ...` (create the label first with `gh label create video-local --color FBCA04` if it doesn't exist).
4. Mark the line in `inbox/links.md` as `- [~] <url> | <note> → issue #<n>`, and record it in the registry with `--decision video-local`.

Locally, `/study` processes the `[~]` lines and `video-local` issues, runs full triage (quality can only be judged from the transcript) and closes the issue with `gh issue close <n> --comment "Processed: projects/<slug>"` (or "Rejected in triage: <reason>").

## Locally

### 1. Extract audio, transcript and contact sheets

```bash
.claude/skills/study/scripts/video-extract.sh <video.mp4 | YouTube URL> <workdir in the scratchpad>
```

The script writes to `<workdir>`: `transcript.json/.srt/.txt`, `transcript_min.txt` (~1 min blocks with `[mm:ss]`) and `sheets/overview_NN.jpg` (1 frame per minute, 6 per sheet, 3x2). Transcription takes ~5 min per hour of video on Apple Silicon. Run it in the background.

- For a URL, the script uses `uvx yt-dlp` to download the video. It goes into `projects/<slug>/sources/` afterwards.
- The language is auto-detected. The transcript stays in the original language.

### 2. Read the contact sheets

Read every `overview_NN.jpg`. Tile `k` (1–6) of sheet `n` is minute `(n-1)*6 + (k-1)`. Note the minutes where a new screen with dense text appears (doc, code, slide, diagram).

### 3. Full-resolution frames only where they matter

```bash
.claude/skills/study/scripts/video-frames.sh <video> <workdir>/key <sec1> <sec2> ...
```

Read these frames to get the exact text (lists, rules, names). **Every list copied from a screen needs a frame in `assets/` that shows it whole.** If it appears cut off, look 10 to 60 s later, when the speaker scrolls. Without that frame, the reviewer marks the list `unresolved`. Copy into `assets/NN-<description>.jpg` only the frames used in the study (usually 6 to 12).

**Don't use** `mpdecimate` or scene detection to deduplicate: with a webcam overlay, every frame is "different", and the result was 228 or 339 useless frames.

### 4. Sources in the project

- `sources/transcript.md`: `transcript_min.txt` with a header (tool, model, language, warning about uncertain names).
- `sources/transcript.srt`
- The original video stays at the root of `projects/<slug>/` (or in `sources/` if it came from the inbox). It is gitignored.

### 5. Transcription pitfalls

- Proper names, products and code names often come out wrong (e.g., "Bugbot" → "Bogbot", "pstack" → "PSAC"). Check them on screen. Anything you can't confirm goes in the glossary as **uncertain**.
- Live-interaction lines ("can you see my screen?", chat noise) stay out of the study.
- In Q&A, record the summarized question and the answer, with the timestamp.
