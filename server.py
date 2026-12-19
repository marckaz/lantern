#!/usr/bin/env python3
"""Lantern: an offline field library.

Run:  python server.py [--port 8787] [--host 127.0.0.1] [--no-browser]

Loads every module in ./modules (*.lkm) and every raster map in ./maps (*.mbtiles),
then serves the app at http://127.0.0.1:8787. Uses only the Python standard library.

Optional local AI: if Ollama (https://ollama.com) is running, the Ask tab answers
questions using only passages from the loaded modules. Set LANTERN_MODEL to pick a model
and OLLAMA_HOST to point somewhere other than http://127.0.0.1:11434.
"""
import argparse
import hashlib
import json
import os
import re
import sqlite3
import sys
import threading
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

VERSION = "0.2.1"
FROZEN = getattr(sys, "frozen", False)
ROOT = Path(sys.executable).resolve().parent if FROZEN else Path(__file__).resolve().parent
WEB = Path(getattr(sys, "_MEIPASS", ROOT)) / "web"
MODULES = ROOT / "modules"
MAPS = ROOT / "maps"
REPO = os.environ.get("LANTERN_REPO", "marckaz/lantern")
CATALOG_URL = os.environ.get("LANTERN_CATALOG", f"https://github.com/{REPO}/releases/latest/download/catalog.json")
OLLAMA = os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434").rstrip("/")
GRADE_RANK = {"A": 0, "B": 1, "C": 2}
STOP = set("a an and are as at be by can do does for from how i in is it my of on or should the to what when where which who why will with you your".split())
WIKILINK = re.compile(r"\[\[([a-z0-9][a-z0-9\-]*)(?:\|[^\]]*)?\]\]")


def connect(path):
    db = sqlite3.connect(Path(path).resolve().as_uri() + "?mode=ro", uri=True, check_same_thread=False)
    db.row_factory = sqlite3.Row
    return db


