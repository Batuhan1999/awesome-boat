<!-- Title: one line, e.g. "feat: add boat-pool to Fleet Managers" -->

## What

<!-- What this PR changes. One paragraph. -->

## Why

<!-- Link the issue: "Closes #N". If there is no issue, say why in a sentence. -->

## How verified

<!-- Evidence, not intention: test output, `make check` result, a workflow run URL. -->
- [ ] `python3 -m pytest tests/ -q` passes
- [ ] `python3 generate_readme.py --check` passes
- [ ] Generated files were regenerated, not hand-edited: README.md, catalog.json, llms.txt, llms-full.txt

## Registry checklist (only if resources.csv changed)

- [ ] New `id` is unique and `link` is not already listed
- [ ] `category` exists in config.yaml
- [ ] Description is the project's own, compressed, with a capture date if it quotes stats
- [ ] Primitive tags are only the ones the entry itself names
- [ ] The link is public and the project is about boat.dev
