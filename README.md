# Antigravity YouTube Agent

A Google Antigravity plugin that runs a YouTube channel: twenty-three skills
for scripts, titles, tests, rivals, analytics, thumbnails, uploads,
community posts, edits, comments, planning, virality research, retention,
Shorts, SEO, chapters, audits, publishing, replies, bulk edits,
livestreams, sponsorship, and faceless production — plus a Claude Code-style search
subagent that searches the codebase, the web, and documentation.

> **Drafts by default — publishing is opt-in.** This plugin writes. You
> publish — unless you set up the six live skills yourself. `/yt-publish`,
> `/yt-reply`, and `/yt-bulk` (plus `/yt-live`, `/yt-sponsor`, and
> `/yt-faceless`, which build on them) can upload, schedule, reply, and
> edit — but only after **your own** YouTube OAuth setup in Google Cloud
> (your own project, your own credentials; none are in this repo), and
> only in **dry-run / confirmation mode by default**, so nothing goes live
> by accident. Every other skill output ends in a block you copy, and the
> last line of every run is the question: **ship it, or change it?**

## The twenty-three commands

| Command | What it does |
| --- | --- |
| `/yt-script` | One idea into a script. Five hooks off 21 formulas, scored, then the spoken script with retention beats marked. |
| `/yt-package` | Title and thumbnail as one pairing, linted for truncation, duplication, and vagueness. |
| `/yt-edit` | A transcript into an edit decision list: dead air, filler cues, retakes, with timecodes. |
| `/yt-comment` | The comment section triaged into four piles, then replies in your voice. Says which one to pin. |
| `/yt-plan` | A week that fits the hours you actually have. One anchor, one cheap one, three Shorts. |
| `/yt-viral` | What is working in your niche, ranked by how far each video beat its own channel, not by how big the channel is. |
| `/yt-retention` | Your retention export read properly: hook leak, the cliffs, the slide, and what to change. |
| `/yt-shorts` | The Shorts already inside a long video, with a new first line written for each. |
| `/yt-seo` | The description, the tags worth having, and the three queries this video should win. |
| `/yt-chapters` | Chapters from a transcript, validated against YouTube's own rules so they render. |
| `/yt-audit` | The whole channel, ending in ONE fix rather than twenty. |
| `/yt-test` | A title and thumbnail A/B test plan for Studio's Test & Compare — three variants, one change each, winner by watch-time share. |
| `/yt-rivals` | Track 3–5 rival channels: what they published, which videos beat their own median, and the one pattern worth stealing. |
| `/yt-analytics` | A Studio export turned into plain language: what grew, what slipped, and the one change to make next. |
| `/yt-thumb` | Three thumbnail concepts for a video — one visual idea each, words, contrast, and what to leave out. |
| `/yt-upload` | A pre-publish checklist and publish plan: metadata, end screens, cards, playlist, and best time to post. |
| `/yt-community` | Community-tab posts and polls in your voice: announcements, questions, behind-the-scenes. |
| `/yt-publish` | Upload and schedule a video via the YouTube Data API: resumable upload, metadata, privacy, `publishAt`. Dry-run by default. |
| `/yt-reply` | Replies to comments from an approval queue: triage, draft in your voice, post only what you approved. |
| `/yt-bulk` | Bulk back-catalog metadata edits from a CSV: title, description, tags, privacy. Dry-run diff first. |
| `/yt-live` | Livestream plan: pre-stream checklist, title and description, chat moderation, post-stream clip plan. |
| `/yt-sponsor` | Sponsorship outreach: email drafts, rate-card guidance (your numbers only), follow-up sequence. |
| `/yt-faceless` | Bulk short-form production: script, voiceover, edit list, upload queue — every video through human review first. |

## The search subagent

`agents/yt-search-agent.md` is a read-only research subagent. Delegate to
it before writing or editing when the answer depends on what already
exists. It searches three sources, in this order:

1. **Codebase** — this plugin and the workspace, via the built-in
   `research` subagent, `read_file`, and sandboxed `grep`/`find`.
2. **Web** — public pages only, via `search_web`. Never a logged-in
   session, never your credentials.
3. **Documentation** — this repo's `README.md`, `rules/AGENTS.md`, and
   each skill's `references/`.

It returns exact file paths (with line numbers when known) or source
URLs — and says plainly when it cannot find something. See
`agents/yt-search-agent.md` for the full Claude Code → Antigravity tool
mapping, including the tools Antigravity does **not** document an
equivalent for (`Glob`, `Grep`).

## Install

### From GitHub (Antigravity CLI)

```bash
agy plugin install https://github.com/abusamet/antigravity-youtube-agent
agy plugin list
```

### Manual install

Copy this folder into either location:

- **Workspace level** — `.agents/plugins/antigravity-youtube-agent/`
  (active only in that project).
- **Global level** — `~/.gemini/config/plugins/antigravity-youtube-agent/`
  (active across all workspaces).

Then reload Antigravity and invoke any skill, e.g. `/yt-script`.

### Validate

```bash
agy plugin validate --strict ./antigravity-youtube-agent
```

