#!/usr/bin/env python3
"""upload.py — upload a video to YouTube with the Data API v3.

Resumable upload (videos.insert): one call opens the session, then the
file goes up in 8 MB chunks, resuming from the last confirmed byte
after a failure. Dry-run by default: it prints the exact request and
uploads nothing unless you pass --publish.

Usage:
    python3 upload.py video.mp4 --title "..." --category-id 22
    python3 upload.py video.mp4 --title "..." --category-id 22 --publish
    python3 upload.py video.mp4 --meta meta.json --privacy private \
        --publish-at 2026-12-20T15:00:00Z --publish --yes

Setup (once): create a Google Cloud project, enable YouTube Data API
v3, create OAuth credentials (Desktop app) with the youtube.upload
scope, and store the credentials in your environment:
    YOUTUBE_CLIENT_ID, YOUTUBE_CLIENT_SECRET, YOUTUBE_REFRESH_TOKEN
No credentials are ever written to a file by this script. The refresh
token is only ever sent to Google's token endpoint.

Quota (checked December 2026, Google's Quota Calculator): each upload
costs 1 call from the Video Uploads bucket — 100 videos.insert calls
per project per day. Older guides say 1,600 units; that was the rule
before December 2025.

Original to this repository. Clean Python 3, standard library only.
Network calls go only to Google's OAuth and YouTube upload endpoints.
"""

import argparse
import json
import mimetypes
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

TOKEN_URL = "https://oauth2.googleapis.com/token"
UPLOAD_URL = "https://www.googleapis.com/upload/youtube/v3/videos"
API_URL = "https://www.googleapis.com/youtube/v3/videos"
DEFAULT_CHUNK_MB = 8
MAX_FILE_BYTES = 256 * 1024 * 1024 * 1024  # 256 GB

# Common YouTube category IDs. The full list is videoCategories.list.
CATEGORIES = {
    "1": "Film & Animation", "2": "Autos & Vehicles", "10": "Music",
    "15": "Pets & Animals", "17": "Sports", "19": "Travel & Events",
    "20": "Gaming", "22": "People & Blogs", "23": "Comedy",
    "24": "Entertainment", "25": "News & Politics",
    "26": "Howto & Style", "27": "Education",
    "28": "Science & Technology", "29": "Nonprofits & Activism",
}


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
             "skills/yt-publish/SKILL.md for the OAuth setup."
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


def build_metadata(args):
    meta = {}
    if args.meta:
        with open(args.meta, encoding="utf-8") as handle:
            meta = json.load(handle)
        if not isinstance(meta, dict):
            fail("--meta must contain a JSON object")
    snippet = dict(meta.get("snippet") or {})
    status = dict(meta.get("status") or {})
    placement = dict(meta.get("paidProductPlacementDetails") or {})

    if args.title is not None:
        snippet["title"] = args.title
    if args.description is not None:
        snippet["description"] = args.description
    if args.tags is not None:
        snippet["tags"] = [t.strip() for t in args.tags.split(",")
                           if t.strip()]
    if args.category_id is not None:
        snippet["categoryId"] = args.category_id
    if args.language is not None:
        snippet["defaultLanguage"] = args.language
    if args.privacy is not None:
        status["privacyStatus"] = args.privacy
    if args.publish_at is not None:
        status["publishAt"] = args.publish_at
    if args.made_for_kids is not None:
        status["selfDeclaredMadeForKids"] = args.made_for_kids == "true"
    if args.synthetic_media is not None:
        status["containsSyntheticMedia"] = args.synthetic_media == "true"
    if args.paid_placement is not None:
        placement["hasPaidProductPlacement"] = \
            args.paid_placement == "true"

    # Defaults applied after merging flags over --meta.
    snippet.setdefault("description", "")
    snippet.setdefault("tags", [])
    snippet.setdefault("defaultLanguage", "en")
    status.setdefault("privacyStatus", "private")
    status.setdefault("selfDeclaredMadeForKids", False)
    status.setdefault("containsSyntheticMedia", False)
    placement.setdefault("hasPaidProductPlacement", False)

    title = snippet.get("title") or ""
    if not title or len(title) > 100 or "<" in title or ">" in title:
        fail("title must be 1-100 characters with no < or >")
    if not snippet.get("categoryId"):
        fail("categoryId is required (--category-id); see --help for "
             "the common list")
    if status.get("publishAt"):
        when = _parse_rfc3339(status["publishAt"])
        if when is None:
            fail("publishAt must be RFC 3339, e.g. 2026-12-20T15:00:00Z")
        if when <= datetime.now(timezone.utc):
            fail("publishAt must be in the future")
        if status.get("privacyStatus") != "private":
            fail("publishAt needs privacyStatus private")
    return {"snippet": snippet, "status": status,
            "paidProductPlacementDetails": placement}


