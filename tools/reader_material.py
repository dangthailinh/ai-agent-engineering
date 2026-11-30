"""Extract small, inert reading records from the publishers' own feeds."""
from html import unescape
from html.parser import HTMLParser
from urllib.request import Request, urlopen
from urllib.parse import urlsplit
import re


def clean(text):
    return " ".join(unescape(text).split())


def blurb(text):
    words = clean(text).split()
    return " ".join(words[:24]) + ("…" if len(words) > 24 else "")


class Blocks(HTMLParser):
    def __init__(self, target):
        super().__init__(convert_charrefs=True)
        self.target = target
        self.current = None
        self.blocks = []

    def handle_starttag(self, tag, attrs):
        if tag == self.target:
            if self.current:
                self.finish()
            self.current = []

    def handle_endtag(self, tag):
        if tag == self.target and self.current is not None:
            self.finish()

    def handle_data(self, text):
        if self.current is not None:
            self.current.append(text)

    def finish(self):
        value = clean("".join(self.current))
        if value:
            self.blocks.append(value)
        self.current = None


def feed_reading(entry, kind, description):
    if kind == "release":
        parser = Blocks("li")
        parser.feed(entry.findtext("{*}content") or "")
        bullets = []
        for line in parser.blocks:
            line = re.sub(r"\s*\([0-9a-f]{7,40}\)\s*$", "", line)
            if line not in bullets:
                bullets.append(line)
        return {"changes": bullets[:24]} if bullets else {}
    if description:
        text = re.sub(r"<[^>]+>", " ", description).strip().splitlines()
        if text and len(clean(text[0]).split()) > 3:
            return {"abstract": blurb(text[0])}
    return {}


def public_intro(item):
    """Some feeds carry only the headline. Pick one short introduction for new entries."""
    url = item["url"]
    if item["source"] == "anthropic":
        slug = urlsplit(url).path.split("/")[-1]
        if not re.fullmatch(r"[a-z0-9-]+", slug):
            return {}
        url = f"https://raw.githubusercontent.com/anthropics/skills/main/skills/{slug}/SKILL.md"
    elif item["source"] != "hf" or urlsplit(url).netloc != "huggingface.co":
        return {}
    try:
        with urlopen(Request(url, headers={"User-Agent": "AIDEX-Library/1.0"}), timeout=8) as res:
            body = res.read(3_000_000).decode("utf-8", "replace")
    except OSError:
        return {}
    if item["source"] == "anthropic":
        front = body.split("---", 2)
        if len(front) < 3:
            return {}
        match = re.search(r"^description:\s*(.*?)(?=\n\w[\w-]*:|\Z)", front[1], re.S | re.M)
        summary = match.group(1).strip(" <>|-\n\r\t\"'") if match else ""
    else:
        parser = Blocks("p")
        parser.feed(body)
        summary = next((p for p in parser.blocks if len(p)>90 and "democratize artificial intelligence" not in p.lower()), "")
    return {"abstract": blurb(summary)} if summary else {}

def markdown_available(url):
    slug = urlsplit(url).path.removeprefix("/blog/")
    if not re.fullmatch(r"[a-z0-9-]+", slug):
        return False
    src = f"https://raw.githubusercontent.com/huggingface/blog/main/{slug}.md"
    try:
        with urlopen(Request(src, method="HEAD"), timeout=6) as response:
            return response.status == 200
    except OSError:
        return False
