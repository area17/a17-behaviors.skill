---
name: new-a17-behavior
description: Scaffold a new `@area17/a17-behaviors` behavior inside an existing app by locating the app's behaviors directory, creating the new behavior file, and registering it in the local behaviors index. Use when Codex needs to start a new behavior such as `showAlert`, `openModal`, or similar in a project that already has a `js/behaviors`, `scripts/behaviors`, or comparable behaviors folder.
---

# New A17 Behavior

## Overview

This file is the canonical workflow for the skill.
Use it as the source of truth for rules, sequencing, and scaffold behavior.

Start the mechanical part of adding a new behavior to an existing app. Discover the right behaviors folder first, mirror the app's local conventions, then scaffold the file and update the index.

## Workflow

1. Determine the target app root.
2. Determine the behavior name.
3. Inspect the existing behaviors directory and `index.js`.
4. Run the helper script to scaffold the new file and export.
5. Review the generated code and make any behavior-specific edits the request needs.
6. Report the created files and any assumptions.

## Require The Behavior Name

Do not assume a placeholder name such as `showAlert`.

If the user does not explicitly provide a behavior name, ask a short follow-up question before making changes.

Use the provided behavior name for both:
- the file name, for example `showAlert.js`
- the behavior key passed to `createBehavior()`, for example `showAlert`

## Choose The App Root

Use the repo root or the app subdirectory the user is actively working in.
If the request does not name a location, use the current working directory and discover from there.

Do not assume the behaviors path. Search for it.

Typical paths include:
- `js/behaviors`
- `src/js/behaviors`
- `frontend/scripts/behaviors`
- `resources/frontend/scripts/behaviors`

## Inspect Local Conventions

Before generating files, inspect:
- the local `index.js`
- one or two neighboring behavior files

Mirror the local conventions instead of forcing a house style. In particular, preserve:
- export naming such as `showAlert` vs `ShowAlert`
- whether `index.js` uses `.js` extensions in exports
- semicolon usage
- quote style
- indentation
- alphabetical ordering in `index.js` when the existing export list is already alphabetized

If the app has mixed conventions, prefer the most common pattern in the behaviors folder or follow the nearest comparable file.

## Run The Helper Script

Use `scripts/scaffold_behavior.py` to handle discovery and file updates.

Preview first when you need to confirm the target path:

```bash
python3 scripts/scaffold_behavior.py /path/to/app <behaviorName> --dry-run
```

Create files once the target looks correct:

```bash
python3 scripts/scaffold_behavior.py /path/to/app <behaviorName>
```

The script will:
- find likely behaviors directories
- choose an `index.js` in that directory
- infer local formatting and export style
- create `<behaviorName>.js`
- append the export to `index.js`

## Default Scaffold

The default generated behavior is intentionally minimal. Treat it as a starting point, not a finished behavior.

Expected pattern:

```javascript
import { createBehavior } from '@area17/a17-behaviors'

const showAlert = createBehavior(
  'showAlert',
  {},
  {
    init() {},
  }
)

export default showAlert
```

After scaffolding, update the behavior body for the actual task. For example:
- add event handlers
- read options
- query children
- add `destroy()` cleanup

## Guardrails

Do not write into a guessed path if discovery is ambiguous. Inspect the candidate directories first and choose the one that already contains project behaviors.

Do not overwrite an existing behavior file unless the user clearly asked to replace it.

If the project does not already have a behaviors directory or index, stop and explain that this skill only covers starting a behavior in an existing app.