def start_session(token, metadata, file_size, mime):
    headers = {
        "Authorization": "Bearer " + token,
        "Content-Type": "application/json; charset=UTF-8",
        "X-Upload-Content-Type": mime,
        "X-Upload-Content-Length": str(file_size),
    }
    body = json.dumps(metadata).encode("utf-8")
    url = (UPLOAD_URL + "?uploadType=resumable"
           "&part=snippet,status,paidProductPlacementDetails")
    status, resp_body, resp_headers = _http("POST", url, body=body,
                                            headers=headers)
    if status != 200:
        fail("could not start upload session (HTTP %s): %s"
             % (status, resp_body.decode("utf-8", "replace")[:500]))
    session = resp_headers.get("Location")
    if not session:
        fail("upload session started but Google returned no session URI")
    return session


def _query_resume(session_uri, file_size):
    headers = {"Content-Length": "0",
               "Content-Range": "bytes */%d" % file_size}
    status, _body, resp_headers = _http("PUT", session_uri, body=b"",
                                        headers=headers)
    if status == 308:
        ranged = resp_headers.get("Range", "")
        if ranged.startswith("bytes=0-"):
            return int(ranged.split("-")[1]) + 1
        return 0
    if status in (200, 201):
        return file_size
    return None


def upload_chunks(session_uri, path, file_size, chunk_bytes):
    uploaded = 0
    stalled = 0
    with open(path, "rb") as handle:
        while uploaded < file_size:
            handle.seek(uploaded)
            chunk = handle.read(chunk_bytes)
            if not chunk:
                break
            start = uploaded
            end = uploaded + len(chunk) - 1
            headers = {
                "Content-Length": str(len(chunk)),
                "Content-Range": "bytes %d-%d/%d" % (start, end, file_size),
            }
            attempt = 0
            while True:
                status, body, resp_headers = _http(
                    "PUT", session_uri, body=chunk, headers=headers)
                if status in (200, 201):
                    return json.loads(body.decode("utf-8", "replace"))
                if status == 308:
                    ranged = resp_headers.get("Range", "")
                    if ranged.startswith("bytes=0-"):
                        confirmed = int(ranged.split("-")[1]) + 1
                    else:
                        confirmed = start
                    if confirmed <= uploaded:
                        stalled += 1
                        if stalled >= 3:
                            fail("upload stalled: the server keeps "
                                 "confirming no new bytes")
                    else:
                        stalled = 0
                    uploaded = confirmed
                    break
                if status in (429, 500, 502, 503, 504) and attempt < 5:
                    attempt += 1
                    time.sleep(min(2 ** attempt, 32))
                    confirmed = _query_resume(session_uri, file_size)
                    if confirmed is not None:
                        uploaded = confirmed
                        break
                    continue
                fail("upload failed (HTTP %s): %s"
                     % (status, body.decode("utf-8", "replace")[:500]))
    fail("upload ended without a response from YouTube")


