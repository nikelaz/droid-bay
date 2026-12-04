---
name: academic-research
description: Research a topic using only academic sources and produce an annotated bibliography as an HTML file with a summary of the findings on top. Use when the user wants scholarly sources gathered and explained for a topic.
---

# Academic Research

Research a topic using only academic sources and produce an annotated bibliography in HTML.

## Workflow

1. Ask the user where to save the bibliography (directory and file name) if they have not said. Do not proceed until you have a path.
2. Clarify the topic and focus if they are ambiguous. Ask at most a couple of short questions.
3. Search academic sources only: Google Scholar, Semantic Scholar, arXiv and other preprint servers, PubMed, JSTOR, DOAJ, publisher sites, university repositories, DBLP and similar. Use several differently worded queries, and follow citations from strong papers. Open each candidate and read at least its abstract; do not annotate from a title alone.
4. Select 6-12 sources unless the topic genuinely supports fewer. Allowed: peer-reviewed papers, conference papers, preprints (label them as such), theses, scholarly books and book chapters, systematic reviews and surveys. Not allowed: blogs, news, forums, Wikipedia, marketing pages, general web articles. Prefer highly cited, recent and survey works, and cover foundational as well as current work.
5. Write the HTML file to the chosen path and tell the user where it is.

## Source rules

* Every source must be real and verified by reading it. Never invent sources, authors, dates or URLs.
* Include authors, year, venue (journal or conference) and DOI or a working URL.
* Drop sources that do not actually discuss the topic.

## Output

A single self-contained HTML file (inline CSS, no external assets, readable without JavaScript) with:

1. **Title** - the research topic.
2. **Summary** - at the top, a few paragraphs on what the research found overall: main findings, points of agreement and disagreement, gaps, and which sources matter most.
3. **Annotated bibliography** - one entry per source, each with:
   * Title as a link to the DOI or URL
   * Authors, year, and venue
   * Source type (journal article, conference paper, preprint, survey, thesis, book)
   * Annotation of 2-4 sentences on what the source contains that is relevant to the topic, its key claims, and why it was selected

Escape all text properly so the HTML is valid.
