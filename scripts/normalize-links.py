"""Remove original download links while preserving gallery previews."""

from pathlib import Path
import re

prefix = r"https:/+raw\.githubusercontent\.com/bifani/photogallery/master/gallery/"
output = Path("build_output")
expected = sum(
    p.is_file() and p.suffix.lower() == ".jpg" for p in Path("gallery").rglob("*")
)
removed = 0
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
    # The bundled LightGallery registers arrow navigation but no Escape handler.
    # Route Escape through its existing close control, only while the modal is open.
    marker = 'id="gallery-escape-support"'
    if marker not in source:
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
