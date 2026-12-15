# Guide: post, article or web page

1. **Fetch the content** with WebFetch. If it fails (login wall, X/Twitter, paywall, JS-rendered page):
   - use agent-browser with Chrome Canary, always **headed** (global rule), and run the `canary-cleanup` skill at the end;
   - if that also fails, ask the owner to paste the text and record that in the frontmatter (`version: text pasted on <date>`).
   - **In the cloud** there's no browser and no one to ask: if the fetch fails (blocked domain, login, paywall), mark the source `needs-local` (see `SKILL.md`) instead of judging it by its title.
   - **X / Twitter:** don't read `x.com` directly (it only returns a truncated summary). Use `https://api.fxtwitter.com/<user>/status/<id>`, which returns JSON with the full text, author, media and quoted post (tested on 2026-10-29). Links inside the post come as `t.co`: follow the redirect and treat the destination as a source of its own if it's the main content.
   - **LinkedIn:** most posts require login. Try the page's `og:title` and `og:description`. If you get the login wall, it's `needs-local`. `lnkd.in` links are shortened: follow the redirect.
2. **Save the source:** `sources/source.md` with the URL, fetch date and the extracted text (no menus or footer). Relevant images (diagrams) go in `assets/`.
3. **Frontmatter:** `version` = fetch date. If the page has an update date, record it in `published`.
4. **Cited links:** list them in a "Cited references" section of the study. Don't ingest them automatically: suggest to the owner which ones are worth adding to the inbox.
5. **Third-party authorship:** state in the header that this is a third-party post that may simplify or date details. Important technical claims should be checked against official documentation before becoming a ●●● principle.

## Refresh

Fetch again, compare with `sources/source.md` (diff) and, if it changed, save it as `sources/source-<date>.md` without overwriting the old one. Update the study and record the change in `log.md`.
