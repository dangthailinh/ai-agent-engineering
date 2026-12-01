"""Build all course and catalog pages. Run with Python 3.9+."""
from datetime import date
from html import escape as e
import json
from math import ceil
from pathlib import Path

from layout import icon, intro, shell
from feed_page import feed_page
from sdk_manual import build_manual

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs"
DATA = json.loads((ROOT / "content/roadmap.json").read_text(encoding="utf-8"))
SOURCES = json.loads((ROOT / "content/sources.json").read_text(encoding="utf-8"))
CHAPTERS = DATA["chapters"]
LESSONS = [item for chapter in CHAPTERS for item in chapter["lessons"]]
NUM = {item["slug"]: n for n, item in enumerate(LESSONS, 1)}
CHAPTER = {item["slug"]: (n, chapter) for n, chapter in enumerate(CHAPTERS, 1)
           for item in chapter["lessons"]}
PAGE_SIZE = 4


def write(route, active, title, description, body):
    dest = OUT / route / "index.html"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(shell(title, description, body, route, active, DATA["repo"], DATA["title"]), encoding="utf-8")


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
        listing = rows(items[idx*PAGE_SIZE:(idx+1)*PAGE_SIZE], root) if items else (
            '<p>Tất cả bài trong lộ trình đã được đăng. '
            f'<a class="back" href="{root}chuong/">Xem lộ trình theo chương →</a></p>')
        spotlight = ""
        if active == "lessons" and idx == 0 and DATA.get("featured_lesson"):
            featured = LESSONS[NUM[DATA["featured_lesson"]]-1]
            spotlight = ('<p class="video-feature"><a href="openai-agents-sdk/">OpenAI Agents SDK · Đọc tài liệu tiếng Việt →</a></p>'
                         '<p class="video-feature"><a href="ban-tin/">Bản tin AI · Xem kiến thức mới từ nhiều nguồn →</a></p>'
                         '<p class="video-feature"><a href="ky-nang/">Chọn bài theo kỹ năng →</a></p>'
                         f'<p class="video-feature"><a href="{lesson_url(featured)}">'
                         f'Video chuyên đề · {e(featured["title"])}</a></p>')
            advanced = LESSONS[NUM[DATA["advanced_start"]]-1]
            spotlight += (f'<p class="video-feature"><a href="{lesson_url(advanced)}">'
                          f'Học chuyên sâu · {e(advanced["title"])}</a></p>')
        body = (f'<main class="wrap listing" id="main"><div id="bai-hoc">'
                + intro(root, title, description, crumb) + spotlight + listing + '</div>'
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
    desc = "Lộ trình AI Agent Engineering, từ vòng lặp của một agent đến harness engineering và các ứng dụng thực tế."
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


def skill_directory():
    groups = json.loads((ROOT / "content/skills.json").read_text(encoding="utf-8"))
    desc = "Chọn việc bạn muốn làm để tìm bài học và ví dụ thực hành."
    parts = [intro("../", "Kỹ năng AI", desc)]
    for group in groups:
        links = []
        for slug in group["lessons"]:
            item = LESSONS[NUM[slug] - 1]
            links.append(f'<li><a href="../{lesson_url(item)}">{e(item["title"])}</a></li>')
        parts.append(f'<section class="chapter" id="{e(group["slug"])}"><h2>{e(group["title"])}</h2>'
                     f'<p>{e(group["description"])}</p><ul>{"".join(links)}</ul></section>')
    write("ky-nang/", "skills", "Kỹ năng AI", desc, '<main class="wrap" id="main">' + ''.join(parts) + '</main>')


def library_page():
    description = "Tài liệu gốc theo chương, kèm mục tiếng Việt để đọc song song."
    groups = []
    for number, chapter in enumerate(CHAPTERS, 1):
        references = {}
        for lesson in chapter["lessons"]:
            offset = 2 if lesson.get("video_url") else 1
            for index, section in enumerate(lesson.get("sections", []), offset):
                for key in section.get("refs", []):
                    label, url = SOURCES[key]
                    references.setdefault(url, (label, lesson_url(lesson) + f"#muc-{index}", section["title"]))
            for label, url in lesson.get("sources", []):
                references.setdefault(url, (label, lesson_url(lesson), lesson["title"]))
        if not references:
            continue
        first_key, why = chapter["reading_start"]
        label, url = SOURCES[first_key]
        _, anchor, section_title = references[url]
        entries = []
        for href, (name, target, title) in references.items():
            if href != url:
                entries.append(f'<li><a href="{e(href)}">{e(name)} ↗</a>'
                               f'<small><a href="../{e(target)}">Đọc cùng bài · {e(title)}</a></small></li>')
        more = (f'<details><summary>{len(entries)} nguồn khác trong chương</summary>'
                f'<ul>{"".join(entries)}</ul></details>') if entries else ""
        groups.append(f'<section class="chapter library-group" id="{e(chapter["slug"])}">'
                      f'<h2>Chương {number:02} · {e(chapter["title"])}</h2>'
                      f'<p><a href="{e(url)}">{e(label)} ↗</a></p><p>{e(why)}</p>'
                      f'<small><a href="../{e(anchor)}">Đọc cùng bài · {e(section_title)}</a></small>{more}</section>')
    shortcuts = ''.join(f'<li><a href="#{e(c["slug"])}">{e(c["title"])}</a></li>' for c in CHAPTERS)
    index = (f'<details class="library-index"><summary>Chọn chương để đọc</summary>'
             f'<nav aria-label="Chọn tài liệu theo chương"><ol>{shortcuts}</ol></nav></details>')
    write("tai-lieu/", "library", "Thư viện tài liệu", description,
          '<main class="wrap" id="main">' + intro("../", "Thư viện tài liệu", description) +
          '<p class="video-feature"><a href="../openai-agents-sdk/muc-luc/">OpenAI Agents SDK tiếng Việt · Từ Intro đến Extensions →</a></p>' +
          index + ''.join(groups) + '</main>')


def video(item):
    name = item.get("video")
    if not name:
        return ""
    if item.get("video_url"):
        return course_player(item)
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


def clock_label(seconds):
    minutes, second = divmod(int(seconds), 60)
    return f"{minutes:02}:{second:02}"


def seek_link(seconds):
    label = clock_label(seconds)
    return (f'<a class="seek" data-seek="{seconds}" href="?t={seconds}#video-khoa-hoc" '
            f'aria-label="Xem video từ {label}">{label}</a>')


def course_player(item):
    sections = item["sections"]
    duration = item["duration_seconds"]
    starts = [s["start"] for s in sections]
    if starts[0] != 0 or starts != sorted(set(starts)) or starts[-1] >= duration:
        raise ValueError("Video chapters must start at zero and increase within the duration")
    cues = ["WEBVTT", ""]
    def stamp(seconds):
        whole = int(seconds)
        return f"{whole//3600:02}:{whole//60%60:02}:{whole%60:02}.{round((seconds-whole)*1000):03}"
    for s, end in zip(sections, [*starts[1:], duration]):
        if any(not s["start"] <= t < end for t, _, _ in s.get("moments", [])):
            raise ValueError(f'Video timestamp outside section: {s["title"]}')
        cues.extend([f'{stamp(s["start"])} --> {stamp(end)}', s["title"], ""])
    name = item["video"]
    if not (OUT/"media"/f"{name}.webp").is_file():
        raise FileNotFoundError(f"Missing video poster for {name}")
    (OUT/"media"/f"{name}-chapters.vtt").write_text("\n".join(cues), encoding="utf-8")
    src = e(item["video_url"])
    links = ''.join(f'<li>{seek_link(s["start"])} <a href="#muc-{i}">{e(s["title"])}</a></li>'
                    for i,s in enumerate(sections, 2))
    return (f'<video id="video-khoa-hoc" controls playsinline preload="metadata" poster="../../media/{name}.webp">'
            f'<source src="{src}" type="video/mp4"><track kind="chapters" src="../../media/{name}-chapters.vtt" '
            f'srclang="vi" label="Các phần trong video"></video><p class="video-source">'
            f'Tiếng Anh · {int(duration)//3600}:{int(duration)//60%60:02}:{int(duration)%60:02} · '
            f'<a href="{src}">Tải MP4 gốc trên GitHub</a></p>'
            f'<ol class="video-index">{links}</ol><script src="../../assets/video-seek.js" defer></script>')


def learning_material(section):
    blocks = []
    if section.get("flow"):
        caption, stages = section["flow"]
        cards = ''.join(f'<li><strong>{e(label)}</strong><span>{e(detail)}</span></li>'
                        for label, detail in stages)
        blocks.append(f'<figure class="flow"><figcaption>{e(caption)}</figcaption><ol>{cards}</ol></figure>')
    if section.get("table"):
        caption, headers, records = section["table"]
        head = ''.join(f'<th scope="col">{e(h)}</th>' for h in headers)
        rows_html = ''.join('<tr>'+''.join(f'<td>{e(v)}</td>' for v in row)+'</tr>' for row in records)
        blocks.append(f'<div class="data-table"><table><caption>{e(caption)}</caption>'
                      f'<thead><tr>{head}</tr></thead><tbody>{rows_html}</tbody></table></div>')
    if section.get("code"):
        blocks.append(f'<pre><code>{e(section["code"])}</code></pre>')
    if section.get("example"):
        name = section["example"]
        source = (OUT / "vi-du" / name).read_text(encoding="utf-8").strip()
        blocks.append(f'<details class="solution" open><summary>Mã nguồn · {e(name)}</summary>'
                      f'<pre><code>{e(source)}</code></pre></details>'
                      f'<p><a download href="../../vi-du/{e(name)}">Tải {e(name)}</a></p>')
    if section.get("check"):
        question, answer = section["check"]
        blocks.append(f'<p><strong>Tự kiểm tra.</strong> {e(question)}</p>'
                      f'<details class="solution"><summary>Đối chiếu lời giải</summary><p>{e(answer)}</p></details>')
    if "clip" in section:
        seconds, label = section["clip"]
        clip_url = "../../bai/" + DATA["featured_lesson"] + f'/?t={seconds}#video-khoa-hoc'
        blocks.append(f'<p><a href="{clip_url}">Xem video ở {clock_label(seconds)} · {e(label)}</a></p>')
    if section.get("refs"):
        links = []
        for key in section["refs"]:
            label, url = SOURCES[key]
            links.append(f'<a href="{e(url)}">{e(label)}</a>')
        blocks.append('<div class="source-note"><span>Đọc nguồn</span> ' + ' · '.join(links) + '</div>')
    return ''.join(blocks)


def article_sections(item):
    parts = []
    if item.get("video_url"):
        parts.append(("Video và mốc thời gian", video(item)))
    for s in item.get("sections", []):
        html = paragraphs(s.get("paras", [])) + steps(s.get("steps", []))
        if s.get("moments"):
            points = ''.join(f'<li>{seek_link(t)} <strong>{e(label)}.</strong> {e(note)}</li>'
                             for t,label,note in s["moments"])
            html += f'<ul class="video-notes">{points}</ul>'
        if s.get("practice"):
            html += '<p class="video-practice"><strong>Thử áp dụng.</strong> '+e(s["practice"])+'</p>'
        html += learning_material(s)
        parts.append((s["title"], html))
    if item.get("video") and not item.get("video_url"):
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
            f'<a href="../../chuong/#{chapter["slug"]}"># Chương {chapter_id:02} · {e(chapter["title"])}</a>'
            f' · <a href="../../tai-lieu/#{chapter["slug"]}">Tài liệu của chương</a></p>'
            f'<nav class="neighbors" aria-label="Bài liền kề">{"".join(neighbors)}</nav></main>')
    write(lesson_url(item), "lessons", item["title"], item["goal"], body)


