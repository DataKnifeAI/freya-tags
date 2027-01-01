# freya-tags

Compact **tag-role matrix** for Freya’s prompt classifier. Freya (or an LLM) pulls one JSON file and asks: **what is this tag for?**

Not a live tagger. Keep/drop against the user’s request stays in Freya. Character names and LoRA activations stay **on the pin**, not in this map.

## Pull

```
https://raw.githubusercontent.com/DataKnifeAI/freya-tags/main/dist/freya-tags.json
```

Pin a release tag when you need a frozen file:

```
https://raw.githubusercontent.com/DataKnifeAI/freya-tags/v0.1.0/dist/freya-tags.json
```

`by_role` lists **bare terms**. Combinators cover the rest:

| Pattern | Role | Example |
|---------|------|---------|
| `{count}{subject}` | count | `1girl`, `2boys` |
| `{key}_{value}` / `{key}-{value}` | quality | `score_9`, `source_anime` |
| `{color}_{garment}` / `*_{garment}` | outfit | `red_shirt`, `fuchsia_shirt` |
| `{size}_{figure}` | body | `wide hips`, `large breasts` |
| `{appearance_mod}_{appearance}` | identity | `shiny skin`, `long hair` |
| `{background_mod}_{setting}` | setting | `simple background` |
| `from_{rel}` | camera | `from behind` |
| `{creature}_{ears\|tail}` | identity | `fox ears` |
| `{color}_{appearance}` | identity | `orange hair`, `black_eyes` |
| `{color}_{setting}` | setting | `white background` |

Last token `eyes` / `hair` / `skin` with a color is **identity**. Last token `background` or `sky` with a color is **setting** (`blue sky`). `act` is what people are doing (kiss, a position). `setting` is place / time / weather (no named IP). `aliases` map spoken forms (`smirking`) onto matrix terms. `stamp_order` is CLIP-front priority for **kept** tags (ask/unknown first, then body, count, identity, act, camera, outfit, setting, quality last). Unknown if nothing matches. Do not invent a role. High-count **roots** are cross-checked against MIT classified attire/setting lists (not vendored).

License: Apache-2.0. CI: sunobe `python.yml` (ruff + pytest). A green push to `main` cuts the next patch GitHub Release (`releases/latest`) so Freya can pin a frozen `dist` file. No Harbor image.

```
python3 scripts/generate.py
python3 scripts/check.py
python3 scripts/lookup.py red_shirt
```

## Roles

| Role | Meaning |
|------|---------|
| `outfit` | clothing and accessories |
| `body` | figure / anatomy terms |
| `camera` | framing, angle |
| `act` | what people are doing (kiss, hug, a position) |
| `count` | how many people |
| `setting` | place / time / weather |
| `identity` | generic marks, not a named IP |
| `quality` | score / rating / source fluff |
| `unknown` | no match |

## Sources

1. `data/by_role.json` — bare terms
2. `data/colors.json`, `garment_roots.json`, `counts.json`, `subjects.json`, `keys.json`, `values.json`, `appearance_roots.json`, `rules.json`
3. `data/overrides.json` — small reviewed fixes

Do not import Danbooru `character` / `copyright` tags or Civitai `trainedWords`.

## What this is not

- Not a tag list inside `freya-api`
- Not community image prompts
- Not a character or IP bible — the LoRA is that source
- Not a row for every `red_shirt` — that is a combinator
