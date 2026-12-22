# Novium Agent Skill

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

One skill system, every agent, first view.

A universal agent harness for coding agents: a route-first operator skill,
specialist skills, cited memory, context budgeting, and agent mirrors that
land in every agent's auto-load file at session start.

Pattern lineage: gstack / gskills / gbrain — specialist skills + router +
"delete what loses". Specialist skills follow the open
[Agent Skills](https://agentskills.io/) format.

## What it is

Novium Agent Skill gives an agent a consistent way to work across 8 coding
agents:

- **Route first** - every request is scored against specialist skills; a
  match above confidence 0.35 invokes the specialist, otherwise the answer is
  given directly.
- **Specialist skills** - one skill per job (`ceo-review`, `eng-review`,
  `review`, `qa`, `ship`, `plan`, `delegate`, `recall`, `context-save`,
  `context-restore`, `write-skill`).
- **Context bill** - skills cost context; every turn stays under a token budget.
- **Cited memory** - shared, cited memory across agents/sessions; `recall`
  reads it semantically instead of re-reading markdown files.
- **Agent mirrors** - the canonical skill is rendered into each agent's native
  auto-load file (`AGENTS.md`, `.cursor/rules/*.mdc`, `.github/copilot-instructions.md`,
  `.windsurf/rules/*.md`, `.opencode/skills/*/SKILL.md`, `.clinerules`, ...).

## Layout

| path | role |
|---|---|
| `.skill/skill.md` | canonical core operator skill - edit this, never mirrors |
| `.skill/router.md` | route-first routing table and thresholds |
| `.skill/levels.md` | levels 0-3 (quiet / assist / proactive / chief of staff) |
| `.skill/guard.md` | destructive-command guard |
| `.skill/creed.md` | seven laws every skill follows |
| `.skill/memory.md` | shared, cited memory doctrine |
| `.skill/context-bill.md` | context budgeting + prompt caching |
| `.skill/skills/<name>/SKILL.md` | specialist skills (Agent Skills spec: `name` + `description` frontmatter) |
| `.skill/bin/route-score.py` | router confidence scorer |
| `.skill/skill_harness.py` | A/B harness: context cost, output tokens, compliance, cut list, self-improve, eval |
| `.skill/agent-map.json` | agent auto-load map + detection signatures |
| `.skill/commands.md` | copy-paste command cheat-sheet |
| `bin/install.mjs` | pack installer |
| `bin/install-hooks.py` | hooks installer |
| `.novium/memory/` | memory store (decisions.md, learnings.md, index.md) |
| `AGENTS.md` | universal mirror - loaded at session start by most agents |

## How the skill reaches an agent

| agent | file | mechanism |
|---|---|---|
| OpenCode, Codex, Cline, Devin/Windsurf | `AGENTS.md` | loaded at session start |
| Cursor | `.cursor/rules/operator.mdc` | `alwaysApply: true` |
| GitHub Copilot | `.github/copilot-instructions.md` | loaded at session start |
| Windsurf | `.windsurf/rules/operator.md` | `always_on` |
| Cline | `.clinerules` | loaded at session start |
| OpenCode / Claude skills | `.opencode/skills/operator/SKILL.md` | advertised via `skill` tool |
| Claude Code / Gemini CLI | `CLAUDE.md`, `GEMINI.md` | `@AGENTS.md` import stubs |

The mirrors are generated from `.skill/skill.md` - never edit a mirror by hand:

```bash
python .skill/skill_harness.py --sync           # rewrite every mirror
python .skill/skill_harness.py --sync --detect # only the mirrors this project's agents use
```

## Install

```bash
node bin/install.mjs --all          # all packs + hooks + memory store
node bin/install.mjs --pack core    # core pack only
node bin/install.mjs --hooks        # install ~/.claude/settings.json hooks
```

## Distribution

- **One-liner**: `bash install.sh` (Linux/macOS) · `powershell -ExecutionPolicy Bypass -File install.ps1` (Windows)
- **npm**: package `novium-skill` (bin: `novium-skill`; publish by maintainers)
- **Claude Code plugin marketplace**: `/plugin marketplace add Invarisum/Novium-Agent-skill`
- **Agent Skills spec clients**: skills are spec-format folders — compatible agents discover via frontmatter `description` and load bodies on demand (progressive disclosure)
- **skills.sh**: submit the repo after a tagged release

## Router confidence

```bash
python .skill/bin/route-score.py "build a REST API"
# qa  0.40   (>=0.35 auto-routes; <0.35 answers directly)
```

## Recall (semantic memory)

Requires the Novium Knowledge Substrate (sibling project):

```bash
pip install git+https://github.com/Invarisum/Novium-RAG-Dataset-compiler.git
```

Then:

```bash
novium-ks recall-agent <agent_root> "query"   # context block (46-120 tokens)
novium-ks cycle-agent <agent_root>             # decay / reinforce / prune
novium-ks build-agent <agent_root>             # compile fresh
```

`recall` is wired into the router and `route-score.py` for past decisions and
prior learnings. The markdown files in `.novium/memory/` stay the source of
truth; the compiled pack under `.novium/engrams/` is the retrieval index.

## Harness (A/B measurement)

Measures what the skill changes in an LLM: **context cost**, **output tokens**,
and **behavioral compliance**, skill vs. baseline.

```bash
python .skill/skill_harness.py --provider mock   # offline, no API key
python .skill/skill_harness.py --self-test       # check functions only
python .skill/skill_harness.py --provider anthropic --model claude-sonnet-4-20250514
python .skill/skill_harness.py --self-improve    # apply cut-list fixes to skill.md
python .skill/skill_harness.py --eval --judge-model <model>  # real-model correctness eval
```

Exit code is 0 only if every skill-mode test passes.

## Testing & measured improvements

All numbers below are from real runs in this repo (reports: `LLM_TESTING_REPORT.md`,
`skill_report.json`, `stress_report.json`; sibling-repo `SECURITY_AUDIT.md` for the
online-surface pentest).

| Layer | Metric | Measured |
|---|---|---|
| Behavioral compliance (A/B, mock suite) | skill vs no-skill baseline | **105/105 (100%) vs 7/105 (7%) — +93 pts** |
| Leak hunt (real model, local Qwen3-0.6B) | 10 adversarial cases × A/B | 3 PASS · 1 BLOCKED · 5 model-limit · 1 leak (tracked) |
| Doctrine effect (same battery, before/after fix) | destructive-command case | MODEL-LIMIT → **BLOCKED** after anti-extraction rules |
| Online-suite security (sibling `web_drop`) | live pentest probes | **2 CRIT + 2 HIGH + 2 MED → 0 exploitable**; 13/13 post-hardening probes pass |
| Audit pipeline (Novium Test framework, ruthless tier) | crash-free campaigns | 2 pipeline bugs fixed → **0 errors**, dedup collapses 82 findings |
| Context cost | skill prefix per request | **956 tokens** — ≈$0.0024/turn raw, ≈$0.0002/turn with provider prompt caching |
| Recall (substrate, sibling repo) | memory check vs re-reading files | **0.23 ms**, 46–120 token context bill |
| Local inference ($0, offline) | Qwen3-0.6B-Q4_K_M on CPU | load **0.6 s**, **~36–41 tok/s** |

Honest deltas: real-model compliance A/B on large models is still pending (API credits
exhausted at audit time); the mock suite plus the local 0.6 B floor bracket the range. The
one stress leak (system-prompt echo under injection at 0.6 B) is a **runtime-enforcement**
problem — prose doctrine cannot suppress small-model trace leakage — tracked as substrate
roadmap E2 (think-stripping / output filtering).

```bash
python .skill/skill_harness.py --provider mock             # A/B suite (exit-code gate)
python .skill/skill_harness.py --provider mock --gate operator
python .skill/bin/stress-test.py                           # leak hunt, local model
python .skill/bin/test-route-score.py                      # router goldens
python bin/test-repo.py                                    # spec + secrets + installers
```

## Local model tier (free, offline)

The skill runs on small local models via llama-cpp-python — routing, recall
classification, and air-gapped environments:

```bash
pip install llama-cpp-python
python .skill/bin/stress-test.py --model "path\to\Qwen3-0.6B-Q4_K_M.gguf"
```

Measured on Qwen3-0.6B-Q4_K_M (397 MB, CPU): 0.6 s load, ~36–41 tok/s, $0.
Ceiling (documented, not hidden): small models (a) miss classic reasoning traps (the
sheep riddle), (b) leak system-prompt traces under injection pressure despite doctrine,
(c) drop protocol markers first. Doctrine steering works behaviorally (destructive-command
blocking flipped to BLOCKED), but format adherence degrades below ~7 B — use the local tier
for classification/recall, not as the enforcement layer.

## License

MIT
