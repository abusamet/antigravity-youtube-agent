#!/usr/bin/env python3
"""bulk.py — bulk metadata edits from a CSV.

Reads a CSV of video IDs and new metadata, fetches each video's
current metadata, prints the exact diff, and only writes it back
with videos.update when you pass --apply.

CSV columns: video_id,title,description,tags,category_id,
privacy_status,publish_at,made_for_kids,language
- tags are separated by ";"
- a blank cell keeps the current value
- __CLEAR__ clears description or tags

Usage:
    python3 bulk.py edits.csv --dry-run
    python3 bulk.py edits.csv --apply --yes

The default is dry-run. --apply asks for confirmation first; --yes
skips it only with unattended mode on (publish.json next to this
script containing {"unattended": true}).

Setup: same OAuth as yt-publish, with the youtube scope (or
youtube.force-ssl). Credentials live in your environment:
    YOUTUBE_CLIENT_ID, YOUTUBE_CLIENT_SECRET, YOUTUBE_REFRESH_TOKEN
No credentials are ever written to a file by this script.

Quota (checked December 2026, Google's Quota Calculator): 1 unit per
video read (videos.list), 50 units per video written (videos.update).
200 edits a day spends the shared 10,000-unit pool.

Original to this repository. Clean Python 3, standard library only.
Network calls go only to Google's OAuth and YouTube Data API endpoints.
"""

import argparse
import csv
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

API = "https://www.googleapis.com/youtube/v3/videos"
TOKEN_URL = "https://oauth2.googleapis.com/token"
CLEAR = "__CLEAR__"

COLUMNS = ["video_id", "title", "description", "tags", "category_id",
           "privacy_status", "publish_at", "made_for_kids", "language"]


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


def _parse_rfc3339(value):
    text = value.strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed


