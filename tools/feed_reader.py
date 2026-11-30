"""Render a permanent, standalone reading page for each feed record."""
from datetime import date
from html import escape as e
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
import json
import re

BASE = "../../../"
KINDS = {"article": "Bài viết", "release": "Bản phát hành", "skill": "Skill",
         "video": "Video", "image": "Hình ảnh", "guide": "Hướng dẫn"}
LESSON = {"Agent": "vong-lap-agent", "SDK": "agent-dau-tien", "RAG": "truy-xuat-tai-lieu",
          "Harness": "harness-engineering", "Agent Skills": "agent-skills", "Đánh giá": "danh-gia",
          "Tài liệu và dữ liệu": "truy-xuat-tai-lieu", "Đa phương thức": "chung-tu-da-phuong-thuc",
          "Lập trình với AI": "coding-agent"}

def inline(text):
    # Only local, editorial Markdown uses this deliberately small subset.
    html = e(text)
    html = re.sub(r"`([^`]+)`", r"<code>\1</code>", html)
    return re.sub(r"\[([^\]]+)\]\((https://[^\s)]+)\)", r'<a href="\2">\1</a>', html)

def worksheet(path):
    parts = []
    for block in path.read_text(encoding="utf-8").strip().split("\n\n"):
        lines = block.splitlines()
        if block.startswith("# "):
            continue
        if block.startswith("## "):
            parts.append(f"<h2>{inline(block[3:])}</h2>")
        elif block.startswith("- "):
            parts.append("<ul>" + "".join(f"<li>{inline(line[2:])}</li>" for line in lines) + "</ul>")
        elif block.startswith("|"):
            def cells(line, tag):
                scope = ' scope="col"' if tag == "th" else ""
                return "".join(f"<{tag}{scope}>{inline(v.strip())}</{tag}>" for v in line.strip("|").split("|"))
            rows = "".join("<tr>" + cells(line, "td") + "</tr>" for line in lines[2:])
            parts.append('<div class="reader-table" tabindex="0" role="region" aria-label="Bảng thực hành">'
                         f'<table><thead><tr>{cells(lines[0], "th")}</tr></thead><tbody>{rows}</tbody></table></div>')
        else:
            parts.append("<p>" + inline(block) + "</p>")
    return "".join(parts)

def youtube_player(row):
    url = urlsplit(row["url"])
    if url.hostname not in {"www.youtube.com", "youtube.com"}:
        return ""
    short = url.path.startswith("/shorts/")
    key = url.path.split("/")[-1] if short else parse_qs(url.query).get("v", [""])[0]
    if not re.fullmatch(r"[\w-]{11}", key, re.ASCII):
        return ""
    frame = "reader-frame short" if short else "reader-frame"
    return (f'<div class="{frame}"><iframe src="https://www.youtube-nocookie.com/embed/{key}" '
            f'title="{e(row["title"])}" allow="encrypted-media; picture-in-picture; fullscreen" '
            'referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe></div>'
            f'<small>Nếu trình phát bị giới hạn, <a href="{e(row["url"])}">xem trên YouTube ↗</a>.</small>')

def original_document(row):
    src = None
    label = "Đọc toàn văn gốc ngay tại đây"
    if row["source"] == "anthropic":
        slug = urlsplit(row["url"]).path.split("/")[-1]
        if re.fullmatch(r"[a-z0-9-]+", slug):
            src = f"https://raw.githubusercontent.com/anthropics/skills/main/skills/{slug}/SKILL.md"
            label = "Đọc SKILL.md gốc ngay tại đây"
    elif row["id"] == "desk-7":
        src = "https://raw.githubusercontent.com/agentskills/agentskills/main/docs/specification.mdx"
    elif row.get("originalMarkdown"):
        slug = urlsplit(row["url"]).path.removeprefix("/blog/")
        if row["source"] == "hf" and re.fullmatch(r"[a-z0-9-]+", slug):
            src = f"https://raw.githubusercontent.com/huggingface/blog/main/{slug}.md"
    if not src:
        return ""
    return (f'<details class="read-skill" data-document="{src}"><summary>{label}</summary>'
            '<p class="skill-status" role="status"></p><div class="skill-content" lang="en"></div>'
            f'<noscript><a href="{src}">Mở văn bản của tác giả</a></noscript></details>'
            f'<script defer src="{BASE}assets/vendor/markdown-it/markdown-it.min.js"></script>'
            f'<script defer src="{BASE}assets/skill-reader.js"></script>')

def local_material(row, docs, lessons):
    url = row["url"]
    file = row.get("file", "")
    if row["kind"] == "image":
        return (f'<figure><img src="{BASE}{e(file)}" width="640" height="520" alt="Quy trình RAG gồm tìm đoạn tài liệu, '
                'đưa đoạn vào ngữ cảnh và đối chiếu câu trả lời."></figure>'
                '<p>Trong ví dụ, người mua hỏi thời hạn đổi hàng. Hệ thống tìm đoạn 3 của chính sách C2, đưa đoạn này vào ngữ cảnh và trả lời kèm căn cứ. Nếu không tìm được chính sách áp dụng, câu trả lời cần nêu rõ dữ kiện còn thiếu.</p>')
    if file.endswith(".md"):
        return worksheet(docs / file)
    if file.endswith(".py"):
        return ('<p>Trong lab này, hàm chạy harness kiểm tra quyền tra đơn trước khi truy cập kho, giới hạn số lần thử và trả về trace cho từng ca. Đọc ba đầu vào ở cuối tệp rồi dự đoán kết quả.</p>'
                f'<pre tabindex="0"><code>{e((docs / file).read_text(encoding="utf-8"))}</code></pre>')
    lesson = lessons[url.strip("/").split("/")[-1]]
    name = lesson["video"]
    src = e(lesson.get("video_url") or BASE + file)
    media = BASE + "media/" + name
    track = (f'<track kind="chapters" src="{media}-chapters.vtt" srclang="vi" label="Chương">'
             if lesson.get("video_url") else f'<track kind="captions" src="{media}.vtt" srclang="vi" label="Tiếng Việt">')
    parts = [f'<video controls playsinline preload="metadata" poster="{media}.webp" id="video-khoa-hoc">'
             f'<source src="{src}" type="video/mp4">{track}</video>']
    for section in lesson["sections"]:
        at = ""
        if "start" in section:
            seconds = int(section["start"])
            at = f'<a class="reader-time" data-seek="{seconds}" href="?t={seconds}#video-khoa-hoc">{seconds//60:02}:{seconds%60:02}</a> '
        parts.append(f'<h2>{at}{e(section["title"])}</h2>')
        parts.extend(f'<p>{e(para)}</p>' for para in section.get("paras", []))
    if lesson.get("video_url"):
        parts.append(f'<script defer src="{BASE}assets/video-seek.js"></script>')
    return "".join(parts)

