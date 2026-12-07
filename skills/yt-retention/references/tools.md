# Tools for yt-retention

## retention.py

Reads a YouTube Studio audience-retention export and finds the leaks.
Runs on clean Python 3 with no dependencies. Vendored in this repo — see
`scripts/README.md` at the plugin root.

```bash
python3 scripts/retention.py retention.csv
python3 scripts/retention.py retention.csv --transcript transcript.srt   # names what was said at each drop
python3 scripts/retention.py retention.csv --json
```

Run it from this skill's directory (`skills/yt-retention/`). The CSV has
two columns: a position (percent or seconds) and a percentage still
watching.

## What it reports

- **HOOK LEAK** — what you lost in the first 30 seconds.
- **CLIFFS** — single steep drops, a specific moment people left at.
- **SLIDE** — the steady bleed rate across the flat middle.

With `--transcript` it prints what you were saying at each cliff, which
is the only version of this report you can act on without scrubbing the
video yourself.
