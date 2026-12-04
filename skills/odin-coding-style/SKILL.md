---
name: odin-coding-style
description: Odin programming style rules. Use when working with Odin code.
---

# Odin Coding Style

* Use `snake_case` for procedures and variables, `PascalCase` for types (structs, enums, unions), and `SCREAMING_SNAKE_CASE` for constants.
* Use `context.allocator` and `context.temp_allocator`; do not hard-code allocators.
* Pass an allocator parameter to procedures that return allocated results to the caller.
* Use `context.temp_allocator` for short-lived allocations and `free_all` it at a clear boundary.
* Prefer arenas when allocations naturally share a lifetime.
* Pair every `make`/`new` with `delete`/`free`, using `defer` right after the allocation.
* Handle errors with a `Result` enum where `Ok = 0` and every other value is an error. Procedures that can fail return a `Result`; return payloads as additional return values.
* Provide a `result_to_string` and `result_to_cstring` procedures that turns each `Result` value into a message, and use it when reporting errors.
* Prefer `core:` and `vendor:` packages over third-party code.
