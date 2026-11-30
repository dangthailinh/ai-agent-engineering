"""Build all course and catalog pages. Run with Python 3.9+."""
from datetime import date
from html import escape as e
import json
from math import ceil
from pathlib import Path

from layout import icon, intro, shell

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs"
DATA = json.loads((ROOT / "content/roadmap.json").read_text(encoding="utf-8"))
CHAPTERS = DATA["chapters"]
LESSONS = [item for chapter in CHAPTERS for item in chapter["lessons"]]
NUM = {item["slug"]: n for n, item in enumerate(LESSONS, 1)}
CHAPTER = {item["slug"]: (n, chapter) for n, chapter in enumerate(CHAPTERS, 1)
           for item in chapter["lessons"]}
PAGE_SIZE = 4


def write(route, active, title, description, body):
    dest = OUT / route / "index.html"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(shell(title, description, body, route, active, DATA["repo"]), encoding="utf-8")


def root_for(route):
    return "../" * route.count("/")


def lesson_url(item):
    return "bai/" + item["slug"] + "/"


def published(item):
    return bool(item.get("sections"))


def meta(item):
    number = NUM[item["slug"]]
    chapter_number, _ = CHAPTER[item["slug"]]
    status = "Đã đăng" if published(item) else "Đề cương"
    symbol = icon("book")
    if published(item) and item.get("published_at"):
        when = date.fromisoformat(item["published_at"])
        symbol = icon("calendar")
        status = f'Đã đăng <time datetime="{when.isoformat()}">{when:%d/%m/%Y}</time>'
    return (f'<div class="meta">{symbol}<span>{status} · Bài {number:02} · '
            f'Chương {chapter_number:02}</span></div>')


def rows(items, root):
    result = []
    for item in items:
        chapter = CHAPTER[item["slug"]][1]["title"]
        result.append(f'<li data-chapter="{e(chapter)}"><h2><a href="{root}{lesson_url(item)}">'
                      f'{e(item["title"])}</a></h2>{meta(item)}<p>{e(item["goal"])}</p></li>')
    return '<ul class="posts">' + ''.join(result) + '</ul>'


def catalog_route(section, number):
    return section if number == 1 else f"{section}trang/{number}/"


def pager(section, page, pages, root):
    if pages < 2:
        return ""
    def control(target, label, direction):
        content = icon(direction) + label if direction == "left" else label + icon(direction)
        if 1 <= target <= pages:
            href = root + catalog_route(section, target) or "./"
            return f'<a href="{href}">{content}</a>'
        return f'<span class="disabled" aria-disabled="true">{content}</span>'
    return (f'<nav class="pager" aria-label="Phân trang">{control(page-1,"Trước","left")}'
            f'<span aria-label="Trang {page} trên {pages}">{page} / {pages}</span>{control(page+1,"Sau","right")}</nav>')


def catalog(section, active, title, description, items):
    pages = max(1, ceil(len(items)/PAGE_SIZE))
    for idx in range(pages):
        route = catalog_route(section, idx+1)
        root = root_for(route)
        crumb = f"{title} (Trang {idx+1})" if pages > 1 else title
        listing = rows(items[idx*PAGE_SIZE:(idx+1)*PAGE_SIZE], root) if items else '<p>Chưa có bài trong mục này.</p>'
        body = (f'<main class="wrap listing" id="main"><div id="bai-hoc">'
                + intro(root, title, description, crumb) + listing + '</div>'
                + pager(section, idx+1, pages, root) + '</main>')
        write(route, active, crumb, description, body)


def chapters_page():
    parts = []
    for idx, chapter in enumerate(CHAPTERS, 1):
        links = ''.join(f'<li><a href="../{lesson_url(item)}">{e(item["title"])}</a></li>'
                        for item in chapter["lessons"])
        start = NUM[chapter["lessons"][0]["slug"]]
        parts.append(f'<section class="chapter" id="{chapter["slug"]}"><h2>Chương {idx:02} · '
                     f'{e(chapter["title"])}</h2><p>{e(chapter["desc"])}</p>'
                     f'<ol start="{start}">{links}</ol></section>')
    desc = "Học theo thứ tự từ nền tảng đến dự án cuối."
    write("chuong/", "chapters", "Chương", desc, '<main class="wrap" id="main">'
          + intro("../", "Chương", desc) + ''.join(parts) + '</main>')


def search_page():
    desc = "Tìm theo tên bài, tên chương hoặc nội dung mô tả."
    body = (intro("../", "Tìm kiếm", desc) +
            '<form class="search-box" role="search"><label class="sr" for="q">Từ khóa</label>'
            + icon("search") + '<input type="search" id="q" name="q" placeholder="Tìm bài học…" autocomplete="off">'
            '</form><p id="result-count" role="status"></p>'
            '<noscript><p>Danh sách đầy đủ bên dưới có thể tìm bằng chức năng tìm trên trang của trình duyệt.</p></noscript>'
            + rows(LESSONS, "../") + '<script src="../assets/search.js" defer></script>')
    write("tim-kiem/", "search", "Tìm kiếm", desc, '<main class="wrap" id="main">'+body+'</main>')


