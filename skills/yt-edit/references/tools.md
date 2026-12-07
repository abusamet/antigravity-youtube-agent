# Tools for yt-edit

## deadair.py

Builds an edit decision list from a timestamped transcript. Runs on
clean Python 3 with no dependencies. Vendored in this repo — see
`scripts/README.md` at the plugin root.

```bash
python3 scripts/deadair.py transcript.srt              # .srt, .vtt, or whisper .json
python3 scripts/deadair.py transcript.srt --floor 0.35 --json
```

Run it from this skill's directory (`skills/yt-edit/`). The default gap
floor is 0.45 seconds; pass `--floor` to change it. `--json` prints a
machine-readable report.

## What it finds

- **DEAD** — gaps between spoken cues longer than the floor.
- **FILLER** — cues that are only filler ("um", "so yeah", "basically").
- **REPEAT** — a sentence restarted (the second take of the same
  opening).

## What it does not do

It does not cut the file. It prints an EDL, the total it would remove,
and the runtime you would land on, and you apply it in whatever editor
you use. Nothing here touches media.
