---
name: yt-reply
description: >-
  Reply to YouTube comments from an approval queue: fetch threads,
  triage them, draft replies in your voice, and post only what you
  approved. Use for "answer my comments", "reply to everyone on the
  new video", or a video you want the comments handled on.
---

# yt-reply

This skill answers comments for you — but you stay in charge. It
fetches the threads on a video, sorts them the way `/yt-comment`
does, drafts replies in your voice, and writes an approval queue.
Nothing is posted until you approve it, unless you switch on fully
automatic replies (see "The gate").

## Before anything posts — read this first

**Live replies need your own YouTube OAuth setup.** No credentials
are included in this repo. Set up your own Google Cloud project and
OAuth client with the `youtube.force-ssl` scope (or the broader
`youtube` scope) and keep the credentials in your own environment
(`YOUTUBE_CLIENT_ID`, `YOUTUBE_CLIENT_SECRET`,
`YOUTUBE_REFRESH_TOKEN`). The plugin never asks for them in chat and
never writes them to a file.

**The first run is a dry-run.** `reply.py` fetches and drafts only.
Posting happens in a separate step, from the queue file, and only
for entries you marked approved. Fully automatic replies are an
opt-in: create `publish.json` next to the script containing
`{"unattended": true}` and pass `--auto --yes`. Nothing goes live by
accident.

## Setup (once)

Same OAuth setup as `/yt-publish`, except the scope: add
`https://www.googleapis.com/auth/youtube.force-ssl` (comments need
it; `https://www.googleapis.com/auth/youtube` also works). See
`skills/yt-publish/SKILL.md` for the full Google Cloud steps.

## The run

1. Fetch the threads (1 quota unit per page, up to 100 threads):

   ```bash
   python3 scripts/reply.py draft --video-id VIDEO_ID --out queue.json
   ```

   This writes `queue.json`: one entry per top-level comment with
   the author, the text, a triage label, a draft reply, and
   `"approved": false`.
2. Triage happens before any draft is written — the same four piles
   as `/yt-comment`: questions, corrections, praise, bait. Bait
   never gets a draft.
3. Read the queue. Edit the drafts in your voice, set
   `"approved": true` on the ones to send, and delete or leave
   anything you do not want posted.
4. Dry-run the post first:

   ```bash
   python3 scripts/reply.py post --queue queue.json --dry-run
   ```

   This prints exactly what would be posted and posts nothing.
5. Post the approved entries:

   ```bash
   python3 scripts/reply.py post --queue queue.json --yes
   ```

   Each reply is a `comments.insert` call (50 quota units). With
   200 replies a day you spend the whole shared 10,000-unit pool —
   reply to the questions first and let the praise wait.

## The filter — what never gets an automatic reply

The tool never posts a reply to a comment that matches any of these,
even in `--auto` mode:

- It contains a link (`http://` or `https://`).
- It matches a spam pattern: "sub4sub", "sub for sub", "earn money",
  "free money", "make money fast", "check out my channel", "visit my
  channel".
- It contains a word from your blocklist file (`blocked-words.txt`,
  one word or phrase per line; empty by default — you fill it in).
- It was triaged as bait.

Those entries are marked `"status": "skip"` in the queue and are
never posted. Hate is not answered with auto-text, ever: if a
comment is abusive, mark it skip and moderate it in Studio instead.

## The gate

Approval queue by default; fully automatic replies only with the
unattended config flag and `--auto --yes`, and never to spam or
hate. Every run ends with the queue file and the question: **ship
it, or change it?**

## Attribution

Original to this repository. API facts checked against Google's
YouTube Data API v3 documentation and Quota Calculator, December
2026.
