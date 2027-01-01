#!/usr/bin/env python3
"""Turn the syllabus Markdown into the course web page.

You don't need to run this yourself: GitHub runs it every time you push.
To preview on your own computer (optional): pip install markdown, then
    python3 build.py
and open _site/index.html in a browser.

How the Markdown becomes the page
  ---                      optional settings block at the very top;
  short title: ...         "short title" is the label at the top left of the bar;
  meets: / room: /         course details shown under the title, with icons
  instructor: / email: /
  office hours:
  new: ...                 optional, one line per item: a "What's new" panel at the
                           top of the page (no "new:" lines = no panel)
  ---
  # Title                  first top-level heading = the page title
  (lines under the title)  the small subtitle under it
  # Section name           every other top-level heading = a section,
                           with its own link in the top bar
  ## Unit II — Truth       inside a section: a unit divider
  ## Wk 5 - Feb 9, 2027    inside a section: a week ("Wk/Week/Exam ... - date");
  **Week title**           the first bold line under it is the week's title
  ## Anything else         an ordinary sub-heading
A section that contains weeks starts with an "at a glance" table of them, with
what is due and a line for today; each week ends with links to the previous and
next week.
  Due: First essay         inside a week: a deadline, shown in the week and in the
  Due Feb 19: First essay  table (add a day if it is not the day of class)
"""
import datetime
import hashlib
import html
import os
import re
import shutil
from pathlib import Path
from urllib.parse import quote, unquote

import markdown

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "Syllabus_v2.md"   # the syllabus file to publish
OUT = HERE / "_site"

UNIT_RE = re.compile(r"^Unit\s+(\S+)\s*[—–-]\s*(.+)$")
WEEK_RE = re.compile(r"^((?:Wk|Week|Exam|Final)\b.*?)\s+[-–—]\s+(.+)$", re.I)


LIST_ITEM = re.compile(r"^\s{0,3}(?:[-*+]|\d+[.)])\s+")


def loosen_lists(text):
    """Allow a list to start right under a line of text (as on GitHub)."""
    out, prev = [], ""
    for line in text.splitlines():
        if LIST_ITEM.match(line) and prev.strip() and not LIST_ITEM.match(prev) and not prev.startswith((" ", "\t")):
            out.append("")
        out.append(line)
        prev = line
    return "\n".join(out)


def md(text):
    return markdown.markdown(loosen_lists(text), extensions=["smarty", "tables", "sane_lists"])


def guide_folders():
    """Every folder here except assignments/ (and hidden or _ folders) holds course guides, whatever its name."""
    return [d for d in sorted(HERE.iterdir())
            if d.is_dir() and d.name != "assignments" and not d.name.startswith((".", "_"))]


def find_file(name):
    """Look for a file by its name alone, anywhere in the folders that are published."""
    for d in guide_folders() + [HERE / "assignments"]:
        for f in sorted(d.rglob(name)):
            if not any(part.startswith((".", "_")) for part in f.relative_to(HERE).parts):
                return f
    return None


def link_to_pages(page, folder=HERE):
    """Make the links to our own files work on the web. `folder` is where the Markdown file is.

    - guide.md becomes guide.html, its web page;
    - if a file was moved, its folder renamed, or the link shortened (Obsidian does
      this), the file is found by its name;
    - a link to a file that is not here (for example, kept off GitHub) becomes plain text.
    """
    def locate(link):
        path = Path(unquote(html.unescape(link)))
        for p in (path, path.with_suffix(".md")) if path.suffix == ".html" else (path,):
            if (folder / p).is_file():
                return folder / p
        for name in (path.name, path.stem + ".md") if path.suffix == ".html" else (path.name,):
            if name and (f := find_file(name)):
                return f
        return None

    def fix(m):
        before, link, rest, after = m.group("before", "link", "rest", "after")
        f = locate(link)
        if f is None:
            print(f"  not here: {link}" + (" (link shown as plain text)" if after is not None else ""))
            return after if after is not None else m.group(0)
        if f.suffix == ".md":
            f = f.with_suffix(".html")
        new = quote(Path(os.path.relpath(f, folder)).as_posix())
        return f'{before}{new}{rest}"' + (f">{after}</a>" if after is not None else "")

    local = r'(?!https?:|mailto:|data:|#|//)(?P<link>[^"#?]+)(?P<rest>[^"]*)"'
    page = re.sub(r'(?P<before><a href=")' + local + r">(?P<after>.*?)</a>", fix, page, flags=re.S)
    return re.sub(r'(?P<before><img [^>]*?src=")' + local + r"(?P<after>(?!))?", fix, page)


