"""CP Book hook.

Entry pages (front matter with `difficulty`) get the design-system article head:
chapter breadcrumb, title, lead, meta line (difficulty badge, reading time,
updated date) and a Prerequisites callout.

Index pages can use placeholders that are filled from the nav and each
entry's front matter, so counts and lists never go stale:

    <!-- cp:stats -->     entries / chapters / C++17 line
    <!-- cp:recent -->    Recently added panel (latest entries by statement)
    <!-- cp:chapters -->  ruled chapter rows
    <!-- cp:entries -->   entry rows for the current chapter
    <!-- cp:chapter-meta --> "3 entries, 13 min total"
"""
import datetime
import html
import os
import re

import yaml

LEVELS = {"Easy": 1, "Medium": 2, "Hard": 3}
BOOK_ICON = (
    '<svg class="i" width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2.5 3.5c1.6-.9 3.6-.9 5.5.3 '
    '1.9-1.2 3.9-1.2 5.5-.3v9c-1.6-.9-3.6-.9-5.5.3-1.9-1.2-3.9-1.2-5.5-.3z"/><path d="M8 3.8v9.3"/></svg>'
)
ARROW = (
    '<svg class="i" width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 3.5 10.5 8 6 12.5"/></svg>'
)

_book = {}


# ---------- helpers ----------
def _read(path):
    text = open(path, encoding="utf-8").read()
    meta, body = {}, text
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, flags=re.S)
    if m:
        meta = yaml.safe_load(m.group(1)) or {}
        body = m.group(2)
    return meta, body


def _minutes(body):
    prose = re.sub(r"```.*?```", "", body, flags=re.S)
    return max(1, round(len(re.findall(r"\w+", prose)) / 200))


def _url(src):
    src = src[:-3]
    if src.endswith("index"):
        src = src[: -len("index")]
    else:
        src += "/"
    return src


def _rel(target, page):
    base = page.url or "."
    r = os.path.relpath(target or ".", base)
    return "./" if r == "." else r + "/"


def _date(d):
    if isinstance(d, str):
        d = datetime.date.fromisoformat(d)
    return f"{d.day} {d.strftime('%b %Y')}"


def badge(level):
    n = LEVELS.get(str(level), 1)
    return (
        f'<span class="cp-badge" data-level="{n}">'
        '<span class="cp-bars" aria-hidden="true"><i></i><i></i><i></i></span>'
        f"{html.escape(str(level))}</span>"
    )


def _statement(e):
    if e["meta"].get("statement"):
        return f'<span class="arithmatex">\\({e["meta"]["statement"]}\\)</span>'
    if e["meta"].get("statement_code"):
        return f'<code>{html.escape(e["meta"]["statement_code"])}</code>'
    return html.escape(e["meta"].get("summary", ""))


# ---------- build the book index from the nav ----------
def on_config(config):
    docs = config["docs_dir"]
    chapters = []
    for item in config["nav"]:
        if not isinstance(item, dict):
            continue
        (name, value), = item.items()
        if not isinstance(value, list):
            continue
        index_src, entries = None, []
        for sub in value:
            if isinstance(sub, str):
                index_src = sub
            else:
                (_, src), = sub.items()
                meta, body = _read(os.path.join(docs, src))
                entries.append({"src": src, "url": _url(src), "meta": meta, "minutes": _minutes(body)})
        cmeta, _ = _read(os.path.join(docs, index_src)) if index_src else ({}, "")
        chapters.append(
            {"name": name, "src": index_src, "url": _url(index_src) if index_src else "", "meta": cmeta, "entries": entries}
        )
    for i, c in enumerate(chapters, 1):
        c["no"] = f"{i:02d}"
        for e in c["entries"]:
            e["chapter"] = c
    _book["chapters"] = chapters
    _book["by_src"] = {e["src"]: e for c in chapters for e in c["entries"]}
    return config


# ---------- placeholders ----------
def _stats():
    n_entries = sum(len(c["entries"]) for c in _book["chapters"])
    n_ch = len(_book["chapters"])
    return (
        '<ul class="cp-stats">'
        f'<li><b>{n_entries}</b>{"entry" if n_entries == 1 else "entries"}</li><li class="dot" aria-hidden="true"></li>'
        f'<li><b>{n_ch}</b>{"chapter" if n_ch == 1 else "chapters"}</li><li class="dot" aria-hidden="true"></li>'
        "<li><b>C++17</b>all code</li></ul>"
    )