def wait_processed(token, video_id, max_minutes):
    deadline = time.time() + max_minutes * 60
    url = API_URL + "?part=status&id=" + urllib.parse.quote(video_id)
    headers = {"Authorization": "Bearer " + token}
    while True:
        status, body, _ = _http("GET", url, headers=headers)
        if status == 200:
            payload = json.loads(body.decode("utf-8", "replace"))
            items = payload.get("items") or []
            if items:
                state = items[0].get("status", {}).get("uploadStatus")
                print("upload status: %s" % state)
                if state == "processed":
                    return True
                if state in ("failed", "rejected"):
                    print("upload did not process: %s" % state,
                          file=sys.stderr)
                    return False
        if time.time() > deadline:
            print("still processing after %d minutes; check in Studio"
                  % max_minutes)
            return False
        time.sleep(15)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Upload a video to YouTube (videos.insert, "
                    "resumable). Dry-run by default.",
        epilog="Categories: " + ", ".join(
            "%s %s" % (num, name)
            for num, name in sorted(CATEGORIES.items())))
    parser.add_argument("video", help="video file to upload")
    parser.add_argument("--title", help="video title (1-100 chars)")
    parser.add_argument("--description", default=None)
    parser.add_argument("--tags", help="comma-separated tags")
    parser.add_argument("--category-id", default=None,
                        help="required; see the category list below")
    parser.add_argument("--language", default=None,
                        help="default language, e.g. en (default en)")
    parser.add_argument("--privacy", default=None,
                        choices=["public", "unlisted", "private"],
                        help="default private")
    parser.add_argument("--publish-at", default=None,
                        help="schedule time, RFC 3339 UTC; needs "
                             "--privacy private")
    parser.add_argument("--made-for-kids", default=None,
                        choices=["true", "false"],
                        help="audience declaration, default false")
    parser.add_argument("--paid-placement", default=None,
                        choices=["true", "false"],
                        help="paid product placement, default false")
    parser.add_argument("--synthetic-media", default=None,
                        choices=["true", "false"],
                        help="realistic altered/synthetic content, "
                             "default false")
    parser.add_argument("--meta", default=None,
                        help="JSON file with snippet/status/ "
                             "paidProductPlacementDetails; flags override it")
    parser.add_argument("--dry-run", action="store_true",
                        help="print the request and upload nothing "
                             "(default)")
    parser.add_argument("--publish", action="store_true",
                        help="actually upload (asks for confirmation)")
    parser.add_argument("--yes", action="store_true",
                        help="skip confirmation; only honored with "
                             "unattended mode on (publish.json)")
    parser.add_argument("--config", default=None,
                        help="path to publish.json (default: publish.json "
                             "next to this script or in the working "
                             "directory)")
    parser.add_argument("--chunk-mb", type=int, default=DEFAULT_CHUNK_MB,
                        help="upload chunk size in MB (default 8)")
    parser.add_argument("--no-wait", action="store_true",
                        help="do not wait for processing to finish")
    parser.add_argument("--max-wait-minutes", type=int, default=10)
    parser.add_argument("--json", action="store_true",
                        help="print machine-readable JSON")
    args = parser.parse_args(argv)

    if args.dry_run and args.publish:
        fail("--dry-run and --publish contradict each other")
    if not os.path.isfile(args.video):
        fail("no such file: %s" % args.video)
    size = os.path.getsize(args.video)
    if size == 0:
        fail("file is empty: %s" % args.video)
    if size > MAX_FILE_BYTES:
        fail("file is larger than 256 GB")
    metadata = build_metadata(args)
    mime = mimetypes.guess_type(args.video)[0] or "application/octet-stream"

    if not args.publish:
        plan = {"video": args.video, "file_size_bytes": size,
                "mime_type": mime, "metadata": metadata,
                "quota": "1 call from the Video Uploads bucket "
                         "(100 videos.insert calls/day)",
                "will_upload": False,
                "next_step": "run again with --publish to upload"}
        if args.json:
            print(json.dumps(plan, indent=2))
        else:
            print("Dry run — nothing will be uploaded.")
            print(json.dumps(plan, indent=2))
        return 0

    title = metadata["snippet"]["title"]
    if not confirm("Upload '%s' (%s, %d bytes) to YouTube?"
                   % (title, args.video, size), args):
        print("cancelled.")
        return 1
    token = refresh_access_token()
    session = start_session(token, metadata, size, mime)
    result = upload_chunks(session, args.video, size,
                           args.chunk_mb * 1024 * 1024)
    video_id = result.get("id")
    print("uploaded: video id %s" % video_id)
    print("watch: https://www.youtube.com/watch?v=%s" % video_id)
    if video_id and not args.no_wait:
        wait_processed(token, video_id, args.max_wait_minutes)
    return 0


if __name__ == "__main__":
    sys.exit(main())