class Library:
    def __init__(self):
        self.lock = threading.Lock()
        self.reload()

    def reload(self):
        modules, index, links = {}, {}, []
        for path in sorted(MODULES.glob("*.lkm")):
            try:
                db = connect(path)
                meta = {r["key"]: r["value"] for r in db.execute("SELECT key, value FROM meta")}
                mid = meta["id"]
                cols = {r[1] for r in db.execute("PRAGMA table_info(articles)")}
                status = "status" if "status" in cols else "'curated' AS status"
                rows = db.execute(f"SELECT id, title, kind, grade, tags, summary, {status} FROM articles").fetchall()
                meta["articles"] = len(rows)
                meta["checklists"] = sum(1 for r in rows if r["kind"] == "checklist")
                meta["imported"] = sum(1 for r in rows if r["status"] == "imported")
                meta["size"] = path.stat().st_size
                modules[mid] = {"meta": meta, "db": db, "path": path}
                for r in rows:
                    if r["id"] in index:
                        print(f"warning: article id {r['id']} appears in two modules; keeping the first")
                        continue
                    index[r["id"]] = {
                        "id": r["id"], "title": r["title"], "kind": r["kind"], "grade": r["grade"],
                        "summary": r["summary"], "module": mid, "status": r["status"],
                        "tags": [t.strip().lower() for t in (r["tags"] or "").split(",") if t.strip()],
                    }
                links += [(r["src"], r["dst"]) for r in db.execute("SELECT src, dst FROM links")]
            except Exception as exc:  # a broken module should not stop the others
                print(f"skipping {path.name}: {exc}")
        maps = {}
        for path in sorted(MAPS.glob("*.mbtiles")) if MAPS.exists() else []:
            try:
                db = connect(path)
                meta = {r["name"]: r["value"] for r in db.execute("SELECT name, value FROM metadata")}
                fmt = meta.get("format", "png").lower()
                zooms = db.execute("SELECT MIN(zoom_level) lo, MAX(zoom_level) hi FROM tiles").fetchone()
                maps[path.stem] = {"db": db, "info": {
                    "id": path.stem, "name": meta.get("name", path.stem), "format": fmt,
                    "raster": fmt in ("png", "jpg", "jpeg", "webp"),
                    "bounds": meta.get("bounds"), "center": meta.get("center"),
                    "minzoom": zooms["lo"], "maxzoom": zooms["hi"],
                    "attribution": meta.get("attribution", ""),
                }}
            except Exception as exc:
                print(f"skipping map {path.name}: {exc}")
        outlinks, backlinks = {}, {}
        for s, d in links:
            if s in index and d in index:
                outlinks.setdefault(s, set()).add(d)
                backlinks.setdefault(d, set()).add(s)
        modules = dict(sorted(modules.items(), key=lambda kv: (int(kv[1]["meta"].get("order", 50)), kv[0])))
        with self.lock:
            old = list(getattr(self, "modules", {}).values()) + list(getattr(self, "maps", {}).values())
            self.modules, self.index, self.maps = modules, index, maps
            self.outlinks, self.backlinks = outlinks, backlinks
        for item in old:
            try:
                item["db"].close()
            except Exception:
                pass

    # ---------- search ----------
    @staticmethod
    def fts_query(q, joiner):
        toks = [t for t in re.findall(r"\w+", q.lower()) if t not in STOP][:12]
        if not toks:
            toks = re.findall(r"\w+", q.lower())[:6]
        # Search each word as typed and also a shorter prefix, so "purify" also finds "purification"
        # (the index stores Porter stems, and the two words stem differently).
        terms = []
        for t in toks:
            terms.append(f'"{t}"*')
            short = t[:max(4, len(t) - 2)]
            if short != t:
                terms.append(f'"{short}"*')
        return " OR ".join(terms) if terms else None

    def search(self, q, module=None, grade="C", kind=None, limit=40, per_article=True):
        # Gather candidates that match any of the words, then rank by relevance (bm25, which already
        # weighs rare words more) boosted by how many of the words each article covers.
        expr = self.fts_query(q, "OR")
        if not expr:
            return []
        return self._run_search(expr, module, grade, kind, limit, per_article, q)

    def _run_search(self, expr, module, grade, kind, limit, per_article, q=""):
        max_rank = GRADE_RANK.get((grade or "C").upper(), 2)
        hits = []
        sql = ("SELECT rowid, article_id, heading, text, bm25(chunks, 0.0, 8.0, 3.0, 1.0) AS score "
               "FROM chunks WHERE chunks MATCH ? ORDER BY score LIMIT 80")
        for mid, mod in self.modules.items():
            if module and module != mid:
                continue
            try:
                rows = mod["db"].execute(sql, (expr,)).fetchall()
            except (sqlite3.OperationalError, sqlite3.ProgrammingError):
                continue
            for r in rows:
                art = self.index.get(r["article_id"])
                if not art or art["module"] != mid:
                    continue
                if GRADE_RANK[art["grade"]] > max_rank or (kind and art["kind"] != kind):
                    continue
                score = r["score"] * (0.7 if art["status"] == "imported" else 1.0)  # bm25: lower is better
                if art["kind"] == "checklist" and kind != "checklist":
                    score *= 0.75            # checklists mention many topics in passing
                hits.append({**art, "heading": r["heading"], "text": r["text"], "score": score,
                             "_rowid": r["rowid"], "_mid": mid})
        # Boost passages and articles that contain more of the question's words.
        toks = [t for t in re.findall(r"\w+", q.lower()) if t not in STOP and len(t) > 2]
        pats = [(t, " " + t[:max(4, len(t) - 2)]) for t in toks]      # word-start prefix checks
        for h in hits:
            hay = f" {h['title']} {h['heading']} {h['text']} {' '.join(h['tags'])}".lower()
            h["matched"] = {t for t, pre in pats if pre in hay}
            h["coverage"] = len(h["matched"])
        n = max(1, len(toks))
        # bm25 is negative (lower is better); covering more of the question's words matters most.
        rank = lambda h: h["score"] * (0.1 + (h["coverage"] / n) ** 1.5)
        hits.sort(key=rank)
        if per_article:
            # Score whole articles: best chunk plus a share of every other matching chunk,
            # so a long article that is all about the topic beats a passing mention.
            best, extra, words = {}, {}, {}
            for h in hits:
                words.setdefault(h["id"], set()).update(h["matched"])
                if h["id"] not in best:
                    best[h["id"]] = h
                else:
                    extra[h["id"]] = extra.get(h["id"], 0.0) + h["score"]
            for aid, h in best.items():
                h["score"] = h["score"] + max(0.35 * extra.get(aid, 0.0), h["score"])  # capped at 2x the best passage
                h["coverage"] = len(words[aid])        # words matched anywhere in the article
            hits = sorted(best.values(), key=rank)
        hits = hits[:limit]
        # Highlighted snippets only for the results we return (snippet() is the slow part).
        for h in hits:
            try:
                row = self.modules[h["_mid"]]["db"].execute(
                    "SELECT snippet(chunks, 3, char(2), char(3), ' … ', 24) FROM chunks "
                    "WHERE chunks MATCH ? AND rowid = ?", (expr, h["_rowid"])).fetchone()
                h["snippet"] = row[0] if row else h["text"][:200]
            except (sqlite3.OperationalError, sqlite3.ProgrammingError):
                h["snippet"] = h["text"][:200]
        return hits

    # ---------- articles ----------
    def article(self, art_id):
        art = self.index.get(art_id)
        if not art:
            return None
        db = self.modules[art["module"]]["db"]
        row = db.execute("SELECT * FROM articles WHERE id = ?", (art_id,)).fetchone()
        titles = {d: self.index[d]["title"] for d in WIKILINK.findall(row["body"]) if d in self.index}
        return {
            **art, "body": row["body"], "caution": row["caution"],
            "sources": json.loads(row["sources"] or "[]"), "link_titles": titles,
            "module_title": self.modules[art["module"]]["meta"]["title"],
            "module_color": self.modules[art["module"]]["meta"]["color"],
        }

    def graph(self, art_id, max_nodes=12):
        art = self.index.get(art_id)
        if not art:
            return None
        picked, reasons = [], {}
        for d in sorted(self.outlinks.get(art_id, ())):
            picked.append(d); reasons[d] = "links to"
        for s in sorted(self.backlinks.get(art_id, ())):
            if s not in reasons:
                picked.append(s); reasons[s] = "linked from"
        tags = set(art["tags"])
        shared = []
        for other in self.index.values():
            if other["id"] == art_id or other["id"] in reasons:
                continue
            n = len(tags & set(other["tags"]))
            if n:
                shared.append((-n, other["module"] != art["module"], other["title"], other["id"]))
        for _, _, _, oid in sorted(shared):
            picked.append(oid); reasons[oid] = "shares topics"
        picked = picked[:max_nodes - 1]
        nodes = [{"id": art_id, "title": art["title"], "module": art["module"], "center": True}]
        nodes += [{"id": p, "title": self.index[p]["title"], "module": self.index[p]["module"],
                   "reason": reasons[p]} for p in picked]
        return {"nodes": nodes, "colors": {m: v["meta"]["color"] for m, v in self.modules.items()}}

    def browse(self, module=None, kind=None):
        items = [a for a in self.index.values()
                 if (not module or a["module"] == module) and (not kind or a["kind"] == kind)]
        return sorted(items, key=lambda a: (a["module"], a["kind"] != "article", a["title"]))

    def asset(self, module, name):
        mod = self.modules.get(module)
        if not mod:
            return None
        return mod["db"].execute("SELECT mime, data FROM assets WHERE name = ?", (name,)).fetchone()

    def tile(self, map_id, z, x, y):
        m = self.maps.get(map_id)
        if not m:
            return None
        tms_y = (1 << z) - 1 - y
        row = m["db"].execute(
            "SELECT tile_data FROM tiles WHERE zoom_level=? AND tile_column=? AND tile_row=?",
            (z, x, tms_y)).fetchone()
        return (row[0], m["info"]["format"]) if row else None


