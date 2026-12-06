"""Summarize Lighthouse audit scores in GitHub Actions."""

import json
import os
from pathlib import Path

reports = sorted(Path("lighthouse_reports").glob("*.json"))
assert len(reports) == 4, f"Expected four reports, found {len(reports)}"
lines = [
    "| Report | Performance | Accessibility | Best practices | SEO |",
    "| --- | ---: | ---: | ---: | ---: |",
]
for report in reports:
    data = json.loads(report.read_text(encoding="utf-8"))
    categories = data["categories"]
    scores = [
        str(round(categories[key]["score"] * 100))
        for key in ("performance", "accessibility", "best-practices", "seo")
    ]
    lines.append("| " + " | ".join([report.stem, *scores]) + " |")
summary = "\n".join(lines) + "\n"
print(summary)
if os.environ.get("GITHUB_STEP_SUMMARY"):
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as file:
        file.write(summary)
