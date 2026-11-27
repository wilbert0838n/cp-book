# Contributing

1. Pick the topic folder under `docs/` (create one if needed).
2. Copy the template below into a new `.md` file.
3. Add the page to `nav` in `mkdocs.yml` and to the topic's `index.md` table.
4. Open a pull request.

## Entry template

```markdown
# Title

## Idea
One-line takeaway.

## Statement
Precise claim. Use \( inline \) and \[ display \] math.

## Why it works
Short proof or intuition.

## Implementation
Code block.

## Problems
- Links to problems where this shows up.
```

## Preview locally

```bash
pip install mkdocs-material
mkdocs serve
```

Then open http://127.0.0.1:8000.
