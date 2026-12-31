# freya-tags

Classifier **reference** for Danbooru-style prompt tags. Freya pulls a generated JSON; it does not grow a wardrobe list in `freya-api`.

Not a live tagger. Request-conditional keep/drop still belongs in Freya (user line + classifier). This file answers: **what is this tag for?** (its **role**)

## Pull (Freya)

```
https://raw.githubusercontent.com/DataKnifeAI/freya-tags/main/dist/freya-tags.json
```

Shape:

```json
{
  "schema": "freya-tags/v1",
  "tags": {
    "lingerie": { "role": "outfit", "source": "seed" },
    "navel": { "role": "body", "source": "seed" }
  }
}
```

Missing tag → exact miss, then combine rules (`{color}_{garment}`, `{color}-{garment}`, `*_{garment}`). Last token must be a **garment root** (`shirt`, not `eyes` / `hair` / `background`). Do not invent a role.

Rebuild after editing `data/`:

```
python3 scripts/import_danbooru.py   # official JSON API, not HTML
python3 scripts/generate.py
python3 scripts/lookup.py lingerie
```

Danbooru is queried with a named User-Agent and sleeps between pages. Outfit roles are **implication antecedents** of garment roots (`dress`, `underwear`, …). Camera/body/identity/quality stay a small seed. We do not scrape HTML or copy post prompts.

## Roles

| Role | Meaning |
|------|---------|
| `outfit` | clothes, underwear, see-through |
| `body` | anatomy |
| `camera` | framing, pose, count |
| `setting` | place / time / weather |
| `identity` | character marks (not clothes) |
| `quality` | masterpiece / score fluff |
| `unknown` | not in the map |

## Sources (priority)

1. `data/overrides.json` — small reviewed fixes
2. `python3 scripts/import_danbooru.py` — Danbooru tag implications (clothes graph) + a small camera/body/quality/identity seed
3. Remaining seed in `data/tags.json`

LoRA **activation**, character names, and IP-specific look (a given show character’s dump) stay **on the pin**. This map is shared vocabulary only: clothes, camera, generic body, generic marks (`cyclops`), quality. Do not import Danbooru `character`/`copyright` tags or Civitai `trainedWords`.

## What this is not

- Not a MARK list inside `freya-api`
- Not “nude this time” — that is the request
- Not Most Reactions community pages
- Not a character/IP bible — the LoRA is that source
