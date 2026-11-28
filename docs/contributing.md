---
title: Contributing
---

# Contributing

<p class="cp-lead">Add an entry in three steps.</p>

1. Create a Markdown file in the chapter's folder under `docs/`.
2. Add it to `nav` in `mkdocs.yml`. The chapter page, home page counts and Recently added list update by themselves.
3. Open a pull request.

## Entry template

```markdown
---
title: "Result Name"
summary: "One plain sentence."
statement: '\gcd(a, b + ka) = \gcd(a, b)'   # LaTeX, shown on the home and chapter pages
difficulty: Easy                             # Easy, Medium or Hard
added: 2026-11-29
updated: 2026-11-29
prerequisites:                               # optional
  - page: other-entry.md
    why: "what the reader needs it for."
---

# Result Name

## Idea
The result, stated first.

## The intuition
A small worked example.

## Implementation
A fenced cpp block with a title, e.g. title="name.cpp".

## Problems
| Source | Problem |
|---|---|
| Codeforces | [2284 C2](https://codeforces.com/contest/2284/problem/C2) |
```

## Preview locally

```bash
pip install mkdocs-material
mkdocs serve
```

Then open http://127.0.0.1:8000.
