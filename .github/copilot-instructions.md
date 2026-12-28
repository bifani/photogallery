# GitHub Copilot instructions

## Project architecture

- This repository hosts a personal static photo and video gallery using Thumbsup and GitHub Pages.
- Retain Thumbsup as the gallery generator. Do not migrate to Hugo or introduce a backend, database, or frontend framework without explicit owner approval.
- Source media live in `gallery/`; Thumbsup reads `config.json`, applies `custom.css`, and generates `build_output/`.
- The current publishing workflow is `.github/workflows/gallery.yml`; inspect its actual configuration before proposing changes.
- Preserve album structure, media quality, existing URLs, and visual behavior unless a change is explicitly requested.

## Git and pull requests

- Start every change from the up-to-date default branch (`main`) on a dedicated, descriptive branch.
- Never commit or push directly to the default branch or manually modify the generated publishing branch.
- Use one focused branch and pull request per logical change; avoid unrelated refactoring.
- Make small, atomic commits with descriptive Conventional Commit messages.
- Open a pull request against the default branch with a summary, rationale, validation results, and known limitations.
- Review the diff and relevant CI checks before requesting merge. Do not merge without explicit owner authorization.
- Never force-push shared branches, rewrite history, or change branch protection without explicit approval.

## Implementation and validation

- Use uv to install prek (`uv tool install prek==0.5.4`), run `prek install` once per clone, and run `prek run --all-files` before committing. Do not install the legacy pre-commit package.
- Use Python 3.12 and `uv sync --locked` for project tooling. Run `uv run --locked pytest -q` for regression tests.
- Run Ruff lint and formatting through prek before opening a PR. Add regression tests for changes to build scripts; use temporary fixtures rather than original media.
- Preserve the source-hash cache invalidation logic and test changed, added, and removed media when modifying caching.
- Keep gallery media excluded from generic formatting hooks; review and stage any hook fixes before committing.

- Inspect existing files and conventions before editing. Prefer minimal, maintainable changes and avoid unnecessary dependencies.
- Keep generated output and temporary files out of source commits.
- Preserve valid JSON and YAML; use strict JSON without comments for Thumbsup configuration.
- For changes affecting the gallery, run the Thumbsup build using the repository's configured environment and check generated pages, thumbnails, album navigation, and asset links.
- For workflow changes, validate YAML, action references, permissions, and trigger conditions. Pull requests should validate without publishing; deployment should occur only from the authorized default-branch workflow.
- Prefer reproducible builds, pinned dependencies, least-privilege permissions, and official GitHub Actions where practical.
- Report checks that could not be executed; never claim unverified success.

## Media, privacy, and performance

- Keep photo download controls disabled while preserving thumbnail enlargement. This is a UI restriction, not access control.
- Treat all committed media as publicly accessible. Check for sensitive EXIF/GPS metadata when adding or processing media.
- Do not delete, rename, recompress, or otherwise modify existing original media without explicit approval.
- Avoid committing duplicate media, generated thumbnails, secrets, credentials, or personal metadata.
- Consider repository growth, build duration, artifact size, and GitHub Pages constraints when proposing changes.
- Never rewrite Git history to reduce repository size without explicit approval and a documented recovery plan.

## Documentation

- Write repository documentation, code comments, commit messages, and pull request descriptions in English.
- Keep current plans under `plans/`, dated historical plans under `plans/archive/`,
  and QA references under `qa/`. Date and label status snapshots clearly.
- Keep the README aligned with actual configuration and deployment procedures.
- Document changes to build, publishing, media handling, or configuration alongside their implementation.
