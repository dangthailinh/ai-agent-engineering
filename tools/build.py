"""Generate the GitHub Pages site using only the Python standard library."""
import json
from html import escape as e
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs"
DATA = json.loads((ROOT / "content/roadmap.json").read_text(encoding="utf-8"))
CHAPTERS = DATA["chapters"]
LESSONS = [item for chapter in CHAPTERS for item in chapter["lessons"]]
NUM = {item["slug"]: n for n, item in enumerate(LESSONS, 1)}
REPO = DATA["repo"]
TITLE = DATA["title"]
MARK = '<span class="mark" aria-hidden="true"><i></i><i></i><i></i></span>'
ARROW = '<span aria-hidden="true">→</span>'


def published(lesson):
    return bool(lesson.get("sections"))


def lesson_url(lesson, prefix=""):
    return f'{prefix}bai/{lesson["slug"]}/'


def shell(title, description, body, prefix="", home=False):
    return f'''<!doctype html>
<html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)} · Agent Notes</title><meta name="description" content="{e(description)}">
<meta name="theme-color" content="#f8f7f2"><link rel="icon" href="{prefix}assets/icon.png">
<link rel="stylesheet" href="{prefix}assets/site.css"></head><body>
<a class="skip" href="#main">Đến nội dung</a>
<header><div class="wrap top"><a class="brand" href="{prefix or './'}">{MARK} Agent Notes</a>
<nav aria-label="Điều hướng chính"><a class="nav-road" href="{prefix or './'}" {'aria-current="page"' if home else ''}>Lộ trình</a>
<a href="{prefix}#bai-hoc">Bài học</a><a href="{REPO}" lang="en">GitHub <span aria-hidden="true">↗</span></a></nav></div></header>
{body}<footer><div class="wrap foot"><span class="foot-brand">{MARK} Agent Notes</span>
<span>Sổ tay AI Agent Engineering</span><a href="{REPO}">Mã nguồn trên GitHub ↗</a></div></footer></body></html>'''


def status(lesson):
    if published(lesson):
        return '<span class="status live"><i></i>Đã đăng</span>'
    return '<span class="status">Đề cương</span>'


def home_page():
    first = next(item for item in LESSONS if published(item))
    count = len(LESSONS)
    total_live = sum(map(published, LESSONS))
    groups = []
    for n,ch in enumerate(CHAPTERS,1):
        cards=[]
        for item in ch["lessons"]:
            num=NUM[item["slug"]]
            cards.append(f'''<a class="course" data-state="{'live' if published(item) else 'plan'}" href="{lesson_url(item)}">
<div class="course-meta"><span>Bài {num:02}</span>{status(item)}</div>
<h4>{e(item["title"])}</h4><p>{e(item["goal"])}</p><div class="card-end"><span>{'Đọc bài học' if published(item) else 'Xem đề cương'}</span>{ARROW}</div></a>''')
        groups.append(f'''<section class="chapter" data-chapter><div class="chapter-head"><span class="chapter-no">Chương {n:02}</span>
<h3>{e(ch["title"])}</h3></div><div class="grid">{''.join(cards)}</div></section>''')
    return shell("Lộ trình "+TITLE,"Lộ trình học AI Agent Engineering bằng tiếng Việt, kèm bài thực hành và video minh họa.",f'''
<main id="main" class="wrap"><section class="hero"><div class="hero-copy"><div class="eyebrow"><span class="short-rule"></span> Sổ tay thực hành</div>
<h1>AI Agent<br><em>Engineering</em></h1><p>Lộ trình học cách xây dựng, kiểm thử và vận hành AI agent qua từng bài thực hành bằng tiếng Việt.</p>
<a class="primary" href="{lesson_url(first)}">Bắt đầu học {ARROW}</a></div>
<figure class="art"><img src="assets/sheets.webp" width="1040" height="640" alt="Ba lớp minh họa cho mô hình, công cụ và kết quả của một agent.">
<figcaption><span>Hình 01</span><span>Mô hình · Công cụ · Kết quả</span></figcaption></figure></section>
<section id="bai-hoc" aria-labelledby="catalog-title"><div class="catalog-head"><div><h2 id="catalog-title">Danh mục bài học</h2>
<p>{len(CHAPTERS)} chương <span>·</span> {count} bài học <span>·</span> {total_live} bài đã đăng</p></div>
<div id="filters" aria-label="Lọc bài học" role="group" hidden><button data-filter="all" aria-pressed="true">Tất cả</button>
<button data-filter="live" aria-pressed="false">Đã đăng</button><button data-filter="plan" aria-pressed="false">Đề cương</button></div></div>
<span class="sr" id="filter-result" role="status"></span>{''.join(groups)}</section></main>
<script src="assets/catalog.js" defer></script>''',home=True)


