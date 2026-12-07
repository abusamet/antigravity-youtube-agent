---
name: yt-test
description: >-
  Plan an A/B test of a video's title and thumbnail using YouTube
  Studio's native Test & Compare. Use for "A/B test", "which thumbnail
  wins", "test my title", "Test & Compare", "test my packaging".
---

# yt-test

Packaging is a guess until you test it. YouTube Studio's Test & Compare
lets you test up to three title and thumbnail options on one video and
picks a winner by **watch-time share** — not by clicks alone. This skill
writes the test plan. You run it in Studio.

## Before you plan

1. Read the creator's voice profile at `youtube/voice.md` in the
   workspace.
2. Get the variants from `/yt-package` — its linted title and thumbnail
   pairings are the test candidates. If there are no linted variants
   yet, run `/yt-package` first.
3. Never invent a number. Baseline click-through rate and watch-time
   share come from YouTube Studio; if you do not have them, say so and
   plan without them.

## The plan

- **Three variants maximum.** Each one changes **one thing only** —
  the wording or the image, never both at once. If two things change
  and one wins, you will not know what won.
- **Run at least 7 days, ideally 14**, before calling a winner.
  Do not judge day one: early clicks come from subscribers, and they
  are not the audience the test is for.
- **Record the baseline first:** the video's click-through rate and
  watch-time share before the test starts, so the result means
  something.
- **The winner is the watch-time share winner**, not the click winner.
  A thumbnail that wins clicks and loses watch time is a thumbnail
  that promises what the video does not deliver. Report both numbers
  and say which one decided it.
- **Stop rule:** if one variant is clearly behind after a full week
  and Studio has not declared a winner, keep the leader and test again
  on the next video. Do not let a test run for a month on a video
  nobody is finding.

## What not to do

- Do not change the video itself mid-test. A new edit invalidates
  the comparison.
- Do not run two tests at once on the same video.
- Do not test a title and a thumbnail from different pairings. The
  pairing is the unit — `/yt-package` lints them together for a
  reason.

## The gate

Nothing here publishes. This skill writes the plan and you run the test
in Studio. Every output ends in a block you copy, and the last line of
every run is the question: **ship it, or change it?**

## Attribution

Original to this repository. The Test & Compare behaviour described
here is YouTube Studio's own feature: up to three title and thumbnail
options, winner by watch-time share.