# ---------- optional local AI via Ollama ----------
def ollama_models():
    try:
        with urllib.request.urlopen(f"{OLLAMA}/api/tags", timeout=1.5) as r:
            models = json.load(r).get("models", [])
        # Cloud-hosted models would send questions off this machine: never offer them.
        return [m["name"] for m in models
                if not m.get("remote_host") and "cloud" not in m["name"].split(":")[-1]]
    except Exception:
        return None


def pick_model(models, wanted=None):
    if wanted and wanted in models:
        return wanted
    env = os.environ.get("LANTERN_MODEL")
    if env and env in models:
        return env
    for pref in ("llama3", "qwen", "gemma", "mistral", "phi"):
        for m in models:
            if m.startswith(pref):
                return m
    return models[0] if models else None


SYSTEM_PROMPT = """You are the answer engine for Lantern, an offline field library.
Answer ONLY from the numbered passages provided. Cite passages like [1] or [2][3] after each claim.
If the passages do not contain the answer, say so plainly. Do not use outside knowledge.
Each passage shows an evidence grade: A = official or consensus guidance, B = established practice,
C = traditional or anecdotal. Prefer A and B. When you use a C passage, say that the evidence is weak.
For medical, electrical or chemical hazards, keep every safety warning from the passages and say
when professional help or emergency services are needed. Be concise and practical: steps beat essays.
Write plain text with simple numbered or dashed lists. Do not use LaTeX, dollar-sign math or tables;
write formulas plainly, for example R = (Vs - Vf) / I."""


