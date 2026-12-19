#!/usr/bin/env python3
"""Lantern module builder.

Turns a folder of Markdown articles into a single .lkm module file
(an SQLite database with a full-text index) that Lantern loads on start.

Usage:
    python build_module.py content/first-aid        # build one module
    python build_module.py --all                    # build every folder in content/

Folder layout:
    content/<module>/module.json    {"id", "title", "version", "description", "color"}
    content/<module>/*.md           one article per file (file name = article id)
    content/<module>/assets/*       images (svg/png/jpg) referenced as ![caption](file.svg)

Article front matter (between --- lines):
    title: Severe Bleeding
    kind: article | checklist
    grade: A | B | C        (A official/consensus, B established practice, C traditional/anecdotal)
    tags: bleeding, trauma
    summary: One-sentence answer shown in results.
    caution: Optional warning shown in a red banner.
    sources:
      - Source document one
      - Source document two
"""
import json
import mimetypes
import re
import sqlite3
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "modules"
GRADES = {"A", "B", "C"}
KINDS = {"article", "checklist"}
WIKILINK = re.compile(r"\[\[([a-z0-9][a-z0-9\-]*)(?:\|[^\]]*)?\]\]")

SCHEMA = """
CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE articles (
    id TEXT PRIMARY KEY, title TEXT NOT NULL, kind TEXT NOT NULL, grade TEXT NOT NULL,
    tags TEXT, summary TEXT, caution TEXT, sources TEXT, body TEXT NOT NULL,
    status TEXT DEFAULT 'curated'
);
CREATE TABLE links (src TEXT, dst TEXT);
CREATE TABLE assets (name TEXT PRIMARY KEY, mime TEXT, data BLOB);
CREATE VIRTUAL TABLE chunks USING fts5(
    article_id UNINDEXED, title, heading, text, tokenize = 'porter unicode61'
);
"""


def parse_front_matter(text, path):
    if not text.startswith("---"):
        raise ValueError(f"{path.name}: missing front matter")
    end = text.find("\n---", 3)
    if end < 0:
        raise ValueError(f"{path.name}: unterminated front matter")
    head, body = text[3:end], text[end + 4:].lstrip("\n")
    meta, current_list = {}, None
    for raw in head.splitlines():
        line = raw.rstrip()
        if not line.strip():
            continue
        if line.lstrip().startswith("- ") and current_list is not None:
            meta[current_list].append(line.lstrip()[2:].strip())
            continue
        key, _, value = line.partition(":")
        key, value = key.strip().lower(), value.strip()
        if not value:
            meta[key], current_list = [], key
        else:
            meta[key], current_list = value, None
    return meta, body


