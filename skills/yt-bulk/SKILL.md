---
name: yt-bulk
description: >-
  Edit metadata across many videos at once from a CSV: title,
  description, tags, category, privacy, and publish time. Use for
  "fix all my old titles", "retitle the series", "update descriptions
  in bulk", or a CSV of video IDs and new metadata.
---

# yt-bulk

This skill rewrites metadata across your back catalog from one CSV
file. It reads the current metadata first, shows you the exact diff,
and only then — with your explicit `--apply` — writes it back with
`videos.update`. The first run is always a dry-run.

## Before anything changes — read this first

**Live edits need your own YouTube OAuth setup.** No credentials
are included in this repo. Set up your own Google Cloud project and
OAuth client with the `youtube` scope (or `youtube.force-ssl`) and
keep the credentials in your own environment
(`YOUTUBE_CLIENT_ID`, `YOUTUBE_CLIENT_SECRET`,
`YOUTUBE_REFRESH_TOKEN`). The plugin never asks for them in chat and
never writes them to a file.

**The first run is a dry-run.** `bulk.py` prints the planned diff
and changes nothing, unless you pass `--apply`. With `--apply` it
still asks for confirmation, unless you switch on unattended mode:
create `publish.json` next to the script containing
`{"unattended": true}` and pass `--yes`. Nothing changes by accident.

## Setup (once)

Same OAuth setup as `/yt-publish`, except the scope: add
`https://www.googleapis.com/auth/youtube`
(`https://www.googleapis.com/auth/youtube.force-ssl` also works).
See `skills/yt-publish/SKILL.md` for the full Google Cloud steps.

## The CSV

One row per video. Columns:

| Column | Meaning |
| --- | --- |
| `video_id` | The 11-character video ID (required). |
| `title` | New title. Blank keeps the current title. |
| `description` | New description. Blank keeps the current one. |
| `tags` | New tags, separated by `;`. Blank keeps the current tags. |
| `category_id` | New category ID. Blank keeps the current one. |
| `privacy_status` | `public`, `unlisted`, or `private`. Blank keeps it. |
| `publish_at` | Schedule time, RFC 3339 UTC. Only with `privacy_status: private`. Blank keeps it. |
| `made_for_kids` | `true` or `false`. Blank keeps it. |
| `language` | New default language, e.g. `en` or `bn`. Blank keeps it. |

Write `__CLEAR__` in a cell to clear that field (description or
tags only). Anything else blank means "do not touch".

Rules the tool enforces before it touches the API:

- Title: 1–100 characters, no `<` or `>`.
- Tags: 500 characters total at most; a warning if any single tag
  is longer than 30 characters.
- `publish_at` must be in the future and needs `privacy_status:
  private`.

## The run

1. Build the CSV. Start small — five rows, not five hundred.
2. Dry-run first, always:

   ```bash
   python3 scripts/bulk.py edits.csv --dry-run
   ```

   With credentials set, this fetches each video's current metadata
   (`videos.list`, 1 unit per video) and prints the old → new diff
   per field. Without credentials it prints the planned new values
   and says the live diff needs your OAuth setup.
3. Read the diff. If it is right, run it again with `--apply --yes`
   (confirmation is asked first unless unattended mode is on).
4. The tool sends one `videos.update` per row (50 units each) with
   the **merged full snippet** — it always reads the current
   metadata first and only changes the fields your CSV names. A
   partial snippet is never sent, because fields left out of an
   update do not reliably survive.

## Quota (checked December 2026)

- 1 unit per video read, 50 units per video written. 200 edits a
  day spends the whole shared 10,000-unit pool (uploads and search
  have their own 100-call buckets and are not affected).
- Quotas reset at midnight Pacific Time.

## The gate

Dry-run first, diff in front of you, `--apply` only when you say
so. Every run ends with the diff and the question: **ship it, or
change it?**

## Attribution

Original to this repository. API facts checked against Google's
YouTube Data API v3 documentation and Quota Calculator, December
2026.
