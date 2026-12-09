"""Remove original download links while preserving gallery previews."""

import html
from pathlib import Path
import re

prefix = r"https:/+raw\.githubusercontent\.com/bifani/photogallery/main/gallery/"
output = Path("build_output")
expected = sum(
    p.is_file() and p.suffix.lower() == ".jpg" for p in Path("gallery").rglob("*")
)
removed = 0


def optimize_homepage(source: str) -> str:
    source = re.sub(
        r'<link\b(?=[^>]*\bhref=["\']public/(?:lightgallery/css/lightgallery\.css|'
        r'lightgallery/css/lg-exif\.min\.css|videojs/video-js\.min\.css)["\'])'
        r"[^>]*>\s*",
        "",
        source,
        flags=re.IGNORECASE,
    )
    source = re.sub(
        r'<script\b(?=[^>]*\bsrc=["\']public/(?:jquery\.min\.js|'
        r"videojs/video\.min\.js|lightgallery/js/(?:lightgallery\.js|"
        r"lg-autoplay\.js|lg-pager\.js|lg-thumbnail\.js|lg-video\.js|"
        r'lg-exif\.min\.js))["\'])[^>]*>\s*</script>\s*',
        "",
        source,
        flags=re.IGNORECASE,
    )
    source = re.sub(
        r"<script>\s*\$\(document\)\.ready\(function\(\)\s*\{\s*"
        r'\$\("#media"\)\.lightGallery\(\{.*?\}\);\s*\}\);\s*</script>\s*',
        "",
        source,
        flags=re.IGNORECASE | re.DOTALL,
    )
    source = re.sub(
        r'<script\b(?=[^>]*\bid=["\']gallery-escape-support["\'])'
        r"[^>]*>.*?</script>\s*",
        "",
        source,
        flags=re.IGNORECASE | re.DOTALL,
    )
    source = re.sub(
        r'<link\b(?=[^>]*\bid=["\']gallery-home-cover-preload["\'])'
        r"[^>]*>\s*",
        "",
        source,
        flags=re.IGNORECASE,
    )

    cover = re.search(
        r"""<a\b[^>]*\bstyle="[^"]*background-image:\s*url\('([^']+)'\)""",
        source,
        flags=re.IGNORECASE,
    )
    if cover is None:
        raise ValueError("Homepage is missing its first album cover background image")

    preload = (
        '<link id="gallery-home-cover-preload" rel="preload" as="image" '
        f'href="{html.escape(cover.group(1), quote=True)}" fetchpriority="high" />\n'
    )
    source, count = re.subn(
        r"</head\s*>", preload + "</head>", source, count=1, flags=re.I
    )
    if count != 1:
        raise ValueError("Homepage is missing its closing head element")
    return source


for page in output.rglob("*.html"):
    source = page.read_text()
    source, count = re.subn(
        r'(data-download-url=")' + prefix + r'[^"]*"',
        r'\g<1>false"',
        source,
    )
    removed += count
    source = re.sub(
        r'href="' + prefix + r'([^"]*)"',
        r'href="media/large/\1"',
        source,
    )
    assert not re.search(prefix, source), f"Original URL remains in {page}"
    if page == output / "index.html":
        source = optimize_homepage(source)
    elif 'id="gallery-escape-support"' not in source:
        # The bundled LightGallery registers arrow navigation but no Escape handler.
        # Route Escape through its existing close control, only while the modal is open.
        script = """<script id="gallery-escape-support">
document.addEventListener('keydown', function (event) {
  if (event.key !== 'Escape') return;
  const gallery = document.querySelector('.lg-outer.lg-visible');
  const close = gallery && gallery.querySelector('.lg-close');
  if (close) {
    event.preventDefault();
    close.click();
  }
});
</script>"""
        assert "</body>" in source, f"Missing body end in {page}"
        source = source.replace("</body>", script + "</body>", 1)
    page.write_text(source)
print(f"Disabled download controls: {removed}; expected photos: {expected}")
assert removed == expected, "Unexpected number of download controls"
assert not any((output / "media/original").rglob("*.jpg")), (
    "Original copies still present"
)
