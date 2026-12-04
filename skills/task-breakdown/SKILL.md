---
name: task-breakdown
description: Break a feature, ticket or vague request into small, ordered, independently shippable steps and write it up as an HTML plan. Use when the user needs to plan work, estimate it, or turn an idea into tasks.
---

# Task Breakdown

Turn a feature or ticket into an ordered list of small steps, written up as an HTML plan.

## Workflow

1. Ask what to break down. Save the plan to the folder the user specifies, or to `~/Downloads` by default.
2. Read the relevant code to understand what exists, what can be reused and where changes would land.
3. Ask about anything in the requirements that is ambiguous and would change the plan. Do not guess; list what is still unanswered as open questions.
4. Split the work into steps that are each small, independently shippable and verifiable. Order them so something works end-to-end as early as possible, and the riskiest or most uncertain step comes early.
5. For each step, state the outcome, where in the code it is likely to change, how to verify it, and what it depends on.
6. Write the plan and tell the user where it is.

## Rules

* A step is done when its outcome is true and verifiable, not when code is written.
* Size steps relatively as S, M or L. Do not give time estimates.
* Base claims about the existing code on what you read, and cite `file:line` or paths. Mark assumptions as assumptions.
* Keep out-of-scope items explicit so the scope does not grow silently.
* Do not write the code. The plan is the deliverable.

## Report

Use `assets/template.html` (in this skill's directory) as the template. Copy it and replace only the sample content; do not change the CSS, fonts, colors, or structure. Omit a section if it does not apply.

* Summary: what is being built, how it is split, the order that gets something working earliest, the riskiest step and the questions to answer first.
* Assumptions and open questions.
* Steps: an overview table with number, step, size and dependencies, then a card for each step with its outcome, where it changes and how to verify it.
* Risks, with the step each one affects and a mitigation.
* Out of scope.

Escape all text so the HTML is valid.