def _recent(page, limit=3):
    entries = [e for c in _book["chapters"] for e in c["entries"]]
    order = {id(e): i for i, e in enumerate(entries)}
    entries.sort(key=lambda e: (str(e["meta"].get("added", "")), order[id(e)]), reverse=True)
    rows = []
    for e in entries[:limit]:
        rows.append(
            f'<a class="cp-stmt" href="{_rel(e["url"], page)}">'
            f'<span class="m">{_statement(e)}</span>'
            f'<span class="t"><b>{html.escape(e["meta"]["title"])}</b><span>{html.escape(e["chapter"]["name"])}</span></span></a>'
        )
    return (
        '<div class="cp-panel"><header><b>Recently added</b></header>' + "".join(rows) + "</div>"
    )


def _chapters(page):
    rows = []
    for c in _book["chapters"]:
        n = len(c["entries"])
        rows.append(
            f'<li><a class="cp-chapter" href="{_rel(c["url"], page)}">'
            f'<span class="no">{c["no"]}</span>'
            f'<span class="name">{html.escape(c["name"])}</span>'
            f'<span class="desc">{html.escape(c["meta"].get("summary", ""))}</span>'
            f'<span class="count">{n} {"entry" if n == 1 else "entries"}</span>'
            f'<span class="go">{ARROW}</span></a></li>'
        )
    return '<ul class="cp-chapters">' + "".join(rows) + "</ul>"


def _chapter_for(page):
    for c in _book["chapters"]:
        if c["src"] == page.file.src_uri:
            return c
    return None


def _entries(page):
    c = _chapter_for(page)
    if not c:
        return ""
    rows = []
    for e in c["entries"]:
        lead = e["meta"].get("summary", "").rstrip(".")
        rows.append(
            f'<li><a class="cp-entry" href="{_rel(e["url"], page)}">'
            f'<span class="name">{html.escape(e["meta"]["title"])}</span>'
            f'<span class="sum">{html.escape(lead)}: {_statement(e)}</span>'
            f'<span class="side">{badge(e["meta"].get("difficulty", "Easy"))}<span>{e["minutes"]} min read</span></span></a></li>'
        )
    return '<ul class="cp-entries">' + "".join(rows) + "</ul>"


def _chapter_meta(page):
    c = _chapter_for(page)
    if not c:
        return ""
    n = len(c["entries"])
    total = sum(e["minutes"] for e in c["entries"])
    return (
        f'<p class="cp-meta"><span>{n} {"entry" if n == 1 else "entries"}</span>'
        f'<span class="dot" aria-hidden="true"></span><span>{total} min total</span></p>'
    )


# ---------- per page ----------
def on_page_markdown(markdown, page, config, files):
    markdown = (
        markdown.replace("<!-- cp:stats -->", _stats())
        .replace("<!-- cp:recent -->", _recent(page))
        .replace("<!-- cp:chapters -->", _chapters(page))
        .replace("<!-- cp:entries -->", _entries(page))
        .replace("<!-- cp:chapter-meta -->", _chapter_meta(page))
    )

    meta = page.meta
    if "difficulty" not in meta:
        return markdown

    entry = _book["by_src"].get(page.file.src_uri)
    chapter = entry["chapter"] if entry else None
    minutes = entry["minutes"] if entry else _minutes(markdown)

    head = []
    if chapter:
        head.append(
            f'<p class="cp-crumbs"><a href="{_rel(chapter["url"], page)}">{html.escape(chapter["name"])}</a></p>\n'
        )
    after = []
    if meta.get("summary"):
        after.append(f'<p class="cp-lead">{html.escape(meta["summary"])}</p>')
    parts = [badge(meta["difficulty"]), f"<span>{minutes} min read</span>"]
    if meta.get("updated"):
        d = meta["updated"]
        iso = d if isinstance(d, str) else d.isoformat()
        parts.append(f'<span>Updated <time datetime="{iso}">{_date(d)}</time></span>')
    after.append('<p class="cp-meta">' + '<span class="dot" aria-hidden="true"></span>'.join(parts) + "</p>")

    prereqs = meta.get("prerequisites") or []
    if prereqs:
        links = []
        for p in prereqs:
            src = os.path.normpath(os.path.join(os.path.dirname(page.file.src_uri), p["page"])).replace(os.sep, "/")
            target = _book["by_src"].get(src)
            title = target["meta"]["title"] if target else p["page"]
            url = target["url"] if target else _url(src)
            why = f' <span class="why">{html.escape(p.get("why", ""))}</span>' if p.get("why") else ""
            links.append(f'<a href="{_rel(url, page)}">{html.escape(title)}</a>{why}')
        after.append(
            f'<div class="cp-callout">{BOOK_ICON}<div><b>Prerequisites</b>' + "<br>".join(links) + "</div></div>"
        )

    return re.sub(
        r"^(# .+)$",
        lambda m: "".join(head) + m.group(1) + "\n\n" + "\n".join(after) + "\n",
        markdown,
        count=1,
        flags=re.M,
    )
