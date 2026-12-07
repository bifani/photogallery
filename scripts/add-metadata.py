"""Add nonvisual search and social metadata to generated gallery pages."""

from html import escape, unescape
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.parse import quote, unquote, urlsplit

BASE = "https://bifani.github.io/photogallery/"
SITE = "Simone Bifani | Photo Gallery"
ROOT = Path("build_output")


class PreviewImages(HTMLParser):
    def __init__(self):
        super().__init__()
        self.sources = []

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag == "img" and values.get("src"):
            self.sources.append(values["src"])
        if values.get("data-src"):
            self.sources.append(values["data-src"])


def preview_url(page, html):
    parser = PreviewImages()
    parser.feed(html)
    root = ROOT.resolve()
    for src in parser.sources:
        parsed = urlsplit(src)
        if parsed.scheme or parsed.netloc:
            continue
        path = (page.parent / unquote(parsed.path)).resolve()
        if not path.is_relative_to(root):
            continue
        relative = path.relative_to(root)
        if relative.parts[:1] != ("media",):
            continue
        if relative.parts[1:2] in (("thumbs",), ("small",)):
            large = root / "media" / "large" / Path(*relative.parts[2:])
            if large.is_file():
                path = large
        if path.is_file() and path.suffix.lower() in (".jpg", ".jpeg", ".png"):
            return BASE + quote(path.relative_to(root).as_posix())
    return None


for page in sorted(ROOT.rglob("*.html")):
    html = page.read_text(encoding="utf-8")
    # Preserve existing language declarations and allow browser zoom.
    html = re.sub(
        r"<html(?=[\\s>])(?![^>]*\\blang\\s*=)",
        '<html lang="en"',
        html,
        count=1,
        flags=re.I,
    )
    html = re.sub(
        r",\\s*(?:user-scalable\\s*=\\s*no|maximum-scale\\s*=\\s*[0-9.]+)",
        "",
        html,
        flags=re.I,
    )
    html = re.sub(
        r"""<meta\b[^>]*\bname=["']viewport["'][^>]*>""",
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        html,
        flags=re.I,
    )
    html = re.sub(
        r"""(<ul\b[^>]*\bid=["']media["'][^>]*>.*?</ul>)""",
        r"<main>\1</main>",
        html,
        count=1,
        flags=re.I | re.S,
    )
    relative = page.relative_to(ROOT).as_posix()
    if relative == "index.html":
        html = html.replace(
            '<div id="albums">',
            '<div id="albums" role="region" aria-label="Photo albums">',
        )
        html = re.sub(
            r"<h3>(.*?)</h3>",
            r'<h3 role="heading" aria-level="2">\1</h3>',
            html,
            flags=re.S,
        )
    url = BASE + ("" if relative == "index.html" else quote(relative))
    match = re.search(r"<title>(.*?)</title>", html, re.I | re.S)
    assert match, f"Missing title: {page}"
    title = unescape(match.group(1)).strip()
    description = (
        "A personal collection of photographic projects by Simone Bifani."
        if relative == "index.html"
        else f"Explore {title} in Simone Bifani's photo gallery."
    )
    tags = [
        f'<meta name="description" content="{escape(description, quote=True)}">',
        f'<link rel="canonical" href="{escape(url, quote=True)}">',
        f'<meta property="og:title" content="{escape(title, quote=True)}">',
        f'<meta property="og:description" content="{escape(description, quote=True)}">',
        f'<meta property="og:url" content="{escape(url, quote=True)}">',
        f'<meta property="og:site_name" content="{SITE}">',
        '<meta property="og:type" content="website">',
    ]
    image = preview_url(page, html)
    if image is None:
        candidates = sorted((ROOT / "media" / "large").rglob("*.jpg"))
        assert candidates, f"No preview image available: {page}"
        image = BASE + quote(candidates[0].relative_to(ROOT).as_posix())
    tags.extend(
        [
            f'<meta property="og:image" content="{escape(image, quote=True)}">',
            '<meta name="twitter:card" content="summary_large_image">',
        ]
    )
    assert not re.search(
        r'<(?:meta|link)\b[^>]*(?:og:title|rel="canonical"|name="description")',
        html,
        re.I,
    ), f"Existing metadata: {page}"
    html, count = re.subn(
        r"</head>", lambda _: "\n".join(tags) + "\n</head>", html, flags=re.I
    )
    assert count == 1, f"Unexpected head count: {page}"
    page.write_text(html, encoding="utf-8")
    print(f"Metadata: {relative}")
