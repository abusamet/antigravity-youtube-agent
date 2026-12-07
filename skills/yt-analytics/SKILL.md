---
name: yt-analytics
description: >-
  Turn a YouTube Studio analytics export into a plain-language summary:
  what grew, what slipped, and what to do next. Use for "how is my
  channel doing", "analytics summary", "why did this video
  underperform", "my numbers".
---

# yt-analytics

Analytics is a report, not a verdict. This skill reads the numbers you
already have and says what changed, in words a person can act on. It
never invents a number and never predicts one.

## Before you start

1. Read the creator's voice profile at `youtube/voice.md` in the
   workspace.
2. Ask for a YouTube Studio analytics export (Analytics → Advanced
   mode → export as CSV). **If no export is provided, ask for it.**
   Never invent views, watch time, or subscriber numbers, and never
   estimate them from a thumbnail or a title.
3. If a second export from an earlier period is provided, compare the
   two. If not, report this period on its own and say the comparison
   is missing.

## The summary tool

`scripts/summary.py` (vendored in this repo, clean Python 3, no
dependencies) reads the export. See `references/tools.md` for the
commands. It reports:

- **Totals** — views, watch time, subscribers gained across the
  export.
- **Top 5 by views** and **top 5 by subscribers gained**.
- **Best publish day** — the weekday whose videos earned the most
  views, when publish dates are in the export.
- Anything it cannot find (a missing column, an empty export) it says
  plainly instead of guessing.

## The optional API path (opt-in, read-only)

If the user has set up their own OAuth credentials, the same questions
can be answered live with the YouTube Analytics API `reports` query —
metrics `views`, `estimatedMinutesWatched`, `averageViewDuration`,
`subscribersGained`, sliced by dimensions like `day`, `video`,
`country`, or `traffic source` — under the `yt-analytics.readonly`
scope. Read-only, always. The credentials live in the user's own
setup and are never committed to this repo. Without them, use the
export.

## The output

Three sections, no more:

- **What grew** — the videos and topics that gained, with the numbers.
- **What slipped** — the videos and topics that lost ground, with the
  numbers.
- **The one change to make next** — a single concrete action, not a
  list of twenty. If the numbers do not support a clear change, say so.

A low number is a reason to look again, not a verdict on the channel.
A high number is not a promise it repeats.

## The gate

Nothing here publishes. This skill writes and you publish. Every output
ends in a block you copy, and the last line of every run is the
question: **ship it, or change it?**

## Attribution

Original to this repository. The Analytics API metrics and dimensions
named here are public YouTube Analytics API v2 `reports` fields.
