---
name: api-load-testing
description: Synthetically load test a REST API endpoint and produce an HTML report. Use when the user wants to measure an endpoint's latency, throughput, error rate or breaking point.
---

# API Load Testing

Load test a REST API endpoint with k6 and produce an HTML report.

## Workflow

1. Ask which endpoint (method, URL, auth, example payload) to test. Save the report to the folder the user specifies, or to `~/Downloads` by default.
2. Confirm the target before sending any traffic. Only test a local or staging target the user has explicitly named. Never test production. Use synthetic data only; never real user or personal data.
3. Ask for the performance goals (for example p95 latency, error rate, expected requests per second). If there are none, propose reasonable thresholds and get the user's agreement.
4. Write a k6 script with the thresholds built in, and save it next to the report.
5. Run the stages in order: smoke, load, stress. Stop and report if the smoke stage fails.
6. Check for a previous baseline and compare against it if one exists.
7. Write the report and tell the user where it is.

If k6 is not installed, say so and ask whether to install it or use another tool.

## Report

Use `assets/template.html` (in this skill's directory) as the template. Copy it and replace only the sample content; do not change the CSS, fonts, colors, or structure.

* Summary: whether the thresholds were met, the headline numbers, where it started to degrade, and the comparison with the baseline.
* Test setup: stages, load levels, durations, data and environment.
* Results: requests per second, p50, p95, p99 and error rate per stage.
* Thresholds: target, actual and pass or fail for each.
* Observations: what the data shows, with numbers.
* Recommendations: what to investigate next. Point to the `api-profiling` skill for finding the cause.

State only what the measurements support. Do not guess at causes. Escape all text so the HTML is valid.