def video_block(item):
    slug=item.get("video")
    if not slug:
        return ""
    for extension in ("mp4","webp","vtt"):
        if not (OUT/"media"/f"{slug}.{extension}").is_file():
            raise FileNotFoundError(f"Missing media for {slug}: {extension}")
    base="../../media/"+slug
    return f'''<section><h2>Video minh họa</h2><video playsinline controls preload="metadata" poster="{base}.webp">
<source src="{base}.mp4" type="video/mp4"><track kind="captions" srclang="vi" label="Tiếng Việt" src="{base}.vtt"></video>
<a class="under" href="{base}.mp4">Mở tệp video MP4 ↗</a></section>'''


def lesson_page(ch, item, idx):
    num=NUM[item["slug"]]
    blocks=[]
    for section in item.get("sections",[]):
        text="".join(f"<p>{e(p)}</p>" for p in section.get("paras",[]))
        if section.get("steps"):
            text+="<ol>"+"".join(f"<li>{e(x)}</li>" for x in section["steps"])+"</ol>"
        blocks.append(f'<section><h2>{e(section["title"])}</h2>{text}</section>')
    blocks.append(video_block(item))
    if item.get("summary"):
        blocks.append('<section><h2>Ghi chép sau bài học</h2>'+''.join(f'<p>{e(p)}</p>' for p in item["summary"])+'</section>')
    if item.get("exercise"):
        blocks.append('<section class="exercise"><h2>Bài tập thực hành</h2><p>'+e(item["exercise"])+'</p></section>')
    if item.get("tasks"):
        blocks.append('<section><h2>Nội dung dự kiến</h2><ol>'+''.join(f"<li>{e(x)}</li>" for x in item["tasks"])+'</ol><p class="note">Bản tổng hợp và video sẽ được bổ sung khi bài học được đăng.</p></section>')
    if item.get("sources"):
        links=''.join(f'<li><a href="{e(url)}">{e(name)} ↗</a></li>' for name,url in item["sources"])
        blocks.append(f'<section><h2>Tài liệu tham khảo</h2><ul>{links}</ul></section>')
    menu=''.join(f'<li><a href="{lesson_url(x,"../../")}" '+('aria-current="page"' if x==item else '')+f'><span>{NUM[x["slug"]]:02}</span>{e(x["title"])}</a></li>' for x in ch["lessons"])
    tail=f'<a class="next" href="../../#bai-hoc">Về danh mục {ARROW}</a>'
    if num<len(LESSONS):
        after=LESSONS[num]
        kind="Bài tiếp theo" if published(after) else "Đề cương tiếp theo"
        tail=f'<a class="next" href="{lesson_url(after,"../../")}"><small>{kind}</small><strong>{e(after["title"])} {ARROW}</strong></a>'
    return shell(item["title"],item["goal"],f'''<main id="main" class="wrap reading">
<a class="back" href="../../#bai-hoc">← Danh mục bài học</a><div class="read-layout"><article>
<div class="course-meta"><span>Chương {idx:02} / Bài {num:02}</span>{status(item)}</div><h1>{e(item["title"])}</h1>
<p class="lead">{e(item["goal"])}</p>{''.join(blocks)}{tail}</article>
<aside><div class="eyebrow">Chương {idx:02}</div><h2>{e(ch["title"])}</h2><ol>{menu}</ol></aside>
</div></main>''',prefix="../../")


if __name__=="__main__":
    if len(NUM)!=len(LESSONS):
        raise ValueError("Lesson slugs must be unique")
    for idx,chapter in enumerate(CHAPTERS,1):
        for item in chapter["lessons"]:
            directory=OUT/"bai"/item["slug"]
            directory.mkdir(parents=True,exist_ok=True)
            (directory/"index.html").write_text(lesson_page(chapter,item,idx),encoding="utf-8")
    (OUT/"index.html").write_text(home_page(),encoding="utf-8")