if __name__ == "__main__":
    if len(NUM) != len(LESSONS):
        raise ValueError("Lesson slugs must be unique")
    catalog("", "lessons", "Thư viện kỹ năng AI", "Bài học, mã mẫu và tài liệu tiếng Việt để xây trợ lý, xử lý tài liệu và tự động hóa công việc với AI.", LESSONS)
    catalog("da-dang/", "published", "Bài đã đăng", "Các bài đã có nội dung để đọc và thực hành.",
            [item for item in LESSONS if published(item)])
    catalog("de-cuong/", "plans", "Đề cương", "Nội dung dự kiến cho các bài tiếp theo trong lộ trình.",
            [item for item in LESSONS if not published(item)])
    if not any(not published(item) for item in LESSONS):
        # Keep bookmarks for the former second page of draft lessons usable.
        write("de-cuong/trang/2/", "plans", "Đề cương", "Các bài trong đề cương đã được đăng.",
              '<main class="wrap" id="main"><h1>Đề cương đã hoàn thành</h1>'
              '<p>Các bài trong danh sách này đã được đăng. <a class="back" href="../../../chuong/">'
              'Xem toàn bộ lộ trình →</a></p></main>')
    chapters_page()
    skill_directory()
    library_page()
    build_manual(write, ROOT)
    feed_page(write, ROOT)
    search_page()
    for lesson in LESSONS:
        lesson_page(lesson)