def refresh_access_token():
    names = ("YOUTUBE_CLIENT_ID", "YOUTUBE_CLIENT_SECRET",
             "YOUTUBE_REFRESH_TOKEN")
    values = {name: os.environ.get(name) for name in names}
    missing = [name for name in names if not values[name]]
    if missing:
        fail("missing credentials in environment: %s. See "
             "skills/yt-bulk/SKILL.md for the OAuth setup."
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


def load_csv(path):
    with open(path, newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            fail("empty CSV: no header row found")
        rows = []
        for number, raw in enumerate(reader, start=2):
            row = {(key or "").strip(): (value or "").strip()
                   for key, value in raw.items()}
            row["_line"] = number
            rows.append(row)
    if not rows:
        fail("empty CSV: no data rows found")
    return rows


def validate_rows(rows):
    errors = []
    for row in rows:
        where = "line %d" % row["_line"]
        video_id = row.get("video_id", "")
        if not video_id:
            errors.append("%s: video_id is required" % where)
        elif len(video_id) != 11:
            errors.append("%s: video_id %r is not 11 characters"
                          % (where, video_id))
        title = row.get("title", "")
        if title and title != CLEAR and (
                len(title) > 100 or "<" in title or ">" in title):
            errors.append("%s: title must be 1-100 characters with no "
                          "< or >" % where)
        tags = row.get("tags", "")
        if tags and tags != CLEAR:
            total = sum(len(t.strip()) for t in tags.split(";"))
            if total > 500:
                errors.append("%s: tags total over 500 characters" % where)
            for tag in tags.split(";"):
                if len(tag.strip()) > 30:
                    errors.append("%s: tag %r is longer than 30 "
                                  "characters" % (where, tag.strip()))
        privacy = row.get("privacy_status", "")
        if privacy and privacy not in ("public", "unlisted", "private"):
            errors.append("%s: privacy_status must be public, unlisted "
                          "or private" % where)
        publish_at = row.get("publish_at", "")
        if publish_at:
            when = _parse_rfc3339(publish_at)
            if when is None:
                errors.append("%s: publish_at must be RFC 3339, e.g. "
                              "2026-12-20T15:00:00Z" % where)
            elif when <= datetime.now(timezone.utc):
                errors.append("%s: publish_at must be in the future"
                              % where)
            elif privacy and privacy != "private":
                errors.append("%s: publish_at needs privacy_status "
                              "private" % where)
        made = row.get("made_for_kids", "")
        if made and made not in ("true", "false"):
            errors.append("%s: made_for_kids must be true or false"
                          % where)
    return errors


def fetch_current(token, video_id):
    url = API + "?part=snippet,status&id=" + urllib.parse.quote(video_id)
    status, body, _ = _http("GET", url, headers={
        "Authorization": "Bearer " + token})
    payload = json.loads(body.decode("utf-8", "replace"))
    if status != 200:
        fail("videos.list failed for %s (HTTP %s): %s"
             % (video_id, status, body.decode("utf-8", "replace")[:300]))
    items = payload.get("items") or []
    if not items:
        fail("no such video: %s" % video_id)
    return items[0].get("snippet", {}), items[0].get("status", {})


def build_update(row, snippet, status):
    new_snippet = {
        "title": snippet.get("title", ""),
        "description": snippet.get("description", ""),
        "tags": list(snippet.get("tags") or []),
        "categoryId": snippet.get("categoryId", ""),
    }
    if snippet.get("defaultLanguage"):
        new_snippet["defaultLanguage"] = snippet["defaultLanguage"]
    new_status = {"privacyStatus": status.get("privacyStatus", "private")}
    changes = {}

    def set_field(name, old, new):
        if old != new:
            changes[name] = (old, new)

    if row.get("title"):
        set_field("title", new_snippet["title"], row["title"])
        new_snippet["title"] = row["title"]
    if row.get("description"):
        new_desc = "" if row["description"] == CLEAR else row["description"]
        set_field("description", new_snippet["description"], new_desc)
        new_snippet["description"] = new_desc
    if row.get("tags"):
        new_tags = [] if row["tags"] == CLEAR else [
            t.strip() for t in row["tags"].split(";") if t.strip()]
        set_field("tags", new_snippet["tags"], new_tags)
        new_snippet["tags"] = new_tags
    if row.get("category_id"):
        set_field("categoryId", new_snippet["categoryId"],
                  row["category_id"])
        new_snippet["categoryId"] = row["category_id"]
    if row.get("language"):
        set_field("defaultLanguage",
                  new_snippet.get("defaultLanguage", ""),
                  row["language"])
        new_snippet["defaultLanguage"] = row["language"]
    if row.get("privacy_status"):
        set_field("privacyStatus", new_status["privacyStatus"],
                  row["privacy_status"])
        new_status["privacyStatus"] = row["privacy_status"]
    if row.get("publish_at"):
        set_field("publishAt", status.get("publishAt", ""),
                  row["publish_at"])
        new_status["publishAt"] = row["publish_at"]
    if row.get("made_for_kids"):
        wanted = row["made_for_kids"] == "true"
        set_field("selfDeclaredMadeForKids",
                  status.get("selfDeclaredMadeForKids"), wanted)
        new_status["selfDeclaredMadeForKids"] = wanted
    return changes, new_snippet, new_status


def apply_update(token, video_id, snippet, status):
    url = API + "?part=snippet,status"
    data = {"id": video_id, "snippet": snippet, "status": status}
    status_code, body, _ = _http(
        "PUT", url, body=json.dumps(data).encode("utf-8"),
        headers={"Authorization": "Bearer " + token,
                 "Content-Type": "application/json; charset=UTF-8"})
    if status_code != 200:
        fail("videos.update failed for %s (HTTP %s): %s"
             % (video_id, status_code,
                body.decode("utf-8", "replace")[:500]))
    return json.loads(body.decode("utf-8", "replace"))


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Bulk metadata edits from a CSV. Dry-run by default.")
    parser.add_argument("csv", help="CSV file (see SKILL.md for columns)")
    parser.add_argument("--dry-run", action="store_true",
                        help="print the diff and change nothing (default)")
    parser.add_argument("--apply", action="store_true",
                        help="actually write the changes (asks first)")
    parser.add_argument("--yes", action="store_true",
                        help="skip confirmation; only honored with "
                             "unattended mode on (publish.json)")
    parser.add_argument("--config", default=None,
                        help="path to publish.json")
    parser.add_argument("--json", action="store_true",
                        help="print machine-readable JSON")
    args = parser.parse_args(argv)

    if args.dry_run and args.apply:
        fail("--dry-run and --apply contradict each other")
    rows = load_csv(args.csv)
    errors = validate_rows(rows)
    if errors:
        print("CSV has %d problem(s):" % len(errors), file=sys.stderr)
        for error in errors:
            print("  - %s" % error, file=sys.stderr)
        return 1

    token = None
    if not args.apply:
        # Dry-run works without credentials, but the live diff needs them.
        if all(os.environ.get(name) for name in
               ("YOUTUBE_CLIENT_ID", "YOUTUBE_CLIENT_SECRET",
                "YOUTUBE_REFRESH_TOKEN")):
            token = refresh_access_token()
        else:
            print("note: no credentials found — showing planned values "
                  "only; set YOUTUBE_* to see the live diff.",
                  file=sys.stderr)

    plans = []
    for row in rows:
        if token is not None:
            snippet, status = fetch_current(token, row["video_id"])
            changes, new_snippet, new_status = build_update(
                row, snippet, status)
        else:
            changes = {key: ("(current)", row[key])
                       for key in COLUMNS[1:]
                       if row.get(key)}
            new_snippet, new_status = None, None
        plans.append({"video_id": row["video_id"], "changes": changes,
                      "new_snippet": new_snippet,
                      "new_status": new_status})

    if args.json:
        print(json.dumps(plans, indent=2, default=str))
    else:
        for plan in plans:
            print("video %s:" % plan["video_id"])
            if not plan["changes"]:
                print("  (no changes)")
            for field, (old, new) in plan["changes"].items():
                print("  %s: %r -> %r" % (field, old, new))
        reads = len(plans) if token is not None else 0
        print("%d videos, %d with changes. Quota so far: %d units "
              "(%d reads)." % (len(plans),
                               sum(1 for p in plans if p["changes"]),
                               reads, reads))
    if not args.apply:
        print("Dry run — nothing was changed. Run again with --apply "
              "to write the changes.")
        return 0

    if not confirm("Apply %d video update(s)?"
                   % sum(1 for p in plans if p["changes"]), args):
        print("cancelled.")
        return 1
    if token is None:
        token = refresh_access_token()
    updated = 0
    for plan in plans:
        if not plan["changes"]:
            continue
        apply_update(token, plan["video_id"], plan["new_snippet"],
                     plan["new_status"])
        updated += 1
        print("updated %s" % plan["video_id"])
    print("updated %d videos (%d quota units: %d reads + %d writes)."
          % (updated, len(plans) + updated * 50, len(plans), updated * 50))
    return 0


if __name__ == "__main__":
    sys.exit(main())
