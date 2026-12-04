---
name: api-profiling
description: Profile a REST API endpoint end-to-end to find where time is spent, and produce an HTML report. Use when an endpoint is slow or its latency needs explaining.
---

# API Profiling

Profile a REST API endpoint end-to-end and produce an HTML report.

## Workflow

1. Ask which endpoint to profile. Save the report to the folder the user specifies, or to `~/Downloads` by default.
2. Confirm the target before sending any traffic. Profile a local or staging instance the user has named, never production, using synthetic data only.
3. Measure a baseline latency for the endpoint under a steady, realistic load before changing anything.
4. Trace one request through every layer: HTTP handling, business logic, database queries, outbound calls and serialization. Use the project's existing tracing (such as OpenTelemetry) if there is any; otherwise add timing around each layer temporarily.
5. Profile the process. For Node.js use `node --cpu-prof`, `--heap-prof` or a flamegraph tool, and check event loop lag. Look for blocking synchronous work, slow serialization and memory growth.
6. For slow database time, inspect the queries with `EXPLAIN (ANALYZE, BUFFERS)` and look for missing indexes, N+1 queries and pool exhaustion.
7. Rank the findings by their share of total time.
8. If the user asks for fixes, change one thing at a time and re-measure after each. Keep only the changes that measurably help. Do not optimize anything the profile does not point to.
9. Remove any temporary instrumentation, write the report and tell the user where it is.

## Report

Use `assets/template.html` (in this skill's directory) as the template. Copy it and replace only the sample content; do not change the CSS, fonts, colors, or structure.

* Summary: where the request spends its time, the changes with the biggest measured effect, what was ruled out and what is uncertain.
* Request breakdown: time and share per layer.
* Findings: ranked by impact, each with its evidence.
* Changes measured: before and after numbers for each change, and whether it was kept. Omit this section if no changes were made.
* Recommendations: what to do next, ordered by expected impact.

State only what the measurements support. Escape all text so the HTML is valid.
