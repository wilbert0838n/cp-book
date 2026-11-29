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


# ---------- Social preview cards (Open Graph) ----------
# Each page gets a 1200x630 card in the design-system style, written to
# site/assets/social/, and <meta property="og:*"> tags via overrides/main.html.

FONTS = os.path.join(os.path.dirname(__file__), "fonts")
CARD = {
    "surface": "#ffffff", "subtle": "#f6f7f9", "border": "#e3e6eb", "border_strong": "#c9ced7",
    "ink": "#0b0d12", "text_muted": "#5b6371", "text_faint": "#656d7b",
}
_cards = []


def _card_path(page):
    url = page.url.strip("/")
    return f"assets/social/{url or 'home'}.png"


def on_page_context(context, page, config, nav):
    meta = page.meta
    path = _card_path(page)
    meta["og_image"] = path
    if meta.get("summary") and not meta.get("description"):
        meta["description"] = meta["summary"]

    entry = _book["by_src"].get(page.file.src_uri)
    chapter = _chapter_for(page)
    card = {"path": path, "title": meta.get("title") or page.title or config["site_name"]}
    if page.is_homepage:
        n = sum(len(c["entries"]) for c in _book["chapters"])
        card.update(kind="home", lead=config["site_description"],
                    stats=[f"{n} entries", f"{len(_book['chapters'])} chapters", "C++17"])
    elif entry:
        card.update(kind="entry", crumb=entry["chapter"]["name"], lead=meta.get("summary", ""),
                    statement=meta.get("statement", ""), code=meta.get("statement_code", ""),
                    level=str(meta.get("difficulty", "Easy")), minutes=entry["minutes"])
    elif chapter:
        n = len(chapter["entries"])
        card.update(kind="chapter", crumb="Chapter " + chapter["no"].lstrip("0"),
                    lead=(chapter["meta"].get("summary", "") + "."),
                    stats=[f"{n} {'entry' if n == 1 else 'entries'}", f"{sum(e['minutes'] for e in chapter['entries'])} min total"])
    else:
        card.update(kind="page", lead=meta.get("description", config["site_description"]))
    _cards.append(card)
    return context


def _tex_for_mathtext(s):
    s = re.sub(r"\\text\{([^}]*)\}", lambda m: r"\mathrm{" + m.group(1).replace(" ", r"\ ") + "}", s)
    s = re.sub(r"\\le(?![a-zA-Z])", r"\\leq", s)
    s = re.sub(r"\\ge(?![a-zA-Z])", r"\\geq", s)
    return s


def _render_math(tex, size_px, color):
    """Typeset TeX with matplotlib mathtext (Computer Modern), return an RGBA image or None."""
    try:
        import io
        import matplotlib
        matplotlib.use("Agg")
        matplotlib.rcParams["mathtext.fontset"] = "cm"
        from matplotlib import mathtext
        from matplotlib.font_manager import FontProperties
        from PIL import Image
        buf = io.BytesIO()
        mathtext.math_to_image("$" + _tex_for_mathtext(tex) + "$", buf, prop=FontProperties(size=size_px),
                               dpi=72, format="png", color=color)
        buf.seek(0)
        return Image.open(buf).convert("RGBA")
    except Exception as exc:  # a statement that mathtext cannot parse just leaves the card without it
        print(f"WARNING -  social card: could not typeset {tex!r}: {exc}")
        return None


