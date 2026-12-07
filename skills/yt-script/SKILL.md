---
name: yt-script
description: >-
  Turn one raw idea into a YouTube script: five hook options written
  against 21 formulas and scored, then the full spoken script with the
  retention beats marked. Use when the user wants a video script, a hook,
  an opening line, or is about to record and does not have the first
  fifteen seconds yet.
---

# yt-script

One idea into a script somebody finishes.

## Setup

This skill scores hooks with `hookscore.py` (see
`references/tools.md`). If the scripts are not installed yet, follow
`scripts/README.md` at the plugin root first — without the tool, score
nothing by eye and say so.

## Before you write

1. Read the creator's voice profile at `youtube/voice.md` in the
   workspace. That file says how they talk on camera, the words they
   never use, who they are talking to, and what they will not claim. If
   it does not exist, ask for **three of their own videos**, read or
   transcribe them, infer the voice, and write the file. A script in the
   wrong voice is worse than no script, because they have to read it
   out loud.
2. Never invent a number, a result, or a source. If a figure would
   strengthen a line and you do not have one, ask for it or write the
   line without it.

## The shape

**The first 15 seconds is the whole job.** It does three things or the
video leaks: confirm the click the title promised, open a question the
viewer cannot close, and prove the payoff exists.

1. **Hook.** Write FIVE hooks spanning the 21 formulas, run them
   through `hookscore.py`, keep the top two, and show the user both
   with their scores. Never hand over one hook.
2. **The turn** (0:15–0:45). Say what the video is going to do, in one
   sentence, and start doing it. No channel intro, no "before we get
   started", no subscribe pitch — those are the most common cause of
   the 0:30 cliff.
3. **The body.** One idea per beat. Mark each beat with what is ON
   SCREEN, not just what is said — a talking head with nothing to look
   at is a podcast.
4. **The payoff.** Deliver the thing the hook promised, explicitly, and
   say that you are delivering it.
5. **The close.** One ask. Not three.

## What to hand back

- The two best hooks with their scored panels.
- The script, beat by beat, with `[ON SCREEN: ...]` on every beat.
- The runtime estimate at 150 words per minute.
- One line naming which formula the winning hook used and why it fits
  this idea.

## The gate

Nothing here publishes. This skill writes and you publish. Every output
ends in a block the user copies, and the last line of every run is the
question: **ship it, or change it?**

## Attribution

Adapted for Antigravity from `yt-script` in
[youtube-agent-skill](https://github.com/Jakeschincariol/youtube-agent-skill)
(MIT, Jake Schincariol). The 21 hook formulas and the `hookscore.py`
scorer are upstream work; see `references/tools.md`.
