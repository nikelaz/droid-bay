---
name: general-research
description: Research a topic across the web and produce an annotated bibliography as an HTML file with a summary of the findings on top. Use when the user wants sources gathered and explained for a topic.
---

# General Research

Research a topic and produce an annotated bibliography in HTML.

## Workflow

1. Ask the user where to save the bibliography (directory and file name) if they have not said. Do not proceed until you have a path.
2. Clarify the topic and focus if they are ambiguous. Ask at most a couple of short questions.
3. Search the web with several differently worded queries. Open the promising pages and read them; do not annotate a source from its title or snippet alone.
4. Select 6-12 sources unless the topic genuinely supports fewer. Prefer authoritative, primary and recent sources, and mix source types: official documentation, reputable articles, books, reports, talks, forums and blogs where they add real insight.
5. Write the HTML file to the chosen path and tell the user where it is.

## Source rules

* Every source must be real and verified by reading it. Never invent sources, authors, dates or URLs.
* Include a working URL, and author and date when available.
* Drop sources that do not actually discuss the topic.

## Output

A single self-contained HTML file (inline CSS, no external assets, readable without JavaScript) with:

1. **Title** - the research topic.
2. **Summary** - at the top, a few paragraphs on what the research found overall: main findings, points of agreement and disagreement, gaps, and which sources matter most.
3. **Annotated bibliography** - one entry per source, each with:
   * Title as a link to the URL
   * Authors, publisher or site, and date
   * Source type
   * Annotation of 2-4 sentences on what the source contains that is relevant to the topic, its key claims, and why it was selected

Escape all text properly so the HTML is valid.
