---
name: git-commits
description: Commit message format and conventions. Use whenever writing a git commit message or committing changes.
---

# Git Commits

* First check how the repository writes commit messages (`git log`), and follow its existing format and convention. This overrides everything below.
* If the repository has no clear convention, use the format `type: description`.
* Write the whole message in lowercase, except for proper nouns, acronyms and identifiers that are cased by nature.
* Use a conventional type prefix: `feat`, `fix`, `chore`, `docs`, `refactor`, `test`, `perf`, `build`, `ci`.
* Write the description in the imperative mood, without a trailing period.
* Describe what the change does and why it matters, not which files were touched.
* Keep each commit to one logical change.