def md_guide(text, folder):
    """Markdown for the course guides: like md(), plus formulas ($...$, $$...$$) and code blocks.

    Formulas and code are set aside first, so that Markdown leaves them alone.
    """
    kept = []

    def keep(block):
        kept.append(block)
        return f"KEPT{len(kept) - 1}KEPT"

    def code(m):
        quote = m.group(1)   # "> " when the code is inside a quoted box
        lines = [re.sub(r"^> ?", "", ln) if quote else ln for ln in m.group(2).splitlines()]
        return quote + keep("<pre><code>" + html.escape("\n".join(lines)) + "</code></pre>")

    text = re.sub(r"^((?:> )?)```\w*\n(.*?)^(?:> )?```[ \t]*$", code, text, flags=re.S | re.M)
    text = re.sub(r"\$\$(.+?)\$\$", lambda m: keep("\\[" + html.escape(m.group(1)) + "\\]"), text)
    text = re.sub(r"\$([^$\n]+?)\$", lambda m: keep("\\(" + html.escape(m.group(1)) + "\\)"), text)
    page = md(text)
    page = re.sub(r"<p>KEPT(\d+)KEPT</p>", lambda m: kept[int(m.group(1))], page)
    page = re.sub(r"KEPT(\d+)KEPT", lambda m: kept[int(m.group(1))], page)
    return link_to_pages(page, folder)


def slug(text, used):
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "section"
    base, n = s, 2
    while s in used:
        s, n = f"{base}-{n}", n + 1
    used.add(s)
    return s


def split_on(text, level):
    """Split Markdown into (heading, body) chunks at headings of one level."""
    marker = "#" * level + " "
    chunks, head, buf = [], None, []
    in_code = False
    for line in text.splitlines():
        if line.startswith("```"):
            in_code = not in_code
        if not in_code and line.startswith(marker):
            chunks.append((head, "\n".join(buf)))
            head, buf = line[len(marker):].strip(), []
        else:
            buf.append(line)
    chunks.append((head, "\n".join(buf)))
    return chunks


def short_date(d):
    return re.sub(r",?\s*\d{4}$", "", d)


def label_text(label):
    m = re.match(r"^Wk\s*(\d+)$", label, re.I)
    return f"Week {m.group(1)}" if m else label


LABEL_LINE = re.compile(r"^\*[^*\s][^*]*\*\s*$")
EMPTY_BULLET = re.compile(r"^\s*[-*+]\s*$")


def separate_labels(text):
    """Give each label line (a line that is all *italic*) a paragraph of its own,
    whether or not there is a blank line around it, and drop empty bullets."""
    out = []
    for line in text.splitlines():
        if EMPTY_BULLET.match(line):
            continue
        out += ["", line.strip(), ""] if LABEL_LINE.match(line) else [line]
    return "\n".join(out)


# A deadline: a line of its own in a week, "Due: First essay" or "Due Feb 19: First essay".
DUE_LINE = re.compile(r"^\**Due(?:\s+([^:*]+?))?\s*:\**\s*(.+?)\s*$", re.M)


def timeline_notes(title, body):
    """Short notes shown beside a week in the "at a glance" table: (style, text, target).
    The target is the spot within the week that a click goes to ("" = not a link)."""
    notes = []
    if re.search(r"no class", title, re.I):
        notes.append(("off", "No class", ""))
    if re.search(r"^\*Exercise[^*]*\*\s*$", body, flags=re.M | re.I):
        notes.append(("ex", "Exercise due", "exercise"))
    if re.search(r"^\*Exam\b[^*]*\*\s*$", body, flags=re.M | re.I):
        notes.append(("due", "Exam", "exam"))
    for day, what in DUE_LINE.findall(body):
        what = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", what).replace("*", "").rstrip(".")
        notes.append(("due", f"{what} due" + (f" {day}" if day else ""), "due"))
    return notes


def iso_date(d):
    """"Feb 9, 2027" -> "2027-02-09", for the "Today" marker ("" if it is not a full date)."""
    for fmt in ("%b %d, %Y", "%B %d, %Y"):
        try:
            return datetime.datetime.strptime(d.strip(), fmt).date().isoformat()
        except ValueError:
            pass
    return ""


def add_targets(h, week_id):
    """Name the exercise, exam and deadline of a week, so that the table can link to them."""
    h = re.sub(r"<h4>(?=Exercise)", f'<h4 id="{week_id}-exercise">', h, count=1)
    h = re.sub(r"<h4>(?=Exam\b)", f'<h4 id="{week_id}-exam">', h, count=1)
    return h.replace('<p class="due">', f'<p class="due" id="{week_id}-due">', 1)


