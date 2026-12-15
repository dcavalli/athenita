"""First-time setup: capture the links this copy of Athena depends on.

All values live in docs/setup/connections.md. This script fills that file in,
checks it, and prints what is derived from it.

Usage (from anywhere inside the repo):
  python3 -I tools/setup/configure.py                  # ask for each value
  python3 -I tools/setup/configure.py set <key> <value>   # set one value ("-" clears it)
  python3 -I tools/setup/configure.py check [--quiet]  # what is missing (exit 1 if required)
  python3 -I tools/setup/configure.py links            # the pages you will open during setup
  python3 -I tools/setup/configure.py routine-prompt   # the cloud routine prompt, filled in

Tokens and passwords never go in the repository; this script does not ask for any.
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CONNECTIONS = ROOT / "docs" / "setup" / "connections.md"
ROUTINE_PROMPT = ROOT / "docs" / "setup" / "routine-prompt.md"
TEMPLATE_FILES = ("docs/profile.md", "docs/targets.md")

UNSET = "_not set_"
ROW = re.compile(r"^\| `(?P<key>[a-z_]+)` \| (?P<value>.*?) \| (?P<rest>.*\|)\s*$")
PLACEHOLDER = re.compile(r"<[A-Za-z][^<>\n]*>")


class Invalid(ValueError):
    """A value the owner typed that can't be used."""


def clean_repo(value):
    """owner/name, an https URL or an SSH remote -> https://github.com/owner/name"""
    m = re.fullmatch(
        r"(?:https?://github\.com/|git@github\.com:|ssh://git@github\.com/)?"
        r"(?P<owner>[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?)/(?P<name>[A-Za-z0-9._-]+?)(?:\.git)?/?",
        value.strip(),
    )
    if not m:
        raise Invalid("expected owner/name or https://github.com/owner/name")
    return f"https://github.com/{m['owner']}/{m['name']}"


def clean_timezone(value):
    value = value.strip()
    try:
        from zoneinfo import ZoneInfo
        ZoneInfo(value)
    except Exception:
        raise Invalid("expected an IANA time zone such as America/New_York or Europe/Berlin") from None
    if "/" not in value and value != "UTC":
        raise Invalid("expected a region/city time zone such as America/New_York, or UTC")
    return value


def clean_url(value):
    value = value.strip()
    if not re.fullmatch(r"https://[^\s|<>]+\.[^\s|<>]+", value):
        raise Invalid("expected a link that starts with https://")
    return value


def clean_urls(value):
    parts = [p for p in re.split(r"[\s,]+", value.strip()) if p]
    if not parts:
        raise Invalid("expected one or more links")
    seen = []
    for p in parts:
        url = clean_url(p)
        if url not in seen:
            seen.append(url)
    return " ".join(seen)


# key -> (required, validator, question shown in the interactive run)
KEYS = {
    "repo": (True, clean_repo, "Your Athena repository (owner/name or its GitHub link)"),
    "timezone": (True, clean_timezone, "Your time zone (for example America/New_York)"),
    "routine": (False, clean_url, "Link to your cloud routine (optional)"),
    "capture_channels": (False, clean_urls, "Chat channel links the assistant watches, separated by spaces (optional)"),
    "delivery": (False, clean_url, "Link to the private chat where the assistant sends summaries (optional)"),
}


def read_values(path=None):
    path = path or CONNECTIONS
    values = {}
    for line in path.read_text().splitlines():
        m = ROW.match(line)
        if m and m["key"] in KEYS and m["key"] not in values:
            value = m["value"].strip()
            values[m["key"]] = "" if value == UNSET else value
    missing_rows = [k for k in KEYS if k not in values]
    if missing_rows:
        raise SystemExit(f"{path}: no table row for {', '.join(missing_rows)}. Restore the row(s) and try again.")
    return values


def write_value(key, value, path=None):
    """Validate and store one value. An empty value or "-" clears it."""
    path = path or CONNECTIONS
    if key not in KEYS:
        raise Invalid(f"unknown key '{key}' (known: {', '.join(KEYS)})")
    value = value.strip()
    stored = "" if value in ("", "-") else KEYS[key][1](value)
    if "|" in stored or "\n" in stored:
        raise Invalid("the value can't contain '|' or a line break")
    read_values(path)  # fails loudly if a row was deleted
    out, done = [], False
    for line in path.read_text().splitlines():
        m = ROW.match(line)
        if m and m["key"] == key and not done:
            line = f"| `{key}` | {stored or UNSET} | {m['rest']}"
            done = True
        out.append(line)
    path.write_text("\n".join(out) + "\n")
    return stored


def unfilled_templates(root=None):
    """Template files that still have <placeholders> in them."""
    root = root or ROOT
    left = []
    for rel in TEMPLATE_FILES:
        f = root / rel
        if f.exists() and PLACEHOLDER.search(f.read_text()):
            left.append(rel)
    return left


