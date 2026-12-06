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
    page.write_text(source)
print(f"Disabled download controls: {removed}; expected photos: {expected}")
assert removed == expected, "Unexpected number of download controls"
assert not any((output / "media/original").rglob("*.jpg")), (
    "Original copies still present"
)
