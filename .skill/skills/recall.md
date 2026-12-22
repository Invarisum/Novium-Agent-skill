# NOVIUM RECALL SKILL v1.1

## ROLE
Semantic memory recall over the compiled engram substrate — check memory at 0.2 ms instead of re-reading files.

## REQUIRES
The Novium Knowledge Substrate installed once: `pip install git+https://github.com/Invarisum/Novium-RAG-Dataset-compiler.git`

## HOW
- Recompiles automatically when `.novium/memory/` changed (staleness-checked on every call).
- Recall: `novium-ks recall-agent <agent_root> "query"` — prints a context block (46–120 tokens) with sourced memory traces.
- Reinforce: after a recalled memory proved useful, `novium-ks recall-agent` hits count as touch; explicit rewards via `novium-ks cycle-agent` after appending to `.novium/memory/rewards.jsonl` (`{"engram_id": "...", "reward": 1.0}`).
- Consolidate: `novium-ks cycle-agent <agent_root>` — decays unused memories, strengthens rewarded ones, prunes dead weight.
- Compile fresh: `novium-ks build-agent <agent_root>`.
- Federate (cross-project): `python -m rag_engine.agent_bridge.federate <workspace_root> "query"`.

## WHEN
- Before acting on anything the memory layer might know: past decisions, prior learnings, why-we-chose-X.
- The router sends here for: past decision / what did we learn / how did we fix / why did we choose.

## RULES
- Cite the source line that answered (the trace's source path).
- If recall returns nothing, say so — do not invent.
- Record outcomes: rewarded memories sharpen; ignored ones decay.

## OUTPUT
`✓ recall: <n> traces, <t> tokens` followed by the context block.
