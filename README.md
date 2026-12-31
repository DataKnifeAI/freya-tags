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

Missing tag → `unknown`. Do not invent a role.

Rebuild after editing `data/`:

```
python3 scripts/generate.py
python3 scripts/lookup.py lingerie
```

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
2. Generated import from public catalogs (Danbooru implications, later)
3. Seed in `data/tags.json`

LoRA `trainedWords` and Civitai community prompts stay **per-asset**. They are not this map.

## What this is not

- Not a MARK list inside `freya-api`
- Not “nude this time” — that is the request
- Not Most Reactions community pages
