#!/usr/bin/env python3
"""reply.py — fetch comment threads, build an approval queue, post approved replies.

Subcommands:
    list  — print the top-level comments on a video (1 quota unit/page)
    draft — fetch threads and write queue.json (no posting)
    post  — post approved entries from a queue file (50 units each)

The default is dry-run: `post` prints what would be posted and posts
nothing. Pass --yes to post, and fully automatic replies (--auto) need
unattended mode on: publish.json next to this script containing
{"unattended": true}.

Setup: same OAuth as yt-publish, with the youtube.force-ssl scope (or
the broader youtube scope). Credentials live in your environment:
    YOUTUBE_CLIENT_ID, YOUTUBE_CLIENT_SECRET, YOUTUBE_REFRESH_TOKEN
No credentials are ever written to a file by this script.

Quota (checked December 2026, Google's Quota Calculator):
commentThreads.list 1 unit per page (up to 100 threads), comments.insert
50 units per reply — 200 replies a day spends the shared 10,000-unit
pool.

Original to this repository. Clean Python 3, standard library only.
Network calls go only to Google's OAuth and YouTube Data API endpoints.
"""

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

API = "https://www.googleapis.com/youtube/v3"
TOKEN_URL = "https://oauth2.googleapis.com/token"

# Spam markers. A comment matching any of these is triaged as bait and
# is never posted, even in --auto mode. Extend with --blocklist.
SPAM_PATTERNS = [
    r"https?://",
    r"sub\s*4\s*sub",
    r"sub for sub",
    r"earn (money|\$)",
    r"free money",
    r"make money fast",
    r"check (out )?my channel",
    r"visit my channel",
    r"crypto.{0,30}(doubl|giveaway|free)",
]


def fail(message):
    print("error: %s" % message, file=sys.stderr)
    raise SystemExit(1)


def _http(method, url, body=None, headers=None):
    req = urllib.request.Request(url, data=body,
                                 headers=headers or {}, method=method)
    try:
        with urllib.request.urlopen(req) as resp:
            return resp.status, resp.read(), resp.headers
    except urllib.error.HTTPError as err:
        return err.code, err.read(), err.headers


def refresh_access_token():
    names = ("YOUTUBE_CLIENT_ID", "YOUTUBE_CLIENT_SECRET",
             "YOUTUBE_REFRESH_TOKEN")
    values = {name: os.environ.get(name) for name in names}
    missing = [name for name in names if not values[name]]
    if missing:
        fail("missing credentials in environment: %s. See "
             "skills/yt-reply/SKILL.md for the OAuth setup."
             % ", ".join(missing))
    data = urllib.parse.urlencode({
        "grant_type": "refresh_token",
        "client_id": values["YOUTUBE_CLIENT_ID"],
        "client_secret": values["YOUTUBE_CLIENT_SECRET"],
        "refresh_token": values["YOUTUBE_REFRESH_TOKEN"],
    }).encode("utf-8")
    status, body, _ = _http(
        "POST", TOKEN_URL, body=data,
        headers={"Content-Type": "application/x-www-form-urlencoded"})
    payload = json.loads(body.decode("utf-8", "replace"))
    if status != 200 or "access_token" not in payload:
        fail("token refresh failed (HTTP %s): %s"
             % (status, payload.get("error_description")
                or payload.get("error")
                or body.decode("utf-8", "replace")[:300]))
    return payload["access_token"]


def load_unattended(config_path):
    path = config_path
    if path is None:
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "publish.json")
        cwd = os.path.join(os.getcwd(), "publish.json")
        path = here if os.path.exists(here) else cwd
    if not os.path.exists(path):
        return False
    try:
        with open(path, encoding="utf-8") as handle:
            return bool(json.load(handle).get("unattended"))
    except (OSError, ValueError):
        return False


