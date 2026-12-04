---
name: postgres-query-analysis
description: Analyze a PostgreSQL query found in the codebase, explain its execution plan and propose improvements. Use when the user asks why a query is slow, whether it is indexed, or wants a query analyzed.
---

# Postgres Query Analysis

Find a query in the codebase, analyze how PostgreSQL executes it, and report what is slow and why.

## Workflow

1. Locate the query the user names. If it is built by an ORM or query builder, work out the actual SQL that is sent. Note how it is called: once per request, in a loop, or in a batch.
2. Read the schema for the tables involved from the migrations or schema definition.
3. Ask for a database connection, such as a `DATABASE_URL` in the environment. Do not read credentials from `.env` files yourself. Only use a local or staging database the user has named, never production, and never real user or personal data.
4. Choose realistic parameters and data volume. Ask the user if you cannot tell what is representative.
5. Run `EXPLAIN (ANALYZE, BUFFERS)` on the query.
6. Analyze the plan for:
   * sequential scans on large tables
   * missing or unused indexes
   * row estimates far from actual rows
   * sorts or hashes spilling to disk
   * N+1 patterns in the calling code
   * lock waits and connection pool exhaustion
7. If `pg_stat_statements` is available, check how often the query runs and its total time.
8. If the user asks for fixes, change one thing at a time (an index, a rewrite) and re-run the plan to compare. Keep only changes that measurably help. Do not apply any schema change to a database without asking.
9. Write the report and tell the user where it is.

## Safety

* `EXPLAIN ANALYZE` executes the query. For `INSERT`, `UPDATE`, `DELETE` or anything that writes, run it inside a transaction and roll it back, or use plain `EXPLAIN` without `ANALYZE`. When in doubt, do not execute.
* Never run a query against a database the user has not named.

## Without a database

If no database is available, read the SQL and schema and suggest likely problems. Label every one of them clearly as unmeasured.

## Report

For a quick question such as whether a query is indexed, answer inline. For a full analysis, save the report to the folder the user specifies (default `~/Downloads`), then use `assets/template.html` (in this skill's directory) as the template. Copy it and replace only the sample content; do not change the CSS, fonts, colors, or structure.

* Summary: what the query does, how long it takes, and the main problem in plain language.
* Assume the reader is not a PostgreSQL expert. Explain every plan step, finding and technical term in plain language, with an everyday analogy where it helps.
* Query: the SQL, where it lives as `file:line`, and the parameters and data volume used.
* Plan breakdown: for each plan node, its name, a one-sentence plain-language explanation of what it does, time, estimated and actual rows, and share.
* Findings: ranked by impact, each with its evidence from the plan and an "In plain terms" paragraph explaining why it matters and what would fix it.
* Glossary: a short table defining every PostgreSQL term used in the report.
* Changes measured: before and after for each change tried, and whether it was kept. Omit this section if no changes were made.
* Recommendations: ordered by expected impact, including changes in the calling code.

State only what the measurements support. Escape all text so the HTML is valid.
