---
name: academic-research
description: Research a topic using only academic sources and produce an annotated bibliography as an HTML file with a summary of the findings on top. Use when the user wants scholarly sources gathered and explained for a topic.
---

# Academic Research

Research a topic using only academic sources and produce an annotated bibliography in HTML.

## Workflow

1. If you have no web search or page fetching tool, tell the user and stop. Never write a bibliography from memory.
2. Get the topic and focus from the user if they are not clear.
3. Save the bibliography to the directory the user specifies, or to `~/Downloads` by default; choose a descriptive file name if none is given. If a file already exists at that path, ask before overwriting it.
4. Search academic sources only, with differently worded queries, and read at least the abstract of each source you intend to cite.
5. Select relevant academic sources: peer-reviewed papers, preprints (label them as such), theses and scholarly books. Do not use blogs, news, forums, Wikipedia or general web pages.
6. Write the HTML file to the chosen path and tell the user where it is.

## Source rules

* Every source must be real. Fetch each URL or DOI and confirm it loads and matches the title, author and date you cite. Drop any source that fails.
* Take title, authors, year and venue from the page, the DOI record or Crossref, never from memory.
* Drop sources that do not actually discuss the topic.
* If you could only read part of a source (paywall, abstract only), say so in its annotation.

## Output

Use `assets/template.html` (in this skill's directory) as the template for every bibliography. Copy it and replace only the sample content; do not change the CSS, fonts, colors, or structure.

* Page title, `<h1>` and `<title>`: the research topic.
* Meta line: number of sources and today's date.
* Summary: at the top, what the research found overall. Claim only what the listed sources support, note where they disagree, and note where the evidence is thin. One `<p>` per paragraph.
* Sources: one `<li class="source">` per source, ordered by relevance to the topic. Title links to the DOI or URL; the byline holds authors, year and venue; the annotation explains what the source contains that is relevant to the topic, its key claims, and why it was selected, keeping what the source says separate from your judgment of it.
* If you could only read part of a source, add `<span class="note">` with a short explanation, as in the template. Omit it otherwise.

Escape all text properly so the HTML is valid.
