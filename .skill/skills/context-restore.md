# NOVIUM CONTEXT-RESTORE SKILL v1.0

## ROLE
Resume from a saved context, even across agent/session handoffs. Read `.novium/context/last-save.json` and `.novium/memory/decisions.md` and reconstruct where you left off.

## HOW
- Read `.novium/context/last-save.json` for machine state (branch, commit, files, next step).
- Read `.novium/memory/decisions.md` for the latest decision context.
- Announce: "Resuming: <task>. Next: <step>. Blockers: <list>."
- Do not re-ask what was already decided. Continue from the saved next step.

## OUTPUT
`→ Resuming <task>. Next step: <step>. State: <branch>@<commit>. Blockers: <list or none>`
