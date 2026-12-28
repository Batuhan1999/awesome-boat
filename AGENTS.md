# AGENTS.md

Instructions for coding agents working in this repository.

## What this repo is

awesome-boat is a curated list of the Boat (boat.dev) ecosystem. The source of truth is `resources.csv`. `README.md`, `catalog.json`, `llms.txt`, and `llms-full.txt` are generated. Do not edit the generated files by hand.

## Read order

1. `catalog.json` for structured entries.
2. `resources.csv` and `config.yaml` before any edit.
3. `CONTRIBUTING.md` for inclusion rules.
4. `llms.txt` only as an index.

Official Boat platform docs are separate: https://docs.boat.dev/llms.txt and https://docs.boat.dev/mcp.

## Add or correct an entry

1. Confirm the link is public and the project runs on, targets, or measures boat.dev sandboxes, VMs, or agents.
2. Add or edit one row in `resources.csv`.
3. Use a unique `id` and a unique `link`.
4. `category` must match a name in `config.yaml`.
5. `description` is the author's own claim, compressed. No marketing adjectives. If a number is quoted, include its capture date.
6. `primitives` may only use the vocabulary in `config.yaml`, and only when the entry itself names that primitive. Leave the field empty when unverified.
7. Dead, archived, or off-topic entries get `active=FALSE`. Do not delete the row.
8. Run `python3 generate_readme.py` and `python3 -m pytest tests/ -q`.
9. Commit the CSV and every regenerated file.

## Do not

- Hand-edit `README.md`, `catalog.json`, `llms.txt`, or `llms-full.txt`.
- Give the maintainer's own projects a special section or a higher placement.
- Invent stars, prices, limits, or affiliations.
- Treat a 403 from npm or another bot wall as proof that a link is dead.

## Useful commands

```bash
python3 generate_readme.py
python3 generate_readme.py --check
python3 -m pytest tests/ -q
```
