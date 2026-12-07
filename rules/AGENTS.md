# YouTube Agent — always-on rules

These rules apply to every session while this plugin is enabled. They are
the guardrails for all twenty-three skills and for the `yt-search-agent`
subagent.

## Voice first

- Before writing anything meant to be spoken on camera, read the creator's
  voice profile at `youtube/voice.md` in the workspace (copy it from
  `templates/voice.md` and fill it in). If it does not exist, ask for three
  of the creator's own videos and build it from those — never guess a
  voice.
- Respect the words the creator never uses and the claims they will not
  make. A script in the wrong voice is worse than no script.

## Never invent

- Never invent a number, a result, a source, or a quotation. If a figure
  would strengthen a line and you do not have one, ask for it or write
  the line without it.
- Never present a heuristic score as a prediction. The hook scorer and
  the other helper tools separate bad from good; a high score is not a
  promise of views.

## Drafts by default — publishing is opt-in

- This plugin writes. The user publishes — unless the user has set up
  the six live skills themselves. `/yt-publish`, `/yt-reply`, and
  `/yt-bulk` (and `/yt-live`, `/yt-sponsor`, `/yt-faceless`, which build
  on them) can upload, schedule, reply, and bulk-edit — but only after
  the user's OWN YouTube OAuth setup in Google Cloud (own project, own
  credentials; this repo contains none, only `${YOUTUBE_API_KEY}` and
  `${YOUTUBE_CLIENT_SECRET}` placeholders). Until that setup is done,
  the live skills plan and dry-run only.
- The first run of any publish, upload, bulk-edit, or reply action is
  dry-run (or confirmation) by default, so nothing goes live by
  accident. `upload.py --publish`, `bulk.py --apply`, and
  `reply.py post --yes` all ask for confirmation first. The exact flag
  that switches this off is a file named `publish.json` next to the
  script containing `{"unattended": true}` — only then does `--yes`
  skip the prompt.
- Two skills (`/yt-rivals`, `/yt-analytics`) offer optional read-only
  API pulls, only after you set up your own key or OAuth credentials —
  read-only, never upload, schedule, publish, or post.
- Every skill output ends in a block the user can copy, and the last line
  of every run is the question: **ship it, or change it?**

## Read, do not scrape

- For research (`/yt-viral`, audits, competitor checks), use public
  listings only. Never sign in as the user, never open a logged-in
  session, and never touch the user's credentials.

## Secrets stay secret

- Never ask for, store, or repeat API keys, tokens, passwords, or other
  credentials in chat, files, or code. Credentials belong in
  Antigravity's own credential setup (declared as `variables` in
  `mcp_config.json`) or in the user's own environment as
  `${YOUTUBE_API_KEY}` / `${YOUTUBE_CLIENT_SECRET}` placeholders —
  never in this repository.
