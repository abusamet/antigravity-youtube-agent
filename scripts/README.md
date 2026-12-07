# Helper scripts — vendored in this repo

The twenty-three skills in this plugin run on ten small Python tools from the
upstream pack (`youtube-agent-skill` by Jake Schincariol,
https://github.com/Jakeschincariol/youtube-agent-skill, MIT). Each tool
is a single dependency-free Python 3 file, and each skill's
`references/tools.md` documents the exact commands.

The tools are **vendored in this repository** (MIT, with an attribution
header in each file naming the upstream repo):

- `skills/yt-script/scripts/hookscore.py` — hook scoring (5 properties, 0–100)
- `skills/yt-script/scripts/hooks.json` — 21 hook formulas
- `skills/yt-package/scripts/title.py` — title + thumbnail linter
- `skills/yt-edit/scripts/deadair.py` — edit decision list from a transcript
- `skills/yt-retention/scripts/retention.py` — retention analysis
- `skills/yt-chapters/scripts/chapters.py` — validated chapters
- `skills/yt-viral/scripts/swipe.py` — outlier ranking by own-channel multiple
- `skills/yt-analytics/scripts/summary.py` — analytics summary from a Studio export
- `skills/yt-publish/scripts/upload.py` — resumable video upload + scheduling (dry-run by default)
- `skills/yt-reply/scripts/reply.py` — comment queue builder + approved replies
- `skills/yt-bulk/scripts/bulk.py` — bulk metadata edits from a CSV (dry-run diff first)

Verified: `python3 -m py_compile` passes on all ten scripts, and each one
prints its usage text when run with no arguments.

Notes:

- `chapters.py` imports the transcript parser from `yt-edit/deadair.py`,
  so keep both tools installed together.
- `swipe.py` reads the hook formulas from
  `skills/yt-script/scripts/hooks.json` — keep that file next to
  `hookscore.py`.
- The tools are plain Python 3 with no dependencies. The seven
  read-only tools only read the files you hand them and print a report;
  they never touch media, never call the network, and never publish
  anything. The three write tools (`upload.py`, `reply.py`, `bulk.py`)
  call only Google's OAuth and YouTube Data API endpoints, and are
  dry-run by default — see each skill's `references/tools.md`.
