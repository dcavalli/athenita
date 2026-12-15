# Inbox

Everything here has not yet become a study.

- **Files** (video, .md, .pdf, .docx): drop them straight into this folder.
- **From the iPhone or the Mac:** use the **"Send to Athena"** shortcut in the Share menu. It creates an issue labeled `inbox` (see `docs/inbox-shortcut.md`).
- **From the terminal:** `gh issue create --label inbox --title "<title>" --body "<url>"`.
- **In the editor:** add a line to `links.md`.

Then run `/study` in a Claude Code session opened at the Athena root. Each processed item leaves the inbox: the file goes to `projects/<slug>/sources/` and the link's line is marked `[x]` in `links.md`, with the study slug.

When a session opens, a hook reports how many items are pending.
