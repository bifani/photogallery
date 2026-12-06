"""Add nonvisual search and social metadata to generated gallery pages."""

from html import escape, unescape
from pathlib import Path
import re
from urllib.parse import quote

BASE = "https://bifani.github.io/photogallery/"
SITE = "Simone Bifani | Photo Gallery"
ROOT = Path("build_output")

for page in sorted(ROOT.rglob("*.html")):
    html = page.read_text(encoding="utf-8")
    relative = page.relative_to(ROOT).as_posix()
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
