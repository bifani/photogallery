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

Install Docker and run from the repository root:

```sh
docker run --rm -v "$(pwd):/work" thumbsupgallery/thumbsup /bin/sh -c "cd /work && thumbsup --config config.json"
```

Open the generated `build_output/index.html` or serve the output with a local static HTTP server.

## Publishing

GitHub Actions builds and validates pull requests. Pushes to `master` build and publish the site using the official GitHub Pages artifact deployment actions. The Pages source must be set to GitHub Actions in repository settings.

Use dedicated branches and pull requests for all changes. Review CI results before merging.

## Media

Organize media into album directories under `gallery/`. Review sensitive EXIF and GPS metadata before committing: source media in this public repository are accessible independently of the generated site. Do not commit generated thumbnails or build output.

## Credits

Based on [GitHub Pages Gallery](https://github.com/gautamkrishnar/github-pages-gallery), powered by Thumbsup.
