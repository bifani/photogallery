from pathlib import Path
from html import unescape
from urllib.parse import unquote
import re

prefix = "https://raw.githubusercontent.com/bifani/photogallery/master/gallery/"
malformed = prefix.replace("https://", "https:/")
output = Path("build_output")
expected = {p.relative_to("gallery").as_posix() for p in Path("gallery").rglob("*") if p.is_file() and p.suffix.lower() == ".jpg"}
actual = set()
repaired = 0
for page in output.rglob("*.html"):
    source = page.read_text()
    repaired += source.count(malformed)
    normalized = source.replace(malformed, prefix)
    if normalized != source:
        page.write_text(normalized)
    for match in re.findall(re.escape(prefix) + r'[^"\x27<>]+', normalized):
        actual.add(unquote(unescape(match[len(prefix):])))
print(f"Repaired URL references: {repaired}")
missing = expected - actual
unexpected = actual - expected
print(f"Expected originals: {len(expected)}, linked: {len(actual)}, missing: {len(missing)}, unexpected: {len(unexpected)}")
assert not missing and not unexpected, "Original photo link mismatch"
assert not any((output / "media/original").rglob("*.jpg")), "Original copies still present"
