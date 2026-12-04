---
name: design-doc
description: Write a design document or architecture decision record that compares options and recommends one. Use when the user needs to decide how to build something, choose between approaches, or record why a decision was made.
---

# Design Doc

Write a design document as an HTML report that compares real options and recommends one.

## Workflow

1. Ask what the decision or design is about. Save the document to the folder the user specifies, or to `~/Downloads` by default.
2. Read the relevant code, docs and configuration first, so the document is grounded in the actual system. Skip this if there is no existing system.
3. Ask the user about the goals, constraints and non-goals that you cannot find yourself. Do not guess requirements.
4. Identify at least two realistic options, including doing nothing or keeping the current approach when that is viable. Do not include options you would not seriously consider.
5. Compare the options against the goals and constraints, recommend one, and say why the others lose.
6. Write the document and tell the user where it is.

## Rules

* Base claims about the existing system on code you read, and cite `file:line`. Mark anything you inferred as inferred.
* Do not present facts about libraries, services or benchmarks that you have not verified. Say when something needs checking.
* Keep unresolved questions in Open Questions instead of hiding them in the design.
* Write for a reader who does not know this system, in plain language, and define terms in the glossary.

## Report

Use `assets/template.html` (in this skill's directory) as the template. Copy it and replace only the sample content; do not change the CSS, fonts, colors, or structure. Omit a section if it does not apply.

* Summary: the problem, the recommendation and the main reason, plus the biggest risk and what is undecided.
* Context and problem: the situation, what is wrong or missing, and why it matters now.
* Goals and non-goals, and constraints.
* Options considered: each with a plain description, pros and cons, and a comparison table.
* Recommendation: why this option wins against the goals and constraints.
* Design: how the recommended option works and what changes in the existing system.
* Risks and mitigations.
* Open questions.
* Glossary.

Escape all text so the HTML is valid.