def _draw_card(card, out_path, site_host):
    from PIL import Image, ImageDraw, ImageFont

    S = 2  # draw at 2x, then downsample for clean antialiasing
    W, H = 1200 * S, 630 * S
    img = Image.new("RGB", (W, H), CARD["surface"])
    d = ImageDraw.Draw(img)

    def font(name, size):
        return ImageFont.truetype(os.path.join(FONTS, name), size * S)

    semibold = lambda s: font("Geist-SemiBold.ttf", s)
    medium = lambda s: font("Geist-Medium.ttf", s)
    regular = lambda s: font("Geist-Regular.ttf", s)
    mono = lambda s: font("GeistMono-Regular.ttf", s)

    pad = 80 * S
    maxw = W - 2 * pad

    def wrap(text, f, width):
        words, lines, cur = text.split(), [], ""
        for w in words:
            t = (cur + " " + w).strip()
            if d.textlength(t, font=f) <= width or not cur:
                cur = t
            else:
                lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        return lines

    # Top row: wordmark and crumb
    y = 72 * S
    big = card["kind"] == "home"
    if not big:
        d.text((pad, y), "CP Book", font=semibold(28), fill=CARD["ink"])
    if card.get("crumb"):
        x = pad + d.textlength("CP Book", font=semibold(28)) + 18 * S
        d.text((x, y), "/", font=regular(28), fill=CARD["border_strong"])
        x += d.textlength("/", font=regular(28)) + 18 * S
        d.text((x, y), card["crumb"], font=regular(28), fill=CARD["text_muted"])

    # Title, sized down until it fits in two lines
    size = 150 if big else 84
    while True:
        tf = semibold(size)
        lines = wrap(card["title"], tf, maxw)
        if len(lines) <= (1 if big else 2) or size <= 52:
            break
        size -= 4
    y = (92 if big else 168) * S
    line_h = int(size * (1.0 if big else 1.06) * S)
    for ln in lines:
        d.text((pad - (6 * S if big else 0), y), ln, font=tf, fill=CARD["ink"])
        y += line_h
    y += 30 * S

    # Lead
    lf = regular(36 if not big else 32)
    for ln in wrap(card.get("lead", ""), lf, maxw if not big else int(maxw * 0.86))[: (3 if big else 2)]:
        d.text((pad, y), ln, font=lf, fill=CARD["text_muted"])
        y += (46 if big else 50) * S
    y += 30 * S

    # Statement: typeset math, or inline code
    if card.get("statement"):
        m = _render_math(card["statement"], 44 * S, CARD["ink"])
        if m is not None:
            if m.width > maxw:
                r = maxw / m.width
                m = m.resize((int(m.width * r), int(m.height * r)), Image.LANCZOS)
            img.paste(m, (pad, y), m)
    elif card.get("code"):
        cf = mono(36)
        tw = d.textlength(card["code"], font=cf)
        d.rounded_rectangle((pad, y, pad + tw + 32 * S, y + 64 * S), radius=8 * S,
                            fill=CARD["subtle"], outline=CARD["border"], width=S)
        d.text((pad + 16 * S, y + 12 * S), card["code"], font=cf, fill=CARD["ink"])

    # Bottom row
    by = H - 112 * S
    d.line((pad, by - 28 * S, W - pad, by - 28 * S), fill=CARD["border"], width=S)
    x = pad
    if card["kind"] == "entry":
        level = card["level"]
        n = LEVELS.get(level, 1)
        bf = medium(24)
        tw = d.textlength(level, font=bf)
        bw, bh = 16 * S + 3 * 6 * S + 10 * S + tw + 20 * S, 46 * S
        d.rounded_rectangle((x, by, x + bw, by + bh), radius=bh // 2, outline=CARD["border"], width=2 * S,
                            fill=CARD["surface"])
        bx = x + 16 * S
        for i, hgt in enumerate((10, 16, 22)):
            d.rounded_rectangle((bx, by + bh // 2 + 11 * S - hgt * S, bx + 5 * S, by + bh // 2 + 11 * S),
                                radius=2 * S, fill=CARD["ink"] if i < n else CARD["border_strong"])
            bx += 9 * S
        d.text((bx + 8 * S, by + 9 * S), level, font=bf, fill=CARD["ink"])
        x += bw + 24 * S
        d.text((x, by + 9 * S), f"{card['minutes']} min read", font=regular(24), fill=CARD["text_muted"])
    elif card.get("stats"):
        sf = regular(24)
        for i, s in enumerate(card["stats"]):
            if i:
                d.ellipse((x, by + 21 * S, x + 6 * S, by + 27 * S), fill=CARD["border_strong"])
                x += 24 * S
            d.text((x, by + 9 * S), s, font=sf, fill=CARD["text_muted"])
            x += d.textlength(s, font=sf) + 24 * S
    hf = mono(22)
    d.text((W - pad - d.textlength(site_host, font=hf), by + 11 * S), site_host, font=hf, fill=CARD["text_faint"])

    img = img.resize((1200, 630), Image.LANCZOS)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    img.save(out_path, optimize=True)


def on_post_build(config):
    host = re.sub(r"^https?://", "", config.get("site_url") or "").rstrip("/")
    for card in _cards:
        _draw_card(card, os.path.join(config["site_dir"], card["path"]), host)
    _cards.clear()
