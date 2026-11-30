"""Collect first-party feeds into a persistent static catalog. Python 3.9+, stdlib only."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from hashlib import sha256
from html import unescape
from io import BytesIO
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.parse import urlsplit, urlunsplit
from urllib.request import Request, urlopen
import json
import gzip
import os
import re
import sys
import time
import xml.etree.ElementTree as ET
from reader_material import feed_reading, markdown_available, public_intro

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "docs/ban-tin/kho.json"
LIMIT = 6 * 1024 * 1024

def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))

def utcstamp(value):
    return value.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")

def date_of(text):
    if not text:
        return None
    for parse in (lambda v: datetime.fromisoformat(v.replace("Z", "+00:00")), parsedate_to_datetime):
        try:
            date = parse(text)
            return utcstamp(date) if date.tzinfo is not None else None
        except (ValueError, TypeError, OverflowError):
            pass
    return None

def source_url(value, host):
    parts = urlsplit(value or "")
    if parts.scheme != "https" or parts.netloc.lower() != host:
        return ""
    return urlunsplit(("https", host, parts.path, parts.query, ""))

TOPICS = [
    ("Harness", r"harness|orchestrat"),
    ("Đánh giá", r"benchmark|evaluat|verification|verifying|reasoning"),
    ("Agent Skills", r"\bskills?\b"),
    ("Agent", r"agent|tool call|function call|codex|chatbot"),
    ("Tài liệu và dữ liệu", r"retrieval|dataset|structured output|document|\brag\b|parquet"),
    ("Đa phương thức", r"speech|voice|video|\bvision|multimodal|audio|robotics"),
    ("Mô hình và suy luận", r"train|inference|quantiz|fine.tun|transformer|reinforcement|model|gemini|local ai"),
    ("Lập trình với AI", r"sdk|api\b|coding|software|prompt|developer"),
]
EDITORIAL_SKIP = re.compile(
    r"mass spec|genom|protein|cheminformat|malware|vulnerabilit|exploit|offensive cyber|cyber frontier|"
    r"penetration test|standard model on a lattice|strategic partnership|doubles revenue|sales teams|"
    r"rethinking what it can build|\bgovernment collaborate", re.I)

def discover(config, labels):
    for attempt in range(2):
        try:
            req = Request(config["feed"], headers={"User-Agent": "AIDEX-Library/1.0 (+https://github.com/dangthailinh/ai-agent-engineering)"})
            if urlsplit(config["feed"]).netloc == "api.github.com" and os.environ.get("GH_TOKEN"):
                req.add_unredirected_header("Authorization", "Bearer " + os.environ["GH_TOKEN"])
            with urlopen(req, timeout=20) as res:
                raw = res.read(LIMIT + 1)
            break
        except OSError:
            if attempt:
                raise
            time.sleep(1)
    if len(raw) > LIMIT:
        raise ValueError("Feed exceeds size limit")
    if raw.startswith(b"\x1f\x8b"):
        with gzip.GzipFile(fileobj=BytesIO(raw)) as stream:
            raw = stream.read(LIMIT + 1)
        if len(raw) > LIMIT:
            raise ValueError("Expanded feed exceeds size limit")
    rows = []
    if config["parser"] == "skills":
        for obj in json.loads(raw):
            if obj["type"] != "dir":
                continue
            slug = obj["name"]
            rows.append((labels.get(slug, slug), obj["html_url"], None, "Agent Skills",
                         {"note": f"Skill {slug} của Anthropic. Đọc hướng dẫn và tệp SKILL.md trên AIDEX.", "revision": obj["sha"]}))
    else:
        root = ET.fromstring(raw)
        entries = root.findall("./channel/item") if config["parser"] == "rss" else root.findall("{*}entry")
        if not entries:
            raise ValueError("Unrecognized or empty feed")
        for entry in entries:
            label = " ".join((entry.findtext("{*}title") or "").split())
            if not label or EDITORIAL_SKIP.search(label):
                continue
            link = entry.find("{*}link")
            if config["parser"] == "atom":
                link = next((el for el in entry.findall("{*}link") if el.get("rel","alternate") == "alternate"), None)
            if link is None:
                continue
            stamp = date_of(entry.findtext("{*}pubDate") or entry.findtext("{*}published") or entry.findtext("{*}updated"))
            topic = next((name for name, pattern in TOPICS if re.search(pattern, label, re.I)), None)
            if config["kind"] == "release":
                label = config["name"] + " · " + label
                topic = "SDK"
            if not topic and config["kind"] != "video":
                continue
            extras = {}
            description = entry.findtext("{*}description") or entry.findtext("{*}group/{*}description") or ""
            extras["reading"] = feed_reading(entry, config["kind"], description)
            plain = unescape(re.sub(r"<[^>]+>", " ", description)).strip().splitlines()
            words = plain[0].split() if plain else []
            if len(words) >= 5 and not any("http" in w for w in words[:16]):
                extras["excerpt"] = " ".join(words[:16]) + ("…" if len(words) > 16 else "")
            rows.append((label, link.get("href") or link.text, stamp, topic or "Kiến thức AI", extras))
            if len(rows) == 12:
                break
    items = []
    for title, url, published, topic, extras in rows:
        url = source_url(url, config["host"])
        if url:
            key = sha256(url.rstrip("/").encode()).hexdigest()[:24]
            items.append(dict(id=key, source=config["id"], title=title[:300], url=url, kind=config["kind"],
                              topic=topic, published=published, **extras))
    if not items and (rows or config["parser"] == "skills"):
        raise ValueError("No valid item URLs")
    return items

def refresh():
    sources = read_json(ROOT / "content/feed-sources.json")
    labels = read_json(ROOT / "content/skill-labels.json")
    previous = read_json(DEST) if DEST.exists() else {"items": [], "sources": []}
    archive = {r["id"]: r for r in previous["items"] if not r["id"].startswith("desk-")}
    old_sources = {s["id"]: s for s in previous["sources"]}
    now = utcstamp(datetime.now(timezone.utc))
    status = {}
    notes = read_json(ROOT / "content/reader-notes.json")
    with ThreadPoolExecutor(max_workers=8) as pool:
        jobs = {pool.submit(discover, src, labels): src for src in sources}
        for job in as_completed(jobs):
            src = jobs[job]
            key = src["id"]
            state = {k: src[k] for k in ("id", "name", "home")}
            try:
                batch = job.result()
            except (OSError, EOFError, ValueError, ET.ParseError, KeyError, TypeError) as exc:
                print(f"{key}: keeping archive ({type(exc).__name__}: {exc})", file=sys.stderr)
                state.update(ok=False, lastSuccess=old_sources.get(key, {}).get("lastSuccess"))
            else:
                for item in batch:
                    old = archive.get(item["id"], {})
                    if key == "hf":
                        item["originalMarkdown"] = old.get("originalMarkdown") or markdown_available(item["url"])
                    material = item.get("reading") or old.get("reading") or {}
                    if not material and item["id"] not in notes:
                        material = public_intro(item)
                    if material:
                        item["reading"] = material
                    item["seen"] = old.get("seen", now)
                    if item.get("revision"):
                        item["changed"] = now if old.get("revision") != item["revision"] else old.get("changed", now)
                    archive[item["id"]] = item
                state.update(ok=True, lastSuccess=now)
                print(f"{key}: {len(batch)} items")
            status[key] = state
    if not any(s["ok"] for s in status.values()) and not DEST.exists():
        raise RuntimeError("All sources failed during initial collection")
    picks = read_json(ROOT / "content/feed-picks.json")
    items = sorted(archive.values(), key=lambda r: r["id"])
    snapshot = dict(schema=1, checked=now, sources=[status[s["id"]] for s in sources], items=picks+items)
    DEST.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n", dir=DEST.parent, delete=False) as f:
        json.dump(snapshot, f, ensure_ascii=False, indent=1)
        f.write("\n")
    Path(f.name).replace(DEST)
    print(f"Archived {len(items)} external items and {len(picks)} editorial selections.")

if __name__ == "__main__":
    refresh()
