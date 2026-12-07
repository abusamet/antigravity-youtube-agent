---
name: yt-live
description: >-
  Plan a livestream end to end: pre-stream checklist, encoder and
  chat setup, the run of show, and the post-stream clips. Use for
  "plan my livestream", "going live checklist", "stream setup", or a
  live Q&A, launch, or watch party.
---

# yt-live

A livestream fails in the hour before it starts, not during it. This
skill is that hour, written down — a checklist, a run of show, and a
plan for what happens to the recording afterwards. It plans; it does
not start a stream by itself. The optional API appendix at the end
covers scheduling the broadcast with the Data API.

## A day before

- **Enable live streaming.** If this is the channel's first stream,
  enable it at least a day early — YouTube can take up to 24 hours
  to activate live streaming the first time. Check in Studio that it
  says enabled before you plan anything else.
- **Verify the account** at youtube.com/verify if you have not: an
  unverified account cannot stream.
- Title and description drafted — `/yt-package` for the title,
  `/yt-seo` for the description. Say the date and time in the title
  only if the stream is scheduled, not if it is "going live soon".
- Thumbnail ready — `/yt-thumb` for the concepts. A live thumbnail
  is a promise; it must match what the stream actually is.
- Encoder tested: OBS (or your encoder of choice) with the stream
  key, a 30-second private test, audio levels checked, backup
  internet or a phone hotspot ready.
- Chat moderation set: at least one moderator who will be there,
  slow mode on for a big audience, blocked-words list updated, and
  the plan for links in chat decided in advance.

## The run of show

Write it as timed blocks, not as a script:

1. **0:00–2:00 — cold open.** Say what this stream is and what will
   happen in it, before any introductions.
2. **The middle — the thing itself.** Q&A, demo, gameplay, launch —
   one thing per block, with a question from chat between blocks.
3. **Last 10 minutes — the close.** The one thing to do next
   (subscribe, watch the video, join the community), then a clean
   goodbye. Never let a stream dribble out.

Keep a clock visible. A stream that runs long because nobody called
the close loses the viewers who would have come back next time.

## During the stream

- Watch stream health, not just the chat: dropped frames mean the
  encoder or the connection, and the fix is lower bitrate first.
- Pin one message: the question, the link, or the thing to do next.
- Note the timestamps of the best moments as they happen — that is
  the clip list for afterwards, and you will not remember them later.

## After the stream

- End the broadcast cleanly and let the VOD process.
- Chapters from the recording — `/yt-chapters` on the transcript.
- Shorts from the best moments — `/yt-shorts` on the VOD, with a
  new first line for each.
- Analytics the next day — `/yt-analytics` on the export: peak
  concurrent viewers, average watch time, and where people left.

## Optional: schedule it with the API

If you have the OAuth setup from `/yt-publish`, the Live Streaming
API (part of the Data API) can schedule the broadcast. Each call
costs 1 unit from the shared 10,000 units/day pool:

- `liveStreams.insert` — creates the ingest endpoint; returns the
  ingestion address and stream key for the encoder.
- `liveBroadcasts.insert` — puts the event on the schedule (title,
  time, privacy).
- `liveBroadcasts.bind` — attaches the broadcast to the stream.
- `liveBroadcasts.transition` — moves it to `testing`, then `live`,
  then `complete`.
- `liveChatMessages.list` (5 units) and `liveChatMessages.insert`
  (20 units) — read and write live chat.

Scope: `https://www.googleapis.com/auth/youtube`. The API part is
optional — the checklist above works without any API setup, and the
stream itself is started from the encoder and Studio, not from here.

## The gate

Nothing here goes live on its own. This skill plans; you start the
stream. Every output ends in a block you copy, and the last line of
every run is the question: **ship it, or change it?**

## Attribution

Original to this repository. API facts checked against Google's
YouTube Data API v3 documentation and Quota Calculator, December
2026.
