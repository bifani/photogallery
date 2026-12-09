"""Validate local HTML links and generated media references."""

import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

BASE = "https://bifani.github.io/photogallery/"
ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else "public_site").resolve()
CSS_URL = re.compile(r"""url\(\s*(?:'([^']*)'|"([^"]*)"|([^)]*))\s*\)""", re.I)


class References(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        for key in ("href", "src", "data-src"):
            if values.get(key):
                self.urls.append(values[key])
        style = values.get("style", "")
        if "background-image" in style.lower():
            for match in CSS_URL.finditer(style):
                self.urls.append(
                    next(value for value in match.groups() if value is not None)
                )
        if tag == "meta" and values.get("property") in ("og:image", "og:url"):
            if values.get("content"):
                self.urls.append(values["content"])


def validate():
    errors = []
    count = 0
    pages = sorted(ROOT.rglob("*.html"))
    assert pages, "No HTML pages found"
    for page in pages:
        parser = References()
        parser.feed(page.read_text(encoding="utf-8"))
        page_url = BASE + page.relative_to(ROOT).as_posix()
        for reference in parser.urls:
            if reference.startswith("#"):
                continue
            url = urlsplit(urljoin(page_url, reference))
            if url.scheme != "https" or url.netloc != "bifani.github.io":
                continue
            if not url.path.startswith("/photogallery/"):
                continue
            relative = unquote(url.path.removeprefix("/photogallery/"))
            target = (ROOT / relative).resolve()
            if target.is_dir():
                target = target / "index.html"
            count += 1
            if not target.is_relative_to(ROOT) or not target.is_file():
                errors.append(f"{page.relative_to(ROOT)}: {reference}")
    print(f"Checked {count} local references across {len(pages)} pages")
    for error in errors:
        print(f"Broken reference: {error}")
    if errors:
        raise SystemExit(f"{len(errors)} broken references")


if __name__ == "__main__":
    validate()
