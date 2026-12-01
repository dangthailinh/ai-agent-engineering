"""Build the Vietnamese OpenAI Agents SDK manual from the pinned, translated snapshot."""
import gzip
import json
from html import escape
from itertools import groupby
from pathlib import PurePosixPath
from urllib.parse import quote
from sdk_archive import make_archive

ROUTE = "openai-agents-sdk/"
SOURCE = "https://openai.github.io/openai-agents-python/"
UPSTREAM = "99621eecd790790df17fa228fbc070bba2306893"


def page_path(record):
    return record["path"] + "/" if record["path"] else ""


def section_id(groups):
    if groups[:2] == ["Tra cứu API", "Phần mở rộng"]:
        return "extensions"
    if groups == ["Bắt đầu"]:
        return "bat-dau"
    if groups == ["Hướng dẫn"]:
        return "huong-dan"
    if groups == ["Tra cứu API", "Agent"]:
        return "api"
    return ""


def build_manual(write, root):
    with gzip.open(root / "content/openai-sdk/manual.json.gz", "rt", encoding="utf-8") as file:
        records = json.load(file)
    snippets = json.loads((root / "content/openai-sdk/examples.json").read_text(encoding="utf-8"))
    index = []
    seen = set()
    for groups, group in groupby(records, key=lambda r: r["groups"]):
        group = list(group)
        anchor = section_id(groups)
        attr = f' id="{anchor}"' if anchor and anchor not in seen else ""
        seen.add(anchor)
        label = " / ".join(groups)
        links = "".join(f'<li data-search="{escape(r["title"]+" "+r["en"]+" "+r["path"]+" "+label)}">'
                        f'<a href="../{page_path(r)}">{escape(r["title"])}</a>'
                        + (f' <small lang="en">{escape(r["en"])}</small>' if r["en"] != r["title"] else "") + '</li>' for r in group)
        index.append(f'<section class="sdk-group"{attr}><h2>{escape(label)}</h2><ul>{links}</ul></section>')
    desc = "135 trang từ Intro đến Extensions, kèm 2 trang liên quan và ví dụ tiếng Việt để học từng mục."
    body = ('<main class="wrap sdk" id="main"><nav class="crumb"><a href="../../tai-lieu/">Thư viện tài liệu</a> / OpenAI Agents SDK</nav>'
            '<h1>Mục lục OpenAI Agents SDK</h1><p class="intro">' + desc + '</p>'
            '<nav class="sdk-bar" aria-label="Đi nhanh"><a href="../">Đọc từ đầu</a><a href="#api">Tra cứu API</a>'
            '<a href="#extensions">Extensions</a><a href="../aidex-openai-agents-sdk-vi.zip" download>Tải bản ngoại tuyến ↓</a></nav>'
            '<div id="sdk-find" hidden><label for="sdk-q">Tìm trang theo tên tiếng Việt, tiếng Anh hoặc tên API</label>'
            '<input type="search" id="sdk-q" placeholder="Ví dụ: chuyển giao, handoff, RedisSession">'
            '<p id="sdk-count" role="status"></p></div>'
            + ''.join(index) + '<script defer src="../../assets/sdk-find.js"></script></main>')
    write(ROUTE+"muc-luc/", "sdk", "Mục lục OpenAI Agents SDK", desc, body)
    for position, record in enumerate(records):
        path = page_path(record)
        base = "../" * len(PurePosixPath(path).parts)
        site = base + "../"
        title = escape(record["title"])
        groups = escape(" / ".join(record["groups"]))
        seq = f'{position+1} / 135' if position < 135 else "Trang liên quan"
        official = SOURCE + path
        chapter_id = ' id="' + escape(record["anchor"]) + '"' if record["anchor"] else ''
        nav = []
        for number, direction in ((position-1, "← Trang trước"), (position+1, "Trang tiếp →")):
            if 0 <= number < len(records):
                other = records[number]
                nav.append(f'<a href="{base + page_path(other) or "./"}"><small>{direction}</small>{escape(other["title"])}</a>')
        code = ""
        if record["path"] in snippets:
            snippet = snippets[record["path"]]
            code = ('<pre tabindex="0"><code>'+ escape(snippet["code"]) + '</code></pre>'
                    + '<p><strong>Quan sát.</strong> ' + escape(snippet["result"]) + '</p>')
        body = (f'<main class="wrap sdk" id="main"><nav class="crumb" aria-label="Đường dẫn">'
                f'<a href="{site}tai-lieu/">Tài liệu</a> / <a href="{base}muc-luc/">OpenAI Agents SDK</a></nav>'
                f'<p class="sdk-meta">{groups} · {seq}</p><h1{chapter_id}>{title}</h1>'
                f'<nav class="sdk-bar" aria-label="Điều hướng sổ tay"><a href="{base}muc-luc/">Mục lục tiếng Việt</a>'
                f'<a href="#vi-du-aidex">Ví dụ dễ hiểu</a><a href="{base}muc-luc/#extensions">Extensions</a>'
                f'<a href="{base}aidex-openai-agents-sdk-vi.zip" download>Tải cả bộ ↓</a></nav>'
                f'<aside class="sdk-example" id="vi-du-aidex"><h2>Ví dụ dễ hiểu</h2><p>{escape(record["example"])}</p>{code}</aside>'
                f'<article class="sdk-text" lang="vi" aria-label="Tài liệu dịch sang tiếng Việt">{record["body"]}</article>'
                f'<div class="sdk-credit">Bản Việt ngữ của AIDEX, có sử dụng dịch máy. Tên API và mã nguồn giữ theo bản tiếng Anh. '
                f'<a href="{official}">Đối chiếu bản chính thức ↗</a> · '
                f'<a href="https://github.com/openai/openai-agents-python/tree/{UPSTREAM}/{quote(path)}">Bản nguồn đã dùng</a> · '
                f'<a href="{base}LICENSE.txt">Giấy phép MIT</a></div>'
                f'<nav class="neighbors" aria-label="Trang liền kề">{"".join(nav)}</nav></main>')
        write(ROUTE + path, "sdk", record["title"]+" · OpenAI Agents SDK", record["example"], body)
    make_archive(root / "docs")