def confirm(question, args):
    unattended = load_unattended(args.config)
    if args.yes:
        if unattended:
            return True
        print("warning: --yes is ignored unless unattended mode is on "
              "(publish.json with {\"unattended\": true}).",
              file=sys.stderr)
    if not sys.stdin.isatty():
        fail("confirmation needed: run interactively, or switch on "
             "unattended mode and pass --yes")
    answer = input(question + " [y/N] ").strip().lower()
    return answer in ("y", "yes")


def load_blocklist(path):
    if not path:
        return []
    with open(path, encoding="utf-8") as handle:
        return [line.strip() for line in handle
                if line.strip() and not line.startswith("#")]


def triage(text, blocklist):
    lowered = text.lower()
    for phrase in blocklist:
        if phrase and phrase.lower() in lowered:
            return "bait", "blocklisted phrase: %s" % phrase
    for pattern in SPAM_PATTERNS:
        if re.search(pattern, lowered):
            return "bait", "spam pattern: %s" % pattern
    if "?" in text or re.match(
            r"^(how|what|why|when|where|can|could|should|is|are|do|does|"
            r"will|would)\b", lowered):
        return "question", ""
    if re.search(r"\b(actually|wrong|mistake|correction|not true|"
                 r"incorrect)\b", lowered):
        return "correction", ""
    if re.search(r"\b(thank|thanks|great|love|loved|amazing|awesome|"
                 r"best|helpful|brilliant)\b", lowered):
        return "praise", ""
    return "other", ""


def api_get(token, path, params):
    url = API + path + "?" + urllib.parse.urlencode(params)
    status, body, _ = _http("GET", url, headers={
        "Authorization": "Bearer " + token})
    payload = json.loads(body.decode("utf-8", "replace"))
    if status != 200:
        fail("API call failed (HTTP %s): %s"
             % (status, body.decode("utf-8", "replace")[:300]))
    return payload


def api_post(token, path, params, data):
    url = API + path + "?" + urllib.parse.urlencode(params)
    status, body, _ = _http(
        "POST", url, body=json.dumps(data).encode("utf-8"),
        headers={"Authorization": "Bearer " + token,
                 "Content-Type": "application/json; charset=UTF-8"})
    payload = json.loads(body.decode("utf-8", "replace"))
    if status != 200:
        fail("API call failed (HTTP %s): %s"
             % (status, body.decode("utf-8", "replace")[:300]))
    return payload


def fetch_threads(token, video_id, max_results):
    payload = api_get(token, "/commentThreads", {
        "part": "snippet", "videoId": video_id,
        "maxResults": max(1, min(100, max_results)),
        "order": "time", "textFormat": "plainText"})
    threads = []
    for item in payload.get("items", []):
        top = item["snippet"]["topLevelComment"]
        threads.append({
            "thread_id": item["id"],
            "comment_id": top["id"],
            "author": top["snippet"].get("authorDisplayName", ""),
            "text": top["snippet"].get("textDisplay", ""),
        })
    return threads, "nextPageToken" in payload


def cmd_list(args):
    token = refresh_access_token()
    threads, more = fetch_threads(token, args.video_id, args.max_results)
    if args.json:
        print(json.dumps(threads, indent=2))
        return 0
    for entry in threads:
        print("[%s] %s: %s" % (entry["thread_id"][:12],
                               entry["author"], entry["text"][:200]))
    print("%d threads (1 quota unit). %s" % (
        len(threads),
        "More pages exist; re-run with a higher --max-results is not "
        "supported — page through in Studio." if more else ""))
    return 0


