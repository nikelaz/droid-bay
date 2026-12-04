---
name: js-coding-style
description: JavaScript (and TypeScript) programming style and architecture rules. Use whenever writing, modifying, reviewing, or designing JS/TS code.
---

# JavaScript Coding Style

- Use `const` by default; use `let` only for variables that are reassigned. Never use `var`.
- Prefer `async`/`await` over raw Promise chains and callbacks.
- Run independent async operations in parallel (`Promise.all`); keep dependent operations sequential.
- Handle errors explicitly; do not silently swallow rejected promises or thrown errors.
- Validate data at boundaries (user input, network, `JSON.parse`); trust types for internal code paths.
- Avoid mutating arguments you do not own; prefer returning new values.
- Keep modules focused; export a small, clear surface.
