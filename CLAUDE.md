# New A17 Behavior

This file is the thin Claude-facing entry point for the skill.
The canonical workflow, guardrails, and scaffolding details live in [SKILL.md](./SKILL.md).

## Use This When

Start a new `@area17/a17-behaviors` behavior in an existing app that already has a behaviors directory and `index.js`.

## Operating Rules

- Do not assume a behavior name. Ask if it was not provided.
- Do not assume the behaviors path. Discover it from the repo.
- Mirror local project conventions.
- Do not overwrite an existing behavior unless the user explicitly asks.
- If the app has no existing behaviors directory and `index.js`, stop and explain that this workflow only covers existing setups.

## Execution Notes

1. Read [SKILL.md](./SKILL.md) for the full workflow before making changes.
2. Inspect the local behaviors directory, `index.js`, and nearby behavior files.
3. Use `scripts/scaffold_behavior.py` to generate the file and export.
4. Review the scaffold and apply any task-specific behavior logic.
