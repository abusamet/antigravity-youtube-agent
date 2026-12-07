---
name: yt-rivals
description: >-
  Track 3–5 rival channels in your niche: what they published, which
  videos beat their own channel's median, and what formats are working.
  Use for "track competitors", "what are rivals doing", "competitor
  videos", "who is winning in my niche".
---

# yt-rivals

`/yt-viral` tells you what is working in your niche. This skill tells
you **who** it is working for, and whether they are pulling away from
you. Same method, narrower lens: a few named rivals, tracked over time.

## Pick the rivals

- **3 to 5 channels**, same niche, similar size — within roughly 10×
  your subscriber count. A channel 100× your size is not a rival, it
  is a weather report.
- Each one must have published in the last 90 days. A dead channel
  teaches you nothing.
- Say why each rival was picked, in one line each. If you cannot say
  why, it is not a rival.

## The manual path (default)

Public listings only. Never sign in as the user, never open a logged-in
session.

1. For each rival, take their last 10–20 videos from their public
   videos page: title, published date, view count.
2. For each video, compute **views per hour** (views ÷ hours since
   publish) and its **multiple of the channel's own median** — the
   same method `/yt-viral` uses with `swipe.py`. A video at 2× its
   own channel's median is an outlier; a video at 0.5× is a miss,
   whatever its raw views say.
3. Flag the outliers and name the pattern: format, topic, packaging,
   length. One pattern per rival, at most.

## The optional API path (opt-in, read-only)

If the user has set up their own YouTube Data API key, the same
numbers can be pulled instead of copied by hand:

- `search.list` (100 quota units per call) to find a channel's videos,
  `videos.list` (1 unit) and `channels.list` (1 unit) for the counts.
  Daily free quota is 10,000 units.
- The key lives in the user's own setup as `${YOUTUBE_API_KEY}` and is
  never committed to this repo. Without it, use the manual path.
- Read-only, always. This path reads public statistics; it never
  uploads, edits, comments, or subscribes to anything.

## The output

A table — rival, video, views per hour, multiple of median — then two
lines: **the one pattern worth stealing** (format, topic, or packaging)
and **the one to ignore** (a spike that does not repeat). If no pattern
repeats across at least two videos, say so instead of inventing one.

## The gate

Nothing here publishes. This skill writes and you publish. Every output
ends in a block you copy, and the last line of every run is the
question: **ship it, or change it?**

## Attribution

Original to this repository. The Data API endpoints named here are
public YouTube Data API v3 methods (`search.list`, `videos.list`,
`channels.list`); quota figures are Google's published free-tier
numbers.
