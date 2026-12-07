---
name: yt-faceless
description: >-
  A bulk short-form production pipeline: idea to script to voiceover
  to edit list to upload queue, with a human quality gate before
  anything publishes. Use for "batch produce Shorts", "faceless
  channel workflow", or a week's worth of Shorts in one sitting.
---

# yt-faceless

This skill turns one sitting into a week's worth of Shorts — but it
is a pipeline with a gate, not a machine that posts while you sleep.
Every video passes a human quality review before it enters the
publish queue. That review is the skill, not an optional extra.

## The warning — read this first

YouTube tightened its rules in 2026 against low-effort,
mass-produced AI content. Channels that publish large volumes of
near-identical, low-value videos risk demonetization or removal.
Volume is not a strategy. A queue of twenty reviewed, distinct
Shorts is a channel; a queue of two hundred unreviewed ones is a
risk. If a video is not good enough to watch yourself, it does not
enter the queue.

## The pipeline

1. **Ideas (batch of 10).** One list, one sitting — `/yt-viral`
   for what is working in the niche, `/yt-plan` for the week. Each
   idea is one line: the claim, the proof, and the payoff.
2. **Scripts.** `/yt-script` for each idea: five hooks, scored, top
   two kept, spoken script with the retention beats marked. Keep
   each script under 60 seconds spoken.
3. **Voiceover.** A human read is best. If you use text-to-speech
   or an AI voice, say so where YouTube asks: set
   `status.containsSyntheticMedia` to `true` on upload when the
   video contains realistic altered or synthetic content. Never pass
   an AI voice off as a human one.
4. **Edit list.** `/yt-edit` from the transcript: dead air, filler
   cues, retakes, with timecodes. Cut to the bone — a Short that
   drags in the first three seconds is a swipe.
5. **Thumbnail and title.** `/yt-thumb` for the concepts,
   `/yt-package` for the pairing. The title and the thumbnail must
   not say the same thing twice.
6. **Human quality review (the gate).** Watch every finished video
   in full, once, and check:
   - [ ] Every fact in it is true, or it is cut.
   - [ ] It is not a reword of another video in the same batch.
   - [ ] The hook works in the first three seconds.
   - [ ] Disclosure is set where the content is synthetic.
   - [ ] You would watch it yourself.
   A video that fails any line goes back for a fix or out of the
   queue. No exceptions for volume.
7. **Upload queue.** Reviewed videos go to `/yt-publish` as
   **private** first, then scheduled. The publish queue is capped
   by how many videos passed review — never by the API's 100
   uploads a day. That bucket is a ceiling, not a target.

## The gate

This skill plans and queues; the review is human, and the publish
step is `/yt-publish` with its dry-run first. Nothing here uploads
on its own. Every output ends in a block you copy, and the last line
of every run is the question: **ship it, or change it?**

## Attribution

Original to this repository. API facts checked against Google's
YouTube Data API v3 documentation, December 2026.
