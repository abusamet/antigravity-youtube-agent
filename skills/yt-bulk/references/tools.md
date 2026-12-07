# tools — yt-bulk

## Script

`bulk.py` — stdlib-only Python 3 (no install, no third-party packages).
Reads credentials from the environment only: `YOUTUBE_CLIENT_ID`,
`YOUTUBE_CLIENT_SECRET`, `YOUTUBE_REFRESH_TOKEN`. No credentials are
ever written to a file by the script.

## Verified API facts

| Endpoint / call | What it does | Quota cost |
|---|---|---|
| `GET /youtube/v3/videos?part=snippet,status&id=...` | Reads a video's current metadata | 1 unit per video |
| `PUT /youtube/v3/videos?part=snippet,status` with `{"id": "...", "snippet": {...}, "status": {...}}` | Writes new metadata | 50 units per video |

- Quota checked December 2026, Google's Quota Calculator.
- OAuth scope: `youtube` (full management) or `youtube.force-ssl`.
  `youtube.readonly` cannot edit.
- The official YouTube Python client (`googleapiclient.discovery`)
  supports `videos().list` and `videos().update`.
- `videos.update` rewrites the whole `snippet` — send the current
  values for any field you are not changing, or they are lost. The
  script does this by fetching the current metadata first.
- `status.publishAt` only applies to a video that has never been
  published, and needs `privacyStatus: private`.
- `selfDeclaredMadeForKids` is only updated when specified (October
  2026) — the script sends it only when the CSV sets it.
- `snippet.title` max 100 characters, no `<` or `>`.
- Tag limits (YouTube Help): a tag is at most 30 characters, all
  tags together at most 500 characters.

## CSV format

Columns: `video_id,title,description,tags,category_id,privacy_status,publish_at,made_for_kids,language`

```csv
video_id,title,description,tags,category_id,privacy_status,publish_at,made_for_kids,language
dQw4w9WgXcQ,New title,,,22,,,,en
abc123XYZ09,,Updated description.,tutorial;howto,,,,,
xyz987ABC01,,,,,,,,
```

- `tags` are separated by `;`
- A blank cell keeps the current value
- `__CLEAR__` clears `description` or `tags`
- `publish_at` is RFC 3339 UTC, e.g. `2026-12-20T15:00:00Z`
- `made_for_kids` is `true` or `false`

## How it works

1. **Validate.** The whole CSV is validated first (video IDs,
   title length and characters, tag limits, privacy values, future
   `publishAt`, `made_for_kids` true/false). If anything is wrong,
   every problem is listed and nothing runs.
2. **Dry-run (default).** With credentials, the script fetches each
   video's current metadata and prints the exact diff, field by
   field, before and after. Without credentials it prints the
   planned values and says so.
3. **Confirm.** `--apply` asks "Apply N video update(s)?" unless
   `--yes` is passed with unattended mode on (see below).
4. **Apply.** Each video is re-fetched, merged with the CSV row,
   and written back with one `videos.update` call. Videos with no
   changes are skipped.

## publish.json (unattended mode)

Create `publish.json` next to `bulk.py` (or in the working directory,
or point at it with `--config`) containing:

```json
{"unattended": true}
```

Only with this flag on does `--yes` skip the confirmation prompt.
Default: unattended mode is off, and `--yes` is ignored with a
warning.

## Examples

```bash
# Dry-run: show the exact diff, change nothing
python3 bulk.py edits.csv --dry-run

# Apply (asks for confirmation first)
python3 bulk.py edits.csv --apply

# Apply unattended (publish.json with {"unattended": true} required)
python3 bulk.py edits.csv --apply --yes

# Machine-readable diff
python3 bulk.py edits.csv --dry-run --json
```
