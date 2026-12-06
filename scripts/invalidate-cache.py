"""Invalidate cached derivatives using source content hashes."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("source", type=Path)
parser.add_argument("output", type=Path)
parser.add_argument("--record", action="store_true")
args = parser.parse_args()
manifest = args.output / ".source-hashes.json"
current = {
    p.relative_to(args.source).as_posix(): hashlib.file_digest(
        p.open("rb"), "sha256"
    ).hexdigest()
    for p in args.source.rglob("*")
    if p.is_file()
}
if args.record:
    manifest.write_text(json.dumps(current, sort_keys=True) + "\n")
else:
    if manifest.exists():
        previous = json.loads(manifest.read_text())
        changed = {p for p in previous if previous[p] != current.get(p)}
        for name in changed:
            for size in ("large", "small", "thumbs"):
                (args.output / "media" / size / name).unlink(missing_ok=True)
        print(f"Invalidated {len(changed)} changed or removed sources")
    elif args.output.exists():
        shutil.rmtree(args.output)
        print("No source manifest: discarded incompatible cache")
    for database in args.output.glob("*.db"):
        database.unlink()
