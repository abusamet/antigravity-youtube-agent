---
name: yt-publish
description: >-
  Upload a finished video and schedule it with the YouTube Data API:
  resumable upload, metadata, privacy, and publishAt. Use for "upload
  this video", "schedule my video", "publish this", or a finished video
  file with a title and description.
---

# yt-publish

This skill uploads a finished video file to your channel and, if you
ask, schedules it — through the YouTube Data API, with the tool
`skills/yt-publish/scripts/upload.py`. It is the one skill in this
plugin that puts a video on YouTube. Everything else only writes.

## Before anything uploads — read this first

**Live publishing needs your own YouTube OAuth setup.** Nothing in
this repo can upload for you out of the box, and no credentials are
included here. You must set up your own Google Cloud project and
OAuth client (see "Setup" below) and keep the credentials in your own
environment (`YOUTUBE_CLIENT_ID`, `YOUTUBE_CLIENT_SECRET`,
`YOUTUBE_REFRESH_TOKEN`). The plugin never asks for them in chat and
never writes them to a file.

**The first run is a dry-run.** `upload.py` prints the exact request
it would send and uploads nothing, unless you pass `--publish`. With
`--publish` it still asks for confirmation, unless you switch on
unattended mode: create `publish.json` next to the script containing
`{"unattended": true}` and pass `--yes`. Nothing goes live by accident.

## Setup (once, in Google Cloud)

1. Create a Google Cloud project and enable **YouTube Data API v3**.
2. Create OAuth credentials (Desktop app): note the client ID and
   client secret — they go in your environment, never in this repo.
3. On the OAuth consent screen, add the scope
   `https://www.googleapis.com/auth/youtube.upload` (upload only; the
   broader `https://www.googleapis.com/auth/youtube` also works).
4. Get a refresh token: open the authorization URL with
   `access_type=offline&prompt=consent`, sign in as the channel
   owner, paste the code back, and store the refresh token in your
   environment. The tool exchanges it for a short-lived access token
   on every run — the refresh token itself is only ever sent to
   Google's token endpoint, never to YouTube and never written to a
   file by this plugin.
5. Verify the channel at youtube.com/verify if videos run longer
   than 15 minutes. Unverified accounts are capped at 15 minutes;
   verified accounts can upload up to 256 GB or 12 hours, whichever
   is less.

## What the upload sends

- `videos.insert` via resumable upload: one call opens the session,
  then the file goes up in 8 MB chunks, resuming from the last
  confirmed byte after a failure.
- `snippet`: title (required, max 100 characters, no `<` or `>`),
  description, tags, `categoryId`, `defaultLanguage`.
- `status`: `privacyStatus` (public, unlisted, or private — the
  script defaults to **private**; the API itself would default to
  public if you left it out, so always say it), `publishAt` for
  scheduling (only with `privacyStatus: private`, and only for a
  video that was never published), `selfDeclaredMadeForKids` (send
  it every time — true or false, never leave it out).
- `paidProductPlacementDetails.hasPaidProductPlacement`: send it
  explicitly every time. Since 16 November 2026 it no longer
  defaults to `false` — leaving it out does not declare "no paid
  placement".
- `status.containsSyntheticMedia`: set `true` when the video
  contains realistic altered or synthetic content.
- Shorts: a vertical (9:16) video of 60 seconds or less is
  classified as a Short automatically.

## Quota (checked December 2026)

- Each upload costs **1 call from the Video Uploads bucket: 100
  `videos.insert` calls per Google Cloud project per day**, plus the
  small reads around it from the shared 10,000 units/day pool.
  Older guides say 1,600 units per upload — that was the rule before
  December 2025. The bucket rule above is current (Google's Quota
  Calculator, last updated 12 November 2026).
- Quotas reset at midnight Pacific Time.

## The run

1. Finish the video and the metadata first — `/yt-upload` for the
   checklist, `/yt-package` for the title and thumbnail, `/yt-seo`
   for the description.
2. Dry-run first, always:

   ```bash
   python3 scripts/upload.py video.mp4 --title "..." --description "..." \
     --tags "a,b,c" --category-id 22 --privacy private \
     --publish-at 2026-12-20T15:00:00Z
   ```

   This prints the request and uploads nothing.
3. Read the dry-run output. If it is right, run it again with
   `--publish` and confirm. For a scheduled upload, use
   `--privacy private --publish-at <RFC 3339 UTC>`.
4. The tool reports the video ID and waits until
   `status.uploadStatus` is `processed` — a video is done when
   YouTube says it is processed, not when the upload returns.

## The gate

This skill publishes — deliberately, and only on your explicit
instruction, with your own OAuth credentials, and with the dry-run
first. Every other skill in this plugin only writes. The last line
of every run is the question: **ship it, or change it?**

## Attribution

Original to this repository. API facts checked against Google's
YouTube Data API v3 documentation, revision history, and Quota
Calculator, December 2026.
