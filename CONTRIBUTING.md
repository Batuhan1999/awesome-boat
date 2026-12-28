# Contributing to awesome-boat

This list is community-maintained. A name, a link, and one line on what the project does are enough to start.

## Ways to contribute

1. **Recommend a resource.** Open the [Recommend a resource](https://github.com/nikolas-sapa/awesome-boat/issues/new?template=recommend-resource.yml) issue. A maintainer or another contributor can turn it into a CSV row.
2. **Correct an entry.** Use [Correct an entry](https://github.com/nikolas-sapa/awesome-boat/issues/new?template=correct-entry.yml) when a description, category, or primitive tag is wrong.
3. **Report a dead or archived link.** Use [Dead or archived link](https://github.com/nikolas-sapa/awesome-boat/issues/new?template=dead-link.yml).
4. **Open a pull request.** Edit `resources.csv`, regenerate, and commit both.

Agents should follow [AGENTS.md](AGENTS.md). The machine-readable catalog is `catalog.json`.

## Pull request steps

1. Add or edit one row in `resources.csv`:
   - `id`: short slug, unique (for example `fleet-flotilla`)
   - `name`, `category`, `subcategory` (optional), `link`
   - `author`, `author_link`, `active` (`TRUE`/`FALSE`), `date_added` (`YYYY-MM-DD`)
   - `description`: one or two lines, the author's own words compressed. No marketing adjectives.
   - `primitives`: optional comma-separated tags from `config.yaml`. Tag only what the entry itself names.
2. Run `python3 generate_readme.py` (needs `pip install pyyaml`). It fails on unknown categories, duplicate ids, and duplicate links.
3. Run `python3 -m pytest tests/ -q`.
4. Commit `resources.csv` and the regenerated files: `README.md`, `catalog.json`, `llms.txt`, and `llms-full.txt`.

## Rules

- Boat-related only: it must run on, target, or measure boat.dev sandboxes, VMs, or agents.
- No self-promotion exceptions: a maintainer's project goes in its functional category like everyone else's.
- Dead links, archived repos, and stale entries get `active=FALSE`, not deleted.
- Throwaway demos, empty repos, and projects that only share the word "boat" do not belong here.

## Good first contributions

- Add one missing public Boat project with a working link.
- Tag primitives on an entry whose own README names snapshot, fork, resume, agent, usage, api, or webhooks.
- Confirm whether an archived or renamed repo should be deactivated.
