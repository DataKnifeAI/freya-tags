# freya-tags

Classifier **reference** for Danbooru-style prompt tags. Freya pulls a generated JSON; it does not grow a wardrobe list in `freya-api`.

Not a live tagger. Request-conditional keep/drop still belongs in Freya (user line + slot pass). This file answers: *what slot is this tag?*

## Pull (Freya)

Generated map (cache it; pin a tag when we start releases):

```
https://raw.githubusercontent.com/DataKnifeAI/freya-tags/main/dist/freya-slots.json
```

Shape:

```json
{
  "schema": "freya-slots/v1",
  "slots": {
    "lingerie": { "slot": "outfit", "source": "seed" },
    "navel": { "slot": "body", "source": "seed" }
  }
}
```

Missing tag → `unknown`. Do not invent a slot.

Rebuild after editing `data/`:

```
python3 scripts/generate.py
python3 scripts/lookup.py lingerie
```

## Slots

| Slot | Meaning |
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
3. Seed in `data/slots.json`

LoRA `trainedWords` and Civitai community prompts stay **per-asset**. They are not this map.

## What this is not

- Not a MARK list inside `freya-api`
- Not “nude this time” — that is the request
- Not Most Reactions community pages
