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

Install Docker and jq, then run from the repository root:

```sh
jq --arg year "$(date -u +%Y)" '.footer = ("© Simone Bifani " + $year)' config.json > config.build.json
docker run --rm -v "$(pwd):/work" thumbsupgallery/thumbsup@sha256:28515408d131016dcd3936c92e32721cc19ab5e883543fa35f078632778237ce /bin/sh -c "cd /work && thumbsup --config config.build.json"
```

Thumbsup may normalize the HTTPS download prefix incorrectly. To reproduce
the publishing workflow locally, restore ownership of generated files on
Linux if necessary, then normalize the generated original-photo links:

```sh
sudo chown -R "$(id -u):$(id -g)" build_output
python3 - <<'PY'
from pathlib import Path

prefix = "https://raw.githubusercontent.com/bifani/photogallery/master/gallery/"
for page in Path("build_output").rglob("*.html"):
    source = page.read_text()
    normalized = source.replace(prefix.replace("https://", "https:/"), prefix)
    if normalized != source:
        page.write_text(normalized)
PY
```

Open the generated `build_output/index.html` or serve the output with a local static HTTP server.

## Development checks

Install [uv](https://docs.astral.sh/uv/), then configure the Git hooks:

```sh
uv tool install prek==0.5.4
prek install
prek run --all-files
```

The native `prek.toml` configuration defines the hooks. The independent
`quality.yml` workflow runs the same pinned prek version in CI.
Source media and generated output are excluded from generic hooks.
Review and stage any automatic fixes before committing.

## Publishing

GitHub Actions builds and validates pull requests. Pushes to `master` affecting gallery media, configuration, CSS or the publishing workflow build and publish the site using the official GitHub Pages artifact deployment actions. Manual dispatch and an annual January 1 rebuild are also supported. The Pages source must be set to GitHub Actions in repository settings.

Use dedicated branches and pull requests for all changes. Review CI results before merging.

## Media

Original photographs are linked directly from the public GitHub repository rather than copied into the Pages artifact. Display images and thumbnails remain local to the generated site. Depending on browser behavior, an original-photo link may open the image instead of initiating a download. CI validates the generated original-photo paths against the source gallery.

Organize media into album directories under `gallery/`. Review sensitive EXIF and GPS metadata before committing: source media in this public repository are accessible independently of the generated site. Do not commit generated thumbnails or build output.

## Credits

Based on [GitHub Pages Gallery](https://github.com/gautamkrishnar/github-pages-gallery), powered by Thumbsup.
