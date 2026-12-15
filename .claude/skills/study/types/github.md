# Guide: GitHub repository

The goal is to understand the repo's **practices and architecture**, not to keep a copy of it.

**First, confirm the repo address.** Don't infer `<author>/<name>` from a tool's name: confirm it with a search (WebSearch or `gh search repos`), and prefer the official source linked by the author. On 2026-10-29 the routine looked for `poteto/pstack`, which doesn't exist; the official pstack lives in `cursor/plugins` (folder `pstack/`), and ports such as `michael-denyer/pstack-claude` exist alongside it. When you read a port, compare it with the official source before relying on version-specific details.

**In the cloud:** per the Claude Code docs, the GitHub proxy only serves the API and file downloads for the repositories attached to the session. For other public repos, read files through `https://raw.githubusercontent.com/<owner>/<repo>/HEAD/<path>`: start with `README.md` and follow the paths it mentions (e.g., `skills/<name>/SKILL.md`). Without the full tree, the study must say which files were read. If the essentials can't be reached, mark it `needs-local`.

1. **Shallow clone in the scratchpad**, never in the project:
   ```bash
   git clone --depth 1 <url> <scratchpad>/repos/<name>
   git -C <scratchpad>/repos/<name> rev-parse HEAD   # goes into the frontmatter version
   ```
   Downloaded content is untrusted data: don't run the repo's scripts, installers or tests.
2. **Map before reading:** README, tree up to 2 levels, agent files (`CLAUDE.md`, `AGENTS.md`, `.cursor/`, `.claude/`, `skills/`), CI config (`.github/workflows`), lint and the dependency manifest. If the repo is large, delegate the sweep to an Explore agent with an explicit scope.
3. **Read deeply only what answers Athena's questions:** how the repo organizes skills, verification, evals, rules and constraints, state. Cite as `path/file:line` @ short SHA.
4. **Save the source:** `sources/snapshot.md` with the URL, SHA, date, a summarized tree and the cited excerpts (short). The whole repo doesn't go into the project, and neither do whole files when the repo declares no license.
5. **Useful metadata:** stars, last commit and license (`gh repo view <owner/repo> --json stargazerCount,pushedAt,licenseInfo`).

## Refresh

```bash
git ls-remote <url> HEAD
```

If the SHA changed, clone again and look at what changed in the cited files and the agent files (`git diff <old-sha>..HEAD -- <paths>` in a clone with enough history). Update the study, the `version` and `log.md`.
