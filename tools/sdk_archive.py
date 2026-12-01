"""Create a deterministic, directly browsable offline copy of the SDK handbook."""
from html import escape, unescape
from io import BytesIO
from pathlib import PurePosixPath
import posixpath
import re
from urllib.parse import urlsplit, urlunsplit
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

PREFIX = "openai-agents-sdk"
SITE = "https://dangthailinh.github.io/ai-agent-engineering/"

def make_archive(docs):
    manual = docs / PREFIX
    archive = manual / "aidex-openai-agents-sdk-vi.zip"
    files = [p for p in manual.rglob("*") if p.is_file() and p != archive]
    assets = ("paper.css", "theme.js", "sdk.css", "sdk-find.js", "icon.png", "aidex-robot.svg")
    files += [docs / "assets" / name for name in assets]
    files += list((docs / "assets/google-sans-code").glob("*"))
    names = {p.relative_to(docs).as_posix() for p in files}
    buf = BytesIO()
    def add(z, name, data):
        info = ZipInfo(name, (2026, 1, 1, 0, 0, 0))
        info.compress_type = ZIP_DEFLATED
        z.writestr(info, data)
    def local_link(match, rel):
        url = urlsplit(unescape(match[1]))
        if url.scheme or url.netloc or not url.path:
            return match[0]
        folder = posixpath.dirname(rel)
        resolved = posixpath.normpath(posixpath.join(folder, url.path))
        if resolved.endswith("aidex-openai-agents-sdk-vi.zip"):
            return 'href="'+SITE+PREFIX+'/aidex-openai-agents-sdk-vi.zip"'
        target = resolved if resolved in names else resolved.rstrip("/") + "/index.html"
        if target in names:
            path = posixpath.relpath(target, folder)
        else:
            path = SITE + (resolved.strip("./") + "/" if resolved != "." else "")
        return 'href="' + escape(urlunsplit(("", "", path, url.query, url.fragment))) + '"'
    with ZipFile(buf, "w") as z:
        add(z, "index.html", ('<!doctype html><html lang="vi"><meta charset="utf-8"><title>OpenAI Agents SDK tiếng Việt</title>'
             '<meta http-equiv="refresh" content="0; url=openai-agents-sdk/index.html"><a href="openai-agents-sdk/index.html">'
             'Mở bản tiếng Việt</a></html>').encode())
        for p in sorted(files):
            rel = p.relative_to(docs).as_posix()
            data = p.read_bytes()
            if p.suffix == ".html":
                text = re.sub(r'href="([^"]*)"', lambda m: local_link(m, rel), data.decode("utf-8"))
                data = text.replace("\r\n", "\n").encode()
            add(z, rel, data)
    content = buf.getvalue()
    if not archive.exists() or archive.read_bytes() != content:
        archive.write_bytes(content)
