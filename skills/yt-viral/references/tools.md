# Tools for yt-viral

## swipe.py

Ranks collected videos by how far each beat its OWN channel, then names
the formula. Runs on clean Python 3 with no dependencies. Vendored in this repo — see `scripts/README.md` at the plugin root.

```bash
python3 scripts/swipe.py collected.json
python3 scripts/swipe.py collected.json --min 2.0 --json
```

Run it from this skill's directory (`skills/yt-viral/`). The default
minimum multiple is 1.5; `--min 2.0` keeps only videos that at least
doubled their channel's median.

## Input

A JSON list, one object per video:

```json
[{"channel": "Some Channel", "title": "...", "views": 412000, "url": "...", "duration": 613}]
```

Every video is scored as a MULTIPLE OF ITS OWN CHANNEL'S MEDIAN, which
needs at least four videos per channel to mean anything — the tool says
so rather than quietly ranking on noise.

## The formula

The formula comes from the 21 hook formulas (`skills/yt-script/
scripts/hooks.json`), matched against the TITLE. It is a judgement about
the words on screen, not a claim about why the video worked.
