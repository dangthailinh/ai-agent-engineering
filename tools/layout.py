"""Shared page shell and navigation for the static course."""
from html import escape

ICONS = {
    "archive": '<rect x="3" y="4" width="18" height="4" rx="1.5"/><path d="M5 8v10a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8m-9 4h4"/>',
    "search": '<circle cx="10.5" cy="10.5" r="7"/><path d="m16 16 5 5"/>',
    "moon": '<path d="M20.8 14.1A9.2 9.2 0 0 1 9.9 3.2a9 9 0 1 0 10.9 10.9Z"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5"/>',
    "menu": '<path d="M3 6h18M7 12h14m-10 6h10"/>',
    "close": '<path d="m5 5 14 14m0-14L5 19"/>',
    "calendar": '<rect x="3.5" y="5" width="17" height="16" rx="2"/><path d="M7.5 3v4m9-4v4m-13 3h17M8 14h.01M12 14h.01M16 14h.01M8 17h.01M12 17h.01"/>',
    "book": '<path d="M12 6c-3-2-6-2-9-1v14c3-1 6-1 9 1 3-2 6-2 9-1V5c-3-1-6-1-9 1Zm0 0v14"/>',
    "left": '<path d="m12 5-7 7 7 7M5 12h16"/>',
    "right": '<path d="m12 5 7 7-7 7M19 12H3"/>',
    "back": '<path d="m15 5-7 7 7 7"/>',
}


def icon(name):
    return (f'<svg class="icon {name}" viewBox="0 0 24 24" width="24" height="24" '
            'fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
            f'stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>')


def shell(title, description, body, page, active, repo, site_name):
    root = "../" * page.count("/")
    brand = escape(site_name)
    tab_title = f"{escape(title)} · {brand}" if page else f"{brand} · Thư viện kỹ năng AI"
    links = [("lessons", "", "Bài học", ""), ("chapters", "chuong/", "Chương", ""),
             ("skills", "ky-nang/", "Kỹ năng", ""), ("library", "tai-lieu/", "Tài liệu", ""),
             ("feed", "ban-tin/", "Bản tin", ""),
             ("published", "da-dang/", "Bài đã đăng", "archive"),
             ("search", "tim-kiem/", "Tìm kiếm", "search")]
    nav = []
    for key, route, label, symbol in links:
        current = ' aria-current="location"' if key == active or (key == "library" and active == "sdk") else ""
        href = root + route or "./"
        if symbol:
            nav.append(f'<a class="icon-btn nav-{key}" href="{href}" aria-label="{label}" title="{label}"{current}>'
                       f'{icon(symbol)}<span class="mobile-label">{label}</span></a>')
        else:
            nav.append(f'<a href="{href}"{current}>{label}</a>')
    return f'''<!doctype html>
<html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{tab_title}</title><meta name="description" content="{escape(description)}">
<meta name="color-scheme" content="light dark"><link rel="icon" type="image/png" sizes="64x64" href="{root}assets/icon.png">
<link rel="icon" type="image/svg+xml" sizes="any" href="{root}assets/aidex-robot.svg">
<script src="{root}assets/theme.js"></script><link rel="stylesheet" href="{root}assets/paper.css">
{f'<link rel="stylesheet" href="{root}assets/{active}.css">' if active in {"feed", "sdk"} else ""}
</head><body><a class="skip" href="#main">Đến nội dung</a>
<header class="wrap" id="top"><div class="bar"><a class="brand" href="{root or './'}"><img src="{root}assets/aidex-robot.svg" alt="" width="32" height="32">{brand}</a>
<button class="menu-btn icon-btn" type="button" aria-label="Mở menu" aria-controls="nav" aria-expanded="false">{icon("menu")}{icon("close")}</button>
<nav id="nav" aria-label="Điều hướng chính">{''.join(nav)}
<button type="button" class="theme-btn icon-btn" aria-label="Đổi giao diện" title="Đổi giao diện sáng/tối">{icon("moon")}{icon("sun")}</button></nav></div></header>
{body}<footer class="wrap"><div class="foot"><span>{brand} · Thư viện kỹ năng AI</span>
<div class="foot-links"><a href="{root}de-cuong/">Đề cương</a><a href="{repo}" aria-label="Mã nguồn trên GitHub">GitHub ↗</a></div></div></footer></body></html>'''


def intro(root, label, description, crumb=None):
    return (f'<nav class="crumb" aria-label="Đường dẫn"><a href="{root or "./"}">Trang chủ</a> '
            f'<span aria-hidden="true">»</span> {escape(crumb or label)}</nav>'
            f'<h1>{escape(label)}</h1><p class="intro">{escape(description)}</p>')
