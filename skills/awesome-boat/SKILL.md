---
name: awesome-boat
description: Read or update the awesome-boat catalog of Boat (boat.dev) ecosystem projects. Use when looking up Boat sandboxes, SDKs, plugins, or when adding a resource to this list.
---

# awesome-boat

Use this skill when the task is to look up Boat ecosystem projects or to change this list.

## Lookup

1. Fetch `catalog.json` from the repo root, or `https://raw.githubusercontent.com/nikolas-sapa/awesome-boat/main/catalog.json`.
2. Filter `entries` where `active` is true.
3. Match on `name`, `category`, `primitives`, or `description`.
4. Open the entry `link` for the project itself. Do not treat this list as Boat platform documentation.
5. For Boat CLI, API, prices, and limits, use https://docs.boat.dev/llms.txt.

## Update

Follow `AGENTS.md`.

- Source of truth: `resources.csv`
- Regenerate with `python3 generate_readme.py`
- Never hand-edit `README.md`, `catalog.json`, `llms.txt`, or `llms-full.txt`
- Inclusion: the project must run on, target, or measure boat.dev sandboxes, VMs, or agents
- If the evidence is incomplete, open a resource issue instead of adding a guessed row