def week_body(body):
    """Pull out the bold title line; turn every label line into the same small heading."""
    m = re.search(r"^\*\*(.+?)\*\*(.*)$", body, flags=re.M)
    title, rest = "", body
    if m:
        title = m.group(1).strip()
        extra = m.group(2).strip()
        rest = (extra + "\n" if extra else "") + body[m.end():]
    due = "".join(
        f'<p class="due"><span>Due{" " + html.escape(day) if day else ""}</span> {re.sub("^<p>|</p>$", "", md(what))}</p>'
        for day, what in DUE_LINE.findall(rest))
    h = due + md(separate_labels(DUE_LINE.sub("", rest)))
    h = re.sub(r"<p><em>([^<]*)</em></p>", r"<h4>\1</h4>", h)
    h = re.sub(r"(<h4>Additional[^<]*</h4>\s*)<ul>", r'\1<ul class="extra">', h)
    return title, h


def due_links(w):
    """What is due in a week, as links for the "at a glance" list."""
    return "".join(
        f'<a class="{kind}" href="#{w["id"]}-{target}">{html.escape(note)}</a>'
        for kind, note, target in w["notes"] if target)


def build_section(name, body, used):
    sid = slug(name, used)
    parts = split_on(body, 2)
    intro = md(parts[0][1])
    weeks, blocks, sidebar = [], [], ""
    for head, text in parts[1:]:
        u = UNIT_RE.match(head)
        w = WEEK_RE.match(head)
        if u:
            blocks.append(("unit", u.group(1), u.group(2).strip()))
        elif w:
            title, h = week_body(text)
            wk = {"label": label_text(w.group(1).strip()), "date": w.group(2).strip(),
                  "title": title, "html": h, "id": slug(w.group(1), used),
                  "notes": timeline_notes(title, text)}
            wk["html"] = add_targets(h, wk["id"])
            m = re.search(r"\d+", wk["label"])
            wk["num"] = m.group(0) if m else "–"
            weeks.append(wk)
            blocks.append(("week", wk))
        else:
            blocks.append(("sub", head, md(text)))

    out = [f'<section class="sec" id="{sid}"><h2 class="sec-title">{html.escape(name)}</h2>{intro}']
    if weeks:
        # "at a glance" list, grouped by unit
        groups, cur = [], ["", []]
        for b in blocks:
            if b[0] == "unit":
                if cur[1] or cur[0]:
                    groups.append(cur)
                cur = [f"{b[1]} · {b[2]}", []]
            elif b[0] == "week":
                cur[1].append(b[1])
        groups.append(cur)
        g = []
        for gname, ws in groups:
            if not ws:
                continue
            items = "".join(
                f'<li data-date="{iso_date(w["date"])}"><a class="go" href="#{w["id"]}"><span class="n">{w["num"]}</span>'
                f'<span class="t">{html.escape(w["title"] or w["label"])}</span></a>'
                f'<span class="dues">{due_links(w)}</span>'
                f'<span class="d">{html.escape(short_date(w["date"]))}</span></li>'
                for w in ws)
            head = f"<h3>{html.escape(gname)}</h3>" if gname else ""
            g.append(f'<div class="glance-group">{head}<ul>{items}</ul></div>')
        out.append(f'<nav class="glance" aria-label="Weeks at a glance">'
                   '<div class="glance-head" aria-hidden="true"><span>Unit</span><span>Week</span><span>Topic</span><span>Date</span></div>'
                   f'{"".join(g)}</nav>')

        out.append('<div class="weeks">')

    for i, b in enumerate(blocks):
        if b[0] == "unit":
            nums = []
            for nb in blocks[i + 1:]:
                if nb[0] == "unit":
                    break
                if nb[0] == "week" and nb[1]["num"].isdigit():
                    nums.append(nb[1]["num"])
            rng = f"Weeks {nums[0]}–{nums[-1]}" if len(nums) > 1 else (f"Week {nums[0]}" if nums else "")
            out.append(f'<div class="unit"><span>Unit {html.escape(b[1])} — {html.escape(b[2])}</span><small>{rng}</small></div>')
        elif b[0] == "sub":
            out.append(f"<h3 class=\"sub\">{html.escape(b[1])}</h3>{b[2]}")
        else:
            w = b[1]
            k = weeks.index(w)
            prev = weeks[k - 1] if k > 0 else None
            nxt = weeks[k + 1] if k + 1 < len(weeks) else None
            pn = (
                '<nav class="pn">'
                + (f'<a href="#{prev["id"]}">← {html.escape(prev["label"])}</a>' if prev else "<span></span>")
                + f'<a class="up" href="#{sid}">All weeks ↑</a>'
                + (f'<a href="#{nxt["id"]}">{html.escape(nxt["label"])} →</a>' if nxt else "<span></span>")
                + "</nav>")
            out.append(
                f'<article class="wk" id="{w["id"]}">'
                f'<div class="meta"><span class="lab">{html.escape(w["label"])}</span>'
                f'<span class="date">{html.escape(w["date"])}</span></div>'
                f'<div class="body"><h3 class="wk-title">{html.escape(w["title"])}</h3>{w["html"]}{pn}</div>'
                "</article>")
    out.append("</div></section>" if weeks else "</section>")
    return sid, "".join(out), sidebar


