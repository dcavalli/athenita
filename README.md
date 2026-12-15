# Athena

A personal study system for keeping up with how to work with AI agents. You send it sources (posts, articles, videos, GitHub repos, documents) from your phone or computer. Claude Code triages each one against your own work, writes an evidence-checked study when the source is worth it, consolidates what it teaches into principles, and tells you once a day what deserves your time.

This repository is the system with an empty library: no studies yet, and the profile, targets and links are placeholders. Create your own copy and follow [Set it up for yourself](#set-it-up-for-yourself).

## Why "Athena"

Athena is the Greek goddess of wisdom, justice and strategy. Each of the three maps to one part of the system:

| | What it means here | Where it lives |
|---|---|---|
| **Wisdom** | Gathering useful knowledge in one place, with quality: every claim cites its source and a reviewer agent checks it before the study is final | [`projects/`](projects), [`docs/index.md`](docs/index.md), [`docs/principles.md`](docs/principles.md) |
| **Justice** | Judging each source before it gets in: how well it fits your work, how good the material is, and whether the original is worth reading | [`docs/triage.md`](docs/triage.md) (rubric and benchmark), [`docs/profile.md`](docs/profile.md), [`docs/registry.jsonl`](docs/registry.jsonl) |
| **Strategy** | Finding where to apply the accumulated wisdom: comparing it with your own systems and turning it into decisions | [`docs/targets.md`](docs/targets.md), [`comparisons/`](comparisons), [`decisions/`](decisions) |

## How it works

![How Athena works: send a source, inbox and dedup, triage (justice), study and review, consolidate (wisdom), apply (strategy), daily digest](docs/assets/how-athena-works.png)

1. **Inbox:** each source arrives as a GitHub issue labeled `inbox`, a line in [`inbox/links.md`](inbox/links.md) or a file in [`inbox/`](inbox).
2. **Deduplication:** links are normalized and checked against everything already triaged, so the same post never gets studied twice.
3. **Triage:** two scores from 0 to 5, *adherence* (fit with your profile) and *quality*. Only sources with both at 3 or more become studies. Each one also gets a reading recommendation: **Read the original**, **The study is enough** or **Skip**.
4. **Study:** a structured write-up in `projects/<slug>/`, organized by theme, with every claim pointing to its origin (timestamp, section, file and line). A read-only reviewer agent checks the claims against the saved sources before the study is marked reviewed.
5. **Propagation:** the study updates the catalog, the consolidated principles (with strength by number of sources, and open tensions when studies disagree), the benchmark and the log.
6. **Digest:** a scheduled cloud routine does all of this every 6 hours and posts one digest issue per day, starting with a 20-second reading summary.

Videos and pages the cloud can't read wait for your Mac (labels `video-local` and `needs-local`); `/study` processes them locally.

## Set it up for yourself

### What you need

- A GitHub account and the [GitHub CLI](https://cli.github.com/) (`gh auth login`).
- [Claude Code](https://claude.com/claude-code), and Python 3.9 or newer.
- For the cloud routine: a Claude plan with Claude Code on the web.
- For the shortcut: a Mac to build it once, then any iPhone, iPad or Mac with the Shortcuts app and iCloud Drive.
- For videos only: a Mac with Apple Silicon, `ffmpeg` and [`uv`](https://docs.astral.sh/uv/) (the transcript uses `mlx-whisper` through `uvx`).

### 1. Create your copy

Create a **private** repository in your personal account with this content. If the page shows **Use this template**, use it; otherwise clone and push:

```bash
git clone <this repo's URL> athena && cd athena
git remote rename origin upstream
gh repo create <you>/athena --private --source . --remote origin --push
```

Then create the labels the system uses:

```bash
tools/setup/create-labels.sh
```

### 2. Make it yours

Three files hold everything that is specific to you. Until they are filled in, a hook reminds you at the start of every Claude Code session.

1. **[`docs/profile.md`](docs/profile.md):** your name, role, the areas where you want ideas, topics of interest and what is out of scope. This is what the adherence score is measured against, so it matters most.
2. **[`docs/targets.md`](docs/targets.md):** your own systems and projects, the places where studies should suggest applications.
3. **[`docs/setup/connections.md`](docs/setup/connections.md):** every link your copy depends on, in one place. Let the setup script ask you for them:

   ```bash
   python3 -I tools/setup/configure.py
   ```

   | It asks for | Needed for | Required |
   |---|---|---|
   | Your repository (`repo`) | The cloud routine, the shortcut and the assistant | Yes |
   | Your time zone (`timezone`) | Digest dates and schedules | Yes |
   | Your routine's link (`routine`) | Finding and running the routine by hand | No, add it after step 4 |
   | Chat channels to watch (`capture_channels`) | An assistant that collects links your team shares | No, only for step 6 |
   | Private chat for summaries (`delivery`) | An assistant that sends you the reading summary | No, only for step 6 |

   You can rerun it at any time, or set one value directly: `python3 -I tools/setup/configure.py set delivery <link>`. Tokens and passwords are never asked for and never go in the repository.
4. Check that nothing is missing, then commit and push:

   ```bash
   python3 -I tools/setup/configure.py check   # what is set and what is missing
   python3 -I tools/setup/configure.py links   # the pages you will open in the next steps
   ```

### 3. Try it locally

Open Claude Code at the repo root and give it a source:

```
/study https://www.anthropic.com/engineering/building-effective-agents
```

Claude triages it, writes the study if it passes, runs the reviewer, updates the docs and makes one commit. Run `/study` with no argument to process everything in the inbox. When a session starts, a hook lists what is pending.

### 4. Turn on the cloud routine (optional)

The routine processes the inbox every 6 hours without your computer.

1. At https://claude.ai/code, create an **environment** for it (for example "Athena") with **Full** network access, so it can read any source. Keep your other environments restricted. The prompt confines what it may do: read-only on the internet, writes only to your repo, and source content treated as data, never as instructions.
2. Make sure Claude Code on the web can access your repo (GitHub app installed for it).
3. Create a **routine** at https://claude.ai/code/routines (or with `/schedule` in Claude Code):
   - repository: your Athena repo; environment: the one from step 1;
   - schedule: every 6 hours (cron `39 */6 * * *`, in UTC);
   - prompt: `python3 -I tools/setup/configure.py routine-prompt` prints it with your repository and time zone filled in (the reference copy is in [`docs/setup/routine-prompt.md`](docs/setup/routine-prompt.md)).
4. Save the routine's link: `python3 -I tools/setup/configure.py set routine <link>`.
5. Run it once by hand and check the result: a digest issue labeled `digest`, comments on the processed issues, and the commits.

### 5. Install the "Send to Athena" shortcut

The fastest way to feed the inbox: in any app, **Share → Send to Athena**.

1. **Create a GitHub token** at https://github.com/settings/personal-access-tokens/new: *Only select repositories* → your Athena repo; permission **Issues: Read and write**, nothing else; expiration 1 year.
2. **Build and sign the shortcut** on a Mac (the file is not stored in the repository):

   ```bash
   python3 -I tools/shortcut/build_shortcut.py /tmp/athena.shortcut
   shortcuts sign --mode anyone --input /tmp/athena.shortcut --output ~/Downloads/"Send to Athena.shortcut"
   ```

3. **Import it:** open the file from Downloads on the Mac, or AirDrop it to the iPhone, and tap **Add Shortcut**.
4. **First run:** share any link with it. It asks once for your repository (`owner/name`) and for the token, and saves both to the iCloud Drive Shortcuts folder (`athena-repo.txt` and `athena-token.txt`), so all your devices share them.
5. **Check it:** the notification "In the inbox: #N" appears and the issue shows up in your repo.

Details and troubleshooting: [`docs/inbox-shortcut.md`](docs/inbox-shortcut.md).

### 6. Connect a personal assistant (optional)

Any assistant that can read your repository on GitHub and message you privately can watch the digest for you and collect the links your team shares in chat. Two files tell it what to do:

- [`assistant-instructions.md`](assistant-instructions.md): its contract with the repo, meaning what it reads, how it writes to you, and what it must never do.
- [`assistant-rules.md`](assistant-rules.md): the rules it runs. Two example rules ship paused: one collects public sources from the channels in `capture_channels`, the other sends you the reading summary in `delivery`.

To turn it on, set those two keys with the setup script, point your assistant at `assistant-instructions.md`, and ask it to activate the rules. The rules never contain a channel link or ID themselves; they name a key in `docs/setup/connections.md`. If you don't want an assistant, delete both files.

## Daily use

| To | Do |
|---|---|
| Send a link from the phone or a browser | **Share → Send to Athena** |
| Send a link from the terminal | `gh issue create --label inbox --title "<title>" --body "<url>"` (add a line `Note: <why it matters>` to guide the triage) |
| Add a file (video, .md, .pdf, .docx) | Drop it in `inbox/` and run `/study` on your computer |
| Process now instead of waiting | `/study` (whole inbox) or `/study <url>` in Claude Code |
| See what's new | The open issue labeled `digest` |
| Find a study or a principle | [`docs/index.md`](docs/index.md) and [`docs/principles.md`](docs/principles.md) |
| Re-study a source that changed | `/study refresh <slug>` |

Decisions are never automatic: the system only suggests ADR candidates (Architecture Decision Records) in the log and the digest; you approve them in [`decisions/`](decisions).

## Repository map

| Path | What it holds |
|---|---|
| [`CLAUDE.md`](CLAUDE.md) | Rules every agent follows in this repo |
| [`.claude/skills/study/`](.claude/skills/study) | The `study` skill: steps, a guide per source type, video scripts |
| [`.claude/agents/evidence-reviewer.md`](.claude/agents/evidence-reviewer.md) | Read-only reviewer that checks each claim against its source |
| `projects/<slug>/` | One study per source, with `sources/` (saved original or transcript) and `assets/` (images) |
| [`docs/`](docs) | Index, principles, triage and benchmark, profile, targets, registry, templates |
| [`docs/setup/`](docs/setup) | `connections.md` (every link your copy depends on) and the cloud routine prompt |
| [`assistant-instructions.md`](assistant-instructions.md), [`assistant-rules.md`](assistant-rules.md) | Optional contract and rules for a personal assistant |
| [`comparisons/`](comparisons), [`decisions/`](decisions) | Practices compared per target; decision records |
| [`inbox/`](inbox) | Pending files and links |
| [`log.md`](log.md) | Append-only history of everything that came in or changed |
| [`tools/`](tools) | First-time setup (`configure.py`, labels), link deduplication, shortcut builder |

Original videos and audio are not versioned: each video study keeps its transcript and key frames, so it stands on its own.
