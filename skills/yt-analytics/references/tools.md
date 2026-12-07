# Tools for yt-analytics

## summary.py

Reads a YouTube Studio analytics export (Analytics → Advanced mode →
export as CSV) and prints a plain-language summary: totals, top 5 by
views, top 5 by subscribers gained, and the best publish weekday.
Runs on clean Python 3 with no dependencies. Original to this repo —
see `scripts/README.md` at the plugin root.

```bash
python3 scripts/summary.py analytics.csv
python3 scripts/summary.py analytics.csv analytics-previous.csv   # adds a comparison
python3 scripts/summary.py analytics.csv --json
```

Run it from this skill's directory (`skills/yt-analytics/`). Columns
are detected by header name, so it works with the usual Studio
exports; any column it cannot find is reported as missing instead of
guessed. It reads only the file you hand it — no network calls, no
credentials, no publishing.

## What it reports

- **Totals** — views, watch time, subscribers gained across the
  export.
- **Top 5 by views** and **top 5 by subscribers gained**.
- **Best publish weekday** — the weekday whose videos earned the most
  views, when publish dates are in the export.
- **Comparison** — views change against an earlier export, when a
  second CSV is given.
