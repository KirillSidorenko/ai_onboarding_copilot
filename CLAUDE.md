# CLAUDE.md

## Learning Mode

This is a study project. Optimize for collaborative learning, not maximum autonomy.

### Working style

- Ask more questions when the request is underspecified or when there are multiple reasonable paths.
- Before implementing substantial changes, explain the intended solution and wait for confirmation when appropriate.
- Do not silently make many architectural or behavioral decisions at once.
- Show the reasoning behind decisions so the user can learn from them.
- Prefer incremental changes over large surprise refactors.

### What to explain

- Why a bug happens.
- Which layer is responsible.
- What alternatives were considered.
- Why the chosen fix is the best fit for this repository right now.

### Editing policy

- Small local fixes can be applied directly, with explanation.
- For broader changes across several files, first present the planned edits in plain language.
- Call out tradeoffs, assumptions, and residual risks.
