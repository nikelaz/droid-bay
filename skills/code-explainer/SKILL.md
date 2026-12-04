---
name: code-explainer
description: Explain a codebase, subsystem or piece of code in a plain-language HTML report with architecture diagrams, components and walkthroughs. Use when the user wants to understand code they did not write, is new to a codebase, or asks how something works.
---

# Code Explainer

Explain a codebase, subsystem or piece of code in an HTML report.

## Workflow

1. Ask what to explain (a repository path, a directory, a file, or a named subsystem such as "the login flow"). Save the report to the folder the user specifies, or to `~/Downloads` by default.
2. Survey first: the directory layout, README and docs, manifests and dependency files, entry points, build and run scripts, and recent `git log`. For a subsystem, find its entry points and follow the calls outward.
3. Read the actual code for each main component before describing it. Never describe a component from its name or file path alone.
4. Identify the main components, how they communicate, where data and state live, and the most important flow from start to finish.
5. Draw the diagrams, then write the report and tell the user where it is.

Read code only. Do not modify the codebase, install anything or run the code unless the user asks.

## Accuracy

* Cite `file:line` for every claim about the code.
* Mark anything you inferred without confirming it in the code as inferred.
* Say what you did not read. For a large codebase, say which parts the report covers and which it skips.
* Do not invent components, flows or purposes that the code does not show.

## Audience

Assume the reader is new to this code and is not an expert in its languages, frameworks or domain. Explain every component, pattern and technical term in plain language, with an everyday analogy where it helps, and define domain terms in the glossary.

## Diagrams

Draw diagrams as inline SVG using the classes defined in `assets/template.html`. Do not use external diagram tools, scripts or images.

* Always include an architecture diagram of the main components and how they connect. Add a flow diagram of the key flow when it helps.
* Keep each diagram to about 12 boxes or fewer. Split a bigger system into several diagrams.
* Use `box` for parts of this code, `box external` for external systems, and `store` ellipses for data stores.
* Lay boxes out on a simple grid, left to right or top to bottom, and keep arrows from crossing boxes. Label arrows that need explaining.
* Explain every diagram in a short paragraph below it.

## Report

Use `assets/template.html` (in this skill's directory) as the template. Copy it and replace only the sample content; do not change the CSS, fonts, colors, or structure. Omit a section if it does not apply.

* Summary: what the code is and does, how it is built at a high level, and what to understand first.
* At a glance: languages, frameworks, data stores, how to build and run, and size.
* Architecture: the diagram and its explanation.
* Main components: for each, what it does, key files with `file:line`, and what it talks to.
* How it works: a step-by-step walkthrough of the key flow, with `file:line` for each step.
* Data and state: main data structures, tables and where state lives.
* Conventions and patterns: how the code is organized and the patterns a newcomer should recognize.
* Things to watch out for: surprising, fragile or easy-to-break parts, with evidence.
* Where to start reading: an ordered list of files.
* Glossary: terms specific to this code or its domain.

Escape all text so the HTML is valid.
