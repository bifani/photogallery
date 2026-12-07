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
for report in reports:
    data = json.loads(report.read_text(encoding="utf-8"))
    lines.extend(["", f"### {report.stem}", ""])
    for category in ("accessibility", "performance", "best-practices"):
        lines.append(f"**{category} — failed scored audits**")
        for ref in data["categories"][category]["auditRefs"]:
            audit = data["audits"][ref["id"]]
            score = audit.get("score")
            if score is not None and score < 1 and ref.get("weight", 0) > 0:
                title = audit["title"]
                value = audit.get("displayValue", "")
                lines.append(f"- {ref['id']}: {title} ({score:.2f}) {value}".rstrip())
                for item in audit.get("details", {}).get("items", [])[:5]:
                    node = item.get("node", {})
                    if isinstance(node, dict) and node.get("selector"):
                        lines.append(f"  - Selector: `{node['selector']}`")
        lines.append("")
    for key in (
        "largest-contentful-paint",
        "cumulative-layout-shift",
        "total-blocking-time",
    ):
        audit = data["audits"].get(key, {})
        lines.append(f"- {key}: {audit.get('displayValue', 'n/a')}")
summary = "\n".join(lines) + "\n"
print(summary)
if os.environ.get("GITHUB_STEP_SUMMARY"):
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as file:
        file.write(summary)
