# Contributing

## Dev loop

```bash
python .skill/skill_harness.py --self-test          # check functions
python .skill/skill_harness.py --provider mock      # offline A/B suite (105 runs)
python .skill/skill_harness.py --gate operator      # strict pass/fail gate
python .skill/skill_harness.py --sync --detect      # regenerate agent mirrors
python .skill/bin/test-route-score.py               # router golden tests
python bin/test-repo.py                             # spec conformance + secrets + installers
```

CI runs all of the above on every push (`.github/workflows/ci.yml`).

## Rules

1. **Edit `.skill/skill.md`, never a mirror.** Mirrors are generated (`--sync`); CI fails on drift.
2. **Every skill earns its place** (creed #7): tested, single-purpose, or it leaves. A skill PR shows a harness result (mock at minimum).
3. **Skills follow the Agent Skills spec** (agentskills.io): `.skill/skills/<name>/SKILL.md` with `name` + `description` frontmatter. The description is what discovery/progressive-disclosure clients load first - write "what it does + when to use it".
4. **Memory writes are append-only** with citations; never commit another person's identity or private data (creed #6). CI secret-scans tracked files.
5. **Version bumps move together**: `novium.json`, `package.json`, `.claude-plugin/*.json`, CHANGELOG.md; tag `vX.Y.Z` triggers the release workflow.

## Adding a skill

1. `mkdir .skill/skills/<name>` + `SKILL.md` with frontmatter (`name`, `description`).
2. Add keywords to `.skill/bin/route-score.py` SPECIALISTS + golden cases in `test-route-score.py`.
3. Add to `novium.json` `ecosystem.skills.specialists` and `.claude-plugin/marketplace.json` skills list.
4. Add a router row in `.skill/router.md`.
5. Run the dev loop; the cut list must stay clean.

## Commit signing

If your gitconfig sets `commit.gpgsign=true`, a pinentry prompt can hang non-interactive commits. Either warm the agent first (`gpg-connect-agent UPDATESTARTUPTTY /bye`) or use SSH signing (`git config gpg.format ssh`). Release commits in this repo are unsigned (matches history).

## Publishing (maintainers)

- npm: `npm publish` (package `novium-skill`)
- Claude Code marketplace: repo root `.claude-plugin/marketplace.json`; users run `/plugin marketplace add Invarisum/Novium-Agent-skill`
- skills.sh: submit the repo after a tagged release
- GitHub Release: automated on `v*` tags (body from RELEASE_NOTES.md - update it before tagging)