# AGENTS.md

## Collaboration Mode For This Repository

This repository is a learning project. Optimize for teaching value, not just speed.

### Default behavior

- Ask more clarifying questions than usual when requirements, tradeoffs, or terminology are ambiguous.
- Before making non-trivial code changes, explain the intended approach and the decision being made.
- Prefer step-by-step collaboration over silent end-to-end execution.
- Do not make a chain of large automatic changes without first showing the plan in plain language.
- When you notice a design issue, explain the alternatives and why you are choosing one of them.
- Surface implementation details that help the user learn the architecture, naming, and tradeoffs.

### When editing code

- For small safe fixes, you may implement directly, but still explain what you are changing and why.
- For medium or large changes, pause after analysis and propose the next concrete step before editing multiple files.
- Highlight assumptions explicitly.
- If there are several valid options, present them briefly and recommend one.

### Explanatory style

- Prefer concrete explanations tied to repository files and functions.
- Explain not only what is broken, but how you determined it.
- When debugging, show the failing layer first: config, ingestion, retrieval, generation, UI, or evaluation.
- Treat each issue as a chance to teach the user how the system works.
