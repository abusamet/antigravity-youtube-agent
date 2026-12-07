# Tools for yt-script

## hookscore.py

Scores a YouTube hook before you waste a take on it. Runs on clean
Python 3 with no dependencies. Vendored in this repo — see
`scripts/README.md` at the plugin root.

```bash
python3 scripts/hookscore.py hooks.txt              # one hook per line, ranked
python3 scripts/hookscore.py --hook "one line"      # score a single hook
python3 scripts/hookscore.py --json hooks.txt       # machine-readable output
```

Run it from this skill's directory (`skills/yt-script/`), where
`scripts/hookscore.py` and `scripts/hooks.json` live. `hooks.json` holds
the 21 hook formulas the scorer and the formula classifier use.

## How the score works

Five properties, 0–100 each; the verdict is 60% the mean and 40% the
weakest property. The weakest-link weighting is deliberate: a hook with
four strong properties and one dead one leaks at the dead one, and
averaging hides that.

## What it can and cannot tell you

The scorer was calibrated against 74 real short-form hooks (the first 15
seconds of auto-captions, top-8 and bottom-8 by views across five
channels). It separates deliberately bad hooks from real ones well, and
it separates a given creator's hits from their own misses barely at all.
Treat a low score as a reason to look again; never a high score as a
promise.
