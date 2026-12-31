# freya-tags

Classifier **reference** for Danbooru-style prompt tags. Freya pulls a **compact rule matrix** for the LLM — not a 2k-row tag dump.

Not a live tagger. Request-conditional keep/drop still belongs in Freya. This file answers: **what is this tag for?** (its **role**)

## Pull (Freya / LLM)

```
https://raw.githubusercontent.com/DataKnifeAI/freya-tags/main/dist/freya-tags.json
```

`by_role` lists **bare terms**. Combine with `colors`, `garment_roots`, and `rules`:

- `{count}{subject}` → **count** (`1girl`, `2girl`, `3girls`, `1boy`) — not camera
- `{key}_{value}` / `{key}-{value}` / `{value}{key}` → quality (`score_9`, `rating-explicit`)
- `{color}_{garment}` / `{color}-{garment}` → outfit
- `*_{garment}` if last token is a garment root → outfit
- last token `eyes` / `hair` / `background` → not outfit

License: Apache-2.0. CI: sunobe `python.yml` (ruff + pytest). No Harbor image.

Rebuild:

```
python3 scripts/generate.py
python3 scripts/check.py
python3 scripts/lookup.py fuchsia_shirt
```

## Roles

| Role | Meaning |
|------|---------|
| `outfit` | clothes, underwear, see-through |
| `body` | anatomy |
| `camera` | framing, angle, pose |
| `count` | how many people (`1girl`, `solo`) |
| `setting` | place / time / weather |
| `identity` | generic marks, not a named IP |
| `quality` | masterpiece / score fluff |
| `unknown` | no match |

## Sources

1. `data/by_role.json` — bare terms
2. `data/colors.json` + `data/garment_roots.json` + `data/rules.json`
3. `data/overrides.json` — small reviewed fixes

LoRA **activation**, character names, and IP-specific look stay **on the pin**. Do not import Danbooru `character`/`copyright` tags or Civitai `trainedWords`.

## What this is not

- Not a MARK list inside `freya-api`
- Not “nude this time” — that is the request
- Not Most Reactions community pages
- Not a character/IP bible — the LoRA is that source
- Not a raw list of every `red_shirt`