def ask(lib, question, model=None, grade="C"):
    hits = lib.search(question, grade=grade, limit=6, per_article=False)
    sources = [{"n": i + 1, "id": h["id"], "title": h["title"], "heading": h["heading"],
                "grade": h["grade"], "module": h["module"], "status": h["status"], "text": h["text"][:1400]}
               for i, h in enumerate(hits)]
    models = ollama_models()
    if not models:
        return {"ai": False, "answer": None, "sources": sources,
                "note": "Local AI is off. Showing the most relevant passages instead."}
    use = pick_model(models, model)
    context = "\n\n".join(
        f"[{s['n']}] (grade {s['grade']}{', imported, unreviewed' if s['status'] == 'imported' else ''}) {s['title']}{' / ' + s['heading'] if s['heading'] else ''}\n{s['text']}"
        for s in sources) or "(no passages found)"
    payload = {
        "model": use, "stream": False, "think": False, "options": {"temperature": 0.2},
        "messages": [{"role": "system", "content": SYSTEM_PROMPT},
                     {"role": "user", "content": f"Passages:\n{context}\n\nQuestion: {question}"}],
    }

    def call(p):
        req = urllib.request.Request(f"{OLLAMA}/api/chat", data=json.dumps(p).encode(),
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=300) as r:
            return json.load(r)["message"]["content"]

    try:
        try:
            answer = call(payload)
        except urllib.error.HTTPError as exc:
            if exc.code != 400:
                raise
            payload.pop("think")  # older Ollama or a model without thinking support
            answer = call(payload)
        answer = re.sub(r"<think>.*?</think>\s*", "", answer, flags=re.S).strip()
        return {"ai": True, "model": use, "answer": answer, "sources": sources}
    except Exception as exc:
        return {"ai": False, "answer": None, "sources": sources, "note": f"Local AI failed: {exc}"}


# ---------- module catalog (download modules from the GitHub release) ----------
_catalog = {"data": None}


def version_tuple(v):
    return tuple(int(x) for x in re.findall(r"\d+", str(v))[:3]) or (0,)


def fetch_catalog():
    req = urllib.request.Request(CATALOG_URL, headers={"User-Agent": f"Lantern/{VERSION}"})
    with urllib.request.urlopen(req, timeout=15) as r:
        data = json.load(r)
    _catalog["data"] = data
    return data


def catalog_view():
    try:
        data = fetch_catalog()
    except Exception as exc:
        reason = getattr(exc, "reason", None) or exc
        return {"online": False, "error": "Can't reach the module download page right now: you may be offline. "
                                          "Installed modules keep working. To add modules without internet, copy "
                                          ".lkm files into the modules folder shown below.",
                "detail": str(reason)[:200],
                "installed": [m["meta"] for m in LIB.modules.values()], "folder": str(MODULES)}
    out = []
    for m in data.get("modules", []):
        mine = LIB.modules.get(m["id"])
        have = mine["meta"].get("version") if mine else None
        out.append({**m, "installed_version": have,
                    "update": bool(have and version_tuple(m["version"]) > version_tuple(have))})
    return {"online": True, "release": data.get("release"), "app_version": data.get("app_version"),
            "this_version": VERSION, "modules": out,
            "installed": [m["meta"] for m in LIB.modules.values()], "folder": str(MODULES)}


