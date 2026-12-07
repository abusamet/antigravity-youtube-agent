# Test searches — yt-search-agent, end to end

Method: the queries below were run the way `agents/yt-search-agent.md`
defines a codebase search — locate files, read the matches, and report
exact paths. (In Antigravity the agent would use the built-in `research`
subagent, `read_file`, and sandboxed `grep`; here the same searches were
run directly against this repo to verify the answers the agent would
return.)

## Query 1 — "Where does hook scoring live?"

Result: hook scoring is documented in **three places**, and the tool
itself is **vendored** in this repo at `skills/yt-script/scripts/` (see `scripts/README.md`):

- `skills/yt-script/SKILL.md:17,42,73` — the skill scores hooks with
  `hookscore.py`, runs five hooks through it, and keeps the top two.
- `skills/yt-script/references/tools.md:3,10-12,16` — the full CLI:
  `python3 scripts/hookscore.py hooks.txt`,
  `python3 scripts/hookscore.py --hook "one line"`,
  `python3 scripts/hookscore.py --json hooks.txt`; notes that
  `scripts/hookscore.py` and `scripts/hooks.json` (21 formulas) live in
  `skills/yt-script/scripts/`.
- `scripts/README.md` — the vendored tool list with verification
  (`python3 -m py_compile` passes on all ten scripts).
- `README.md:109-112` — lists `hookscore.py` among the ten helper tools.

Verdict: PASS. The search returns the right files, and the tool is
vendored in the repo at the documented path.

## Query 2 — "Where is the publish boundary documented?"

Result: the boundary is now **drafts by default, publishing opt-in**
— six live skills can publish, but only after the user's own OAuth
setup, and only in dry-run / confirmation mode by default. It is
documented at **four levels**, so it holds no matter which component
answers:

- `README.md:10-16` — the top-of-README boundary ("Drafts by default
  — publishing is opt-in") and `README.md:133-156` — setup step 4,
  "Live publishing: your own OAuth setup (opt-in)", stating both
  facts plainly: own OAuth in Google Cloud, and first run dry-run /
  confirmation by default, switched off only by `publish.json` with
  `{"unattended": true}`.
- `rules/AGENTS.md:26-45` — the always-on rule, with the same two
  facts: own OAuth setup first, dry-run / confirmation by default,
  `publish.json` as the exact off-switch.
- `agents/yt-search-agent.md:107-112` — the agent is read-only and
  must stop if a search touches publishing or the YouTube Data API.
- Every draft skill's `SKILL.md` ("The gate" section) — the eleven
  original skills carry "Nothing here publishes. This skill writes and
  you publish." The six live skills carry the opt-in gate instead.

Verdict: PASS. The boundary is present in the README, the always-on
rules, the agent definition, and every skill.

## Query 3 — "Where does A/B testing live?"

Result: the new test skill is findable from three places:

- `skills/yt-test/SKILL.md` — the full Test & Compare plan: three
  variants, one change each, winner by watch-time share, 7–14 day run.
- `README.md` — the `/yt-test` row in the twenty-three-commands table.
- `plugin.json` — `testing` in `keywords`.

Verdict: PASS. The search returns the skill file, the README row, and
the manifest keyword.

## Query 4 — "Where does publishing / uploading live?"

Result: the new publish skill is findable from five places:

- `skills/yt-publish/SKILL.md` — the full upload + schedule skill:
  OAuth setup, resumable upload, `publishAt`, disclosures, quota.
- `skills/yt-publish/scripts/upload.py` — the stdlib-only upload tool;
  dry-run by default, `--publish` asks for confirmation.
- `skills/yt-publish/references/tools.md` — the verified API facts
  (videos.insert, 100 calls/day bucket, resumable protocol).
- `README.md:41` — the `/yt-publish` row in the twenty-three-commands
  table; `README.md:133-156` — setup step 4 (own OAuth, dry-run by
  default, `publish.json` off-switch).
- `plugin.json` — `publish` in `keywords`, and the suggested prompt
  "Upload this video and schedule it for Saturday".

Verdict: PASS. The search returns the skill file, the script, the API
reference, the README row and setup section, and the manifest keyword
and prompt.

## Structural validation (run 7 Dec 2026)

- `plugin.json` parses as valid JSON; `name` is `youtube-agent`
  (kebab-case, matches `^[a-z0-9]+(-[a-z0-9]+)*$`); `description` is
  157 characters (120–160 required); `suggestedPrompts` has 3 entries
  (max 3); `keywords` has 16 entries; every field is within the
  official schema's allowed set (no extra properties).
- All 23 `skills/<name>/SKILL.md` frontmatter `name` values match
  their parent directory names.
- All ten Python helper tools are vendored under `skills/*/scripts/`
  with `hooks.json` (21 formulas); `python3 -m py_compile` passes on
  all ten (including the new `upload.py`, `reply.py`, and `bulk.py`,
  smoke-tested dry-run: upload prints the planned request, bulk prints
  the planned diff, reply prints the queue preview — all with no
  network calls and no credentials).
- `agents/yt-search-agent.md` frontmatter: `name: yt-search-agent`,
  `model: inherit`, `mainAgent: false`, `subagent: true`; its `skills`
  list names all 23 skills.

Not run here: `agy plugin validate --strict` (requires the Antigravity
CLI on the user's machine) — run it before the first install; see
`README.md`.