def strip_md(text):
    text = re.sub(r"```.*?```", lambda m: m.group(0).strip("`"), text, flags=re.S)
    text = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"\[\[([^\]|]+)\|([^\]]+)\]\]", r"\2", text)
    text = re.sub(r"\[\[([^\]]+)\]\]", lambda m: m.group(1).replace("-", " "), text)
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"[*_`>#|]", " ", text)
    text = re.sub(r"- \[[ x]\]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def split_sections(body):
    """Split an article at '## ' headings so search can point at the right section."""
    sections, heading, buf = [], "", []
    for line in body.splitlines():
        if line.startswith("## "):
            if buf:
                sections.append((heading, "\n".join(buf)))
            heading, buf = line[3:].strip(), []
        else:
            buf.append(line)
    if buf:
        sections.append((heading, "\n".join(buf)))
    return [(h, t) for h, t in sections if t.strip() or h]


def chunk_text(text, size=260):
    """Split long sections into ~size-word chunks at paragraph breaks, for sharper search and AI context."""
    paras, chunks, cur, n = re.split(r"\n\s*\n", text), [], [], 0
    for para in paras:
        w = len(para.split())
        if cur and n + w > size:
            chunks.append("\n\n".join(cur)); cur, n = [], 0
        cur.append(para); n += w
    if cur:
        chunks.append("\n\n".join(cur))
    return chunks or [text]


def build(src: Path):
    manifest = json.loads((src / "module.json").read_text(encoding="utf-8"))
    mod_id = manifest["id"]
    OUT.mkdir(exist_ok=True)
    tmp = OUT / f"{mod_id}.lkm.tmp"
    if tmp.exists():
        tmp.unlink()
    db = sqlite3.connect(tmp)
    db.executescript(SCHEMA)

    warnings, ids = [], set()
    articles = []
    for path in sorted(p for p in src.rglob("*.md") if "assets" not in p.relative_to(src).parts):
        meta, body = parse_front_matter(path.read_text(encoding="utf-8"), path)
        art_id = path.stem
        grade = meta.get("grade", "").upper()
        kind = meta.get("kind", "article").lower()
        if grade not in GRADES:
            raise ValueError(f"{path.name}: grade must be A, B or C (got {grade!r})")
        if kind not in KINDS:
            raise ValueError(f"{path.name}: kind must be article or checklist")
        if not meta.get("sources"):
            warnings.append(f"{path.name}: no sources listed")
        if art_id in ids:
            raise ValueError(f"{path.name}: duplicate article id {art_id}")
        ids.add(art_id)
        articles.append((art_id, meta, body, grade, kind))

    asset_names = set()
    asset_dir = src / "assets"
    if asset_dir.is_dir():
        for f in sorted(asset_dir.iterdir()):
            if f.is_file():
                mime = mimetypes.guess_type(f.name)[0] or "application/octet-stream"
                db.execute("INSERT INTO assets VALUES (?,?,?)", (f.name, mime, f.read_bytes()))
                asset_names.add(f.name)

    for art_id, meta, body, grade, kind in articles:
        sources = meta.get("sources") or []
        if isinstance(sources, str):
            sources = [sources]
        db.execute(
            "INSERT INTO articles VALUES (?,?,?,?,?,?,?,?,?,?)",
            (art_id, meta.get("title", art_id), kind, grade, meta.get("tags", ""),
             meta.get("summary", ""), meta.get("caution", ""), json.dumps(sources), body,
             meta.get("status", "curated")),
        )
        for dst in sorted(set(WIKILINK.findall(body))):
            db.execute("INSERT INTO links VALUES (?,?)", (art_id, dst))
            if dst not in ids and meta.get("status") != "imported":
                warnings.append(f"{art_id}: link [[{dst}]] is not in this module (fine if another module has it)")
        for img in re.findall(r"!\[[^\]]*\]\(([^)\s]+)\)", body):
            if img not in asset_names:
                warnings.append(f"{art_id}: image {img} not found in assets/")
        title = meta.get("title", art_id)
        summary = meta.get("summary", "")
        tags = meta.get("tags", "")
        sections = split_sections(body)
        first = True
        for heading, text in sections:
            for piece in chunk_text(text):
                extra = f"{summary} {tags} " if first else ""
                db.execute("INSERT INTO chunks VALUES (?,?,?,?)",
                           (art_id, title, heading, extra + strip_md(piece)))
                first = False

    meta_rows = {
        "id": mod_id,
        "title": manifest.get("title", mod_id),
        "version": manifest.get("version", "0.1.0"),
        "description": manifest.get("description", ""),
        "color": manifest.get("color", "#888888"),
        "order": str(manifest.get("order", 50)),
        "built": time.strftime("%Y-%m-%d %H:%M"),
        "format": "lantern-1",
    }
    db.executemany("INSERT INTO meta VALUES (?,?)", meta_rows.items())
    db.execute("INSERT INTO chunks(chunks) VALUES ('optimize')")
    db.commit()
    db.execute("VACUUM")
    db.close()
    final = OUT / f"{mod_id}.lkm"
    try:
        tmp.replace(final)
    except PermissionError:
        tmp.unlink(missing_ok=True)
        sys.exit(f"Cannot replace {final.name}: it is in use. Stop Lantern (Ctrl+C in its window), "
                 f"run the build again, then start Lantern.")
    imported = sum(1 for a in articles if a[1].get("status") == "imported")
    note = f" ({imported} imported, unreviewed)" if imported else ""
    print(f"built {final.relative_to(ROOT)}: {len(articles)} articles{note}, {len(asset_names)} assets")
    for w in warnings:
        print(f"  warning: {w}")
    return len(articles)


def main(argv):
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    if not argv:
        print(__doc__)
        return 1
    if argv[0] == "--all":
        folders = [p for p in sorted((ROOT / "content").iterdir()) if (p / "module.json").exists()]
    else:
        folders = [Path(a).resolve() for a in argv]
    total = sum(build(f) for f in folders)
    print(f"done: {len(folders)} modules, {total} articles")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