def render_readers(write, root, data):
    docs = root / "docs"
    content = root / "content"
    notes = {}
    for filename in ("reader-notes.json", "reader-media-releases.json"):
        notes.update(json.loads((content / filename).read_text(encoding="utf-8")))
    roadmap = json.loads((content / "roadmap.json").read_text(encoding="utf-8"))
    lessons = {lesson["slug"]: lesson for ch in roadmap["chapters"] for lesson in ch["lessons"]}
    names = {s["id"]: s["name"] for s in data["sources"]}
    names.update(aidex="AIDEX", spec="Agent Skills")
    for row in data["items"]:
        key = row["id"]
        if not re.fullmatch(r"(desk-\d+|[0-9a-f]{24})", key):
            raise ValueError("Invalid reader ID")
        note = notes.get(key, {})
        material = row.get("reading", {})
        name = names[row["source"]]
        title = row["title"]
        kind = KINDS[row["kind"]]
        stamp = row.get("published") or row.get("changed") or row.get("seen")
        when = ""
        if stamp:
            dd = date.fromisoformat(stamp[:10])
            label = "Ngày đăng" if row.get("published") else "Ghi nhận"
            when = f' · {label} <time datetime="{dd}">{dd:%d/%m/%Y}</time>'
        parts = []
        if row["source"] == "aidex":
            parts.append(local_material(row, docs, lessons))
        else:
            if row["kind"] == "video":
                parts.append(youtube_player(row))
            if note.get("body"):
                parts.append(f'<p class="reader-lead">{e(note["body"])}</p>')
            else:
                abstract = material.get("abstract") or row.get("excerpt")
                if abstract:
                    parts.append(f'<h2>Giới thiệu từ nguồn</h2><p lang="en">{e(abstract)}</p>')
                slug = LESSON.get(row["topic"], "vong-lap-agent")
                lesson = lessons[slug]
                parts.append(f'<h2>Đọc cùng bài {e(lesson["title"])}</h2>')
                for para in lesson["sections"][0].get("paras", [])[:2]:
                    parts.append(f'<p>{e(para)}</p>')
            if note.get("example"):
                parts.append(f'<h2>Yêu cầu mẫu</h2><blockquote>{e(note["example"])}</blockquote>')
            if note.get("practice"):
                parts.append(f'<h2>Thử áp dụng</h2><p>{e(note["practice"])}</p>')
            parts.append(original_document(row))
            if material.get("changes"):
                bullets = "".join(f'<li>{e(line)}</li>' for line in material["changes"])
                parts.append(f'<h2>Thay đổi từ nhà phát triển</h2><ul lang="en">{bullets}</ul>')
        actions = []
        def action(text, url, attrs=""):
            return f'<a {attrs} href="{e(url)}">{e(text)}</a>'
        if row["source"] != "aidex":
            actions.append(action("Xem nguồn gốc · " + name + " ↗", row["url"]))
        if row.get("file"):
            file = row["file"]
            actions.append(action("Tải " + Path(file).suffix[1:].upper() + " ↓", BASE + file, "download"))
        slug = row["url"].split("/")[1] if row["url"].startswith("bai/") else LESSON.get(row["topic"])
        if slug:
            actions.append(action("Bài học · " + lessons[slug]["title"], BASE + "bai/" + slug + "/"))
        if material.get("changes"):
            license_file = "google-adk" if row["source"] == "adk" else "openai-agents"
            actions.append(action("Giấy phép · " + name, "../../licenses/" + license_file + ".txt"))
        related = "".join(f"<li>{a}</li>" for a in actions)
        description = note.get("body") or row.get("note") or title
        badge = ("Tài liệu AIDEX" if row["source"] == "aidex" else
                 "Tóm lược AIDEX" if note and row["kind"] == "article" else "Bản đọc AIDEX")
        back = '<a class="read-back" href="../../" data-return-feed>← Về bản tin</a>'
        body = (f'<main class="wrap feed-reader" id="main">{back}<article>'
                f'<header class="read-heading"><p class="read-byline">{badge} · {e(kind)}</p><h1>{e(title)}</h1>'
                f'<p class="read-origin">{e(name)} · {e(row["topic"])}{when}</p></header>'
                f'<div class="read-body">{"".join(parts)}</div></article><aside class="read-related">'
                f'<h2>Tài liệu đi kèm</h2><ul>{related}</ul></aside>{back}</main>'
                f'<script defer src="{BASE}assets/feed-return.js"></script>')
        write("ban-tin/doc/" + key + "/", "feed", title, description[:190], body)
