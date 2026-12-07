# Tools for yt-package

## title.py

Lints a YouTube title and thumbnail pairing before you publish it.
Runs on clean Python 3 with no dependencies. Vendored in this repo — see
`scripts/README.md` at the plugin root.

```bash
python3 scripts/title.py --title "..." --thumb "AI RAN IT"
python3 scripts/title.py titles.txt            # one title per line, ranked
python3 scripts/title.py --title "..." --json  # machine-readable output
```

Run it from this skill's directory (`skills/yt-package/`).

## What it checks

- **Length:** YouTube truncates around 60 characters on desktop search
  and around 40 on a mobile home feed; the hard limit is 100. Both
  limits are reported because they are different failures.
- **Duplication:** the thumbnail must not repeat the title's words —
  the pairing should say the same promise in different words.
- **Thumbnail length:** more than three words on the thumbnail is
  flagged; at feed size a fourth word is a grey smear.
- **Vagueness:** vague adjectives are flagged — swap them for a number,
  a name, or a date.
- **Shouting:** more than two all-caps words reads as spam.
- **Front-loading:** if the first three words are all filler, move the
  subject forward.

The pairing is the unit, not the title. A title that repeats the
thumbnail text wastes half the click surface.
