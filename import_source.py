#!/usr/bin/env python3
"""Lantern source importer: turn a manual (PDF, HTML, TXT or Markdown) into Lantern articles.

    python import_source.py FILE --module survival --grade A --title "ATP 3-50.21 Survival (US Army, 2018)"
    python import_source.py FILE ... --dry-run          # show the planned articles, write nothing
    python import_source.py --manifest                  # import every file listed in sources/sources.json
    python import_source.py --fetch                     # download the manifest files you don't have yet

What it does:
  1. Extracts text (PDF via poppler's pdftotext or the pypdf package; HTML and text natively).
  2. Removes running headers and footers, page numbers, tables of contents and index pages.
  3. Finds chapter and section headings, then cuts the document into articles of a useful size,
     merging tiny sections and splitting very long ones.
  4. Turns WARNING / CAUTION / DANGER paragraphs into red callouts and the article's caution banner.
  5. Writes one Markdown article per section into content/<module>/imported/<prefix>/, each with
     the grade you chose, auto tags and summary, a citation with page numbers, and status "imported"
     so the app shows it as not yet reviewed.

Re-running the same import replaces that prefix folder. Then run: python build_module.py --all

Only import documents you are allowed to redistribute: US federal works (public domain), documents
marked "approved for public release", or openly licensed works (keep their attribution).
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import time
import urllib.request
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content"
SOURCES = ROOT / "sources"
MANIFEST = SOURCES / "sources.json"

STOP = set("""a about above after again against all also am an and any are as at be because been before being
below between both but by can could did do does doing down during each either else even every few for from
further had has have having he her here hers him his how however i if in into is it its itself just less
may might more most must my no nor not now of off often on once only or other our out over own per same
shall she should since so some such than that the their them then there these they this those through thus
to too under until up upon us use used uses using very was we well were what when where whether which while
who whom why will with within without would you your yours figure table chapter section page appendix see
also shown following example examples note one two three four five first second third must however may""".split())
SMALL_WORDS = set("a an and as at but by for from in into of on or the to via vs with".split())
GENERIC_TITLES = set("""introduction overview general summary procedure procedures purpose scope background
methods considerations basics discussion description notes applications other miscellaneous""".split())
SKIP_SECTIONS = re.compile(r"^(table of )?contents$|^index$|^list of (figures|tables|illustrations)$|"
                           r"^(acronyms|abbreviations)( and (abbreviations|acronyms))?$|^distribution|^references$|"
                           r"^summary of changes$|^this page intentionally|^glossary$|^source notes$|^bibliography$", re.I)
BULLET = re.compile(r"^\s*(?:[•●▪■◦○∙·\ue000-\uf8ff]|[-–*]|o(?=\s)|z(?=\s+[A-Z0-9(\"“]))\s+")
INLINE_BULLET = re.compile(r"\s+(?:[•●▪■\ue000-\uf8ff]|z(?=\s+[A-Z0-9(\"“]))\s+")
CALLOUT = re.compile(r"^(WARNING|CAUTION|DANGER|NOTE)S?\b[\s:.\-–]*", re.I)


# ---------------------------------------------------------------- extraction
def find_pdftotext():
    exe = shutil.which("pdftotext")
    if exe:
        return exe
    for cand in (r"C:\Program Files\Git\mingw64\bin\pdftotext.exe",
                 r"C:\Program Files\poppler\Library\bin\pdftotext.exe",
                 "/usr/bin/pdftotext", "/opt/homebrew/bin/pdftotext", "/usr/local/bin/pdftotext"):
        if Path(cand).exists():
            return cand
    return None


def extract_pdf(path, first=None, last=None):
    exe = find_pdftotext()
    if exe:
        cmd = [exe, "-enc", "UTF-8"]
        if first:
            cmd += ["-f", str(first)]
        if last:
            cmd += ["-l", str(last)]
        out = subprocess.run(cmd + [str(path), "-"], capture_output=True, check=True).stdout
        pages = out.decode("utf-8", "replace").split("\f")
        start = first or 1
        return [(start + i, p) for i, p in enumerate(pages) if p.strip()]
    try:
        import pypdf
    except ImportError:
        sys.exit("PDF import needs poppler's pdftotext on PATH, or run: pip install pypdf")
    reader = pypdf.PdfReader(str(path))
    lo, hi = (first or 1), (last or len(reader.pages))
    return [(n, reader.pages[n - 1].extract_text() or "") for n in range(lo, hi + 1)]


class _HTMLText(HTMLParser):
    SKIP = {"script", "style", "nav", "header", "footer", "aside", "form", "noscript", "svg", "button"}
    BLOCK = {"p", "div", "section", "article", "main", "br", "tr", "table", "ul", "ol", "dl", "dd", "dt",
             "blockquote", "pre", "figure", "figcaption"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.skip = [], 0

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self.skip += 1
        elif not self.skip:
            if re.fullmatch(r"h[1-6]", tag):
                self.out.append("\n\n" + "#" * min(int(tag[1]) + 0, 3) + " ")
            elif tag == "li":
                self.out.append("\n- ")
            elif tag in ("td", "th"):
                self.out.append(" | ")
            elif tag in self.BLOCK:
                self.out.append("\n\n")

    def handle_endtag(self, tag):
        if tag in self.SKIP:
            self.skip = max(0, self.skip - 1)
        elif not self.skip and (re.fullmatch(r"h[1-6]", tag) or tag in self.BLOCK or tag == "li"):
            self.out.append("\n\n" if tag != "li" else "\n")

    def handle_data(self, data):
        if not self.skip:
            self.out.append(re.sub(r"\s+", " ", data))


def extract_html(path):
    p = _HTMLText()
    p.feed(path.read_text(encoding="utf-8", errors="replace"))
    text = "".join(p.out)
    text = re.sub(r"[ \t]+\n", "\n", text)
    text = re.sub(r"\n(#+) \s*\n+", r"\n\1 ", text)
    return [(None, text)]


def extract(path, pages=None):
    first = last = None
    if pages:
        a, _, b = pages.partition("-")
        first, last = int(a), int(b or a)
    ext = path.suffix.lower()
    if ext == ".pdf":
        return extract_pdf(path, first, last)
    if ext in (".html", ".htm"):
        return extract_html(path)
    return [(None, path.read_text(encoding="utf-8", errors="replace"))]


# ---------------------------------------------------------------- cleaning
ICON_CODE = re.compile(r"(?<![\w-])(?=[0-9bB]*\d)[0-9]*[bB][0-9]*(?![\w-])")


def strip_icon_codes(pages):
    """Some PDFs render section icons as short codes like 'B37' or '2b39': remove them."""
    out = []
    for no, text in pages:
        lines = []
        for l in text.splitlines():
            c = ICON_CODE.sub("", l)
            if l.strip() and not c.strip():
                continue                  # the whole line was a code
            lines.append(re.sub(r"[ \t]{2,}", " ", c).rstrip() if c != l else l)
        out.append((no, "\n".join(lines)))
    return out


PAGE_NUM = re.compile(r"^\s*(?:page\s+)?(?:[0-9]{1,4}|[ivxlc]{1,6}|[A-Z]?-?\d{1,3}-\d{1,3}|[A-Z]-\d{1,3})\s*$", re.I)


def strip_running_lines(pages):
    """Remove headers/footers that repeat across pages (digits normalised) and bare page numbers."""
    if len(pages) < 4:
        return pages
    norm = lambda s: re.sub(r"\d+", "#", re.sub(r"\s+", " ", s.strip().lower()))
    edge = Counter()
    for _, text in pages:
        lines = [l for l in text.splitlines() if l.strip()]
        for l in set(lines[:4] + lines[-4:]):
            edge[norm(l)] += 1
    threshold = max(4, int(len(pages) * 0.03))
    running = {k for k, v in edge.items() if v >= threshold and len(k) < 120}
    cleaned, opened = [], set()
    for no, text in pages:
        lines = text.splitlines()
        nonblank = [i for i, l in enumerate(lines) if l.strip()]
        edges = set(nonblank[:4] + nonblank[-4:])

        def chapter_opening(i):
            # The first "Chapter 3" followed by a short title line opens the chapter; every later
            # "Chapter 3" at a page edge is a running header.
            m = CHAPTER.match(lines[i].strip())
            if not m:
                return False
            label = f"{m.group(1).lower()} {m.group(2).lower()}"
            nxt = next((lines[j].strip() for j in nonblank if j > i), "")
            if label in opened or not (0 < len(nxt) <= 60 and not re.search(r"[.;,]$", nxt)
                                       and not BULLET.match(nxt)):
                return False
            opened.add(label)
            return True

        protected = set()
        for i in nonblank:
            if i in edges and chapter_opening(i):
                protected.add(i)
                protected.update([j for j in nonblank if j > i][:1])  # its title line too
        keep = [l for i, l in enumerate(lines)
                if i in protected or not (i in edges and (norm(l) in running or PAGE_NUM.match(l)))]
        cleaned.append((no, "\n".join(keep)))
    return cleaned


def title_case(s):
    s = re.sub(r"\s+", " ", s).strip(" .:-–—")
    letters = [c for c in s if c.isalpha()]
    if letters and sum(c.isupper() for c in letters) / len(letters) > 0.8:
        words = s.lower().split(" ")
        s = " ".join(w if (i and w in SMALL_WORDS) else w[:1].upper() + w[1:] for i, w in enumerate(words))
    return s


CHAPTER = re.compile(r"^(chapter|appendix|part|annex)\s+([0-9]+|[A-Z]|[IVXL]+)\b[\s.:—–-]*(.*)$", re.I)


def heading_level(text):
    """Return (level, title) if this one-line paragraph looks like a heading, else None."""
    t = text.strip()
    md = re.match(r"^(#{1,3})\s+(.+)$", t)
    if md:
        return (1 if len(md.group(1)) == 1 else 2), md.group(2).strip()
    if len(t) > 90 or len(t) < 3 or re.search(r"[.;,]$", t) or not re.search(r"[A-Za-z]{3}", t):
        return None
    if re.match(r"^(figure|table|exhibit)\s+[A-Z0-9]+(-\d+)?[.:]", t, re.I):
        return None
    m = CHAPTER.match(t)
    if m:
        rest = m.group(3).strip()
        if CHAPTER.match(rest) or re.match(r"^(figure|table|exhibit)\s", rest, re.I):
            return None                  # contents line ("Chapter 8 Appendix A") or a caption, not a title
        return 1, rest
    words = t.split()
    if len(words) > 12 or re.match(r"^\d+-\d+\.", t) or re.match(r"^\(?[a-z0-9]\)", t) or t.startswith(("•", "- ")):
        return None
    letters = [c for c in t if c.isalpha()]
    if len(letters) >= 4 and sum(c.isupper() for c in letters) / len(letters) > 0.9:
        return 2, t
    if re.match(r"^\d+(\.\d+)+\.?\s+[A-Z]", t):
        return 2, re.sub(r"^\d+(\.\d+)+\.?\s+", "", t)
    m = re.match(r"^(\d{1,2})\.\s+([A-Z][^.]{2,70})$", t)
    if m and len(words) <= 9:
        return 2, m.group(2)
    content = [w for w in words if w.lower() not in SMALL_WORDS]
    if 1 <= len(words) <= 10 and content and sum(w[:1].isupper() for w in content) / len(content) >= 0.85 \
            and not t.endswith(":") and not re.search(r"\d{2,}", t):
        return 2, t
    return None


def is_caps(t):
    letters = [c for c in t if c.isalpha()]
    return len(letters) >= 4 and sum(c.isupper() for c in letters) / len(letters) > 0.9


def join_lines(lines):
    out = ""
    for line in lines:
        line = line.strip()
        if not line:
            continue
        if out.endswith("-") and line[:1].islower():
            out = out[:-1] + line
        else:
            out = f"{out} {line}" if out else line
    return re.sub(r"\s+", " ", out)


def is_junk(text):
    if re.search(r"(\.\s?){4,}\s*[\dA-Z]+-?\d*\s*$", text):  # table-of-contents dot leaders
        return True
    letters = sum(c.isalpha() for c in text)
    return letters < 0.5 * max(len(text.replace(" ", "")), 1) or len(text.split()) < 3


NUMBERED_ITEM = re.compile(r"^\(?\d{1,2}[.)]\s+\S")
GLYPH_ONLY = re.compile(r"^\s*[•●▪■◦○∙·\uf0b7\uf0a7]\s*$")


def blocks_from_pages(pages):
    """Line-based segmentation (pdftotext rarely leaves blank lines between paragraphs).

    Yields dicts: {type: heading|para|list|callout, text/items, level, page}.
    """
    lens = sorted(len(l.strip()) for _, t in pages for l in t.splitlines() if len(l.strip()) > 30)
    full = lens[int(len(lens) * 0.6)] if lens else 80      # length of a typical full-width line
    blocks, state = [], {"pending": None}

    def add_items(items, no):
        for item in items:
            item = re.sub(r"^\(?(\d{1,2})[.)]\s+", r"\1. ", BULLET.sub("", item).strip())
            if not re.search(r"[A-Za-z]{3}", item):
                continue
            if blocks and blocks[-1]["type"] == "list":
                blocks[-1]["items"].append(item)
            else:
                blocks.append({"type": "list", "items": [item], "page": no})

    def emit(lines, kind, no):
        if not lines:
            return
        text = join_lines(lines)
        last = blocks[-1] if blocks else None
        # a sentence cut by a page or column break: glue it back on
        if last and text[:1].islower() and kind == "text":
            tail = last["items"][-1] if last["type"] == "list" else last.get("text", "")
            if last["type"] in ("para", "list") and tail and not re.search(r"[.!?:]$", tail):
                if last["type"] == "list":
                    last["items"][-1] = f"{tail} {text}"
                else:
                    last["text"] = f"{tail} {text}"
                return
        # bullets that pdftotext ran together on one line
        if INLINE_BULLET.search(text) or BULLET.match(text):
            head, *rest = INLINE_BULLET.split(" " + text)
            head = BULLET.sub("", head.strip()) if BULLET.match(head.strip()) else head
            if BULLET.match(text):
                rest = [head] + rest
                head = ""
            if kind == "item":
                add_items([head] + rest, no)
                return
            if head.strip():
                emit_text(head, no)
            add_items(rest, no)
            return
        if kind == "item":
            add_items([text], no)
            return
        emit_text(text, no)

    def emit_text(text, no):
        m = CALLOUT.match(text)
        if state["pending"] or (m and len(text.split()) > 3):
            kind_ = (state["pending"] or m.group(1)).upper().rstrip("S")
            body = CALLOUT.sub("", text) if m else text
            blocks.append({"type": "callout", "kind": kind_, "text": body, "page": no})
            state["pending"] = None
            return
        if not is_junk(text):
            blocks.append({"type": "para", "text": text, "page": no})

    for no, text in pages:
        para, kind = [], "text"
        lines = [l.strip() for l in text.splitlines()]
        i = 0
        while i < len(lines):
            line = lines[i]
            if GLYPH_ONLY.match(line) and i + 1 < len(lines):
                line = "• " + lines[i + 1]; i += 1
            i += 1
            if not line:
                emit(para, kind, no); para, kind = [], "text"
                continue
            prev = para[-1] if para else ""
            prev_ended = not para or bool(re.search(r"[.!?:”\")]$", prev))
            if (not para or prev_ended or len(prev) < 0.6 * full) and len(line) <= max(0.9 * full, 40):
                h = heading_level(line)
                # a heading wrapped onto two or three short lines
                joined, take, last = line, 0, line
                for k in (0, 1):
                    nxt = lines[i + k] if i + k < len(lines) else ""
                    if not nxt or len(joined) > 45 or len(nxt) > 45 or BULLET.match(nxt):
                        break
                    bare_chapter = (m := CHAPTER.match(last)) and not m.group(3).strip()
                    if not bare_chapter and is_caps(nxt) != is_caps(last):
                        break                    # "Massive Bleeding Control" + "OVERVIEW OF ..." are two headings
                    joined, last = f"{joined} {nxt.rstrip('.')}", nxt
                    cand = heading_level(joined)
                    if cand and len(cand[1]) <= 80:
                        h, take = cand, k + 1
                i += take
                if h:
                    word = h[1].strip().upper().rstrip("S")
                    emit(para, kind, no); para, kind = [], "text"
                    if word in ("WARNING", "CAUTION", "DANGER", "NOTE"):
                        state["pending"] = word
                    else:
                        blocks.append({"type": "heading", "level": h[0], "text": h[1], "page": no})
                    continue
            if BULLET.match(line) or (NUMBERED_ITEM.match(line) and prev_ended):
                emit(para, kind, no); para, kind = [line], "item"
                continue
            if para and prev_ended and len(prev) < 0.75 * full:
                emit(para, kind, no); para, kind = [], "text"
            para.append(line)
        emit(para, kind, no)
    return blocks


# ---------------------------------------------------------------- sections and articles
def sections_from_blocks(blocks):
    sections, chapter, cur = [], "", None
    i = 0
    while i < len(blocks):
        b = blocks[i]
        if b["type"] == "heading":
            title = b["text"]
            if b["level"] == 1:
                if not title and i + 1 < len(blocks) and blocks[i + 1]["type"] == "heading":
                    title = blocks[i + 1]["text"]; i += 1
                if not title:            # a bare "Chapter 4" with no title: not a real chapter start
                    i += 1
                    continue
                chapter = title_case(title)
                cur = {"title": chapter, "chapter": chapter, "blocks": []}
            else:
                if chapter and title_case(title).lower() == chapter.lower() and cur is not None:
                    i += 1               # the chapter's own name repeated mid-chapter (a running header)
                    continue
                cur = {"title": title_case(title), "chapter": chapter, "blocks": []}
            sections.append(cur)
        else:
            if cur is None:
                cur = {"title": "", "chapter": "", "blocks": []}
                sections.append(cur)
            cur["blocks"].append(b)
        i += 1
    out = []
    for s in sections:
        if SKIP_SECTIONS.search(s["title"] or "") or SKIP_SECTIONS.search(s["chapter"] or "x"):
            continue
        s["words"] = sum(len((b.get("text") or " ".join(b.get("items", []))).split()) for b in s["blocks"])
        if s["words"]:
            out.append(s)
    return out


def render(blocks):
    parts = []
    for b in blocks:
        if b["type"] == "para" and INLINE_BULLET.search(b["text"]):
            head, *rest = INLINE_BULLET.split(b["text"])
            parts.append(head)
            parts.append("\n".join(f"- {it}" for it in rest if it.strip()))
        elif b["type"] == "para":
            parts.append(b["text"])
        elif b["type"] == "list":
            b = {**b, "items": [x.strip() for it in b["items"] for x in INLINE_BULLET.split(it) if x.strip()]}
            parts.append("\n".join(it if re.match(r"^\d{1,2}\. ", it) else f"- {it}" for it in b["items"]))
        elif b["type"] == "callout":
            label = b["kind"].title()
            parts.append(f"> {'! ' if b['kind'] != 'NOTE' else ''}**{label}:** {b['text']}")
        elif b["type"] == "subhead":
            parts.append(f"## {b['text']}")
    return "\n\n".join(parts)


def build_articles(sections, min_words, max_words):
    # merge small sections into the next one in the same chapter
    merged, carry = [], None
    for s in sections:
        if carry and carry["chapter"] == s["chapter"]:
            s = {**s, "title": carry["title"], "blocks": carry["blocks"] +
                 [{"type": "subhead", "text": s["title"], "page": None}] + s["blocks"],
                 "words": carry["words"] + s["words"]}
        elif carry:
            merged.append(carry)
        carry = s if s["words"] < min_words else None
        if carry is None:
            merged.append(s)
    if carry:
        if merged and merged[-1]["chapter"] == carry["chapter"]:
            last = merged[-1]
            last["blocks"] += [{"type": "subhead", "text": carry["title"], "page": None}] + carry["blocks"]
            last["words"] += carry["words"]
        elif carry["words"] >= 40:
            merged.append(carry)
    # split long ones at block boundaries
    articles = []
    for s in merged:
        if s["words"] <= max_words:
            articles.append(s)
            continue
        part, n, words = [], 1, 0
        for b in s["blocks"]:
            w = len((b.get("text") or " ".join(b.get("items", []))).split())
            if part and words + w > max_words * 0.8:
                articles.append({**s, "title": f"{s['title']} (part {n})", "blocks": part, "words": words})
                part, words, n = [], 0, n + 1
            part.append(b); words += w
        if part:
            articles.append({**s, "title": f"{s['title']} (part {n})" if n > 1 else s["title"],
                             "blocks": part, "words": words})
    counts = Counter((a["title"] or "").lower().split(" (part")[0] for a in articles)
    for a in articles:
        t = a["title"] or a["chapter"] or "Untitled"
        base = t.lower().split(" (part")[0]
        if a["chapter"] and a["chapter"] != t and (base in GENERIC_TITLES or len(t) < 8 or counts[base] > 1):
            t = f"{a['chapter']}: {t}"
        a["title"] = t[:110]
        pages = [b["page"] for b in a["blocks"] if b.get("page")]
        a["pages"] = (min(pages), max(pages)) if pages else None
    return articles


def slugify(s, n=60):
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", s.lower())).strip("-")[:n].strip("-") or "section"


def keywords(articles, extra_tags, k=5):
    docs = []
    for a in articles:
        words = re.findall(r"[a-z][a-z\-]{3,}", render(a["blocks"]).lower())
        docs.append(Counter(w for w in words if w not in STOP))
    df = Counter(w for d in docs for w in d)
    n = len(docs)
    for a, d in zip(articles, docs):
        scored = sorted(d, key=lambda w: -(d[w] * (1 + (n / (1 + df[w])) ** 0.5)))
        title_words = [w for w in re.findall(r"[a-z]{4,}", a["title"].lower()) if w not in STOP]
        tags = []
        for w in title_words + scored:
            if w not in tags:
                tags.append(w)
            if len(tags) >= k:
                break
        a["tags"] = extra_tags + [t for t in tags if t not in extra_tags]


def summary_of(blocks):
    for b in blocks:
        if b["type"] == "list" and not any(x["type"] == "para" for x in blocks[:3]):
            items = [re.sub(r"^\d{1,2}\.\s+", "", it) for it in b["items"][:2]]
            s = " ".join(items)
            return s if len(s) <= 240 else s[:230].rsplit(" ", 1)[0] + "…"
        if b["type"] == "para" and len(b["text"].split()) >= 8:
            text = re.sub(r"^\(?[0-9A-Z]{1,3}-?\d{0,3}[.)]\s+", "", b["text"])
            m = re.match(r"(.{30,240}?[.!?])(\s|$)", text)
            s = m.group(1) if m else text[:220].rsplit(" ", 1)[0] + "…"
            return s
    return ""


def one_line(s):
    return re.sub(r"\s+", " ", s or "").replace("---", "—").strip()


# ---------------------------------------------------------------- main import
def import_file(path, module, grade, title, prefix=None, tags="", pages=None, url="", license_="",
                min_words=180, max_words=1500, dry_run=False, module_title=None):
    path = Path(path)
    if not path.exists():
        sys.exit(f"Not found: {path}")
    grade = grade.upper()
    if grade not in ("A", "B", "C"):
        sys.exit("--grade must be A, B or C")
    prefix = slugify(prefix or path.stem, 24)
    mod_dir = CONTENT / module
    if not (mod_dir / "module.json").exists():
        if not module_title:
            sys.exit(f"Module '{module}' does not exist. Pass --module-title to create it.")
        if not dry_run:
            mod_dir.mkdir(parents=True, exist_ok=True)
            (mod_dir / "module.json").write_text(json.dumps(
                {"id": module, "title": module_title, "version": "0.1.0",
                 "description": f"Imported from {title}.", "color": "#555555", "order": 40}, indent=2) + "\n",
                encoding="utf-8")

    t0 = time.time()
    raw = extract(path, pages)
    pages_clean = strip_running_lines(strip_icon_codes(raw))
    blocks = blocks_from_pages(pages_clean)
    sections = sections_from_blocks(blocks)
    articles = build_articles(sections, min_words, max_words)
    extra = [t.strip().lower() for t in tags.split(",") if t.strip()]
    keywords(articles, extra)

    existing = {p.stem for p in CONTENT.rglob("*.md") if f"imported{chr(92)}{prefix}" not in str(p)
                and f"imported/{prefix}" not in p.as_posix()}
    used = set()
    for a in articles:
        base = f"{prefix}-{slugify(a['title'])}"
        aid, n = base, 2
        while aid in used or aid in existing:
            aid, n = f"{base}-{n}", n + 1
        used.add(aid)
        a["id"] = aid

    total_words = sum(a["words"] for a in articles)
    print(f"{path.name}: {len(raw)} pages → {len(blocks)} blocks → {len(sections)} sections → "
          f"{len(articles)} articles, {total_words:,} words ({time.time() - t0:.1f}s)")
    if dry_run:
        for a in articles:
            pg = f"p.{a['pages'][0]}–{a['pages'][1]}" if a["pages"] else ""
            print(f"  {a['words']:>5}w  {pg:<12} {a['title']}")
        return articles

    out = mod_dir / "imported" / prefix
    if out.exists():
        for old in out.glob("*.md"):
            old.unlink()
    out.mkdir(parents=True, exist_ok=True)
    for a in articles:
        body = render(a["blocks"])
        cautions = [b["text"] for b in a["blocks"] if b["type"] == "callout" and b["kind"] != "NOTE"]
        caution = one_line(cautions[0])[:220] if cautions else ""
        cite = title
        if a["chapter"] and a["chapter"] not in a["title"]:
            cite += f", {a['chapter']}"
        if a["pages"]:
            p0, p1 = a["pages"]
            cite += f", page {p0}" if p0 == p1 else f", pages {p0}–{p1}"
        lines = ["---", f"title: {one_line(a['title'])}", "kind: article", f"grade: {grade}",
                 f"tags: {', '.join(a['tags'])}", f"summary: {one_line(summary_of(a['blocks']))}"]
        if caution:
            lines.append(f"caution: {caution}")
        lines += ["status: imported", "sources:", f"  - {one_line(cite)}"]
        if url:
            lines.append(f"  - {one_line(url)}")
        if license_:
            lines.append(f"  - License: {one_line(license_)}")
        lines += ["---", body, ""]
        (out / f"{a['id']}.md").write_text("\n".join(lines), encoding="utf-8")
    (out / "_import.json").write_text(json.dumps({
        "source": str(path.name), "title": title, "grade": grade, "url": url, "license": license_,
        "imported": time.strftime("%Y-%m-%d %H:%M"), "articles": len(articles), "words": total_words,
    }, indent=2), encoding="utf-8")
    print(f"wrote {len(articles)} articles to {out.relative_to(ROOT)}")
    return articles


def load_manifest():
    if not MANIFEST.exists():
        sys.exit(f"No manifest at {MANIFEST.relative_to(ROOT)}")
    return json.loads(MANIFEST.read_text(encoding="utf-8"))["sources"]


def run_manifest(dry_run):
    missing = []
    for s in load_manifest():
        f = SOURCES / s["file"]
        if not f.exists():
            missing.append(s)
            continue
        import_file(f, s["module"], s["grade"], s["title"], s.get("prefix"), s.get("tags", ""),
                    s.get("pages"), s.get("url", ""), s.get("license", ""),
                    s.get("min_words", 180), s.get("max_words", 1500), dry_run, s.get("module_title"))
    if missing:
        print("\nNot downloaded yet (put them in sources/, or run --fetch):")
        for s in missing:
            print(f"  {s['file']:<34} {s.get('url') or s.get('landing', '')}")


def fetch_missing():
    SOURCES.mkdir(exist_ok=True)
    for s in load_manifest():
        f = SOURCES / s["file"]
        if f.exists() or not s.get("url"):
            continue
        print(f"downloading {s['file']} from {s['url']} …")
        req = urllib.request.Request(s["url"], headers={"User-Agent": "Lantern-importer/0.1"})
        try:
            with urllib.request.urlopen(req, timeout=120) as r, open(f.with_suffix(f.suffix + ".part"), "wb") as out:
                shutil.copyfileobj(r, out)
            f.with_suffix(f.suffix + ".part").replace(f)
            print(f"  saved {f.stat().st_size / 1e6:.1f} MB")
        except Exception as exc:
            print(f"  failed: {exc}. Download it by hand from {s.get('landing') or s['url']}")


def main():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", nargs="?", help="PDF, HTML, TXT or MD file to import")
    ap.add_argument("--module", help="target module id, e.g. survival")
    ap.add_argument("--module-title", help="create the module with this title if it does not exist")
    ap.add_argument("--grade", default="A", help="evidence grade for this source: A, B or C")
    ap.add_argument("--title", help="citation title, e.g. 'TC 4-02.1 First Aid (US Army, 2015)'")
    ap.add_argument("--prefix", help="short id prefix for articles (default: file name)")
    ap.add_argument("--tags", default="", help="comma-separated tags added to every article")
    ap.add_argument("--pages", help="PDF page range to import, e.g. 15-240 (skips front matter)")
    ap.add_argument("--url", default="", help="where the source came from (added to citations)")
    ap.add_argument("--license", default="", help="license or distribution statement")
    ap.add_argument("--min-words", type=int, default=180)
    ap.add_argument("--max-words", type=int, default=1500)
    ap.add_argument("--dry-run", action="store_true", help="show planned articles without writing")
    ap.add_argument("--manifest", action="store_true", help="import everything in sources/sources.json")
    ap.add_argument("--fetch", action="store_true", help="download manifest files that are missing")
    a = ap.parse_args()
    if a.fetch:
        return fetch_missing()
    if a.manifest:
        return run_manifest(a.dry_run)
    if not (a.file and a.module and a.title):
        ap.error("give a FILE with --module and --title (or use --manifest)")
    import_file(a.file, a.module, a.grade, a.title, a.prefix, a.tags, a.pages, a.url, a.license,
                a.min_words, a.max_words, a.dry_run, a.module_title)


if __name__ == "__main__":
    main()
