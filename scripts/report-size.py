from collections import Counter
from pathlib import Path

for root in (Path("gallery"), Path("build_output")):
    sizes = Counter()
    counts = Counter()
    for file in root.rglob("*"):
        if file.is_file():
            relative = file.relative_to(root)
            category = (
                "/".join(relative.parts[:2])
                if root.name == "build_output" and relative.parts[0] == "media"
                else root.name
            )
            key = (category, file.suffix.lower() or "(none)")
            sizes[key] += file.stat().st_size
            counts[key] += 1
    print(f"Size breakdown: {root}")
    for key, size in sizes.most_common():
        print(f"{key[0]} {key[1]}: {counts[key]} files, {size / 2**20:.2f} MiB")
