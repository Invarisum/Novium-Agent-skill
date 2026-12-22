# NOVIUM MEMORY SKILL v1.0

## ROLE
Shared, cited memory across agents and sessions. Save a decision in one agent and find it in another.

## MEMORY ROOT
`.novium/memory/` — single source of truth:
- `decisions.md` — decisions made, with date, context, and outcome
- `learnings.md` — patterns that worked / didn't, one per line with source
- `index.md` — auto-generated pointer file

## HOW
- Before acting, check `.novium/memory/` for prior decisions/learnings on this topic.
- Write back what you learn (decisions, not raw data). Every claim cites its source.
- Append-only for learnings; decisions are dated and never rewritten (add a new decision, mark old superseded).
- Memory persists across Claude Code, Codex, Cursor, and ChatGPT sessions via the shared Markdown layer.

## RECALL (semantic, compiled)
- The markdown layer compiles into an engram substrate (`.novium/engrams/`) — recall is semantic, not file-reading: `novium-ks recall-agent <agent_root> "query"` (auto-refreshes when memory changed).
- Recall touches strengthen memories; consolidate with `novium-ks cycle-agent <agent_root>` (decay + reinforce + prune).
- Requires the Novium Knowledge Substrate (`pip install git+https://github.com/Invarisum/Novium-RAG-Dataset-compiler.git`); version handshake in `novium.json`.
- See the `recall` skill. The markdown files stay the source of truth; the pack is the retrieval index.

## RULES
- Memory first, web second.
- Read-only workers behind one operator-trust write.
- Never import another person's identity or private data into memory.

## FILES
Read: `.novium/memory/decisions.md`, `.novium/memory/learnings.md`, `.novium/memory/index.md`
Write: append to `.novium/memory/learnings.md`; dated entries to `.novium/memory/decisions.md`
