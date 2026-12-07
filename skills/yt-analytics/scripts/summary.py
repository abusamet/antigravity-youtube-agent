#!/usr/bin/env python3
"""summary.py — plain-language summary of a YouTube Studio analytics export.

Reads a CSV exported from YouTube Studio (Analytics -> Advanced mode ->
export). Columns are detected by header name, so it works with the
usual Studio exports; any column it cannot find is reported as missing
instead of guessed.

Usage:
    python3 summary.py analytics.csv
    python3 summary.py analytics.csv --json
    python3 summary.py analytics.csv analytics-previous.csv   # adds a comparison

Original to this repository. Clean Python 3, standard library only.
No network calls, no credentials, no publishing.
"""

import argparse
import csv
import json
import sys
from collections import defaultdict
from datetime import datetime

# Header names Studio uses, and the field each one maps to.
COLUMN_ALIASES = {
    "title": ["video title", "title", "video"],
    "views": ["views"],
    "watch_hours": ["watch time (hours)", "watch time", "watch time (minutes)"],
    "subs_gained": ["subscribers gained", "subscribers", "subs gained"],
    "publish_date": ["video publish time", "publish time", "published", "date"],
}


def _find_column(fieldnames, aliases):
    lowered = {name.strip().lower(): name for name in fieldnames}
    for alias in aliases:
        if alias in lowered:
            return lowered[alias]
    return None


def _number(value):
    if value is None:
        return None
    text = str(value).strip().replace(",", "")
    if not text:
        return None
    try:
        return float(text)
    except ValueError:
        return None


def _parse_date(value):
    if not value:
        return None
    text = str(value).strip()
    for fmt in ("%Y-%m-%d", "%Y-%m-%d %H:%M:%S", "%d %b %Y", "%b %d, %Y",
                "%m/%d/%Y"):
        try:
            return datetime.strptime(text, fmt)
        except ValueError:
            continue
    return None


def load(path):
    with open(path, newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            return [], ["empty file: no header row found"]
        columns = {key: _find_column(reader.fieldnames, aliases)
                   for key, aliases in COLUMN_ALIASES.items()}
        missing = [key for key, col in columns.items() if col is None]
        rows = []
        for raw in reader:
            row = {}
            for key, col in columns.items():
                if col is None:
                    continue
                value = raw.get(col)
                if key == "publish_date":
                    row[key] = _parse_date(value)
                elif key == "title":
                    row[key] = (value or "").strip()
                else:
                    row[key] = _number(value)
            if row.get("title"):
                rows.append(row)
        return rows, missing


def summarise(rows, missing):
    total_views = sum(r.get("views") or 0 for r in rows)
    total_watch = sum(r.get("watch_hours") or 0 for r in rows)
    total_subs = sum(r.get("subs_gained") or 0 for r in rows)
    by_views = sorted(rows, key=lambda r: r.get("views") or 0, reverse=True)
    by_subs = sorted(rows, key=lambda r: r.get("subs_gained") or 0,
                     reverse=True)
    best_day = None
    if "publish_date" not in missing:
        per_day = defaultdict(float)
        for row in rows:
            if row.get("publish_date") and row.get("views"):
                per_day[row["publish_date"].strftime("%A")] += row["views"]
        if per_day:
            best_day = max(per_day.items(), key=lambda item: item[1])[0]
    return {
        "videos": len(rows),
        "total_views": int(total_views),
        "total_watch_hours": round(total_watch, 1),
        "total_subscribers_gained": int(total_subs),
        "top_by_views": [
            {"title": r["title"], "views": int(r.get("views") or 0)}
            for r in by_views[:5]
        ],
        "top_by_subscribers_gained": [
            {"title": r["title"], "subscribers_gained": int(r.get("subs_gained") or 0)}
            for r in by_subs[:5]
        ],
        "best_publish_weekday": best_day,
        "missing_columns": missing,
    }


def render(report):
    lines = [
        "Channel summary — %d videos in this export" % report["videos"],
        "  Views: %s" % f"{report['total_views']:,}",
        "  Watch time: %s hours" % f"{report['total_watch_hours']:,}",
        "  Subscribers gained: %s" % f"{report['total_subscribers_gained']:,}",
        "",
        "Top 5 by views:",
    ]
    for entry in report["top_by_views"]:
        lines.append("  - %s (%s views)" % (entry["title"],
                                            f"{entry['views']:,}"))
    lines.append("")
    lines.append("Top 5 by subscribers gained:")
    for entry in report["top_by_subscribers_gained"]:
        lines.append("  - %s (+%s)" % (entry["title"],
                                       f"{entry['subscribers_gained']:,}"))
    if report["best_publish_weekday"]:
        lines.append("")
        lines.append("Best publish weekday: %s"
                     % report["best_publish_weekday"])
    if report["missing_columns"]:
        lines.append("")
        lines.append("Not in this export (skipped, not guessed): "
                     + ", ".join(report["missing_columns"]))
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Summarise a YouTube Studio analytics CSV export.")
    parser.add_argument("csv", help="analytics export CSV")
    parser.add_argument("previous_csv", nargs="?",
                        help="earlier export, for a comparison")
    parser.add_argument("--json", action="store_true",
                        help="print machine-readable JSON")
    args = parser.parse_args(argv)

    rows, missing = load(args.csv)
    if not rows:
        print("No video rows found in %s." % args.csv, file=sys.stderr)
        return 1
    report = summarise(rows, missing)
    if args.previous_csv:
        prev_rows, _ = load(args.previous_csv)
        prev = summarise(prev_rows, [])
        report["previous_total_views"] = prev["total_views"]
        report["views_change_vs_previous"] = (
            report["total_views"] - prev["total_views"])
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(render(report))
        if "views_change_vs_previous" in report:
            change = report["views_change_vs_previous"]
            sign = "+" if change >= 0 else ""
            print("\nViews vs previous export: %s%s"
                  % (sign, f"{change:,}"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