def video(item):
    name = item.get("video")
    if not name:
        return ""
    for ext in ("mp4","webp","vtt"):
        if not (OUT / "media" / f"{name}.{ext}").is_file():
            raise FileNotFoundError(f"Missing {name}.{ext}")
    url = "../../media/" + name
    return (f'<video controls playsinline preload="metadata" poster="{url}.webp"><source src="{url}.mp4" type="video/mp4">'
            f'<track kind="captions" src="{url}.vtt" srclang="vi" label="Tiếng Việt"></video>'
            f'<a href="{url}.mp4">Mở tệp MP4 ↗</a>')


def paragraphs(texts):
    return ''.join(f'<p>{e(p)}</p>' for p in texts)


def steps(items):
    if not items:
        return ""
    return '<ol>'+''.join(f'<li>{e(s)}</li>' for s in items)+'</ol>'


def article_sections(item):
    parts = [(s["title"], paragraphs(s.get("paras",[]))+steps(s.get("steps",[]))) for s in item.get("sections",[])]
    if item.get("video"):
        parts.append(("Video minh họa", video(item)))
    if item.get("summary"):
        parts.append(("Ghi chép sau bài học", paragraphs(item["summary"])))
    if item.get("exercise"):
        parts.append(("Bài tập thực hành", paragraphs([item["exercise"]])))
    if item.get("tasks"):
        parts.append(("Nội dung dự kiến", steps(item["tasks"]) +
                      "<p>Bản tổng hợp và video sẽ được bổ sung khi bài học được đăng.</p>"))
    if item.get("sources"):
        links = ''.join(f'<li><a href="{e(url)}">{e(name)} ↗</a></li>' for name,url in item["sources"])
        parts.append(("Tài liệu tham khảo", "<ul>"+links+"</ul>"))
    return parts


def lesson_page(item):
    num = NUM[item["slug"]]
    chapter_id, chapter = CHAPTER[item["slug"]]
    parts = article_sections(item)
    anchors = [(f"muc-{i}", title, html) for i,(title,html) in enumerate(parts,1)]
    sections = ''.join(f'<section id="{anchor}"><h2>{e(title)} <a class="permalink" href="#{anchor}" '
                       f'aria-label="Liên kết đến {e(title)}">#</a></h2>{html}</section>' for anchor,title,html in anchors)
    toc = ""
    if len(anchors)>1:
        links = ''.join(f'<li><a href="#{a}">{e(t)}</a></li>' for a,t,_ in anchors)
        toc = (f'<details class="toc"><summary>Mục lục</summary><nav aria-label="Mục lục"><ul>{links}</ul>'
               '<a href="#top" class="to-top">↑ Đầu trang</a></nav></details>')
    catalog_path = "../../" + catalog_route("", ceil(num/PAGE_SIZE))
    neighbors = []
    for index, label in [(num-2, "← Bài trước"),(num, "Bài tiếp theo →")]:
        if 0 <= index < len(LESSONS):
            other = LESSONS[index]
            neighbors.append(f'<a href="../../{lesson_url(other)}"><small>{label}</small>{e(other["title"])}</a>')
    body = (f'<main class="wrap reader" id="main"><a class="back" href="{catalog_path}#bai-hoc">{icon("back")} Danh mục bài học</a>'
            f'<article><h1>{e(item["title"])}</h1>{meta(item)}<div class="reading-body">{toc}<div class="prose">'
            f'<p>{e(item["goal"])}</p>{sections}</div></div></article><p class="chapter-link">'
            f'<a href="../../chuong/#{chapter["slug"]}"># Chương {chapter_id:02} · {e(chapter["title"])}</a></p>'
            f'<nav class="neighbors" aria-label="Bài liền kề">{"".join(neighbors)}</nav></main>')
    write(lesson_url(item), "lessons", item["title"], item["goal"], body)


if __name__ == "__main__":
    if len(NUM) != len(LESSONS):
        raise ValueError("Lesson slugs must be unique")
    catalog("", "lessons", "Bài học", "Lộ trình thực hành AI Agent Engineering bằng tiếng Việt.", LESSONS)
    catalog("da-dang/", "published", "Bài đã đăng", "Các bài đã có nội dung để đọc và thực hành.",
            [item for item in LESSONS if published(item)])
    catalog("de-cuong/", "plans", "Đề cương", "Nội dung dự kiến cho các bài tiếp theo trong lộ trình.",
            [item for item in LESSONS if not published(item)])
    chapters_page()
    search_page()
    for lesson in LESSONS:
        lesson_page(lesson)