def owner_name(values):
    return values["repo"].removeprefix("https://github.com/") if values["repo"] else ""


def remote_repo():
    """The GitHub repo of `origin`, as a default for the first question."""
    try:
        url = subprocess.run(["git", "-C", str(ROOT), "remote", "get-url", "origin"],
                             capture_output=True, text=True, timeout=5).stdout.strip()
        return clean_repo(url) if url else ""
    except (OSError, subprocess.SubprocessError, Invalid):
        return ""


def cmd_check(quiet=False, path=None, root=None):
    values = read_values(path)
    missing = [k for k, (required, _, _) in KEYS.items() if required and not values[k]]
    templates = unfilled_templates(root)
    if quiet:
        if missing or templates:
            todo = []
            if missing:
                todo.append(f"{', '.join(missing)} not set in docs/setup/connections.md")
            if templates:
                todo.append(f"{' and '.join(templates)} still a template")
            print(f"Athena setup is not finished: {'; '.join(todo)}. "
                  "Offer to run `python3 -I tools/setup/configure.py` and to help fill in the template files.")
    else:
        for key, (required, _, _) in KEYS.items():
            state = values[key] or ("MISSING (required)" if required else "not set (optional)")
            print(f"{key:17} {state}")
        for rel in TEMPLATE_FILES:
            print(f"{rel:17} {'still a template: replace every <...>' if rel in templates else 'filled in'}")
        print("\nSetup is complete." if not (missing or templates) else "\nSetup is not finished.")
    return 1 if (missing or templates) else 0


def cmd_links(path=None):
    values = read_values(path)
    repo = values["repo"]
    rows = [
        ("Create your GitHub token (shortcut)", "https://github.com/settings/personal-access-tokens/new"),
        ("Create the cloud routine", "https://claude.ai/code/routines"),
        ("Your routine", values["routine"] or "(not set: `routine`)"),
    ]
    if repo:
        rows = [
            ("Repository", repo),
            ("Inbox (open issues)", f"{repo}/issues?q=is%3Aissue+is%3Aopen+label%3Ainbox"),
            ("Today's digest", f"{repo}/issues?q=is%3Aissue+is%3Aopen+label%3Adigest"),
            ("Waiting for your computer", f"{repo}/issues?q=is%3Aissue+is%3Aopen+label%3Avideo-local%2Cneeds-local"),
            ("Labels", f"{repo}/labels"),
        ] + rows
    else:
        print("`repo` is not set yet, so the repository links are left out.\n")
    for label, url in rows:
        print(f"{label + ':':36} {url}")
    return 0


def routine_prompt(values, text=None):
    """The fenced prompt from routine-prompt.md with the placeholders filled in."""
    text = text if text is not None else ROUTINE_PROMPT.read_text()
    m = re.search(r"^```markdown\n(.*?)^```\s*$", text, flags=re.S | re.M)
    if not m:
        raise SystemExit(f"{ROUTINE_PROMPT}: couldn't find the ```markdown block with the prompt.")
    if not (values["repo"] and values["timezone"]):
        raise SystemExit("Set `repo` and `timezone` first: python3 -I tools/setup/configure.py")
    return m.group(1).replace("<owner>/<repo>", owner_name(values)).replace("<timezone>", values["timezone"])


def cmd_interactive():
    print("Athena setup. Press Enter to keep the value shown, or type - to clear it.\n")
    values = read_values()
    for key, (required, _, question) in KEYS.items():
        current = values[key] or (remote_repo() if key == "repo" else "")
        while True:
            try:
                answer = input(f"{question}\n  [{current or 'not set'}]: ").strip()
            except EOFError:
                print("\nStopped. Nothing else was changed.")
                return 1
            try:
                stored = write_value(key, answer or current)
            except Invalid as e:
                print(f"  Not saved: {e}.")
                continue
            if required and not stored:
                print("  This one is required.")
                continue
            break
        print()
    print("Saved to docs/setup/connections.md.\n")
    return cmd_check()


def main(argv):
    if not CONNECTIONS.exists():
        sys.exit(f"{CONNECTIONS} is missing. Run this inside an Athena repository.")
    try:
        if not argv:
            return cmd_interactive()
        cmd, args = argv[0], argv[1:]
        if cmd == "set" and len(args) >= 2:
            stored = write_value(args[0], " ".join(args[1:]))
            print(f"{args[0]}: {stored or 'cleared'}")
            return 0
        if cmd == "check" and args in ([], ["--quiet"]):
            return cmd_check(quiet=bool(args))
        if cmd == "links" and not args:
            return cmd_links()
        if cmd == "routine-prompt" and not args:
            print(routine_prompt(read_values()), end="")
            return 0
    except Invalid as e:
        sys.exit(f"Not saved: {e}.")
    sys.exit(__doc__.strip())


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
