# Release Notes — Novium Agent Skill v1.1.0

**Ship date: 2026-12-23, 20:00** · ships together with Novium Knowledge Substrate (dataset compiler) v1.1.0
**Base:** v1.0 (Operator Skill System — router, memory doctrine, context bill, 8-agent sync)

## Added

### Recall skill (`.skill/skills/recall.md`)
- Semantic memory recall over the compiled engram substrate — check memory at **0.2 ms / ~46–120 tokens** instead of re-reading markdown files
- Auto-refreshes the compiled pack whenever `.novium/memory/` changes (staleness-checked on every call)
- `--outcome <engram_id> 1|0` records route outcomes; `--cycle` runs decay / reinforce / prune — **memory sharpens with use**
- Cross-project federation: recall across every compiled pack in a workspace

### Router integration
- `recall` wired into `router.md` and `route-score.py` keywords (past decision / what did we learn / why did we choose / how did we fix)
- Verified: "what did we decide about the memory layer" → `recall 0.80`; existing routes unchanged

### Bridge contract (novium.json)
- Declares `agent_bridge: ">=1.0"` — version handshake with the dataset compiler; drift warns instead of silently breaking
- Ecosystem role `agent-skill`; bridge contract documented (compile_agent / recall / --outcome / --cycle)

## Changed
- `memory.md`: markdown stays the **source of truth**; the compiled pack (`.novium/engrams/`, gitignored) is the retrieval index — auto-refreshed by recall
- `.novium/engrams/` + `rewards.jsonl` gitignored (derived artifacts)

## Fixed (pre-ship audit)
- `bin/install.mjs`: crashed on every invocation — `novium.json` lacked `ecosystem.skills`; manifest section added, installer defaults safely on missing config
- `skill_harness.py --sync`: overwrote `.skill/router.md`, `levels.md`, `guard.md`, `creed.md`, `context-bill.md`, `memory.md` with the core skill content; mirror list now agent-facing mirrors only
- `skill_harness.py`: crashed with `TypeError` when a provider returned `content: null`; coerced to empty string (anthropic + openai formats)
- `.skill/commands.md`: documented flags didn't exist (`--skill`, `--ab`, `--root`, `--baseline-skill`, `--timeout`, `--compact`); rewritten against real argparse
- MIT `LICENSE` file added; stale `.opencode/skills/operator/SKILL.md` mirror regenerated from `.skill/skill.md`

## Dependencies
- Requires the dataset compiler repo (sibling) for recall: `rag_engine.agent_bridge` — contract ≥1.0
- Compiled with the substrate in CI-equivalent checks: 22 engrams from the live skill, recall verified

## Honest limits
- The substrate adds knowledge/recall, not reasoning — model quality remains the model's
- v1.1.0 evidence is mock-provider A/B (91/91 vs 7/91) + route-score checks; real-model A/B pending — at audit time the audit key had no credits (HTTP 402) and OpenRouter's free tier was rate-limited (HTTP 429). Re-run when a key has headroom: `python .skill/skill_harness.py --provider openrouter --model <model>:free`
- Multilingual language-leak issues in base models (e.g. Qwen4 CJK leak) are base-model-level; sampler presets are a tracked idea