## First-time setup

### 1. Your voice file (10 minutes, worth it)

```bash
cp templates/voice.md youtube/voice.md
```

Fill in `youtube/voice.md` in your workspace: who you talk to, how you
actually talk, the words you never use, and what you will not claim.
Every skill reads it before writing anything you will say on camera. If
it does not exist, the skills will ask for three of your videos and
build it from those.

### 2. The helper scripts

Ten small Python tools do the scoring, linting, summarising,
uploading, replying, and bulk editing (`hookscore.py`, `title.py`,
`deadair.py`, `retention.py`, `chapters.py`, `swipe.py`, `summary.py`,
`upload.py`, `reply.py`, `bulk.py`).
They are plain Python 3 with no dependencies. They are documented in
each skill's `references/tools.md` and vendored in this repo under each
skill's `scripts/` directory (see `scripts/README.md` for the list and
the upstream MIT attribution).

### 3. Optional read-only API access (opt-in)

No API use by default. Two skills can pull public numbers instead of
copying them by hand, but only after you set up your own credentials:

- `/yt-rivals` — YouTube Data API v3 (`search.list`, `videos.list`,
  `channels.list`), read-only, with your own API key as
  `${YOUTUBE_API_KEY}`.
- `/yt-analytics` — YouTube Analytics API `reports` query, read-only,
  under the `yt-analytics.readonly` OAuth scope.

Keys and credentials live in your own setup and are never committed to
this repo. Without them, both skills work from public listings and
Studio exports instead.

### 4. Live publishing: your own OAuth setup (opt-in)

Two things to know before first use — they are also in
`rules/AGENTS.md`, the always-on rules.

1. **Live publishing, uploading, scheduling, bulk editing, and
   replying need your OWN YouTube OAuth setup in Google Cloud.**
   Your own project, your own credentials. This repo contains no
   credentials — only `${YOUTUBE_API_KEY}` and
   `${YOUTUBE_CLIENT_SECRET}` placeholders. Follow the setup in
   `skills/yt-publish/SKILL.md` (about 20 minutes, once): enable
   YouTube Data API v3, create OAuth credentials (Desktop app), get
   a refresh token. Until you do, the six live skills plan and
   dry-run only.
2. **The first run of any publish, upload, bulk-edit, or reply
   action is dry-run (or confirmation) by default, so nothing goes
   live by accident.** `upload.py --publish`, `bulk.py --apply`, and
   `reply.py post --yes` all ask for confirmation first. The exact
   flag that switches this off is a file named `publish.json` next
   to the script containing `{"unattended": true}` — only then does
   `--yes` skip the prompt. Leave it off unless you run these
   unattended on purpose.

## What is NOT in this plugin

- **No `mcp_config.json`.** No API use by default — the skills use
  local scripts and public listings only. Two skills offer optional
  read-only API pulls (see "Optional read-only API access" above).
  If a future version adds a YouTube Data API server, it belongs in
  `mcp_config.json` with the key declared as a `variables` entry
  (`${YOUTUBE_API_KEY}`), never committed.
- **No `hooks.json`.** Lifecycle hooks are optional and not needed for
  these skills. A future `PreToolUse` guard could block publish-shaped
  tool calls; it is listed as a TODO in the repo.
- **No publishing by default.** Six skills (`/yt-publish`,
  `/yt-reply`, `/yt-bulk`, `/yt-live`, `/yt-sponsor`, `/yt-faceless`)
  can publish, upload, reply, and bulk-edit — but only after your own
  OAuth setup (see step 4 above), and only in dry-run / confirmation
  mode until you switch unattended mode on. See the boundary at the
  top.

## Naming note

The repository is `antigravity-youtube-agent`, but the plugin manifest
(`plugin.json`) names the plugin `youtube-agent` with display name
"YouTube Agent". Antigravity's own naming rules say a plugin name and
display name must not lead with "Antigravity", "Gemini", "Claude", or
"Cursor" — and `youtube-agent` is also the upstream pack's plugin name.

## Attribution

The eleven YouTube skills are an Antigravity adaptation of
[`youtube-agent-skill`](https://github.com/Jakeschincariol/youtube-agent-skill)
by Jake Schincariol (MIT License). The skill workflows, the 21 hook
formulas, and the six helper tools originate there. The Antigravity
packaging (`plugin.json`, agents, rules), the adapted wording, and this
README are new work in this repository. The six additional skills
(`yt-test`, `yt-rivals`, `yt-analytics`, `yt-thumb`, `yt-upload`,
`yt-community`) and the `summary.py` analytics tool are original to
this repository, as are the six live skills (`yt-publish`, `yt-reply`,
`yt-bulk`, `yt-live`, `yt-sponsor`, `yt-faceless`) and their tools
(`upload.py`, `reply.py`, `bulk.py`).

## Contributing

Found a wrong trigger, a stale rule, or a better workflow? Open an
issue or a pull request. Keep the boundaries: drafts by default, never invent
a number, public listings only, no credentials in the repo.

## License

MIT — see [LICENSE](LICENSE).
