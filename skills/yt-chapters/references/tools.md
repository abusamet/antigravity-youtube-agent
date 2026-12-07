# Tools for yt-chapters

## chapters.py

Builds YouTube chapters from a timestamped transcript. Runs on clean
Python 3 with no dependencies. Vendored in this repo — see
`scripts/README.md` at the plugin root.

```bash
python3 scripts/chapters.py transcript.srt            # or .vtt / whisper .json
python3 scripts/chapters.py transcript.srt --target 8 --json
```

Run it from this skill's directory (`skills/yt-chapters/`). The default
target is 7 chapters; pass `--target` to change it.

## Rules it enforces (YouTube's own)

- The list must start at 00:00.
- It needs at least three entries.
- Each chapter must be at least 10 seconds long.

A block that breaks any of those silently does not become chapters, so
the tool checks instead of trusting.

## How boundaries are found

Boundaries come from the gaps — the pauses you actually took between
sections — scored by how long the pause was and how much the vocabulary
changes across it. It is a first draft you retitle, not a summariser.

**Dependency:** `chapters.py` imports the transcript parser from
`skills/yt-edit/scripts/deadair.py` — keep both tools together
together.
