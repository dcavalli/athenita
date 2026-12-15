"""Source deduplication for Athena.

Usage:
  python3 -I tools/dedup/registry.py canonical <url>         # print the canonical address
  python3 -I tools/dedup/registry.py check <url> [<url>...]  # look up each url in the registry (one JSON per line)
  python3 -I tools/dedup/registry.py add --url U --decision D [--slug S] [--issue N] [--note T]   # insert or update

The registry is docs/registry.jsonl: one JSON line per source already triaged.
Decisions: incorporated | rejected | needs-local | video-local
"""
import argparse
import datetime
import json
import os
import re
import sys
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

REGISTRY = os.path.join(os.path.dirname(__file__), "..", "..", "docs", "registry.jsonl")

TRACKING = re.compile(r"^(utm_.*|s|t|si|ref|ref_src|ref_url|fbclid|gclid|igshid|mc_cid|mc_eid|a|trk|trackingid|lipi|rcm|source|feature)$", re.I)
X_HOSTS = {"x.com", "twitter.com", "mobile.twitter.com", "mobile.x.com", "fxtwitter.com", "vxtwitter.com", "api.fxtwitter.com"}
IG_HOSTS = {"instagram.com", "m.instagram.com", "instagr.am"}
# /p/, /reel/, /reels/ and /tv/ all address one media by its shortcode, with or without the
# username in front. /share/... carries an opaque token and /reels/audio/<id> is a sound page.
IG_MEDIA = re.compile(r"^/(?:(?!share/)[^/]+/)?(?:p|reels?|tv)/(?!audio(?:/|$))([A-Za-z0-9_-]+)")


def canonical(url):
    url = url.strip().strip("<>").rstrip(".,;)")
    if "://" not in url:
        url = "https://" + url
    parts = urlsplit(url)
    host = parts.netloc.lower().split("@")[-1].split(":")[0]
    if host.startswith("www."):
        host = host[4:]
    path = re.sub(r"/+$", "", parts.path) or "/"

    if host in X_HOSTS:
        m = re.search(r"/status(?:es)?/(\d+)", path)
        if m:
            return f"x.com/status/{m.group(1)}"
        return f"x.com{path.lower()}"

    if host in IG_HOSTS:
        # The query is dropped whole: share parameters (dmpr, igsh) differ on every share.
        m = IG_MEDIA.match(path)
        if m:
            return f"instagram.com/p/{m.group(1)}"

    if host == "youtu.be":
        return f"youtube.com/watch?v={path.strip('/')}"
    if host in {"youtube.com", "m.youtube.com"}:
        q = dict(parse_qsl(parts.query))
        if path == "/watch" and "v" in q:
            return f"youtube.com/watch?v={q['v']}"
        m = re.match(r"/(shorts|live|embed)/([^/]+)", path)
        if m:
            return f"youtube.com/watch?v={m.group(2)}"

    if host == "github.com":
        segs = [s for s in path.split("/") if s]
        if len(segs) >= 2:
            return "github.com/" + "/".join(s.lower() for s in segs[:2]) + ("/" + "/".join(segs[2:]) if len(segs) > 2 else "")

    query = urlencode(sorted((k, v) for k, v in parse_qsl(parts.query) if not TRACKING.match(k)))
    return urlunsplit(("", host, path, query, "")).lstrip("/")


def load():
    if not os.path.exists(REGISTRY):
        return []
    with open(REGISTRY) as f:
        return [json.loads(line) for line in f if line.strip()]


def check(urls):
    entries = load()
    results = []
    for url in urls:
        key = canonical(url)
        hits = [e for e in entries if e["canonical"] == key or key in e.get("aliases", [])]
        results.append({"url": url, "canonical": key, "matches": hits})
    seen = {}
    for r in results:
        r["same_as_earlier_in_batch"] = seen.get(r["canonical"])
        seen.setdefault(r["canonical"], r["url"])
    return results


def add(args):
    """Insert the source or update its existing row (e.g., needs-local -> incorporated)."""
    entries = load()
    key = canonical(args.url)
    entry = next((e for e in entries if e["canonical"] == key or key in e.get("aliases", [])), None)
    fields = {
        "decision": args.decision,
        "slug": args.slug,
        "issue": args.issue,
        "date": datetime.date.today().isoformat(),
        "note": args.note,
    }
    if entry:
        entry.update({k: v for k, v in fields.items() if v is not None})
        status = "updated"
    else:
        entry = {"canonical": key, "url": args.url, **fields}
        entries.append(entry)
        status = "added"
    with open(REGISTRY, "w") as f:
        f.writelines(json.dumps(e, ensure_ascii=False) + "\n" for e in entries)
    print(json.dumps({"status": status, **entry}, ensure_ascii=False))


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("canonical").add_argument("url")
    sub.add_parser("check").add_argument("urls", nargs="+")
    p_add = sub.add_parser("add")
    p_add.add_argument("--url", required=True)
    p_add.add_argument("--decision", required=True, choices=["incorporated", "rejected", "needs-local", "video-local"])
    p_add.add_argument("--slug")
    p_add.add_argument("--issue", type=int)
    p_add.add_argument("--note")
    args = parser.parse_args()

    if args.cmd == "canonical":
        print(canonical(args.url))
    elif args.cmd == "check":
        print(json.dumps(check(args.urls), ensure_ascii=False, indent=2))
    else:
        add(args)


if __name__ == "__main__":
    sys.exit(main())
