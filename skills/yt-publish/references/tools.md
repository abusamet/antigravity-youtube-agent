# tools — yt-publish

## Script

`upload.py` — stdlib-only Python 3 (no install, no third-party packages).
Reads credentials from the environment only: `YOUTUBE_CLIENT_ID`,
`YOUTUBE_CLIENT_SECRET`, `YOUTUBE_REFRESH_TOKEN`. No credentials are
ever written to a file by the script.

## Verified API facts

| Endpoint / call | What it does | Quota cost |
|---|---|---|
| `POST https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status,paidProductPlacementDetails` | Starts the resumable upload session; returns the session URI in the `Location` header. | 1 call from the Video Uploads bucket (100 videos.insert calls/day) |
| `PUT <session URI>` with `Content-Range: bytes start-end/total` | Uploads one chunk; `200` = done (returns the video resource), `308 Resume Incomplete` = more to go (check the `Range` header) | part of the same insert call |
| `PUT <session URI>` with `Content-Length: 0` and `Content-Range: bytes */total` | Asks the server how much it already has, to resume after a failure | part of the same insert call |
| `GET https://www.googleapis.com/youtube/v3/videos?part=status&id=...` | Polls `status.uploadStatus` until `processed` | 1 unit per poll |

- Quota checked December 2026, Google's Quota Calculator.
- `videos.insert` costs 1 call from the Video Uploads bucket — 100
  videos.insert calls per project per day. Older guides say 1,600
  units; that was the rule before December 2025.
- OAuth scopes: `youtube.upload` (upload only, the least privilege
  that works), `youtube` (full channel management).
- `videos.insert` is supported by the official YouTube Python client.
- Upload limits (YouTube Help): default 15 minutes; a verified
  account can upload up to 256 GB or 12 hours, whichever is less.
  Verify at youtube.com/verify.
- `snippet.title` is required, max 100 characters, no `<` or `>`.
  `status.privacyStatus` defaults to public if omitted — the script
  defaults to private.
- `publishAt` only works with `privacyStatus: private` and a video
  that has never been published.
- `selfDeclaredMadeForKids` is only updated when specified — the
  script sends it every time (default false).
- `paidProductPlacementDetails.hasPaidProductPlacement` no longer
  defaults to `false` (16 November 2026) — send it explicitly; the
  script does (default false).
- `status.containsSyntheticMedia` marks realistic altered or
  synthetic content (disclosure required since 2024).
- Uploads from unverified API projects are no longer restricted to
  private (2 November 2026).
- A video is done when `status.uploadStatus` is `processed`.
- Service accounts cannot upload — an OAuth user token is required.

## How it works

1. **Metadata.** `--title` / `--description` / `--tags` / `--category-id`
   / `--language` / `--privacy` / `--publish-at` / `--made-for-kids` /
   `--paid-placement` / `--synthetic-media`, or `--meta meta.json`
   with `snippet`, `status`, `paidProductPlacementDetails`. Flags
   override `--meta`. Validation: title length and characters, future
   `publishAt`, private privacy for scheduled uploads.
2. **Dry-run (default).** Prints the metadata JSON, file size, MIME
   type and quota cost. Uploads nothing.
3. **Confirm.** `--publish` asks "Upload …?" unless `--yes` is passed
   with unattended mode on (see `publish.json` below).
4. **Session.** One POST opens the resumable session; the script
   reads the session URI from the `Location` header.
5. **Chunks.** The file goes up in 8 MB chunks (`--chunk-mb`). A
   `308` response says how much the server has; after a `429`/`5xx`
   the script asks the server (`bytes */total`) and resumes from the
   last confirmed byte. It fails if the upload stalls three times
   without progress.
6. **Wait.** By default it polls `videos.list?part=status` every 15
   seconds (up to `--max-wait-minutes`, default 10) until the video
   is `processed`. `--no-wait` skips this.

## publish.json (unattended mode)

Create `publish.json` next to `upload.py` (or in the working
directory, or point at it with `--config`) containing:

```json
{"unattended": true}
```

Only with this flag on does `--yes` skip the confirmation prompt.
Default: unattended mode is off, and `--yes` is ignored with a
warning. This file is the one flag that switches dry-run off for
automated runs — keep it in the repo root, not in a shared folder.

## Examples

```bash
# Dry-run (default): prints the request, uploads nothing
python3 upload.py video.mp4 --title "My video" --category-id 22

# Actually upload (asks for confirmation first)
python3 upload.py video.mp4 --title "My video" --category-id 22 --publish

# Schedule for Saturday 15:00 UTC, then upload unattended
python3 upload.py video.mp4 --title "My video" --category-id 22 \
  --privacy private --publish-at 2026-12-20T15:00:00Z --publish --yes

# Metadata from a JSON file (flags override it)
python3 upload.py video.mp4 --meta meta.json --publish

# Machine-readable dry-run output
python3 upload.py video.mp4 --title "My video" --category-id 22 --json
```

`meta.json` shape:

```json
{
  "snippet": {
    "title": "My video",
    "description": "About this video.",
    "tags": ["topic", "tutorial"],
    "categoryId": "22",
    "defaultLanguage": "en"
  },
  "status": {
    "privacyStatus": "private",
    "publishAt": "2026-12-20T15:00:00Z",
    "selfDeclaredMadeForKids": false,
    "containsSyntheticMedia": false
  },
  "paidProductPlacementDetails": {"hasPaidProductPlacement": false}
}
```

## Common categories

| ID | Name | ID | Name |
|---|---|---|---|
| 1 | Film & Animation | 22 | People & Blogs |
| 2 | Autos & Vehicles | 23 | Comedy |
| 10 | Music | 24 | Entertainment |
| 15 | Pets & Animals | 25 | News & Politics |
| 17 | Sports | 26 | Howto & Style |
| 19 | Travel & Events | 27 | Education |
| 20 | Gaming | 28 | Science & Technology |
| | | 29 | Nonprofits & Activism |

The full list is `videoCategories.list`.
