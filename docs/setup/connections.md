# Connections

> Every link this copy of Athena depends on, in one place. Other files point here by key (for example "the channels in `capture_channels`") and never repeat the values.
> **Fill it in** with `python3 -I tools/setup/configure.py`, or edit the Value column by hand. `python3 -I tools/setup/configure.py check` lists what is still missing.
> These values identify your accounts and workspaces. Keep your copy of the repository private.

## Required

| Key | Value | What it is |
|---|---|---|
| `repo` | _not set_ | Your Athena repository, as `https://github.com/<owner>/<name>` |
| `timezone` | _not set_ | Your IANA time zone, used for digest dates and schedules (for example `America/New_York`) |

## Cloud routine (optional)

| Key | Value | What it is |
|---|---|---|
| `routine` | _not set_ | Link to your scheduled routine, so you and your agents can find and run it |

## Personal assistant (optional)

| Key | Value | What it is |
|---|---|---|
| `capture_channels` | _not set_ | Chat channels the assistant watches for sources: one link per channel (the link your chat app gives you with "Copy link"), separated by spaces |
| `delivery` | _not set_ | Link to the private chat where the assistant sends reading summaries |

## Who reads each key

| Key | Read by |
|---|---|
| `repo` | The cloud routine prompt, the assistant (where it creates inbox issues), and you on the shortcut's first run (as `owner/name`) |
| `timezone` | The cloud routine prompt (digest date) and the assistant's schedules |
| `routine` | You, when you want to run the routine by hand or change its schedule |
| `capture_channels` | Rule AR1 in [`assistant-rules.md`](../../assistant-rules.md) |
| `delivery` | Rule AR2 and the delivery rule in [`assistant-rules.md`](../../assistant-rules.md) |

## What never goes here

Tokens, passwords and API keys. The shortcut's GitHub token stays in your iCloud Drive (see [`docs/inbox-shortcut.md`](../inbox-shortcut.md)), never in the repository.
