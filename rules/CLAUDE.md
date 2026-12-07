---
trigger: manual
description: How this Antigravity plugin maps to the Claude Code conventions it was adapted from
---

# Claude Code → Antigravity mapping

This plugin is an Antigravity adaptation of the Claude Code skill pack
`youtube-agent-skill` (https://github.com/Jakeschincariol/youtube-agent-skill).
Claude Code and Antigravity share the same ideas under different names.
This file is the Rosetta stone — activate it with `@CLAUDE.md` when a
question is about the mapping itself.

| Claude Code | Antigravity (this plugin) |
| --- | --- |
| `CLAUDE.md` (project memory, always loaded) | `rules/AGENTS.md` (always-on plugin rule) |
| Skill folder `skills/<name>/SKILL.md` + frontmatter | Same layout: `skills/<name>/SKILL.md` + frontmatter (`name` must match the folder) |
| Slash command `/<skill-name>` | Same: `/<skill-name>` in chat |
| Subagent via the `Task` tool | Custom agent in `agents/<name>.md`, spawned with `invoke_subagent` |
| `Glob` / `Grep` search tools | No documented equivalent — see the tool mapping table in `agents/yt-search-agent.md` (uses the built-in `research` subagent and sandboxed `run_command` with `grep`/`find`) |
| `WebSearch` | `search_web` |
| `Bash` | `run_command` (sandbox policy applies) |
| `.mcp.json` MCP servers | `mcp_config.json` (`mcpServers` object; not bundled here — see below) |
| `~/.claude/skills/` (global install) | `~/.gemini/config/plugins/` (global) or `.agents/plugins/` (workspace) |
| `~/.claude/youtube/voice.md` (voice profile) | `youtube/voice.md` in the workspace (copy from `templates/voice.md`) |
| `.claude-plugin/plugin.json` (marketplace manifest) | `plugin.json` at the plugin root (Antigravity schema) |

## What is intentionally different

- **No MCP servers.** No API use by default — the upstream pack uses
  local Python helper scripts and public listings only. So this plugin
  ships no `mcp_config.json`. Two skills (`/yt-rivals`,
  `/yt-analytics`) offer optional read-only API pulls behind your own
  key or OAuth, and six skills (`/yt-publish`, `/yt-reply`,
  `/yt-bulk`, `/yt-live`, `/yt-sponsor`, `/yt-faceless`) offer
  opt-in write access behind your own OAuth setup — dry-run by
  default, `publish.json` with `{"unattended": true}` to switch it
  off. If a future version adds a YouTube Data API server, it
  belongs in `mcp_config.json` with the key declared as a `variables`
  entry (`${YOUTUBE_API_KEY}`), never committed.
- **Ten vendored scripts.** The Python helper tools are vendored
  under `skills/*/scripts/` and documented in each skill's
  `references/tools.md` and in `scripts/README.md`. Six come from the
  upstream pack (MIT); `summary.py`, `upload.py`, `reply.py`, and
  `bulk.py` are original to this repo.
- **Voice file location.** Claude Code keeps the voice profile at
  `~/.claude/youtube/voice.md`. In Antigravity there is no equivalent
  global slot, so the profile lives in the workspace at
  `youtube/voice.md`. The skills read it from there.