# course details shown under the title, with a small icon each
# (any of these lines in the settings block; leave one out to hide it)
ICONS = {
    "meets": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "room": '<path d="M12 21s-7-6.2-7-11.5A7 7 0 0 1 19 9.5C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>',
    "instructor": '<circle cx="12" cy="8" r="4"/><path d="M4 21c1.5-4 4.5-6 8-6s6.5 2 8 6"/>',
    "email": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>',
    "office hours": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
}
LABELS = {"meets": "Meets", "room": "Room", "instructor": "Instructor", "email": "Email", "office hours": "Office hours"}


# Which details share a line, and which keep a visible label.
INFO_ROWS = [["meets", "room"], ["instructor", "email"], ["office hours"]]
SHOW_LABEL = {"instructor", "office hours"}


def info_list(settings):
    rows = []
    for keys in INFO_ROWS:
        items = []
        for key in keys:
            value = settings.get(key)
            if not value:
                continue
            text = html.escape(value)
            if key == "email" and "@" in value:
                text = f'<a href="mailto:{html.escape(value)}">{text}</a>'
            if key == "instructor" and settings.get("website"):
                text = f'<a href="{html.escape(settings["website"])}">{text}</a>'
            svg = (f'<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" '
                   f'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[key]}</svg>')
            label = (f'<span class="k">{LABELS[key]}:</span> ' if key in SHOW_LABEL
                     else f'<span class="sr">{LABELS[key]}: </span>')
            items.append(f'<span class="item" title="{LABELS[key]}">{svg}{label}<span class="v">{text}</span></span>')
        if items:
            rows.append(f'<li>{"".join(items)}</li>')
    return f'<ul class="info">{"".join(rows)}</ul>' if rows else ""


def news_box(items):
    """The "What's new" lines under the course details ("new: ..." in the settings block; none = nothing shown)."""
    if not items:
        return ""
    lines = "".join(f"<li>{re.sub('^<p>|</p>$', '', md(i))}</li>" for i in items)
    return f'<div class="news"><h2>What’s new</h2><ul>{lines}</ul></div>'


def main():
    text = SOURCE.read_text(encoding="utf-8")
    # optional settings block at the very top of the file, e.g.
    #   ---
    #   short title: PHI 420/555 · Spring 2027
    #   ---
    settings, news = {}, []
    m = re.match(r"---\s*\n(.*?)\n---\s*\n", text, flags=re.S)
    if m:
        for line in m.group(1).splitlines():
            key, sep, value = line.partition(":")
            if sep:
                if key.strip().lower() == "new":
                    if value.strip():
                        news.append(value.strip())
                    continue
                settings[key.strip().lower()] = value.strip()
        text = text[m.end():]
    chunks = split_on(text, 1)
    used = set()
    title, subtitle = "Syllabus", ""
    sections, nav, sidebars = [], [], []
    first = True
    for head, body in chunks:
        if head is None:
            continue
        if first:
            title, subtitle, first = head, md(body), False
            continue
        sid, h, sidebar = build_section(head, body, used)
        sections.append(h)
        sidebars.append(sidebar)
        nav.append(f'<a href="#{sid}">{html.escape(head)}</a>')

    page = (HERE / "template.html").read_text(encoding="utf-8")
    # stamp the stylesheet link with a version, so browsers never use an old copy
    version = hashlib.md5((HERE / "style.css").read_bytes()).hexdigest()[:8]
    page = page.replace('href="style.css"', f'href="style.css?v={version}"')
    full = re.sub(r"\s*[—–-]\s*Syllabus.*$", "", title)
    main_title, _, tagline = full.partition(": ")
    brand = settings.get("short title") or main_title   # label at the top left of the bar
    page_info = info_list(settings)
    page = (page.replace("{{brand}}", html.escape(brand))
                .replace("{{title}}", html.escape(main_title))
                .replace("{{tagline}}", html.escape(tagline))
                .replace("{{info}}", page_info + news_box(news))
                .replace("{{subtitle}}", subtitle)
                .replace("{{nav}}", "".join(nav))
                .replace("{{sidebar}}", "".join(sidebars))
                .replace("{{content}}", "".join(sections)))
    emblem = HERE / "emblem.svg"   # the small logo in the top bar; delete the file to show none
    page = page.replace("{{emblem}}", emblem.read_text(encoding="utf-8") if emblem.exists() else "")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    (OUT / "index.html").write_text(link_to_pages(page), encoding="utf-8")
    shutil.copy(HERE / "style.css", OUT / "style.css")
    (OUT / ".nojekyll").write_text("")
    build_extra_pages(settings, brand, version)
    build_guides(brand, version)
    print(f"Built {OUT / 'index.html'}: {len(nav)} sections")


