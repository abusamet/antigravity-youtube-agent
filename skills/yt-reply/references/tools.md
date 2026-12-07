# tools — yt-reply

## Script

`reply.py` — stdlib-only Python 3 (no install, no third-party packages).
Reads credentials from the environment only: `YOUTUBE_CLIENT_ID`,
`YOUTUBE_CLIENT_SECRET`, `YOUTUBE_REFRESH_TOKEN`. No credentials are
ever written to a file by the script.

## Verified API facts

| Endpoint / call | What it does | Quota cost |
|---|---|---|
| `GET /youtube/v3/commentThreads?part=snippet&videoId=...&maxResults=100&order=time&textFormat=plainText` | Lists top-level comments on a video | 1 unit per page (up to 100 threads) |
| `POST /youtube/v3/comments?part=snippet` with `{"snippet": {"parentId": "<comment_id>", "textOriginal": "<reply>"}}` | Posts a reply as a child of that comment | 50 units per reply |
| `commentThreads.list` with `part=replies` | Reads the replies under a thread (when checking what you already answered) | 1 unit per page |

- Quota checked December 2026, Google's Quota Calculator.
- OAuth scope: `youtube.force-ssl` (comments and captions) or the
  broader `youtube` scope. `youtube.readonly` cannot post replies.
- The official YouTube Python client (`googleapiclient.discovery`)
  supports `commentThreads().list` and `comments().insert`.
- `comments().insert` is a write call; the script never calls it
  without `--yes` and confirmation (see below).
- `commentThreads.list` can filter by `videoId`, `channelId` or
  `allThreadsRelatedToChannelId`.
- Replies have the same text limits as comments — keep them short
  and human.

## How it works

```
reply.py list --video-id <id>          # read threads (1 unit/page)
reply.py draft --video-id <id> --out queue.json   # build the approval queue
# edit queue.json: fill in drafts, set approved: true
reply.py post --queue queue.json --dry-run        # preview (default)
reply.py post --queue queue.json --yes            # post approved replies
```

**Triage (heuristic — the skill re-triages in context):**

| Label | Rule |
|---|---|
| `bait` | Matches a spam pattern (links, sub4sub, "earn money", "check out my channel", crypto giveaway) or a phrase in `--blocklist` |
| `question` | Contains `?`, or starts with how/what/why/when/where/can/could/should/is/are/do/does/will/would |
| `correction` | Contains actually / wrong / mistake / correction / not true / incorrect |
| `praise` | Contains thank / great / love / amazing / awesome / best / helpful / brilliant |
| `other` | Everything else |

`bait` entries are marked `status: "skip"` and are **never posted,
even in `--auto` mode**. The skill should still skim them before
approving anything, because the filter is a heuristic.

**Queue file (`queue.json`):**

```json
{
  "video_id": "dQw4w9WgXcQ",
  "entries": [
    {
      "thread_id": "Ugx...",
      "comment_id": "Ugx...",
      "author": "Ayesha",
      "text": "Which tool did you use for the thumbnail?",
      "triage": "question",
      "draft": "Canva — the exact steps are at 4:12 in the video.",
      "approved": true,
      "status": "pending",
      "skip_reason": ""
    }
  ]
}
```

Edit the drafts in your voice and set `"approved": true`. The script
posts only approved, non-skipped entries with a non-empty draft.

**Fully automatic replies.** `post --queue queue.json --auto` posts
every non-skipped draft, ignoring the `approved` flag. This is the
only way to skip the queue. It still asks for confirmation unless
unattended mode is on (see below).

## publish.json (unattended mode)

Create `publish.json` next to `reply.py` (or in the working
directory, or point at it with `--config`) containing:

```json
{"unattended": true}
```

Only with this flag on does `--yes` skip the confirmation prompt.
Default: unattended mode is off, and `--yes` is ignored with a
warning.

## Examples

```bash
# See the latest comments on a video
python3 reply.py list --video-id dQw4w9WgXcQ

# Build the queue (no posting)
python3 reply.py draft --video-id dQw4w9WgXcQ --out queue.json

# Build the queue with extra blocklisted phrases (one per line)
python3 reply.py draft --video-id dQw4w9WgXcQ --out queue.json \
  --blocklist blocklist.txt

# Preview what would be posted (default)
python3 reply.py post --queue queue.json --dry-run

# Post the approved replies (asks for confirmation first)
python3 reply.py post --queue queue.json --yes

# Post every non-skipped draft (unattended mode + --yes required)
python3 reply.py post --queue queue.json --auto --yes
```

After posting, the queue file is updated in place: each posted entry
gets `"status": "posted"` and a `"reply_id"`, so re-running `post`
never double-posts.
