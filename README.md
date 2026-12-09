# Simone Bifani | Photo Gallery

A personal static photography and video gallery, generated with [Thumbsup](https://thumbsup.github.io/) and published through GitHub Pages.

**Live gallery:** https://bifani.github.io/photogallery/

## Repository structure

- `gallery/`: source photographs, videos and album directories.
- `config.json`: Thumbsup configuration.
- `custom.css`: optional theme customizations.
- `build_output/`: generated site (not source content).
- `.github/workflows/gallery.yml`: build, validation and deployment.
- `.github/copilot-instructions.md`: repository-wide development guidelines.

## Local build

Install Docker, jq, uv and Python 3.12. From the repository root, install the
locked tooling and generate the build-specific footer:

```sh
uv sync --locked
jq --arg year "$(date -u +%Y)" '.footer = ("© Simone Bifani " + $year)' config.json > config.build.json
docker run --rm -v "$(pwd):/work" thumbsupgallery/thumbsup@sha256:28515408d131016dcd3936c92e32721cc19ab5e883543fa35f078632778237ce /bin/sh -c "cd /work && thumbsup --config config.build.json"
```

Thumbsup writes to `build_output/`. Restore ownership of those generated files
on Linux if necessary, then prepare and validate the public output:

```sh
sudo chown -R "$(id -u):$(id -g)" build_output
uv run --locked python scripts/normalize-links.py
uv run --locked python scripts/add-metadata.py
make stage-public
make validate-public
```

Serve the validated site with `uv run --locked python -m http.server 8000 --directory public_site`.
Remove the temporary `config.build.json` when finished.

## Development checks

Install [uv](https://docs.astral.sh/uv/), then configure the Git hooks:

```sh
uv tool install prek==0.5.4
prek install
make sync
make check
```

The Makefile exposes `sync`, `lock-check`, `lint`, `test` and `check` targets shared by local development and CI.
The native `prek.toml` configuration defines the hooks. The independent
`quality.yml` workflow runs the same pinned prek version in CI.
Source media and generated output are excluded from generic hooks.
Review and stage any automatic fixes before committing.

## Publishing

GitHub Actions builds and validates pull requests. Pushes to `main` affecting gallery media, configuration, CSS or the publishing workflow build and publish the site using the official GitHub Pages artifact deployment actions. Manual dispatch and an annual January 1 rebuild are also supported. The Pages source must be set to GitHub Actions in repository settings.

Use dedicated branches and pull requests for all changes. Review CI results before merging.

## Extended audits and caching

Run the **Extended browser QA** workflow manually from GitHub Actions or with
`gh workflow run extended-browser.yml --ref main`. It exercises Firefox and
WebKit, accessibility, visual comparison and Lighthouse; it does not publish
to Pages. The extended audit requires the reviewed visual reference manifest in
`docs/visual-baseline.json`; if the reference is missing, the audit fails rather
than reporting a successful comparison. The monthly **Gallery audit** workflow
also supports manual runs.

The homepage preloads its first album cover and omits LightGallery and Video.js
assets, which are only needed on album pages. Album pages retain the interactive
viewer and its required assets.

CI caches Thumbsup derivatives by configuration and source-media hashes. On a
cache miss, the recorded source hashes invalidate derivatives for changed and
removed photos before rebuilding. The internal hash manifest is excluded from
the public site.

## Media

Original-photo download controls are disabled in the published gallery. Display images and thumbnails remain local to the generated site. The public source repository still exposes original photographs; this is not access control.

Organize media into album directories under `gallery/`. Review sensitive EXIF and GPS metadata before committing: source media in this public repository are accessible independently of the generated site. Do not commit generated thumbnails or build output.

## Credits

Based on [GitHub Pages Gallery](https://github.com/gautamkrishnar/github-pages-gallery), powered by Thumbsup.