EXTRA_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Lato:ital,wght@0,400;0,700;1,400&family=Montserrat:wght@300;400&display=swap">
<link rel="stylesheet" href="../style.css?v={version}">
</head>
<body>
<header class="bar">
  <a class="brand" href="../index.html"><span class="logo" aria-hidden="true">{emblem}</span><span class="name">{brand}</span></a>
  <nav class="links" aria-label="Back"><a href="{back}">&larr; Back to the syllabus</a></nav>
</header>
<main>
<section class="sec"><h2 class="sec-title">{title}</h2>{body}</section>
</main>
</body>
</html>
"""


def build_extra_pages(settings, brand, version):
    """Turn each Markdown file in assignments/ into its own page.

    A file may start with a small settings block, e.g.
        ---
        week: Wk 3
        ---
    so that "Back to the syllabus" returns to that week. The first "# " heading
    is the page title. Other files in assignments/ (PDFs, images) are copied as they are.
    """
    src = HERE / "assignments"
    if not src.is_dir():
        return
    dest = OUT / "assignments"
    dest.mkdir()
    emblem = HERE / "emblem.svg"
    logo = emblem.read_text(encoding="utf-8") if emblem.exists() else ""
    for f in sorted(src.iterdir()):
        if f.name.startswith("."):
            continue
        if f.suffix.lower() != ".md":
            shutil.copy(f, dest / f.name)
            continue
        text = f.read_text(encoding="utf-8")
        meta = {}
        m = re.match(r"---\s*\n(.*?)\n---\s*\n", text, flags=re.S)
        if m:
            for line in m.group(1).splitlines():
                k, sep, v = line.partition(":")
                if sep:
                    meta[k.strip().lower()] = v.strip()
            text = text[m.end():]
        title = f.stem
        h = re.search(r"^# (.+)$", text, flags=re.M)
        if h:
            title = h.group(1).strip()
            text = text[:h.start()] + text[h.end():]
        back = "../index.html"
        if meta.get("week"):
            back += "#" + re.sub(r"[^a-z0-9]+", "-", meta["week"].lower()).strip("-")
        page = EXTRA_PAGE.format(title=html.escape(title), version=version, emblem=logo,
                                 brand=html.escape(brand), back=back, body=md(text))
        (dest / (f.stem + ".html")).write_text(page, encoding="utf-8")


MATH = """<script>MathJax = {tex: {inlineMath: [["\\\\(", "\\\\)"]], displayMath: [["\\\\[", "\\\\]"]]}};</script>
<script async src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js"></script>
"""


def build_guides(brand, version):
    """Publish the course guides: each Markdown file becomes a page; figures and interactive pages are copied."""
    emblem = HERE / "emblem.svg"
    logo = emblem.read_text(encoding="utf-8") if emblem.exists() else ""
    for src in guide_folders():
        dest = OUT / src.name
        shutil.copytree(src, dest, ignore=shutil.ignore_patterns("*.md", ".*", "_*"))
        for f in sorted(src.glob("*.md")):
            text = f.read_text(encoding="utf-8")
            title = f.stem.replace("_", " ")
            h = re.search(r"^# (.+)$", text, flags=re.M)
            if h:
                title = h.group(1).strip()
                text = text[:h.start()] + text[h.end():]
            body = f'<div class="guide">{md_guide(text, src)}</div>'
            page = EXTRA_PAGE.format(title=html.escape(title), version=version, emblem=logo,
                                     brand=html.escape(brand), back="../index.html", body=body)
            if "\\(" in body or "\\[" in body:
                page = page.replace("</head>", MATH + "</head>")
            (dest / (f.stem + ".html")).write_text(page, encoding="utf-8")


if __name__ == "__main__":
    main()