def cmd_draft(args):
    token = refresh_access_token()
    blocklist = load_blocklist(args.blocklist)
    threads, more = fetch_threads(token, args.video_id, args.max_results)
    entries = []
    for thread in threads:
        label, reason = triage(thread["text"], blocklist)
        entries.append({
            "thread_id": thread["thread_id"],
            "comment_id": thread["comment_id"],
            "author": thread["author"],
            "text": thread["text"],
            "triage": label,
            "draft": "",
            "approved": False,
            "status": "skip" if label == "bait" else "pending",
            "skip_reason": reason,
        })
    queue = {"video_id": args.video_id, "entries": entries}
    with open(args.out, "w", encoding="utf-8") as handle:
        json.dump(queue, handle, indent=2, ensure_ascii=False)
    counts = {}
    for entry in entries:
        counts[entry["triage"]] = counts.get(entry["triage"], 0) + 1
    print("wrote %s: %d entries %s%s" % (
        args.out, len(entries), counts,
        " (more pages exist; first page only)" if more else ""))
    print("Fill in the drafts, set approved: true, then run: "
          "reply.py post --queue %s --dry-run" % args.out)
    return 0


def cmd_post(args):
    with open(args.queue, encoding="utf-8") as handle:
        queue = json.load(handle)
    entries = queue.get("entries", [])
    if args.auto:
        todo = [e for e in entries
                if e.get("status") != "skip" and (e.get("draft") or "")]
    else:
        todo = [e for e in entries
                if e.get("approved") and e.get("status") != "skip"
                and (e.get("draft") or "")]
    skipped = [e for e in entries if e.get("status") == "skip"]
    unapproved = [e for e in entries
                  if not args.auto and not e.get("approved")
                  and e.get("status") != "skip"]
    if args.dry_run:
        print("Dry run — nothing will be posted.")
        for entry in todo:
            print("- reply to %s (%s): %s"
                  % (entry["author"], entry["triage"], entry["draft"][:160]))
        print("%d to post, %d skipped by the filter, %d unapproved. "
              "Quota if posted: %d units (%d replies x 50)."
              % (len(todo), len(skipped), len(unapproved),
                 len(todo) * 50, len(todo)))
        return 0
    if not todo:
        print("nothing to post.")
        return 0
    if not confirm("Post %d replies to video %s?"
                   % (len(todo), queue.get("video_id")), args):
        print("cancelled.")
        return 1
    token = refresh_access_token()
    posted = 0
    for entry in todo:
        result = api_post(token, "/comments", {"part": "snippet"}, {
            "snippet": {"parentId": entry["comment_id"],
                        "textOriginal": entry["draft"]}})
        entry["status"] = "posted"
        entry["reply_id"] = result.get("id")
        posted += 1
        print("posted reply to %s (id %s)"
              % (entry["author"], result.get("id")))
    with open(args.queue, "w", encoding="utf-8") as handle:
        json.dump(queue, handle, indent=2, ensure_ascii=False)
    print("posted %d replies (%d quota units). Queue file updated."
          % (posted, posted * 50))
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Fetch comment threads, build an approval queue, "
                    "post approved replies. Dry-run by default.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_list = sub.add_parser("list", help="print top-level comments")
    p_list.add_argument("--video-id", required=True)
    p_list.add_argument("--max-results", type=int, default=100)
    p_list.add_argument("--json", action="store_true")
    p_list.set_defaults(func=cmd_list)

    p_draft = sub.add_parser("draft", help="fetch threads, write a queue")
    p_draft.add_argument("--video-id", required=True)
    p_draft.add_argument("--out", required=True, help="queue JSON file")
    p_draft.add_argument("--max-results", type=int, default=100)
    p_draft.add_argument("--blocklist", default=None,
                         help="file of phrases to never reply to, one "
                              "per line")
    p_draft.set_defaults(func=cmd_draft)

    p_post = sub.add_parser("post", help="post approved replies")
    p_post.add_argument("--queue", required=True)
    p_post.add_argument("--auto", action="store_true",
                        help="post every non-skipped draft, ignoring the "
                             "approved flag (needs unattended mode + --yes)")
    p_post.add_argument("--dry-run", action="store_true",
                        help="print what would be posted (default)")
    p_post.add_argument("--yes", action="store_true",
                        help="skip confirmation; only honored with "
                             "unattended mode on (publish.json)")
    p_post.add_argument("--config", default=None,
                        help="path to publish.json")
    p_post.set_defaults(func=cmd_post)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