def install_module(mid):
    data = _catalog["data"] or fetch_catalog()
    entry = next((m for m in data.get("modules", []) if m["id"] == mid), None)
    if not entry:
        raise ValueError(f"{mid} is not in the catalog")
    local_test = entry["url"].startswith(("http://127.0.0.1", "http://localhost"))
    if not re.fullmatch(r"[a-z0-9][a-z0-9\-]*", mid) or not (entry["url"].startswith("https://") or local_test):
        raise ValueError("bad catalog entry")
    final = MODULES / f"{mid}.lkm"
    part = MODULES / f"{mid}.lkm.part"
    sha = hashlib.sha256()
    req = urllib.request.Request(entry["url"], headers={"User-Agent": f"Lantern/{VERSION}"})
    with urllib.request.urlopen(req, timeout=60) as r, open(part, "wb") as out:
        while chunk := r.read(1 << 16):
            sha.update(chunk)
            out.write(chunk)
    try:
        if entry.get("sha256") and sha.hexdigest() != entry["sha256"]:
            raise ValueError("download was corrupted (checksum mismatch); please try again")
        check = connect(part)
        got = check.execute("SELECT value FROM meta WHERE key='id'").fetchone()
        check.close()
        if not got or got[0] != mid:
            raise ValueError("downloaded file is not the expected Lantern module")
        with LIB.lock:
            mod = LIB.modules.get(mid)
            if mod:
                mod["db"].close()
            os.replace(part, final)
    finally:
        if part.exists():
            part.unlink()
    LIB.reload()
    return {"ok": True, "id": mid, "version": entry["version"]}


def remove_module(mid):
    mod = LIB.modules.get(mid)
    if not mod:
        raise ValueError(f"{mid} is not installed")
    with LIB.lock:
        mod["db"].close()
        Path(mod["path"]).unlink()
    LIB.reload()
    return {"ok": True, "id": mid}


# ---------- HTTP ----------
class Server(ThreadingHTTPServer):
    # On Windows SO_REUSEADDR lets a second process bind a port that is already in use.
    allow_reuse_address = os.name != "nt"
    daemon_threads = True


LIB = None
STATIC_TYPES = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8",
                ".css": "text/css; charset=utf-8", ".svg": "image/svg+xml", ".png": "image/png",
                ".ico": "image/x-icon", ".json": "application/json"}
TILE_TYPES = {"png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg", "webp": "image/webp"}


class Handler(BaseHTTPRequestHandler):
    server_version = f"Lantern/{VERSION}"

    def log_message(self, fmt, *args):
        if os.environ.get("LANTERN_LOG"):
            super().log_message(fmt, *args)

    def send(self, code, data, ctype="application/json", cache=False):
        if not isinstance(data, (bytes, bytearray)):
            data = json.dumps(data).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "max-age=86400" if cache else "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        url = urllib.parse.urlparse(self.path)
        qs = {k: v[0] for k, v in urllib.parse.parse_qs(url.query).items()}
        parts = [urllib.parse.unquote(p) for p in url.path.strip("/").split("/") if p]
        try:
            if not parts or parts[0] != "api":
                return self.static(url.path)
            route = parts[1] if len(parts) > 1 else ""
            if route == "modules":
                return self.send(200, {"modules": [m["meta"] for m in LIB.modules.values()],
                                       "maps": [m["info"] for m in LIB.maps.values()]})
            if route == "search":
                q = qs.get("q", "").strip()
                hits = LIB.search(q, qs.get("module") or None, qs.get("grade", "C"), qs.get("kind") or None) if q else []
                for h in hits:
                    for k in ("text", "matched", "_rowid", "_mid"):
                        h.pop(k, None)
                return self.send(200, {"q": q, "results": hits})
            if route == "article" and len(parts) == 3:
                art = LIB.article(parts[2])
                return self.send(200, art) if art else self.send(404, {"error": "not found"})
            if route == "graph" and len(parts) == 3:
                g = LIB.graph(parts[2])
                return self.send(200, g) if g else self.send(404, {"error": "not found"})
            if route == "browse":
                return self.send(200, {"items": LIB.browse(qs.get("module") or None, qs.get("kind") or None)})
            if route == "asset" and len(parts) == 4:
                row = LIB.asset(parts[2], parts[3])
                if not row:
                    return self.send(404, {"error": "not found"})
                csp = row["mime"] == "image/svg+xml"
                self.send_response(200)
                self.send_header("Content-Type", row["mime"])
                self.send_header("Content-Length", str(len(row["data"])))
                self.send_header("Cache-Control", "max-age=86400")
                if csp:
                    self.send_header("Content-Security-Policy", "default-src 'none'; style-src 'unsafe-inline'")
                self.end_headers()
                return self.wfile.write(row["data"])
            if route == "tiles" and len(parts) == 6:
                z, x, y = int(parts[3]), int(parts[4]), int(parts[5].split(".")[0])
                t = LIB.tile(parts[2], z, x, y)
                if not t:
                    return self.send(404, b"", "text/plain")
                return self.send(200, t[0], TILE_TYPES.get(t[1], "application/octet-stream"), cache=True)
            if route == "ai":
                models = ollama_models()
                return self.send(200, {"available": bool(models), "models": models or [],
                                       "default": pick_model(models) if models else None, "host": OLLAMA})
            if route == "catalog":
                return self.send(200, catalog_view())
            if route == "version":
                return self.send(200, {"version": VERSION, "frozen": FROZEN, "modules_folder": str(MODULES)})
            if route == "reload":
                LIB.reload()
                return self.send(200, {"ok": True, "modules": len(LIB.modules), "maps": len(LIB.maps)})
            return self.send(404, {"error": "unknown endpoint"})
        except (ValueError, KeyError) as exc:
            return self.send(400, {"error": str(exc)})

    def same_origin(self):
        """Block other websites from driving this local server (CSRF / DNS rebinding)."""
        if "application/json" not in self.headers.get("Content-Type", ""):
            return False
        origin = self.headers.get("Origin")
        host = self.headers.get("Host", "")
        if origin and urllib.parse.urlparse(origin).netloc != host:
            return False
        return True

    def do_POST(self):
        if self.path not in ("/api/ask", "/api/install", "/api/remove"):
            return self.send(404, {"error": "unknown endpoint"})
        if not self.same_origin():
            return self.send(403, {"error": "forbidden"})
        length = min(int(self.headers.get("Content-Length", 0)), 20000)
        try:
            body = json.loads(self.rfile.read(length) or b"{}")
        except json.JSONDecodeError:
            return self.send(400, {"error": "bad json"})
        if self.path in ("/api/install", "/api/remove"):
            try:
                fn = install_module if self.path == "/api/install" else remove_module
                return self.send(200, fn(str(body.get("id", ""))))
            except Exception as exc:
                return self.send(400, {"error": str(exc)})
        q = str(body.get("q", "")).strip()[:1000]
        if not q:
            return self.send(400, {"error": "empty question"})
        return self.send(200, ask(LIB, q, body.get("model"), body.get("grade", "C")))

    def static(self, path):
        rel = "index.html" if path in ("", "/") else path.lstrip("/")
        target = (WEB / rel).resolve()
        if WEB not in target.parents and target != WEB or not target.is_file():
            return self.send(404, b"not found", "text/plain")
        ctype = STATIC_TYPES.get(target.suffix, "application/octet-stream")
        return self.send(200, target.read_bytes(), ctype)


