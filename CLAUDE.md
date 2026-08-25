# New A17 Behavior

Use this workflow when asked to start a new `@area17/a17-behaviors` behavior in an existing app.

## Rules

- Do not assume a behavior name. If the user does not provide one, ask for it before making changes.
- Do not assume the behaviors path. Search the repo for an existing behaviors directory and its `index.js`.
- Mirror local project conventions instead of forcing a single style.
- Do not overwrite an existing behavior file unless the user explicitly asks.
- If the project does not already have a behaviors directory and `index.js`, stop and explain that this workflow only covers existing apps.

## Typical behavior paths

- `js/behaviors`
- `src/js/behaviors`
- `frontend/scripts/behaviors`
- `resources/frontend/scripts/behaviors`
- `scripts/behaviors`

## Workflow

1. Identify the app root.
2. Confirm the behavior name if missing.
3. Inspect the local behaviors directory, `index.js`, and one or two neighboring behavior files.
4. Preserve local conventions:
   - export naming such as `showAlert` vs `ShowAlert`
   - `.js` extension usage in exports
   - semicolons
   - quote style
   - indentation
   - alphabetical ordering in `index.js` when the current export list is already sorted
5. Run the helper script:

```bash
python3 scripts/scaffold_behavior.py /path/to/app <behaviorName> --dry-run
python3 scripts/scaffold_behavior.py /path/to/app <behaviorName>
```

6. Review the generated behavior and make any task-specific edits.

## Helper script behavior

`scripts/scaffold_behavior.py` will:

- find likely behaviors directories
- choose an `index.js`
- infer local formatting and export style
- create `<behaviorName>.js`
- append the export to `index.js`

## Default scaffold

The generated file is intentionally minimal:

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

Replace `showAlert` with the requested behavior name and then add the real behavior logic.
