"""Regression tests for the gallery build scripts."""

from pathlib import Path
import subprocess
import sys

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


def run_script(name, *args, cwd):
    return subprocess.run(
        [sys.executable, str(SCRIPTS / name), *map(str, args)],
        cwd=cwd,
        check=True,
        capture_output=True,
        text=True,
    )


def test_cache_invalidation(tmp_path):
    source = tmp_path / "gallery"
    source.mkdir()
    output = tmp_path / "build_output"
    output.mkdir()
    photo = source / "photo.jpg"
    photo.write_bytes(b"before")
    for size in ("large", "small", "thumbs"):
        derivative = output / "media" / size / photo.name
        derivative.parent.mkdir(parents=True)
        derivative.write_bytes(b"cached")
    run_script("invalidate-cache.py", source, output, "--record", cwd=tmp_path)
    photo.write_bytes(b"after")
    run_script("invalidate-cache.py", source, output, cwd=tmp_path)
    assert not list(output.rglob("*.jpg"))


def test_disable_download_preserves_preview(tmp_path):
    source = tmp_path / "gallery"
    source.mkdir()
    (source / "photo.jpg").touch()
    output = tmp_path / "build_output"
    output.mkdir()
    page = output / "index.html"
    prefix = "https:/raw.githubusercontent.com/"
    url = prefix + "bifani/photogallery/main/gallery/photo.jpg"
    page.write_text(
        f'<html><head></head><body><a style="background-image: '
        f"url('media/small/Album/cover.jpg')\"></a>"
        f'<li data-src="media/large/photo.jpg" data-download-url="{url}">'
        f'<a href="{url}"><img src="media/thumbs/photo.jpg"></a></li></body></html>'
    )
    run_script("normalize-links.py", cwd=tmp_path)
    html = page.read_text()
    assert 'data-download-url="false"' in html
    assert 'data-src="media/large/photo.jpg"' in html
    assert 'src="media/thumbs/photo.jpg"' in html
    assert "raw.githubusercontent.com" not in html
    assert 'id="gallery-escape-support"' not in html
    assert 'id="gallery-home-cover-preload"' in html
    assert 'href="media/small/Album/cover.jpg"' in html


def test_homepage_skips_album_assets_but_album_pages_keep_them(tmp_path):
    (tmp_path / "gallery").mkdir()
    output = tmp_path / "build_output"
    output.mkdir()
    styles = (
        '<link rel="stylesheet" href="public/lightgallery/css/lightgallery.css">'
        '<link rel="stylesheet" href="public/videojs/video-js.min.css">'
        '<link rel="stylesheet" href="public/lightgallery/css/lg-exif.min.css">'
        '<link rel="stylesheet" href="public/core.css">'
        '<link rel="stylesheet" href="public/theme.css">'
    )
    scripts = (
        '<script src="public/jquery.min.js"></script>'
        '<script src="public/videojs/video.min.js"></script>'
        '<script src="public/lightgallery/js/lightgallery.js"></script>'
        '<script src="public/lightgallery/js/lg-video.js"></script>'
        '<script>$(document).ready(function() { $("#media").lightGallery({'
        "videojs: true"
        "}); });</script>"
        '<script id="gallery-escape-support">document.addEventListener("keydown", '
        "function () {});</script>"
    )
    home = output / "index.html"
    home.write_text(
        f"<html><head>{styles}</head><body>"
        '<a href="Album.html" style="background-image: '
        "url('media/small/Album/cover.jpg')\"></a>"
        f"{scripts}</body></html>"
    )
    album = output / "Album.html"
    album.write_text(
        f'<html><head>{styles}</head><body><ul id="media"></ul>{scripts}</body></html>'
    )

    run_script("normalize-links.py", cwd=tmp_path)
    home_html = home.read_text()
    album_html = album.read_text()

    assert "public/jquery.min.js" not in home_html
    assert "public/lightgallery/" not in home_html
    assert "public/videojs/" not in home_html
    assert "public/core.css" in home_html
    assert "public/theme.css" in home_html
    assert home_html.count('id="gallery-home-cover-preload"') == 1
    assert 'href="media/small/Album/cover.jpg"' in home_html
    assert 'id="gallery-escape-support"' not in home_html

    assert 'src="public/jquery.min.js"' in album_html
    assert 'src="public/lightgallery/js/lightgallery.js"' in album_html
    assert 'src="public/videojs/video.min.js"' in album_html
    assert 'href="public/lightgallery/css/lightgallery.css"' in album_html
    assert 'id="gallery-escape-support"' in album_html


def test_size_report(tmp_path):
    for name in ("gallery", "build_output"):
        (tmp_path / name).mkdir()
    (tmp_path / "gallery" / "photo.jpg").write_bytes(b"photo")
    result = run_script("report-size.py", cwd=tmp_path)
    assert "gallery .jpg: 1 files" in result.stdout


def test_validate_background_image_links(tmp_path):
    public = tmp_path / "public_site"
    cover = public / "media" / "small" / "Album Name" / "cover.jpg"
    cover.parent.mkdir(parents=True)
    cover.write_bytes(b"cover")
    (public / "index.html").write_text(
        "<a style=\"background-image: url('media/small/Album%20Name/cover.jpg')\">"
        "Album</a>"
    )

    valid = run_script("validate-links.py", public, cwd=tmp_path)
    assert "Checked 1 local references across 1 pages" in valid.stdout

    cover.unlink()
    invalid = subprocess.run(
        [sys.executable, str(SCRIPTS / "validate-links.py"), str(public)],
        cwd=tmp_path,
        capture_output=True,
        text=True,
    )
    assert invalid.returncode != 0
    assert "Broken reference: index.html:" in invalid.stdout