def already_running(port):
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/version", timeout=1.5) as r:
            return "version" in json.load(r)
    except Exception:
        return False


def main():
    global LIB
    ap = argparse.ArgumentParser(description="Lantern offline field library")
    ap.add_argument("--port", type=int, default=8787)
    ap.add_argument("--host", default="127.0.0.1", help="use 0.0.0.0 to share on your local network")
    ap.add_argument("--no-browser", action="store_true")
    args = ap.parse_args()
    MODULES.mkdir(exist_ok=True)
    MAPS.mkdir(exist_ok=True)
    for stale in MODULES.glob("*.part"):
        stale.unlink(missing_ok=True)
    LIB = Library()
    total = sum(m["meta"]["articles"] for m in LIB.modules.values())
    print(f"Lantern {VERSION}: {len(LIB.modules)} modules, {total} articles, {len(LIB.maps)} maps")
    print(f"Modules folder: {MODULES}")
    if not LIB.modules:
        print("No modules installed yet: open the Modules page in the app to download them.")
    if already_running(args.port):
        url = f"http://127.0.0.1:{args.port}/"
        print(f"Lantern is already running at {url}. Opening it.")
        if not args.no_browser:
            webbrowser.open(url)
        return 0
    httpd = None
    for port in range(args.port, args.port + 10):
        try:
            httpd = Server((args.host, port), Handler)
            break
        except OSError:
            if already_running(port):
                url = f"http://127.0.0.1:{port}/"
                print(f"Lantern is already running at {url}. Opening it.")
                if not args.no_browser:
                    webbrowser.open(url)
                return 0
    if httpd is None:
        print(f"No free port between {args.port} and {args.port + 9}. Try --port 9000.")
        return 1
    url = f"http://127.0.0.1:{httpd.server_address[1]}/"
    print(f"Lantern is running at {url}  (close this window or press Ctrl+C to stop)")
    if not args.no_browser:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nstopped")


if __name__ == "__main__":
    sys.exit(main())
